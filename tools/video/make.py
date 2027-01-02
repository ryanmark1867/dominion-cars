"""Build the media kit: narrated videos, captions, the GIF, the share card and logo PNG.

  pip install playwright edge-tts imageio-ffmpeg numpy && playwright install chromium
  python tools/video/make.py            # everything
  python tools/video/make.py gif stills # just some jobs (or a video name)

Narration text in scripts.json is sent to Microsoft's online speech service by edge-tts.
"""
import asyncio, json, re, subprocess, sys, tempfile, wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import edge_tts, imageio_ffmpeg
import numpy as np
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "media"
SCENE = (ROOT / "tools/video/scene.html").as_uri()
SCRIPTS = json.loads((ROOT / "tools/video/scripts.json").read_text("utf-8"))
FF = imageio_ffmpeg.get_ffmpeg_exe()
VOICE, FPS, PAD, PAUSE = "en-CA-LiamNeural", 24, 0.45, 0.5
SIZES = {"vertical": (540, 960), "wide": (960, 540)}  # rendered at 2x


def ff(*args):
    subprocess.run([FF, "-y", "-loglevel", "error", *map(str, args)], check=True)


def seconds(path):
    err = subprocess.run([FF, "-i", str(path)], capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)


def quietest(x, at):
    """The quietest spot within 50 ms of a word boundary, in samples."""
    spots = range(max(0, int((at - .05) * 24000)), int((at + .05) * 24000), 24)
    return min(spots, key=lambda i: np.abs(x[max(0, i - 120):i + 120]).mean())


def narrate(name, tmp):
    """Speak each line, time each beat to it, and write one audio track plus captions."""
    beats, t, vtt, inputs, chain = [dict(b) for b in SCRIPTS[name]["beats"]], 0.0, "WEBVTT\n", [], []
    stamp = lambda s: f"{int(s // 60):02d}:{s % 60:06.3f}"

    async def one(text, path):
        words, audio = [], b""
        rate, text = re.match(r"([+-]\d+%)? ?(.*)", text).groups()
        async for c in edge_tts.Communicate(re.sub(r"[][]", "", text).replace("VIN", "vin").replace("RAV4", "Rav 4"), VOICE, rate=rate or "+0%", boundary="WordBoundary").stream():
            if c["type"] == "audio":
                audio += c["data"]
            elif c["type"] == "WordBoundary":
                words.append((c["text"], c["offset"] / 1e7, c["duration"] / 1e7))
        path.write_bytes(audio)
        return words

    async def speak(parts):
        return await asyncio.gather(*(one(p, tmp / f"{i}-{j}.mp3") for i, ps in enumerate(parts) for j, p in enumerate(ps)))
    # "speak" in scripts.json overrides how a line is said. " | " is a pause (" |0.8 " sets its seconds). " + " joins
    # two takes with only the hush a hard consonant needs (so join before one), and words in [brackets] are spoken, to set the intonation, but cut out.
    # A take can start with a speed, such as "-10% ".
    parts = [[p.strip() for p in re.split(r" (?:\|[\d.]*|\+) ", b.get("speak", b["say"]))] for b in beats]
    timings = iter(asyncio.run(speak(parts)))
    for i, b in enumerate(beats):
        audio, joins = [], re.findall(r" (\|[\d.]*|\+) ", b.get("speak", ""))
        for j, part in enumerate(parts[i]):
            words = next(timings)
            x = np.frombuffer(subprocess.run([FF, "-v", "error", "-i", str(tmp / f"{i}-{j}.mp3"), "-ac", "1", "-ar", "24000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
            loud = np.flatnonzero(np.abs(x) > .006)  # speech files start and end in silence, so trim it
            a, z = max(0, loud[0] - 480), loud[-1] + 480
            lag = loud[0] / 24000 - words[0][1]  # the reported word times run about 0.1 s early
            part = re.sub(r"^[+-]\d+% ", "", part)
            if part.startswith("["):
                a = quietest(x, words[len(part[1:part.index("]")].split())][1] + lag)
            if part.endswith("]"):
                z = quietest(x, words[len(part[:part.rindex("[")].split())][1] + lag)
            x = x[a:z].copy()
            x[:72] *= np.linspace(0, 1, 72); x[-72:] *= np.linspace(1, 0, 72)  # 3 ms, so no join clicks
            gap = 0 if not j else .035 if joins[j - 1] == "+" else float(joins[j - 1][1:] or PAUSE)
            audio += [np.zeros(int(gap * 24000), np.float32), x]
        with wave.open(str(tmp / f"{i}.wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000)
            w.writeframes((np.clip(np.concatenate(audio), -1, 1) * 32767).astype("<i2").tobytes())
        spoken = seconds(tmp / f"{i}.wav")
        b["at"], b["len"] = t, spoken + PAD + (1.4 if b.get("end") else 0)
        vtt += f"\n{stamp(t + .2)} --> {stamp(t + .2 + spoken)}\n{b['say']}\n"
        inputs += ["-i", tmp / f"{i}.wav"]
        chain.append(f"[{i}]adelay={int((t + .2) * 1000)}:all=1[a{i}]")
        t += b["len"]
    n = len(beats)
    ff(*inputs, "-filter_complex", ";".join(chain) + ";" + "".join(f"[a{i}]" for i in range(n)) + f"amix={n}:normalize=0,loudnorm=I=-16:TP=-1.5,apad[o]",
       "-map", "[o]", "-t", t, "-ar", 48000, tmp / "voice.wav")
    (OUT / f"{name}.vtt").write_text(vtt, "utf-8", newline="\n")
    return beats, t


def render(beats, total, size, fps, encode_args, scale=2, scene="scene.html", **opts):
    """Step the scene frame by frame and pipe the pictures to ffmpeg."""
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": size[0], "height": size[1]}, device_scale_factor=scale)
        pg.goto((ROOT / "tools/video" / scene).as_uri(), wait_until="networkidle")
        pg.evaluate("async d => {await Promise.all(['800 40px Overpass','700 40px \"Overpass Mono\"'].map(f=>document.fonts.load(f))); setup(d)}", {"beats": beats, **opts})
        assert pg.evaluate("document.fonts.check('800 40px Overpass')"), "Overpass did not load"
        enc = subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(fps), "-i", "-", *map(str, encode_args)], stdin=subprocess.PIPE)
        for f in range(round(total * fps)):
            pg.evaluate("t => seek(t)", f / fps)
            enc.stdin.write(pg.screenshot(type="jpeg", quality=93))
        enc.stdin.close()
        br.close()
        if enc.wait():
            raise RuntimeError("ffmpeg failed")


def video(job):
    name, shape, beats, total, audio = job
    cars = {"look-for-the-2": ("rav4", "#eceff0"), "built-in-canada": ("civic", "#eceff0"), "why-it-matters": ("pacifica", "#eceff0")}[name]
    render(beats, total, SIZES[shape], FPS, ["-i", audio, "-c:v", "libx264", "-crf", 21, "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", OUT / f"{name}-{shape}.mp4"], car=cars[0], color=cars[1])
    if shape == "vertical":  # poster for the media page: the frame the first key message has settled on
        ff("-ss", beats[2]["at"] + beats[2]["len"] * .7, "-i", OUT / f"{name}-vertical.mp4", "-frames:v", 1, "-vf", "scale=720:-1", OUT / f"{name}-poster.jpg")
    return f"{name}-{shape}.mp4 {total:.1f}s"


def loop():
    """The beats of the square animation, shared by the GIF and its video version."""
    # Opens on the campaign line, because some apps show only the first frame.
    beats = [dict(bg="green", end=True, text="Look for the 2"), dict(bg="stop", plate="1", text="Built in the U.S."), dict(bg="stop", plate="4", text="Built in the U.S."), dict(bg="stop", plate="5", text="Built in the U.S."),
             dict(bg="green", plate="2", text="Built in Canada")]
    t = 0
    for b, n in zip(beats, (1.8, .9, .9, .9, 2.4)):
        b["at"], b["len"] = t, n
        t += n
    return beats, t


SUB = "Check the first character of the VIN"


def silent(name):
    """Beats, length and scene settings of a silent square animation."""
    if name == "look-for-the-2":
        return *loop(), dict(still=True, sub=SUB)
    order, t, beats = {"stop-sign": [("1", 1.7), ("4", 1.3), ("5", 1.3), ("2", 2.6)], "canada-map": [("2", 2.6), ("1", 1.3), ("4", 1.3), ("5", 1.5)]}[name], 1.6, [dict(at=0, len=1.6, end=True)]
    for d, n in order:
        beats.append(dict(at=t, len=n, d=d))
        t += n
    return beats, t, dict(scene="signs.html", look={"stop-sign": "signs", "canada-map": "map"}[name])


def gif(name="look-for-the-2"):
    beats, t, opts = silent(name)
    render(beats, t, (540, 540), 12, ["-filter_complex", "scale=600:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle", OUT / f"{name}.gif"], **opts)
    return f"{name}.gif"


def square(name="look-for-the-2"):
    """The GIF as a video, for apps such as Threads that refuse GIFs: four loops with a silent sound track."""
    beats, t, opts = silent(name)
    once = OUT / f"{name}-once.mp4"
    render(beats, t, (540, 540), 30, ["-c:v", "libx264", "-crf", 16, "-pix_fmt", "yuv420p", once], **opts)
    ff("-stream_loop", 3, "-i", once, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-c:v", "libx264", "-crf", 18, "-preset", "slow", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-r", 30, "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", OUT / f"{name}-square.mp4")
    once.unlink()
    return f"{name}-square.mp4"


def stills(_=None):
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": 1200, "height": 630})
        pg.goto(SCENE, wait_until="networkidle")
        pg.evaluate("b => {setup({beats:[b],still:true}); seek(1)}", {"at": 0, "len": 3, "bg": "green", "card": "If the VIN starts with 2, the vehicle was built in Canada."})
        # Park two of the cars on the road.
        pg.evaluate("() => {const d = document.querySelector('#drv'); d.style.cssText = 'display:flex;gap:150px;width:auto;left:50%;bottom:6%;transform:translateX(-50%)'; d.innerHTML = [['rav4','#cf202d'],['charger','#f08a1d'],['silverado','#2f7fd6']].map(c => carSVG(...c).replace('<svg ', '<svg style=\"width:230px\" ')).join('')}")
        pg.evaluate("document.fonts.ready")
        pg.screenshot(path=OUT / "share-card.png")
        pg.set_viewport_size({"width": 1160, "height": 880})
        pg.set_content(f"<body style='margin:0;background:transparent'>{(ROOT / 'img/logo.svg').read_text('utf-8').replace('<svg ', '<svg width=1160 height=880 ', 1)}")
        pg.screenshot(path=OUT / "logo.png", omit_background=True)
        br.close()
    return "share-card.png, logo.png"


def main():
    OUT.mkdir(exist_ok=True)
    want = sys.argv[1:] or [*SCRIPTS, "gif", "square", "stop-sign", "canada-map", "stills"]
    with tempfile.TemporaryDirectory() as td, ProcessPoolExecutor(6) as pool:
        futures = [pool.submit(f) for k, f in (("gif", gif), ("square", square), ("stills", stills)) if k in want]
        futures += [pool.submit(f, k) for k in ("stop-sign", "canada-map") if k in want for f in (gif, square)]
        for name in (n for n in SCRIPTS if n in want):
            tmp = Path(td) / name
            tmp.mkdir()
            beats, total = narrate(name, tmp)
            futures += [pool.submit(video, (name, s, beats, total, tmp / "voice.wav")) for s in SIZES]
        for f in futures:
            print(f.result(), flush=True)


if __name__ == "__main__":
    main()

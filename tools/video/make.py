"""Build the media kit: narrated videos, captions, the GIF, the share card and logo PNG.

  pip install playwright edge-tts imageio-ffmpeg && playwright install chromium
  python tools/video/make.py            # everything
  python tools/video/make.py gif stills # just some jobs (or a video name)

Narration text in scripts.json is sent to Microsoft's online speech service by edge-tts.
"""
import asyncio, json, re, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import edge_tts, imageio_ffmpeg
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "media"
SCENE = (ROOT / "tools/video/scene.html").as_uri()
SCRIPTS = json.loads((ROOT / "tools/video/scripts.json").read_text("utf-8"))
FF = imageio_ffmpeg.get_ffmpeg_exe()
VOICE, FPS, PAD = "en-CA-LiamNeural", 24, 0.45
SIZES = {"vertical": (540, 960), "wide": (960, 540)}  # rendered at 2x


def ff(*args):
    subprocess.run([FF, "-y", "-loglevel", "error", *map(str, args)], check=True)


def seconds(path):
    err = subprocess.run([FF, "-i", str(path)], capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)


def narrate(name, tmp):
    """Speak each line, time each beat to it, and write one audio track plus captions."""
    beats, t, vtt, inputs, chain = [dict(b) for b in SCRIPTS[name]["beats"]], 0.0, "WEBVTT\n", [], []
    stamp = lambda s: f"{int(s // 60):02d}:{s % 60:06.3f}"

    async def speak():
        await asyncio.gather(*(edge_tts.Communicate(b["say"].replace("VIN", "vin").replace("RAV4", "Rav 4"), VOICE).save(str(tmp / f"{i}.mp3")) for i, b in enumerate(beats)))
    asyncio.run(speak())
    for i, b in enumerate(beats):
        # Speech files end in silence, so trim it before timing the beat.
        ff("-i", tmp / f"{i}.mp3", "-af", "areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse", tmp / f"{i}.wav")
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


def render(beats, total, size, fps, encode_args, scale=2, **opts):
    """Step the scene frame by frame and pipe the pictures to ffmpeg."""
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": size[0], "height": size[1]}, device_scale_factor=scale)
        pg.goto(SCENE, wait_until="networkidle")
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


def gif(_=None):
    # Opens on the campaign line, because some apps show only the first frame.
    beats = [dict(bg="green", end=True, text="Look for the 2"), dict(bg="stop", plate="1", text="Built in the U.S."), dict(bg="stop", plate="4", text="Built in the U.S."), dict(bg="stop", plate="5", text="Built in the U.S."),
             dict(bg="green", plate="2", text="Built in Canada")]
    t = 0
    for b, n in zip(beats, (1.8, .9, .9, .9, 2.4)):
        b["at"], b["len"] = t, n
        t += n
    render(beats, t, (540, 540), 12, ["-filter_complex", "scale=600:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle", OUT / "look-for-the-2.gif"], still=True, sub="Check the first character of the VIN")
    return "look-for-the-2.gif"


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
    want = sys.argv[1:] or [*SCRIPTS, "gif", "stills"]
    with tempfile.TemporaryDirectory() as td, ProcessPoolExecutor(6) as pool:
        futures = [pool.submit(f) for k, f in (("gif", gif), ("stills", stills)) if k in want]
        for name in (n for n in SCRIPTS if n in want):
            tmp = Path(td) / name
            tmp.mkdir()
            beats, total = narrate(name, tmp)
            futures += [pool.submit(video, (name, s, beats, total, tmp / "voice.wav")) for s in SIZES]
        for f in futures:
            print(f.result(), flush=True)


if __name__ == "__main__":
    main()

"""Move the spoken emphasis onto one word, in the same voice.

The speech service decides which word to stress and ignores hints in the text. This reshapes the
pitch, length and loudness of the recording around a chosen word (pitch-synchronous overlap-add).
"""
import numpy as np

PEAK, LEVEL = 168, 108  # Hz: top of the stressed word, and the ceiling for the words before it
HOP = .005


def track(x, sr):
    """Pitch in Hz every 5 ms, 0 where there is no voice."""
    n, lo, hi, out = int(.045 * sr), int(sr / 260), int(sr / 65), []
    pad = np.pad(x, n // 2)
    for i in range(0, len(x), int(HOP * sr)):
        s = pad[i:i + n] - pad[i:i + n].mean()
        if len(s) < n or np.sqrt((s ** 2).mean()) < .012:
            out.append(0); continue
        size = 2 ** int(np.ceil(np.log2(2 * n)))
        a = np.fft.irfft(np.abs(np.fft.rfft(s, size)) ** 2)[:hi + 2] / np.linspace(1, 1 - (hi + 1) / n, hi + 2)
        peaks = [k for k in range(lo, hi) if a[k] > a[k - 1] and a[k] >= a[k + 1] and a[k] > .5 * a[0]]
        best = max((a[k] for k in peaks), default=0)
        out.append(next((sr / k for k in peaks if a[k] > .88 * best), 0))
    f = np.array(out)
    return np.array([np.median(f[max(0, i - 2):i + 3]) if f[i] else 0 for i in range(len(f))])


def marks(x, sr, f):
    """One mark per voice pulse, and one every 5 ms elsewhere. Returns positions, periods, voiced."""
    k = max(3, int(sr / 900)); low = np.convolve(x, np.hanning(k) / np.hanning(k).sum(), "same")
    at = lambda p: f[min(len(f) - 1, int(p / sr / HOP))]
    pos, per, voi, p, fresh = [], [], [], 0, True
    while p < len(x):
        h = at(p)
        if not h:
            pos.append(p); per.append(int(HOP * sr)); voi.append(False); p += int(HOP * sr); fresh = True; continue
        T = int(sr / h); w = T // 2 if fresh else T // 6
        a, b = max(0, p - w), min(len(x), p + w + 1)
        q = a + int(np.argmax(low[a:b]))
        if pos and q <= pos[-1] + T // 3: q = p
        pos.append(q); per.append(T); voi.append(True); fresh = False; p = q + T
    return np.array(pos), np.array(per), np.array(voi)


def stress(x, sr, words, i, longer=1.25, gain_db=8):
    """words: [(text, start, length)] in seconds; i: index of the word to stress."""
    f = track(x, sr); start, size = words[i][1], words[i][2]; end = start + size
    t = np.arange(len(f)) * HOP
    begin = 0
    for j in range(i - 1, -1, -1):  # the sentence starts after the last long gap
        begin = words[j][1]
        if j and words[j][1] - words[j - 1][1] - words[j - 1][2] > .4: break
    goal = f.copy()
    before = (t >= begin) & (t < start) & (f > 0)
    goal[before] = np.minimum(f[before], LEVEL + .15 * (f[before] - LEVEL))
    u = (t - start) / size; inside = (u >= 0) & (u < 1) & (f > 0)
    goal[inside] = np.interp(u[inside], [0, .35, .55, 1], [LEVEL + 12, PEAK, PEAK - 4, 98])
    ratio = np.where(f > 0, goal / np.where(f > 0, f, 1), np.nan)
    ok = ~np.isnan(ratio); ratio = np.interp(t, t[ok], ratio[ok])
    win = np.hanning(9) / np.hanning(9).sum(); ratio = np.convolve(np.pad(ratio, 4, "edge"), win, "valid")
    knots_in = [0, start, end, len(x) / sr]; d = size * (longer - 1); knots_out = [0, start, end + d, len(x) / sr + d]
    pos, per, voi = marks(x, sr, f); n = int(knots_out[-1] * sr); y = np.zeros(n + sr); norm = np.zeros(n + sr); p = 0.0
    while p < n:
        src = np.interp(p / sr, knots_out, knots_in) * sr; k = int(np.argmin(np.abs(pos - src))); T = per[k]
        r = np.interp(src / sr, t, ratio) if voi[k] else 1
        g = np.arange(-T, T + 1); ok = (pos[k] + g >= 0) & (pos[k] + g < len(x)) & (int(p) + g >= 0); g = g[ok]
        w = .5 + .5 * np.cos(np.pi * g / T)
        y[int(p) + g] += x[pos[k] + g] * w; norm[int(p) + g] += w; p += T / r
    y = (y / np.maximum(norm, .35))[:n]
    at = np.arange(n) / sr
    lift = np.interp(at, [start - .04, start + .05, end + d - .08, end + d + .02], [0, gain_db, gain_db, 0])
    return (y * 10 ** (lift / 20)).astype(np.float32), [(w, *(lambda a, b: (a, b - a))(*np.interp([s, s + l], knots_in, knots_out))) for w, s, l in words]

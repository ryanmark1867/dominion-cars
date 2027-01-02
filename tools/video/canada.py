"""Write canada.js, the outline of Canada used by signs.html.

  python tools/video/canada.py path/to/countries-50m.json

The input is countries-50m.json from the npm package world-atlas (Natural Earth data, public domain).
"""
import json, sys
from math import atan, cos, log, pi, radians, sin, tan
from pathlib import Path

d = json.loads(Path(sys.argv[1]).read_text("utf-8"))
(sx, sy), (tx, ty) = d["transform"]["scale"], d["transform"]["translate"]
canada = next(g for g in d["objects"]["countries"]["geometries"] if g["properties"]["name"] == "Canada")


def arc(i):
    x = y = 0
    pts = []
    for dx, dy in d["arcs"][i if i >= 0 else ~i]:
        x += dx; y += dy
        pts.append((x * sx + tx, y * sy + ty))
    return pts if i >= 0 else pts[::-1]


# Lambert conformal conic, the shape Canadians know from atlases.
p1, p2, l0 = radians(49), radians(77), radians(-95)
f = lambda p: tan(pi / 4 + p / 2)
n = log(cos(p1) / cos(p2)) / log(f(p2) / f(p1))
k = cos(p1) * f(p1) ** n / n


def project(lon, lat):
    r, a = k / f(radians(min(lat, 89))) ** n, n * (radians(lon) - l0)
    return r * sin(a), r * cos(a)


rings = []
for poly in canada["arcs"]:
    for ring in poly:
        pts = [q for i in ring for q in arc(i)]
        rings.append([project(*q) for q in pts])
xs, ys = [x for r in rings for x, _ in r], [y for r in rings for _, y in r]
s, x0, y0 = 1000 / (max(xs) - min(xs)), min(xs), min(ys)
path, kept = "", 0
for r in rings:
    r = [((x - x0) * s, (y - y0) * s) for x, y in r]
    if abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1]))) / 2 < 12:
        continue  # specks
    out = [r[0]]
    for q in r[1:]:
        if abs(q[0] - out[-1][0]) + abs(q[1] - out[-1][1]) > 1.6:
            out.append(q)
    path += "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in out) + "Z"
    kept += 1
h = (max(ys) - y0) * s
Path(__file__).with_name("canada.js").write_text(f"// Made by canada.py from Natural Earth data (public domain). 1000 wide, {h:.0f} high.\nconst CANADA='{path}';\n", "utf-8", newline="\n")
print(kept, "pieces", round(h), "high", len(path), "characters")

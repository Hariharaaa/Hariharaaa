"""The HST mark: three letters bent from bundles of wire.

`tubes()` is the model. blender/hero.py builds the sculpture from it, for the README and for the live version on the companion site.
Units: the letters are 280 tall, centred on 0,0, y up, z towards the viewer.
"""
import math

from svgkit import n

R = 23  # half the thickness of a letter


def _line(x1, y1, x2, y2, steps=26):
    return [(x1 + (x2 - x1) * i / steps, y1 + (y2 - y1) * i / steps) for i in range(steps + 1)]


def _arc(cx, cy, rx, ry, a, b, steps=30):
    return [(cx + rx * math.cos(math.radians(a + (b - a) * i / steps)), cy + ry * math.sin(math.radians(a + (b - a) * i / steps))) for i in range(steps + 1)]


def tubes():
    """Centre lines, back to front. One bundle bends through the S and runs on as the bar of the T.

    `call` is the crossbar of the H, the one part that carries the accent.
    """
    top, rail, s = 140, 140 - R, 0
    one = _arc(s, -rail / 2, 63, rail / 2, -152, 90, 40) + _arc(s, rail / 2, 63, rail / 2, 270, 90, 30)[1:] + _line(s, rail, 262, rail, 24)[1:]
    return [dict(name="call", path=_line(-246, 0, -112, 0, 20)), dict(name="left", path=_line(-246, -top, -246, top)),
            dict(name="stem", path=_line(168, -top, 168, rail)), dict(name="one", path=one), dict(name="right", path=_line(-112, -top, -112, top))]


def frames(path):
    """Each point with the direction the bundle runs in and how far along it is."""
    out, far = [], 0
    for i, p in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        size = math.dist(a, b)
        far += math.dist(p, path[i - 1]) if i else 0
        out.append((*p, (b[0] - a[0]) / size, (b[1] - a[1]) / size, far))
    return out


def split(track, groups, tone_of):
    """Cuts one line into runs of equal tone. Stretches that face away are left out."""
    run, tone = [], None
    for here, v in track:
        now = tone_of(v) if v[2] > .02 else None
        if run:
            run.append(here)
        if now != tone:
            if tone is not None:
                groups.setdefault(tone, []).append(run)
            run, tone = [here], now
    if tone is not None and len(run) > 1:
        groups.setdefault(tone, []).append(run)


def trace(points):
    """Relative coordinates, dropping points that lie on a straight run."""
    keep = [points[0]]
    for p, q in zip(points[1:], points[2:]):
        a = keep[-1]
        if abs((p[0] - a[0]) * (q[1] - a[1]) - (p[1] - a[1]) * (q[0] - a[0])) > .6:
            keep.append(p)
    keep.append(points[-1])
    x, y = (round(v, 1) for v in keep[0])
    d = f"M{n(x)} {n(y)}"
    for px, py in keep[1:]:
        px, py = round(px, 1), round(py, 1)
        d += f"l{n(px - x)} {n(py - y)}"
        x, y = px, py
    return d.replace(" -", "-")

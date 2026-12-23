"""Small drawing kit behind the profile artwork. Standard library only."""
import json
import math
import re
from pathlib import Path

GLYPHS = json.loads((Path(__file__).parent / "glyphs.json").read_text())


def n(v):
    s = f"{v:.1f}"
    return "0" if s in ("-0.0", "0.0") else s.removesuffix(".0")


# ---- lettering: outlined, so it looks the same on every device ----------------

def measure(text, size, style="text", track=0):
    face = GLYPHS[style]
    w = sum(face["glyphs"][c][0] for c in text)
    w += sum(face["kern"].get(a + b, 0) for a, b in zip(text, text[1:]))
    return w * size / 1000 + track * max(len(text) - 1, 0)


def text(s, x, y, size, fill, style="text", anchor="start", track=0, extra=""):
    face, k = GLYPHS[style], size / 1000
    x -= {"start": 0, "middle": 0.5, "end": 1}[anchor] * measure(s, size, style, track)
    out = []
    for i, c in enumerate(s):
        adv, d = face["glyphs"][c]
        out.append(re.sub(r"(-?\d+) (-?\d+)",
                          lambda m: f"{int(m[1]) * k + x:.2f} {int(m[2]) * k + y:.2f}", d))
        x += (adv + face["kern"].get(s[i:i + 2], 0)) * k + track
    return f'<path fill="{fill}" d="{"".join(out)}"{extra}/>'


# ---- noise and contour lines --------------------------------------------------

def _hash(ix, iy, seed):
    h = (ix * 374761393 + iy * 668265263 + seed * 974711) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 32767.5 - 1


def noise(x, y, seed=1):
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    ux, uy = (t * t * t * (t * (t * 6 - 15) + 10) for t in (fx, fy))
    a, b = _hash(ix, iy, seed), _hash(ix + 1, iy, seed)
    c, d = _hash(ix, iy + 1, seed), _hash(ix + 1, iy + 1, seed)
    return (a + (b - a) * ux) * (1 - uy) + (c + (d - c) * ux) * uy


def contours(field, box, step, levels):
    """Marching squares. Returns {level: [polyline, ...]}."""
    x0, y0, x1, y1 = box
    nx, ny = int((x1 - x0) / step), int((y1 - y0) / step)
    g = [[field(x0 + i * step, y0 + j * step) for i in range(nx + 1)] for j in range(ny + 1)]
    edges = {1: "LB", 2: "BR", 3: "LR", 4: "TR", 6: "TB", 7: "LT",
             8: "LT", 9: "TB", 11: "TR", 12: "LR", 13: "BR", 14: "LB"}
    result = {}
    for lv in levels:
        links = {}

        def point(kind, i, j):
            if kind in "TB":
                j += kind == "B"
                a, b = g[j][i], g[j][i + 1]
                return ("h", i, j), (x0 + (i + (lv - a) / (b - a)) * step, y0 + j * step)
            i += kind == "R"
            a, b = g[j][i], g[j + 1][i]
            return ("v", i, j), (x0 + i * step, y0 + (j + (lv - a) / (b - a)) * step)

        pos = {}
        for j in range(ny):
            for i in range(nx):
                case = (8 * (g[j][i] > lv) + 4 * (g[j][i + 1] > lv)
                        + 2 * (g[j + 1][i + 1] > lv) + (g[j + 1][i] > lv))
                pairs = ["LT", "BR"] if case == 5 else ["TR", "LB"] if case == 10 else \
                    [edges[case]] if case in edges else []
                for p in pairs:
                    (ka, pa), (kb, pb) = point(p[0], i, j), point(p[1], i, j)
                    pos[ka], pos[kb] = pa, pb
                    links.setdefault(ka, []).append(kb)
                    links.setdefault(kb, []).append(ka)
        lines, seen = [], set()
        for start in sorted(links, key=lambda k: len(links[k])):  # open ends first
            if start in seen:
                continue
            chain, cur = [start], start
            seen.add(start)
            while True:
                nxt = next((k for k in links[cur] if k not in seen), None)
                if nxt is None:
                    break
                seen.add(nxt)
                chain.append(nxt)
                cur = nxt
            if len(links[start]) == 2 and start in links[cur] and len(chain) > 2:
                chain.append(start)
            if len(chain) > 5:
                lines.append([pos[k] for k in chain])
        result[lv] = lines
    return result


def smooth(pts, gap=7):
    """Polyline to a light, smooth quadratic path in relative coordinates."""
    closed = pts[0] == pts[-1]
    keep = [pts[0]]
    for p in pts[1:-1]:
        if math.dist(p, keep[-1]) >= gap:
            keep.append(p)
    if not closed:
        keep.append(pts[-1])
    if len(keep) < 3:
        return ""
    mid = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    if closed:
        start, ring = mid(keep[-1], keep[0]), keep
        steps = [(p, mid(p, ring[(i + 1) % len(ring)])) for i, p in enumerate(ring)]
    else:
        start = keep[0]
        steps = [(p, mid(p, keep[i + 2]) if i + 2 < len(keep) - 1 else keep[-1])
                 for i, p in enumerate(keep[1:-1])]
    cx, cy = round(start[0], 1), round(start[1], 1)
    d = f"M{n(cx)} {n(cy)}"
    for c, e in steps:
        ex, ey = round(e[0], 1), round(e[1], 1)
        d += f"q{n(c[0] - cx)} {n(c[1] - cy)} {n(ex - cx)} {n(ey - cy)}"
        cx, cy = ex, ey
    return (d + ("z" if closed else "")).replace(" -", "-")


# ---- shared pieces --------------------------------------------------------------

def node(x, y, r, color, bg, halo=True):
    ring = f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r * 2.4)}" fill="{color}" opacity=".16"/>' if halo else ""
    return (ring + f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{bg}" stroke="{color}" stroke-width="{n(r * .45)}"/>')


def signal(d, color, head, width=2, dur=7, delay=0, tail=9):
    """A light travelling along a path. Still reads as a highlight when animation is off."""
    out = ""
    for length, w, c, o in ((tail, width, color, .55), (tail * .45, width, color, 1), (.35, width * 2.1, head, 1)):
        out += (f'<path class="s" pathLength="100" d="{d}" stroke="{c}" stroke-width="{n(w)}" opacity="{o}" '
                f'stroke-dasharray="{length:g} 200" style="--o:{length:g};animation-duration:{dur}s;animation-delay:{delay}s"/>')
    return f'<g fill="none" stroke-linecap="round">{out}</g>'


MOTION = ("<style>.s{stroke-dashoffset:calc(var(--o) * 1px - 62px);animation:t 7s linear infinite}"
          "@keyframes t{from{stroke-dashoffset:calc(var(--o) * 1px)}to{stroke-dashoffset:calc(var(--o) * 1px - 110px)}}"
          "@media(prefers-reduced-motion:reduce){.s{animation:none}}</style>")


def svg(w, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{title}"><title>{title}</title>{body}</svg>\n')

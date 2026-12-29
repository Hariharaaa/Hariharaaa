"""Small drawing kit behind the profile artwork. Standard library only."""
import json
import math
import re
from pathlib import Path
from xml.sax.saxutils import escape

GLYPHS = json.loads((Path(__file__).parent / "glyphs.json").read_text())


def n(v):
    s = f"{v:.1f}"
    return "0" if s in ("-0.0", "0.0") else s.removesuffix(".0")


def mix(a, b, t):
    a, b = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (a, b))
    return "#" + "".join(f"{round(x + (y - x) * max(0, min(1, t))):02X}" for x, y in zip(a, b))


# ---- lettering: outlined, so it looks the same on every device ----------------

def measure(text, size, style="text", track=0):
    face = GLYPHS[style]
    w = sum(face["glyphs"][c][0] for c in text)
    w += sum(face["kern"].get(a + b, 0) for a, b in zip(text, text[1:]))
    return w * size / 1000 + track * max(len(text) - 1, 0)


def fit(s, width, size, style="text"):
    """Keep only characters we have outlines for, and shorten to fit."""
    s = " ".join("".join(c if c in GLYPHS[style]["glyphs"] else " " for c in s).split())
    if measure(s, size, style) <= width:
        return s
    while s and measure(s + "...", size, style) > width:
        s = s[:-1]
    return s.rstrip(" ,.;:-") + "..."


def _outline(d, k, x, y):
    """A glyph in the final size, in relative coordinates: about half the bytes of absolute ones."""
    out, px, py = "", 0, 0
    for command, points in re.findall(r"([MLQCZ])([^MLQCZ]*)", d):
        pts = [(round(int(a) * k + x, 1), round(int(b) * k + y, 1)) for a, b in re.findall(r"(-?\d+) (-?\d+)", points)]
        if command == "M":
            out += f"M{n(pts[0][0])} {n(pts[0][1])}"
            start = pts[0]
        elif command == "Z":
            out, pts = out + "z", [start]
        else:
            out += command.lower() + " ".join(f"{n(a - px)} {n(b - py)}" for a, b in pts)
        px, py = pts[-1]
    return out.replace(" -", "-")


def text(s, x, y, size, fill, style="text", anchor="start", track=0, extra=""):
    face, k = GLYPHS[style], size / 1000
    x -= {"start": 0, "middle": 0.5, "end": 1}[anchor] * measure(s, size, style, track)
    out = []
    for i, c in enumerate(s):
        adv, d = face["glyphs"][c]
        out.append(_outline(d, k, x, y))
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


MOTION = ("<style>.s{stroke-dashoffset:calc(var(--o) * 1px - 62px);animation:t 7s linear infinite}"
          "@keyframes t{from{stroke-dashoffset:calc(var(--o) * 1px)}to{stroke-dashoffset:calc(var(--o) * 1px - 110px)}}"
          "@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>")


class Story:
    """One looping story, told in CSS keyframes.

    What an element looks like without its animation is the finished picture. The loop opens on that
    picture (it starts at `rest` percent) and it is also what reduced-motion visitors keep.
    """

    def __init__(self, loop, rest=88):
        self.loop, self.rest, self.rules = loop, rest, {}

    def at(self, frames, dur=0, delay=None, ease="ease-in-out"):
        """frames: {percent or (from, to): css}. Returns a class attribute."""
        body = "".join(",".join(f"{q:g}%" for q in (k if isinstance(k, tuple) else (k,))) + "{" + css + "}"
                       for k, css in frames.items())
        wait = -self.loop * self.rest / 100 if delay is None and not dur else (delay or 0)
        key = (body, dur or self.loop, wait, ease)
        name = self.rules.setdefault(key, f"k{len(self.rules)}")
        return f' class="{name}"'

    def show(self, a, b, low=0, ease="ease-out"):
        """Hidden until a, fully there by b, then it stays until the loop starts over."""
        return self.at({0: "opacity:1", 4: f"opacity:{low}", a: f"opacity:{low}", (b, 100): "opacity:1"}, ease=ease)

    def pop(self, a, b, small=.6):
        """Like show, but it lands with a little spring. Draw the element around 0,0."""
        return self.at({0: "opacity:1;transform:none", 4: f"opacity:0;transform:scale({small})",
                        a: f"opacity:0;transform:scale({small})", (a + b) / 2: "opacity:1;transform:scale(1.08)",
                        (b, 100): "opacity:1;transform:none"})

    def ring(self, x, y, r, color, a, b, grow=3.2, width=3):
        """A pulse that spreads once. Not part of the finished picture."""
        c = self.at({(0, a): "opacity:0;transform:scale(1)", a + 1: "opacity:.9;transform:scale(1)",
                     (b, 100): f"opacity:0;transform:scale({grow})"}, ease="ease-out")
        return (f'<g transform="translate({n(x)} {n(y)})"><circle r="{n(r)}" fill="none" stroke="{color}" '
                f'stroke-width="{width}" opacity="0"{c}/></g>')

    def run(self, d, color, a, b, head="#fff", width=3, tail=16):
        """A light that crosses the path once, between a and b."""
        out = ""
        for length, w, c, o in ((tail, width, color, .6), (tail * .4, width, color, 1), (.4, width * 2.2, head, 1)):
            k = self.at({(0, a): f"stroke-dashoffset:{length:g}px", (b, 100): "stroke-dashoffset:-102px"})
            out += (f'<path d="{d}" pathLength="100" stroke="{c}" stroke-width="{n(w)}" opacity="{o}" '
                    f'stroke-dasharray="{length:g} 300" stroke-dashoffset="-102"{k}/>')
        return f'<g fill="none" stroke-linecap="round">{out}</g>'

    def style(self):
        out = ""
        for (body, dur, wait, ease), name in self.rules.items():
            out += f"@keyframes {name}{{{body}}}.{name}{{animation:{name} {dur:g}s {ease} {wait:g}s infinite}}"
        return out


def motion(*stories):
    return MOTION.replace("@media", "".join(s.style() for s in stories) + "@media", 1)


def svg(w, h, title, body):
    title = escape(title, {'"': "&quot;"})
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{title}"><title>{title}</title>{body}</svg>\n')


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

"""The HST mark: three letters bent from bundles of wire, modelled in 3D and lit from above.

`tubes()` is the model. The README drawings here and the live version on the companion site are both made from it.
Units: the letters are 280 tall, centred on 0,0, y up, z towards the viewer.
"""
import math

from svgkit import mix, n

R = 23  # half the thickness of a letter
STRANDS = 32  # wires around each bundle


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


def camera(yaw, pitch, scale, cx, cy, far=1500):
    ya, pa = math.radians(yaw), math.radians(pitch)

    def turn(x, y, z):
        x, z = x * math.cos(ya) + z * math.sin(ya), -x * math.sin(ya) + z * math.cos(ya)
        return x, y * math.cos(pa) - z * math.sin(pa), y * math.sin(pa) + z * math.cos(pa)

    def see(x, y, z):
        x, y, z = turn(x, y, z)
        k = scale * far / (far - z)
        return cx + x * k, cy - y * k
    return turn, see


def unit(*v):
    size = math.hypot(*v)
    return tuple(c / size for c in v)


def step(a, b, v):
    v = max(0, min(1, (v - a) / (b - a)))
    return v * v * (3 - 2 * v)


def metal(nx, ny, nz, near):
    """How bright polished steel is when it faces this way: it mirrors a dim room with a pale ceiling."""
    rx, ry = 2 * nz * nx, 2 * nz * ny
    return .04 + near * (.30 * step(-.2, 1, ry) + .13 * step(.35, 1, -rx) + .16 * step(.5, .95, rx) + .05 * step(.3, 1, -ry))


def lamp(nx, ny, nz, near, at):
    """A long studio light. `at` swings it round the object, from -1 to 1."""
    rx, ry, rz = 2 * nz * nx, 2 * nz * ny, 2 * nz * nz - 1
    a = at * .85
    across = rx * math.cos(a) - rz * math.sin(a)
    return near * max(1 - step(.05, .26, abs(across + .42)), .9 * (1 - step(.04, .2, abs(ry - .62 - .2 * at))) * step(-.5, .3, rz + .5))


def sculpture(t, view, wire=1.5, tones=9, twist=0, lamps=(0,), s=None):
    """The mark as SVG. Wires are cut where the light changes and gathered by tone, so it stays a small file.

    With several lamps, each gets its own layer of highlights and they fade into each other: the light moves, the object doesn't.
    """
    turn, see = view
    out, glow = "", [""] * len(lamps)
    for tube in tubes():
        points, call = frames(tube["path"]), tube["name"] == "call"
        sides = ([], [])
        for x, y, tx, ty, _ in points:
            ax, ay, _z = turn(tx, ty, 0)
            size = math.hypot(ax, ay)
            c, edge = see(x, y, 0), see(x - ty * R, y + tx * R, 0)
            r = max(math.dist(c, edge), 1) * 1.02
            for side, sign in zip(sides, (1, -1)):
                side.append((c[0] - sign * ay / size * r, c[1] - sign * ax / size * r))
        shape = "M" + "L".join(f"{n(a)} {n(b)}" for a, b in sides[0] + sides[1][::-1]) + "z"
        ink = lambda v: (mix(mix(BODY, STEEL_HOT, .42), STEEL_HOT, v * 3) if call else mix("#2A2F36", "#DDE1E6", v * 1.9))
        body, bright = {}, [{} for _ in lamps]
        for w in range(STRANDS):
            track = []
            for x, y, tx, ty, far in points:
                a = math.tau * w / STRANDS + far * twist
                q = math.cos(a) * -ty, math.cos(a) * tx, math.sin(a)
                track.append((see(x + q[0] * R, y + q[1] * R, q[2] * R), (*turn(*q), reach(x, y))))
            split(track, body, lambda v: round(metal(*v) * (tones - 1) * 1.6))
            for lit, at in zip(bright, lamps):
                split(track, lit, lambda v: round(lamp(*v, at) * 5) or None)
        layer = lambda groups, color: "".join(f'<path d="{"".join(trace(r) for r in runs)}" stroke="{color(tone)}"/>' for tone, runs in sorted(groups.items()))
        ends = ""
        for i, sign in ((0, -1), (-1, 1)):  # a cut end that faces us shows every wire as a dot
            x, y, tx, ty, _ = points[i]
            if turn(tx * sign, ty * sign, 0)[2] > .05:
                ring = lambda r, count: [see(x - math.cos(q) * ty * r, y + math.cos(q) * tx * r, math.sin(q) * r) for q in (math.tau * k / count for k in range(count))]
                ends += (f'<path d="M{"L".join(f"{n(a)} {n(b)}" for a, b in ring(R, 30))}z" fill="{BODY}"/>'
                         f'<path d="{"".join(f"M{n(a)} {n(b)}h0" for r in (.93, .7, .46, .22) for a, b in ring(r * R, round(26 * r)))}" stroke="#DDE1E6" stroke-width="{n(wire * 1.25)}"/>')
        out += f'<path d="{shape}" fill="{mix(BODY, STEEL_HOT, .2) if call else BODY}"/>' + layer(body, lambda k: ink(k / (tones - 1)))
        shades = (0, .22, .42, .62, .82, 1)
        for k, groups in enumerate(bright):
            hot = layer(groups, lambda k: mix(ink(.35), "#FFD9CF" if call else "#FFFFFF", shades[k]))
            if len(lamps) == 1:
                out += hot
            else:  # painted with its own tube, so a nearer letter still covers it
                out += f'<g{phase(s, k, len(lamps))} opacity="{int(k == 0)}">{hot}</g>'
        out += ends
    return f'<g fill="none" stroke-width="{wire}" stroke-linecap="round" stroke-linejoin="round">{out}</g>'


BODY, STEEL_HOT = "#0C0E11", "#FF6846"  # the same dark steel and the same accent in both themes


def reach(x, y):
    """The light hangs above the S, so the feet of the letters sink into shade."""
    return .30 + .70 * step(330, 40, math.hypot(x * .55 - 10, y - 130))


def phase(s, k, count):
    """Layer k of `count` lights: 0 is the resting one, the light swings out through 1, 2 and back, then the other way."""
    half = count // 2
    there, other = list(range(half + 1)), [0, *range(half + 1, count)]
    order = there + there[-2:0:-1] + other + other[-2:0:-1]
    return s.at({100 * i / len(order): f"opacity:{int(order[i % len(order)] == k)}" for i in range(len(order) + 1)}, ease="linear", delay=0)


def split(track, groups, tone_of):
    """Cuts one wire into runs of equal tone. The far side of the bundle is left out."""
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

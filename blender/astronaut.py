"""The astronaut who travels through the whole page: a white and graphite suit, a mirrored visor, orange lamps.

Everything is worked out from a pose: where the elbows, wrists, knees and ankles are. The suit is built in metres, facing -y.
"""
import math
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import materials
import shapes
from materials import rgb

PATCH = Path(__file__).parent / "textures/patch.png"
NAME = Path(__file__).parent / "textures/name.png"

# (elbow, wrist, way the palm faces) and (knee, ankle, way the toes point), left side first (+x)
FLOATING = dict(arms=[((.455, -.13, 1.235), (.36, -.40, 1.215), (-.5, .2, -1)), ((-.45, -.10, 1.26), (-.66, -.34, 1.31), (.3, -.1, -1))],
                legs=[((.155, -.27, .56), (.20, -.01, .19), (.1, -1, -.55)), ((-.14, -.13, .46), (-.19, .22, .14), (-.1, -.7, -.95))])
STANDING = dict(arms=[((.40, .02, 1.17), (.43, -.10, .92), (-1, 0, 0)), ((-.40, .03, 1.17), (-.44, -.06, .91), (1, 0, 0))],
                legs=[((.13, -.05, .50), (.15, .02, .13), (.25, -1, 0)), ((-.13, -.04, .50), (-.16, .02, .13), (-.25, -1, 0))])


# ---- fabric and shell ------------------------------------------------------------

def cloth(name, color, weave=520.0, rough=.86):
    """Woven outer layer: a fine grid, soft wear, and a little dust in the hollows."""
    m, n, end = materials.blank(name)
    uv = n("ShaderNodeTexCoord", out=2)
    a = n("ShaderNodeTexWave", named={"Vector": uv, "Scale": weave / 6, "Distortion": .4}, out=1, bands_direction="X")
    b = n("ShaderNodeTexWave", named={"Vector": uv, "Scale": weave / 6, "Distortion": .4}, out=1, bands_direction="Y")
    grid = n.math("MULTIPLY", a, b)
    place = n("ShaderNodeTexCoord", out=3)
    wear = n("ShaderNodeTexNoise", named={"Vector": place, "Scale": 9.0, "Detail": 6.0, "Roughness": .62})
    crease = n("ShaderNodeTexNoise", named={"Vector": place, "Scale": 46.0, "Detail": 4.0, "Roughness": .55})
    c = rgb(color)
    tint = n("ShaderNodeMix", named={0: n.ramp(wear, (.30, 1.0), (.62, 0.0)), 6: c, 7: (c[0] * .74, c[1] * .73, c[2] * .71, 1)}, out=2, data_type="RGBA")
    height = n.math("ADD", n.math("MULTIPLY", grid, .22), n.math("MULTIPLY", crease, 1.0))
    return materials.finish(m, n, end, (height, .34, .004), Base_Color=tint, Roughness=rough, Sheen_Weight=.35, Sheen_Roughness=.45, Specular_IOR_Level=.3)


def shell(name, color, rough=.34):
    """Moulded composite: smooth, faintly orange-peeled, with a clear coat that picks up long highlights."""
    m, n, end = materials.blank(name)
    place = n("ShaderNodeTexCoord", out=3)
    peel = n("ShaderNodeTexNoise", named={"Vector": place, "Scale": 60.0, "Detail": 2.0})
    wear = n("ShaderNodeTexNoise", named={"Vector": place, "Scale": 5.0, "Detail": 7.0, "Roughness": .65})
    c = rgb(color)
    tint = n("ShaderNodeMix", named={0: n.ramp(wear, (.32, .7), (.6, 0.0)), 6: c, 7: (c[0] * .82, c[1] * .82, c[2] * .82, 1)}, out=2, data_type="RGBA")
    return materials.finish(m, n, end, (peel, .05, .002), Base_Color=tint, Roughness=n.math("MULTIPLY_ADD", wear, .18, rough - .09), Coat_Weight=.35, Coat_Roughness=.16)


def picture(name, file, glow=0.0):
    """A printed badge. The picture's own transparency cuts it out."""
    m, n, end = materials.blank(name)
    image = bpy.data.images.load(str(file), check_existing=True)
    tex = n("ShaderNodeTexImage", n("ShaderNodeTexCoord", out=2), image=image)
    body = n("ShaderNodeBsdfPrincipled", named={"Base Color": tex, "Roughness": .7, "Emission Color": tex, "Emission Strength": glow})
    n.plug(end.inputs[0], n("ShaderNodeMixShader", tex.node.outputs[1], n("ShaderNodeBsdfTransparent"), body))
    return m


def visor(color="#EBC795", rough=.02):
    """Gold on glass: a warm mirror that lets a little of the dark inside show where it faces us."""
    m, n, end = materials.blank("visor")
    smudge = n("ShaderNodeTexNoise", named={"Vector": n("ShaderNodeTexCoord", out=3), "Scale": 14.0, "Detail": 5.0})
    facing = n("ShaderNodeLayerWeight", .28, out=1)
    inside = n("ShaderNodeBsdfPrincipled", named={"Base Color": rgb("#050608"), "Roughness": .25})
    gold = n("ShaderNodeBsdfGlossy", named={"Color": rgb(color), "Roughness": n.math("MULTIPLY_ADD", smudge, .05, rough)})
    n.plug(end.inputs[0], n("ShaderNodeMixShader", n.math("MULTIPLY_ADD", facing, .22, .76), inside, gold))
    return m


def kit(lamps=1.0):
    return dict(white=cloth("suit white", "#E3E5E8"), graphite=cloth("suit graphite", "#2B2F37", 420, .8), orange=cloth("suit orange", "#E2561F"),
                shell=shell("suit shell", "#E9EAEC"), dark=shell("suit dark shell", "#23272E", .42), metal=materials.brushed("suit metal", "#B4B8BE", .28, (80, 80, 80)),
                rubber=materials.matte("suit rubber", "#16181C", .62, .2), glass=visor(), lamp=materials.lamp("suit lamp", "#FF713D", 9 * lamps),
                cool=materials.lamp("suit cool lamp", "#45D9FF", 5 * lamps), head=materials.lamp("suit head lamp", "#F4F8FF", 16 * lamps))


# ---- building with rings of points ------------------------------------------------

def loft(name, rings, material, caps=True, uv=None):
    """A skin over a row of rings. rings: (rows, around, 3)"""
    rings = np.asarray(rings, float)
    rows, around = rings.shape[:2]
    faces = [(i * around + k, i * around + (k + 1) % around, (i + 1) * around + (k + 1) % around, (i + 1) * around + k) for i in range(rows - 1) for k in range(around)]
    if caps:
        faces += [tuple(range(around - 1, -1, -1)), tuple((rows - 1) * around + k for k in range(around))]
    u, v = np.meshgrid(np.linspace(0, 1, around), np.linspace(0, 1, rows))
    return shapes.mesh(name, rings.reshape(-1, 3), faces, material, uv=np.stack([u, v], -1).reshape(-1, 2) if uv is None else uv)


def oval(middle, across, up, a, b, square=2.0, around=64):
    """One ring: a circle that turns into a rounded box as `square` grows."""
    t = np.linspace(0, math.tau, around, endpoint=False)
    c, s = np.cos(t), np.sin(t)
    x, y = np.sign(c) * np.abs(c) ** (2 / square) * a, np.sign(s) * np.abs(s) ** (2 / square) * b
    return np.asarray(middle, float) + x[:, None] * np.asarray(across, float) + y[:, None] * np.asarray(up, float)


def frames(path):
    """A steady pair of directions across a path, so a tube round it doesn't twist."""
    along = np.gradient(path, axis=0)
    along /= np.linalg.norm(along, axis=1, keepdims=True)
    side = np.cross(along[0], (0, 1, 0) if abs(along[0][1]) < .9 else (1, 0, 0))
    sides, ups = [], []
    for t in along:
        side = side - t * side.dot(t)
        side = side / np.linalg.norm(side)
        sides.append(side)
        ups.append(np.cross(t, side))
    return along, np.array(sides), np.array(ups)


def folds(u, a, seed, deep):
    """How far the cloth stands out: sharp little ridges across the limb, long soft ones along it."""
    v = Vector((u * 15 + seed * 7.3, math.cos(a) * .75, math.sin(a) * .75 + seed))
    ridge = 1 - abs(noise.noise(v) * 1.9)
    fine = 1 - abs(noise.noise(v * 2.3 + Vector((3, 1, 8))) * 1.8)
    slow = noise.noise(Vector((u * 4 + seed, math.cos(a) * 1.4, math.sin(a) * 1.4)))
    return deep * (max(ridge, 0) ** 2.2 * .75 + max(fine, 0) ** 2 * .28 + slow * .55 - .3)


class Limb:
    """An arm or a leg: one path, dressed in zones of cloth, bellows and rings."""

    def __init__(self, a, b, c, bend=.86):
        a, b, c = (np.asarray(v, float) for v in (a, b, c))
        path = shapes.curve(a, a + (b - a) * bend, c + (b - c) * bend, c, 500)
        far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
        self.length = far[-1]
        t = np.linspace(0, far[-1], 700)
        self.path = np.stack([np.interp(t, far, path[:, i]) for i in range(3)], 1)
        self.along, self.side, self.up = frames(self.path)

    def tube(self, name, start, end, radius, material, around=56, gap=.004):
        """radius(v, u, a): v runs 0 to 1 along the zone, u is metres along the limb, a is the angle round it."""
        rows = max(int((end - start) * self.length / gap), 4)
        rings = []
        angles = np.linspace(0, math.tau, around, endpoint=False)
        for v in np.linspace(0, 1, rows):
            at = min(max((start + (end - start) * v), 0), 1) * (len(self.path) - 1)
            i = min(int(at), len(self.path) - 2)
            f = at - i
            p, s, up = (x[i] * (1 - f) + x[i + 1] * f for x in (self.path, self.side, self.up))
            u = (start + (end - start) * v) * self.length
            rings.append([p + (s * math.cos(a) + up * math.sin(a)) * radius(v, u, a) for a in angles])
        uv = [(k / around * .55, (start + (end - start) * i / (rows - 1)) * self.length) for i in range(rows) for k in range(around)]
        return loft(name, rings, material, uv=uv)

    def sleeve(self, start, end, r0, r1, material, seed, deep=.006, puff=.05, stripe=None):
        """A stretch of cloth. `stripe` is (from, to, material) for a band sewn on it."""
        ends = lambda v: min(v, 1 - v)
        skin = lambda v, u, a: (r0 + (r1 - r0) * v) * (1 + puff * math.sin(math.pi * v)) * (1 - .10 * max(0, 1 - ends(v) / .05) ** 2) + folds(u, a, seed, deep) * min(ends(v) / .08, 1)
        if stripe:
            low, high, dye = stripe
            self.band = self.tube("stripe", low, high, lambda v, u, a: skin((low + (high - low) * v - start) / (end - start), u, a) + (.0018 if .06 < v < .94 else -.001), dye, gap=.0022)
        seam = lambda v, u, a: skin(v, u, a) - .0030 * math.exp(-(math.sin((a - 2.1) / 2) / .035) ** 2)  # the stitched seam down the inside
        return self.tube("sleeve", start, end, seam, material, 84)

    def bellows(self, start, end, r0, r1, material, ribs):
        return self.tube("bellows", start, end, lambda v, u, a: r0 + (r1 - r0) * v + .0065 * abs(math.sin(math.pi * ribs * v)) ** .55 - .004, material, 56, .0022)

    def ring(self, at, r, material, width=.022, lip=.006):
        half = width / 2 / self.length
        profile = lambda v: r + (lip if .22 < v < .78 else 0) - .004 * (1 if v < .04 or v > .96 else 0)
        return self.tube("ring", at - half, at + half, lambda v, u, a: profile(v), material, 64, .0016)

    def at(self, v):
        i = min(int(v * (len(self.path) - 1)), len(self.path) - 1)
        return self.path[i], self.along[i], self.side[i], self.up[i]


def glove(wrist, ahead, palm, m, curl=.55, size=1.0, thumb=1):
    """A pressurised glove, fingers relaxed the way they are when nobody is holding anything."""
    d = np.asarray(ahead, float) / np.linalg.norm(ahead)
    p = np.asarray(palm, float) - d * np.dot(palm, d)
    p /= np.linalg.norm(p)
    w = np.cross(d, p) * thumb
    at = np.asarray(wrist, float)
    k = size
    parts = [loft("palm", [oval(at + d * x * k + p * lift * k, w, p, a * k, b * k, 2.6, 40) for x, a, b, lift in
                           ((-.005, .034, .030, 0), (.010, .040, .031, 0), (.035, .047, .030, .002), (.065, .050, .028, .004), (.090, .049, .024, .006), (.106, .043, .017, .008), (.112, .030, .010, .008))], m["graphite"])]
    for i in range(4):
        long = (.074, .084, .080, .064)[i] * k
        base = at + d * .098 * k + w * (i - 1.5) * .0235 * k + p * .005 * k
        bend = curl * (1 + .16 * (3 - i))
        mid = base + (d * math.cos(bend * .5) + p * math.sin(bend * .5)) * long * .55
        tip = mid + (d * math.cos(bend * 1.7) + p * math.sin(bend * 1.7)) * long * .55
        path = shapes.curve(base - d * .01, base + d * long * .35, mid, tip, 26)
        r = np.interp(np.linspace(0, 1, 26), (0, .3, .5, .8, .95, 1), (.0135, .0128, .0138, .0122, .0095, .004)) * k
        points, faces, uv = shapes.sweep(path, r, 16)
        parts.append(shapes.mesh("finger", points, faces, m["graphite"], uv))
        points, faces, uv = shapes.sweep(path[17:], r[17:] + .0008 * k, 16)
        parts.append(shapes.mesh("fingertip", points, faces, m["rubber"], uv))
    base = at + d * .022 * k - w * .040 * k + p * .008 * k
    path = shapes.curve(base, base - w * .025 * k + d * .02 * k, base - w * .03 * k + d * .052 * k + p * .012 * k, base - w * .018 * k + d * .082 * k + p * .030 * k, 22)
    points, faces, uv = shapes.sweep(path, np.interp(np.linspace(0, 1, 22), (0, .5, .9, 1), (.019, .0155, .012, .004)) * k, 16)
    parts.append(shapes.mesh("thumb", points, faces, m["graphite"], uv))
    parts.append(loft("back of the hand", [oval(at + d * x * k - p * (.026 + lift) * k, w, p, a * k, .006 * k, 3.2, 36) for x, a, lift in ((.018, .006, -.002), (.022, .028, .002), (.060, .034, .004), (.084, .032, .003), (.090, .010, -.001))], m["shell"]))
    return parts


def boot(ankle, down, toes, m):
    """A moon boot: soft upper, hard sole with ridges."""
    z = -np.asarray(down, float) / np.linalg.norm(down)
    f = np.asarray(toes, float) - z * np.dot(toes, z)
    f /= np.linalg.norm(f)
    w = np.cross(f, z)
    at = np.asarray(ankle, float)
    foot = lambda x, a, b, h: oval(at + f * x + z * (h - .125), w, z, a, b, 2.5, 48)
    parts = [loft("boot", [foot(-.092, .012, .012, .045), foot(-.088, .040, .040, .048), (foot(-.070, .054, .056, .062)), foot(-.030, .062, .070, .075), foot(.02, .064, .066, .070), foot(.07, .062, .052, .056), foot(.12, .060, .041, .045), foot(.16, .054, .034, .038), foot(.184, .038, .024, .032), foot(.192, .012, .008, .028)], m["white"])]
    parts.append(loft("toe cap", [foot(.112, .0625, .0435, .044), foot(.13, .062, .041, .042), foot(.163, .056, .0365, .038), foot(.188, .040, .026, .031), foot(.197, .012, .008, .027)], m["dark"]))
    for low, high, wide, material in ((-.016, .012, 1.12, m["rubber"]),):
        outline = [(-.100, .020), (-.094, .046), (-.065, .060), (-.02, .063), (.03, .064), (.08, .067), (.13, .067), (.168, .058), (.194, .036), (.204, .012)]
        rows = [[at + f * x + w * side * y * wide / 1.12 + z * (h - .125) for h in (low, high)] for x, y in outline for side in (1,)]
        points = [p for row in rows for p in row] + [at + f * x - w * y + z * (h - .125) for x, y in reversed(outline) for h in (low, high)]
        k = len(points) // 2
        faces = [(2 * i, 2 * ((i + 1) % k), 2 * ((i + 1) % k) + 1, 2 * i + 1) for i in range(k)] + [tuple(2 * i + 1 for i in range(k)), tuple(2 * i for i in reversed(range(k)))]
        sole = shapes.mesh("sole", points, faces, material, smooth=False)
        parts.append(shapes.round_off(sole, .005, 3))
        for i in range(9):
            x = -.080 + i * .031
            parts.append(turned_box("tread", (.012, .115 if 1 < i else .09, .010), at + f * x + z * (low - .128), f, w, z, m["rubber"]))
    return parts


def turned_box(name, size, at, x, y, z, material, bevel=.002):
    """A box set along any three directions."""
    thing = shapes.box(name, size, material, (0, 0, 0), bevel, 3)
    turn = Matrix((x, y, z)).transposed().to_4x4()
    thing.matrix_world = Matrix.Translation(Vector(at)) @ turn
    return thing


def badge(material, middle, normal, up, size, bulge=0.0, around=.10):
    """A patch laid on a rounded surface."""
    nrm, up = Vector(normal).normalized(), Vector(up)
    up = (up - nrm * up.dot(nrm)).normalized()
    side = up.cross(nrm)
    steps, w, h = 12, *(size if isinstance(size, tuple) else (size, size))
    points, uv = [], []
    for j in range(steps + 1):
        for i in range(steps + 1):
            x, y = (i / steps - .5) * w, (j / steps - .5) * h
            points.append(Vector(middle) + side * x + up * y - nrm * ((x * x) / (2 * around) if bulge else 0))
            uv.append((i / steps, j / steps))
    faces = [(j * (steps + 1) + i, j * (steps + 1) + i + 1, (j + 1) * (steps + 1) + i + 1, (j + 1) * (steps + 1) + i) for j in range(steps) for i in range(steps)]
    return shapes.mesh("badge", points, faces, material, uv)


# ---- the parts of the suit ----------------------------------------------------------

def helmet(m, r=.172):
    """Drawn round 0,0,0. The opening is an oval looking slightly down."""
    parts = []
    look = Vector((0, -1, -.05)).normalized()
    wide, tall = math.radians(66), math.radians(52)

    def inside(p, grow=1.0):
        """Below 1 is inside the opening."""
        x, z = math.atan2(p[0], -p[1]), math.asin(max(-1, min(1, p[2] + .05)))
        return (abs(x) / (wide * grow)) ** 2.6 + (abs(z) / (tall * grow)) ** 2.6

    rows, around = 150, 220
    points, faces, keep = [], [], []
    for j in range(rows + 1):
        b = math.pi * (j / rows - .5)
        for i in range(around):
            a = math.tau * i / around
            p = (math.cos(b) * math.sin(a), -math.cos(b) * math.cos(a), math.sin(b))
            near = inside(p)
            keep.append(near)
            lift = 1.045 + .012 * math.exp(-((near ** .4 - 1.12) / .10) ** 2)
            points.append((p[0] * r * lift, p[1] * r * lift * (1.02 if p[1] > 0 else 1), p[2] * r * lift * 1.02))
    for j in range(rows):
        for i in range(around):
            q = (j * around + i, j * around + (i + 1) % around, (j + 1) * around + (i + 1) % around, (j + 1) * around + i)
            if min(keep[c] for c in q) > 1:
                faces.append(q)
    skin = shapes.mesh("helmet", points, faces, m["shell"])
    thick = skin.modifiers.new("thick", "SOLIDIFY")
    thick.thickness, thick.offset = .009, -1
    parts.append(skin)

    edge = []
    for k in range(241):  # the rim follows the opening
        t = math.tau * k / 240
        c, s = math.cos(t), math.sin(t)
        x, z = math.copysign(abs(c) ** (2 / 2.6), c) * wide, math.copysign(abs(s) ** (2 / 2.6), s) * tall
        b = math.asin(max(-1, min(1, math.sin(z) - .05)))
        edge.append((math.cos(b) * math.sin(x) * r * 1.052, -math.cos(b) * math.cos(x) * r * 1.052, math.sin(b) * r * 1.07))
    points, faces, uv = shapes.sweep(edge, .0075, 14)
    parts.append(shapes.mesh("rim", points, faces, m["dark"], uv))
    points, faces, uv = shapes.sweep([tuple(c * 1.028 for c in p) for p in edge], .0022, 8)
    parts.append(shapes.mesh("rim line", points, faces, m["metal"], uv))

    glass = shapes.ball("visor", r * 1.018, m["glass"], detail=6)
    parts.append(glass)
    for side in (-1, 1):
        parts.append(shapes.turned("ear", [(0, .050), (.012, .053), (.020, .050), (.024, .040), (.024, .018), (.030, .016), (.030, .002)], m["dark"], (side * r * 1.00, .03, 0), (side, 0, 0), 64))
        parts.append(shapes.turned("ear ring", [(.0215, .043), (.0245, .043), (.0245, .038), (.0215, .038), (.0215, .043)], m["lamp"], (side * r * 1.00, .03, 0), (side, 0, 0), 64))
        lamp = shapes.slab("lamp house", .066, .040, .032, .012, m["dark"], (side * r * .74, -.052, r * .86), .005, 6)
        lamp.rotation_euler = (math.radians(74), 0, side * math.radians(26))
        glow = shapes.slab("lamp", .050, .026, .006, .009, m["head"], (side * r * .74, -.052, r * .86), .002, 6)
        glow.rotation_euler = lamp.rotation_euler
        glow.location = lamp.location + lamp.rotation_euler.to_matrix() @ Vector((0, 0, .0155))
        parts += [lamp, glow]
    crest = [(0, y, math.sqrt(max((r * 1.075) ** 2 - y * y, 0))) for y in np.linspace(-.055, .150, 30)]
    points, faces, uv = shapes.sweep(crest, .009, 12)
    parts.append(shapes.mesh("crest", points, faces, m["orange"], uv))
    return parts


def torso(m):
    """Hard upper body, the control unit on the chest, and the waist."""
    x, y = (1, 0, 0), (0, 1, 0)
    ring = lambda z, a, b, back=0.0, e=2.7: oval((0, back, z), x, y, a, b, e, 96)
    heights = (1.035, 1.10, 1.18, 1.27, 1.36, 1.43, 1.485, 1.52)

    def skin(z, turn, out=.0015):
        """A point on the hard shell: turn is in degrees, 0 at the front, positive to the left arm."""
        a, b, back = (np.interp(z, heights, v) for v in ((.165, .196, .216, .232, .238, .226, .188, .150), (.118, .143, .155, .162, .160, .150, .134, .126), (0, 0, 0, 0, .004, .010, .014, .012)))
        t = math.radians(turn - 90)
        c, s = math.cos(t), math.sin(t)
        return (math.copysign(abs(c) ** (2 / 2.7), c) * (a + out), back + math.copysign(abs(s) ** (2 / 2.7), s) * (b + out), z)
    parts = [loft("chest", [ring(1.035, .165, .118), ring(1.05, .180, .130), ring(1.10, .196, .143), ring(1.18, .216, .155), ring(1.27, .232, .162), ring(1.36, .238, .160, .004), ring(1.43, .226, .150, .010), ring(1.485, .188, .134, .014), ring(1.52, .150, .126, .012, 2.3), ring(1.538, .138, .124, .010, 2.1)], m["shell"])]
    parts.append(shapes.turned("neck", [(0, .124), (.004, .136), (.022, .140), (.030, .136), (.034, .124)], m["metal"], (0, .008, 1.530), sides=128))
    parts.append(shapes.turned("neck seal", [(0, .118), (.030, .121), (.05, .116)], m["dark"], (0, .008, 1.552), sides=96))
    seams = [[skin(1.155, q) for q in range(-180, 181, 3)]]
    for side in (-1, 1):
        seams += [[skin(z, side * (52 + 16 * math.sin((z - 1.05) * 6))) for z in np.linspace(1.05, 1.50, 40)], [skin(z, side * 24) for z in np.linspace(1.045, 1.155, 14)]]
    parts.append(shapes.tubes("seam", seams, .0017, m["dark"], 6))
    parts.append(shapes.tubes("piping", [[skin(z, side * (55 + 16 * math.sin((z - 1.05) * 6)), .001) for z in np.linspace(1.165, 1.46, 30)] for side in (-1, 1)], .0030, m["orange"], 8))
    for q in (-38, 38):
        parts += [turned_box("rib", (.060, .004, .005), skin(1.075 + .013 * i, q, .001), Vector((math.cos(math.radians(q)), math.sin(math.radians(q)), 0)), Vector((-math.sin(math.radians(q)), math.cos(math.radians(q)), 0)), Vector((0, 0, 1)), m["dark"], .001) for i in range(5)]
    rows = 46
    parts.append(loft("waist", [ring(1.05 - .115 * i / rows, .160 + .006 * abs(math.sin(math.pi * 5 * i / rows)) ** .6, .116 + .006 * abs(math.sin(math.pi * 5 * i / rows)) ** .6, .002, 2.4) for i in range(rows + 1)], m["graphite"]))
    parts.append(loft("belt", [ring(.948, .166, .122), ring(.944, .176, .130), ring(.918, .178, .132), ring(.914, .168, .124)], m["metal"]))
    hips = []
    for i in range(40):
        v = i / 39
        z = .925 - .17 * v
        a, b = np.interp(v, (0, .35, .8, 1), (.166, .186, .172, .120)), np.interp(v, (0, .35, .8, 1), (.122, .136, .126, .075))
        row = ring(z, 1, 1, 0, 2.3)
        for k, p in enumerate(row):
            t = math.tau * k / 96
            f = folds(z, t, 3, .015) * math.sin(math.pi * min(v * 3, 1) / 2)
            row[k] = (p[0] * (a + f), p[1] * (b + f), z)
        hips.append(row)
    parts.append(loft("hips", hips, m["white"]))

    # the unit on the chest: a screen, dials, and the hoses that run to the pack
    parts.append(shapes.slab("chest unit", .262, .150, .075, .022, m["dark"], (0, -.178, 1.262), .010, 8))
    parts[-1].rotation_euler = (math.radians(90), 0, 0)
    parts.append(shapes.slab("chest plate", .236, .126, .008, .014, m["shell"], (0, -.2175, 1.262), .003, 8))
    parts[-1].rotation_euler = (math.radians(90), 0, 0)
    face = -.2225
    parts.append(shapes.slab("screen glass", .104, .058, .004, .006, m["rubber"], (-.050, face, 1.278), .001, 6))
    parts[-1].rotation_euler = (math.radians(90), 0, 0)
    pulse = [(-.095 + .09 * i / 40, face - .0032, 1.280 + .016 * math.exp(-((i - 20) / 1.6) ** 2) - .010 * math.exp(-((i - 24) / 1.4) ** 2)) for i in range(41)]
    parts.append(shapes.tubes("pulse", [pulse], .0011, m["cool"], 6))
    parts += [shapes.box("level", (w, .002, .004), m["cool"] if i else m["lamp"], (-.095 + w / 2, face - .003, 1.262 - i * .0072), 0) for i, w in enumerate((.052, .036))]
    for i in range(2):
        parts.append(shapes.turned("dial", [(0, .018), (.010, .017), (.014, .012), (.014, .002)], m["metal"], (.036 + i * .046, face + .002, 1.288), (0, -1, 0), 40))
        parts.append(shapes.box("dial mark", (.002, .002, .012), m["lamp"], (.036 + i * .046, face - .0135, 1.294), 0))
    parts += [shapes.turned("switch", [(0, .005), (.012, .004), (.013, .001)], m["orange"] if i == 1 else m["metal"], (.022 + i * .020, face, 1.238), (0, -1, 0), 20) for i in range(5)]
    parts += [shapes.ball("status", .0032, m["lamp"] if i == 0 else m["cool"], (-.094 + i * .013, face - .001, 1.228), 2) for i in range(3)]
    for side in (-1, 1):
        parts.append(shapes.turned("socket", [(0, .024), (.016, .024), (.020, .020), (.026, .018)], m["metal"], (side * .118, -.158, 1.205), (side * .5, -1, -.35), 48))
        hose = shapes.curve((side * .122, -.178, 1.197), (side * .165, -.265, 1.13), (side * .270, -.13, 1.16), (side * .228, .13, 1.24), 90)
        ribs = .0125 + .0016 * np.abs(np.sin(np.linspace(0, 34 * math.pi, 90)))
        points, faces, uv = shapes.sweep(hose, ribs, 18)
        parts.append(shapes.mesh("hose", points, faces, m["rubber"] if side < 0 else m["graphite"], uv))
    if NAME.exists():
        parts.append(badge(picture("name tag", NAME), (.066, -.1605, 1.395), (.12, -1, .10), (0, 0, 1), (.098, .0267)))
    if PATCH.exists():
        parts.append(badge(picture("patch on the chest", PATCH), (-.070, -.1600, 1.408), (-.12, -1, .14), (0, 0, 1), .078))
    return parts


def pack(m):
    """Life support: tanks behind panels, radiators, an antenna, and a strip of orange light."""
    parts = [shapes.slab("pack", .470, .640, .205, .045, m["shell"], (0, .262, 1.270), .018, 10)]
    parts[0].rotation_euler = (math.radians(90), 0, 0)
    parts.append(shapes.slab("pack frame", .492, .560, .120, .040, m["dark"], (0, .235, 1.262), .010, 10))
    parts[-1].rotation_euler = (math.radians(90), 0, 0)
    back = .3655
    for x, z, w, h in ((-.112, 1.43, .190, .230), (.112, 1.43, .190, .230), (0, 1.14, .400, .250)):
        parts.append(shapes.slab("panel", w, h, .010, .018, m["shell"], (x, back, z), .003, 8))
        parts[-1].rotation_euler = (math.radians(90), 0, 0)
    parts += [shapes.box("vent", (.15, .006, .006), m["dark"], (-.112, back + .006, 1.36 + i * .017), .001, 2) for i in range(9)]
    parts += [shapes.box("vent", (.15, .006, .006), m["dark"], (.112, back + .006, 1.36 + i * .017), .001, 2) for i in range(9)]
    parts += [shapes.turned("bolt", [(0, .006), (.005, .006), (.006, .004), (.006, .001)], m["metal"], (x, back + .004, z), (0, 1, 0), 16) for x in (-.18, .18) for z in (1.04, 1.24)]
    parts.append(shapes.box("strip", (.24, .004, .010), m["lamp"], (0, back + .007, 1.20), .002, 2))
    for side in (-1, 1):
        parts.append(shapes.box("side strip", (.006, .012, .36), m["lamp"], (side * .2375, .262, 1.30), .002, 2))
        parts.append(shapes.turned("tank", [(-.17, .010), (-.165, .032), (-.150, .044), (.150, .044), (.165, .032), (.17, .010)], m["metal"], (side * .262, .285, 1.08), sides=48))
        parts.append(shapes.turned("nozzle", [(0, .010), (.012, .012), (.030, .020), (.030, .017), (.012, .006)], m["dark"], (side * .235, .30, 1.545), (side, 0, .4), 32))
        shoulder = shapes.curve((side * .135, .20, 1.565), (side * .140, .06, 1.60), (side * .172, -.13, 1.565), (side * .150, -.158, 1.325), 40)
        points, faces, uv = shapes.sweep(shoulder, .0145, 12)
        parts.append(shapes.mesh("strap", points, faces, m["graphite"], uv))
    parts.append(shapes.tubes("antenna", [[(.17, .29, 1.57), (.17, .29, 1.80)]], .0028, m["metal"], 8))
    parts.append(shapes.ball("antenna tip", .0075, m["lamp"], (.17, .29, 1.805), 3))
    parts.append(shapes.slab("pack top", .30, .13, .045, .03, m["dark"], (0, .262, 1.605), .010, 8))
    return parts


def build(pose=FLOATING, lamps=1.0, name="astronaut"):
    """Returns the holders to move: body (everything), head, arms and legs (each turns about its own joint)."""
    m = kit(lamps)
    def empty(name, at=(0, 0, 0), parent=None):
        thing = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(thing)
        thing.location = at
        thing.parent = parent
        return thing

    body = empty(name)

    def hold(parts, holder, at=(0, 0, 0)):
        bpy.context.view_layer.update()
        for part in parts:
            part.matrix_world = Matrix.Translation(-Vector(at)) @ part.matrix_world
            part.parent = holder
    hold(torso(m) + pack(m), body)
    head = empty(name + " head", (0, .010, 1.695), body)
    hold(helmet(m), head)
    out = dict(body=body, head=head, arms=[], legs=[], kit=m)

    for i, (elbow, wrist, palm) in enumerate(pose["arms"]):
        side = 1 if i == 0 else -1
        joint = (side * .222, .012, 1.425)
        arm = Limb(joint, elbow, wrist)
        parts = [shapes.ball("shoulder", .112, m["white"], joint, 5), arm.ring(.085, .097, m["metal"], .024), arm.sleeve(0, .085, .108, .098, m["graphite"], 1 + i, .002, 0),
                 arm.sleeve(.09, .36, .094, .082, m["white"], 11 + i, .013, .05, (.285, .312, m["orange"])), arm.band, arm.ring(.365, .080, m["dark"], .016, .004),
                 arm.bellows(.37, .60, .076, .070, m["graphite"], 9), arm.ring(.605, .071, m["dark"], .016, .004),
                 arm.sleeve(.61, .93, .071, .058, m["white"], 21 + i, .011), arm.ring(.945, .056, m["metal"], .026), arm.sleeve(.955, 1.0, .050, .042, m["graphite"], 2, .001, 0)]
        spot, ahead, _, _ = arm.at(.82)  # the little screen on the forearm
        out_of = Vector((side * .55, -.6, .6))
        out_of = (out_of - Vector(ahead) * out_of.dot(Vector(ahead))).normalized()
        across = Vector(ahead).cross(out_of)
        parts.append(turned_box("wrist unit", (.085, .058, .016), Vector(spot) + out_of * .062, Vector(ahead), across, out_of, m["dark"], .004))
        parts.append(turned_box("wrist screen", (.062, .038, .003), Vector(spot) + out_of * .0715, Vector(ahead), across, out_of, m["cool"] if i == 0 else m["rubber"], .001))
        if PATCH.exists():
            here, ahead, _, _ = arm.at(.20)
            away = Vector((side, -.35, .12))
            away = (away - Vector(ahead) * away.dot(Vector(ahead))).normalized()
            parts.append(badge(picture("patch on the sleeve", PATCH), Vector(here) + away * .105, away, -Vector(ahead), .092, 1, .10))
        end, ahead, _, _ = arm.at(1.0)
        parts += glove(end, ahead, palm, m, thumb=-side)
        shoulder = empty(f"{name} arm {i}", joint, body)
        hold(parts, shoulder, joint)
        out["arms"].append(shoulder)

    for i, (knee, ankle, toes) in enumerate(pose["legs"]):
        side = 1 if i == 0 else -1
        joint = (side * .092, 0, .845)
        leg = Limb(joint, knee, ankle)
        parts = [leg.sleeve(0, .40, .118, .098, m["white"], 31 + i, .017, .05, (.225, .248, m["orange"])), leg.band, leg.ring(.405, .093, m["dark"], .018, .004),
                 leg.bellows(.41, .60, .091, .084, m["graphite"], 8), leg.ring(.605, .084, m["dark"], .018, .004), leg.sleeve(.61, .925, .089, .075, m["white"], 41 + i, .015),
                 leg.ring(.94, .071, m["metal"], .026), leg.sleeve(.95, 1.0, .068, .066, m["graphite"], 3, .001, 0)]
        here, ahead, _, _ = leg.at(.505)
        front = Vector((0, -1, .2))
        front = (front - Vector(ahead) * front.dot(Vector(ahead))).normalized()
        across = Vector(ahead).cross(front)
        pad = loft("knee pad", [oval(Vector(here) + front * (.082 + h), Vector(ahead), across, a, b, 2.8, 40) for h, a, b in ((-.02, .070, .060), (0, .072, .062), (.012, .062, .052), (.017, .040, .032))], m["shell"])
        parts.append(pad)
        end, ahead, _, _ = leg.at(1.0)
        parts += boot(end, ahead, toes, m)
        hip = empty(f"{name} leg {i}", joint, body)
        hold(parts, hip, joint)
        out["legs"].append(hip)
    return out

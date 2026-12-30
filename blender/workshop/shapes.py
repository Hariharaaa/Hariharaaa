"""Meshes the machines are built from. Plain numbers in, an object with crisp, bevelled edges out."""
import functools
import json
import math
import re
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

TAU = math.tau
GLYPHS = json.loads((Path(__file__).parents[2] / "scripts/glyphs.json").read_text())


def link(data, name, at=(0, 0, 0), parent=None):
    thing = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(thing)
    thing.location, thing.parent = at, parent
    return thing


def empty(name="holder", at=(0, 0, 0), parent=None):
    return link(None, name, at, parent)


def mesh(name, points, faces, material=None, parent=None, at=(0, 0, 0), uv=None, strand=None, smooth=True, angle=35):
    data = bpy.data.meshes.new(name)
    data.from_pydata([tuple(map(float, p)) for p in points], [], [tuple(map(int, f)) for f in faces])
    data.polygons.foreach_set("use_smooth", [smooth] * len(data.polygons))
    if uv is not None:
        corners = np.empty(len(data.loops), int)
        data.loops.foreach_get("vertex_index", corners)
        data.uv_layers.new().data.foreach_set("uv", np.asarray(uv, float)[corners].ravel())
    if strand is not None:
        data.attributes.new("strand", "FLOAT", "POINT").data.foreach_set("value", np.asarray(strand, float))
    if material:
        data.materials.append(material)
    if smooth and angle:
        data.set_sharp_from_angle(angle=math.radians(angle))
    return link(data, name, at, parent)


def soften(thing, width, segments=3):
    """Chamfers catch the light. Without them metal looks like paper."""
    if width:
        mod = thing.modifiers.new("edges", "BEVEL")
        mod.width, mod.segments, mod.limit_method, mod.harden_normals, mod.angle_limit = width, segments, "ANGLE", True, math.radians(40)
    return thing


def circle(r, count=96, start=0.0):
    return [(r * math.cos(TAU * k / count + start), r * math.sin(TAU * k / count + start)) for k in range(count)]


def rounded(w, h, r, steps=7):
    """The outline of a rounded rectangle, centred."""
    r = min(r, w / 2 - 1e-4, h / 2 - 1e-4)
    return [(cx * (w / 2 - r) + r * math.cos(math.radians(a + 90 * i / steps)), cy * (h / 2 - r) + r * math.sin(math.radians(a + 90 * i / steps)))
            for cx, cy, a in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for i in range(steps + 1)]


def capsule(r1, r2, length, steps=24):
    """The outline of a machine link: a circle at the origin, another at (length, 0), and the straight sides between them."""
    a = math.acos(max(min((r1 - r2) / length, 1), -1))
    first = [(r1 * math.cos(q), r1 * math.sin(q)) for q in np.linspace(a, TAU - a, steps)]
    second = [(length + r2 * math.cos(q), r2 * math.sin(q)) for q in np.linspace(-a, a, steps)]
    return first + second


def plate(name, outline, thick, material, parent=None, at=(0, 0, 0), bevel=.01, segments=3):
    """An outline in x and y, given a thickness along z, centred on z = 0."""
    k = len(outline)
    points = [(x, y, z) for z in (-thick / 2, thick / 2) for x, y in outline]
    faces = [tuple(range(k - 1, -1, -1)), tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]
    return soften(mesh(name, points, faces, material, parent, at), bevel, segments)


def annulus(name, outer, inner, thick, material, parent=None, at=(0, 0, 0), bevel=.006, segments=2):
    """A plate with a hole: two outlines with the same number of points."""
    k = len(outer)
    points = [(x, y, z) for z in (-thick / 2, thick / 2) for loop in (outer, inner) for x, y in loop]
    o0, i0, o1, i1 = 0, k, 2 * k, 3 * k
    faces = []
    for a in range(k):
        b = (a + 1) % k
        faces += [(o0 + a, o0 + b, o1 + b, o1 + a), (i0 + b, i0 + a, i1 + a, i1 + b), (o1 + a, o1 + b, i1 + b, i1 + a), (o0 + b, o0 + a, i0 + a, i0 + b)]
    return soften(mesh(name, points, faces, material, parent, at), bevel, segments)


def box(name, size, material, parent=None, at=(0, 0, 0), bevel=.012, corner=0):
    """A block. `corner` rounds the outline seen from above."""
    if corner:
        return plate(name, rounded(size[0], size[1], corner), size[2], material, parent, at, bevel)
    x, y, z = (v / 2 for v in size)
    points = [(sx * x, sy * y, sz * z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    return soften(mesh(name, points, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], material, parent, at), bevel)


def turned(name, profile, material, parent=None, at=(0, 0, 0), axis=None, sides=96, closed=False):
    """A part from a lathe. profile: (radius, height) pairs. `closed`: the profile is a loop, so the part is a ring."""
    points = [(r * math.cos(TAU * k / sides), r * math.sin(TAU * k / sides), z) for r, z in profile for k in range(sides)]
    rows = len(profile)
    faces = [(i * sides + k, i * sides + (k + 1) % sides, (i + 1) % rows * sides + (k + 1) % sides, (i + 1) % rows * sides + k) for i in range(rows if closed else rows - 1) for k in range(sides)]
    if not closed:
        faces += [tuple(range(sides - 1, -1, -1)), tuple((rows - 1) * sides + k for k in range(sides))]
    thing = mesh(name, points, faces, material, parent, at, angle=28)
    if axis:
        turn(thing, axis)
    return thing


def ringed(name, r1, r2, z1, z2, material, parent=None, at=(0, 0, 0), c=.012, sides=144):
    """A turned ring from radius r1 to r2 with chamfered corners."""
    c = min(c, (r2 - r1) / 3, (z2 - z1) / 3)
    return turned(name, [(r1 + c, z1), (r2 - c, z1), (r2, z1 + c), (r2, z2 - c), (r2 - c, z2), (r1 + c, z2), (r1, z2 - c), (r1, z1 + c)], material, parent, at, sides=sides, closed=True)


def rod(name, r, z1, z2, material, parent=None, at=(0, 0, 0), axis=None, c=.01, sides=48):
    c = min(c, r / 3, abs(z2 - z1) / 3)
    return turned(name, [(r - c, z1), (r, z1 + c), (r, z2 - c), (r - c, z2)], material, parent, at, axis, sides)


def turn(thing, axis):
    thing.rotation_euler = Vector(axis).to_track_quat("Z", "Y").to_euler()
    return thing


def ball(name, r, material, parent=None, at=(0, 0, 0), detail=3):
    import bmesh
    data, b = bpy.data.meshes.new(name), bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=detail, radius=r)
    b.to_mesh(data)
    b.free()
    data.polygons.foreach_set("use_smooth", [True] * len(data.polygons))
    data.materials.append(material)
    return link(data, name, at, parent)


def sweep(path, radius, sides=10):
    """A round tube along a path: points, faces and (length, turn) for each point."""
    path = np.asarray(path, float)
    radius = np.broadcast_to(radius, len(path))
    along = np.gradient(path, axis=0)
    along /= np.maximum(np.linalg.norm(along, axis=1, keepdims=True), 1e-9)
    side = np.cross(along[0], (0, 0, 1) if abs(along[0][2]) < .9 else (1, 0, 0))
    points, uv, far = [], [], 0
    for i, (p, t) in enumerate(zip(path, along)):
        side = side - t * side.dot(t)
        side /= max(np.linalg.norm(side), 1e-9)
        up = np.cross(t, side)
        far += np.linalg.norm(p - path[i - 1]) if i else 0
        for k in range(sides + 1):
            a = TAU * k / sides
            points.append(p + (side * math.cos(a) + up * math.sin(a)) * radius[i])
            uv.append((far, k / sides))
    w = sides + 1
    faces = [(i * w + k, i * w + k + 1, (i + 1) * w + k + 1, (i + 1) * w + k) for i in range(len(path) - 1) for k in range(sides)]
    return points, faces + [tuple(range(sides - 1, -1, -1)), tuple((len(path) - 1) * w + k for k in range(sides))], uv


def tubes(name, paths, radius, material, parent=None, sides=8, when=None):
    """Many tubes in one object. `when`: (start, length) of the loop, for light that runs along them: each point's `strand` is its moment."""
    points, faces, uv, strand = [], [], [], []
    for i, path in enumerate(paths):
        p, f, u = sweep(path, radius[i] if isinstance(radius, (list, tuple)) else radius, sides)
        faces += [tuple(k + len(points) for k in face) for face in f]
        points += p
        uv += u
        start, length = when[i] if isinstance(when, list) else when or (i * .137 % 1, 0)
        strand += [start + length * q[0] / max(u[-1][0], 1e-6) for q in u]
    return mesh(name, points, faces, material, parent, uv=uv, strand=strand, angle=60)


def many(name, shapes, material, parent=None, bevel=0):
    """Joins (points, faces) lists into one object, for ticks, screws and other small things that come in hundreds."""
    points, faces = [], []
    for p, f in shapes:
        faces += [tuple(k + len(points) for k in face) for face in f]
        points += list(p)
    return soften(mesh(name, points, faces, material, parent, smooth=bool(bevel)), bevel, 1)


def block(size, at=(0, 0, 0), spin=0.0):
    """(points, faces) of a small block turned about z, for many()."""
    x, y, z = (v / 2 for v in size)
    c, s = math.cos(spin), math.sin(spin)
    points = [(at[0] + a * x * c - b * y * s, at[1] + a * x * s + b * y * c, at[2] + d * z) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    return points, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def around(count, r, start=0.0):
    """(angle, x, y) for things that stand in a circle."""
    return [(a, r * math.cos(a), r * math.sin(a)) for a in (TAU * k / count + start for k in range(count))]


def screws(name, places, r, material, dark, parent=None, high=.35):
    """Socket head screws, seen from +z: a chamfered head and a six-sided hole. places: (x, y, z)."""
    heads, holes = [], []
    for i, (x, y, z) in enumerate(places):
        ring = [(q, h) for q, h in ((r, 0), (r, high * r), (r * .86, high * r * 1.35))]
        k = 20
        points = [(x + q * math.cos(TAU * j / k), y + q * math.sin(TAU * j / k), z + h) for q, h in ring for j in range(k)]
        heads.append((points, [(a * k + j, a * k + (j + 1) % k, (a + 1) * k + (j + 1) % k, (a + 1) * k + j) for a in range(2) for j in range(k)] + [tuple(2 * k + j for j in range(k))]))
        turn_ = i * 1.7
        holes.append(([(x + r * .5 * math.cos(TAU * j / 6 + turn_), y + r * .5 * math.sin(TAU * j / 6 + turn_), z + high * r * 1.37) for j in range(6)], [tuple(range(6))]))
    out = many(name, heads, material, parent)
    many(name + " sockets", holes, dark, parent)
    return out


def copy(source, at, parent=None, spin=None, scale=None):
    """The same mesh again, without storing it twice."""
    thing = link(source.data, source.name, at, parent)
    for mod in source.modifiers:
        twin = thing.modifiers.new(mod.name, mod.type)
        for key in ("width", "segments", "limit_method", "harden_normals", "angle_limit"):
            setattr(twin, key, getattr(mod, key))
    thing.rotation_euler = spin or source.rotation_euler
    if scale:
        thing.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return thing


@functools.lru_cache(None)
def glyph(style, c):
    """One letter as a flat mesh: (points, triangles, edges of the outline), 1000 units to the em.

    The outlines of a font may cross themselves, and a filled curve would leave holes there. So the letter is cut into triangles, and those inside any outline stay."""
    loops = []
    for command, numbers in re.findall(r"([MLQCZ])([^MLQCZ]*)", GLYPHS[style]["glyphs"][c][1]):
        p = [(int(a), -int(b)) for a, b in re.findall(r"(-?\d+) (-?\d+)", numbers)]
        if command == "M":
            loop = p
        elif command == "L":
            loop += p
        elif command in "QC":
            now = loop[-1]
            for i in range(1, 7):
                t = i / 6
                u = 1 - t
                weights = (u * u, 2 * u * t, t * t) if command == "Q" else (u ** 3, 3 * u * u * t, 3 * u * t * t, t ** 3)
                loop.append(tuple(sum(w * q[axis] for w, q in zip(weights, (now, *p))) for axis in (0, 1)))
        else:
            loops.append([q for i, q in enumerate(loop) if math.dist(q, loop[i - 1]) > 1e-6])
    points, edges = [], []
    for loop in loops:
        n = len(points)
        points += loop
        edges += [(n + i, n + (i + 1) % len(loop)) for i in range(len(loop))]
    if not points:
        return [], [], []
    points, _, faces, *_ = delaunay_2d_cdt([Vector(q) for q in points], edges, [], 0, 1e-4)
    points = [tuple(q) for q in points]

    def inside(x, y):
        turns = 0
        for loop in loops:
            for (ax, ay), (bx, by) in zip(loop, loop[1:] + loop[:1]):
                left = (bx - ax) * (y - ay) - (x - ax) * (by - ay)
                turns += (ay <= y < by and left > 0) - (by <= y < ay and left < 0)
        return turns != 0

    faces = [f for f in faces if inside(*(sum(points[i][axis] for i in f) / 3 for axis in (0, 1)))]
    around_ = [e for f in faces for e in zip(f, f[1:] + f[:1])]
    seen = set(around_)
    return points, faces, [e for e in around_ if e[::-1] not in seen]


def letters(words, size, material, parent=None, at=(0, 0, 0), style="strong", deep=.01, track=0.0, anchor="middle", name="letters"):
    """Real lettering from the same outlines the drawings use. It lies in x and y, facing +z, with its baseline on y = 0."""
    face, k = GLYPHS[style], size / 1000
    widths = [face["glyphs"][c][0] + face["kern"].get(words[i:i + 2], 0) + track * 1000 for i, c in enumerate(words)]
    x = {"start": 0, "middle": -.5, "end": -1}[anchor] * (sum(widths) - track * 1000)
    points, faces = [], []
    for c, wide in zip(words, widths):
        flat, triangles, edges = glyph(style, c)
        n, m = len(points), len(flat)
        points += [((x + a) * k, b * k, z) for z in (deep / 2, -deep / 2) for a, b in flat]
        faces += [tuple(n + i for i in f) for f in triangles] + [(n + b, n + a, n + m + a, n + m + b) for a, b in edges]
        x += wide
    return mesh(name, points, faces, material, parent, at, smooth=False)


def wide(words, size, style="strong", track=0.0):
    face = GLYPHS[style]
    return size / 1000 * (sum(face["glyphs"][c][0] + face["kern"].get(words[i:i + 2], 0) + track * 1000 for i, c in enumerate(words)) - track * 1000)


def show(thing, on):
    """Takes something out of the picture, with everything attached to it, by moving it far away."""
    thing.delta_location.z = 0 if on else -300


def curve(a, b, c, d, steps=48):
    """A Bezier path."""
    t = np.linspace(0, 1, steps)[:, None]
    a, b, c, d = (np.asarray(v, float) for v in (a, b, c, d))
    return (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t ** 2 * c + t ** 3 * d


def bend(points, r=.1, steps=6):
    """A path of straight runs with rounded corners, like a pipe or a circuit trace."""
    points = [np.asarray(p, float) for p in points]
    out = [points[0]]
    for a, b, c in zip(points, points[1:], points[2:]):
        u, v = a - b, c - b
        lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        q = min(r, lu * .49, lv * .49)
        p0, p1 = b + u / lu * q, b + v / lv * q
        out += [(1 - t) ** 2 * p0 + 2 * t * (1 - t) * b + t * t * p1 for t in np.linspace(0, 1, steps)]
    return np.array(out + [points[-1]])


def dense(path, step=.03):
    """The same path with a point every `step`, so light runs along it evenly."""
    path = np.asarray(path, float)
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    want = np.linspace(0, far[-1], max(int(far[-1] / step), 2) + 1)
    return np.stack([np.interp(want, far, path[:, k]) for k in range(3)], 1)

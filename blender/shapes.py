"""Meshes the scenes are built from. Plain numbers in, a smooth-shaded object out."""
import math

import bpy
import numpy as np


def mesh(name, points, faces, material=None, uv=None, strand=None, smooth=True):
    data = bpy.data.meshes.new(name)
    data.from_pydata([tuple(map(float, p)) for p in points], [], [tuple(map(int, f)) for f in faces])
    data.polygons.foreach_set("use_smooth", [smooth] * len(data.polygons))
    if uv is not None:
        layer = data.uv_layers.new()
        corners = np.empty(len(data.loops), int)
        data.loops.foreach_get("vertex_index", corners)
        layer.data.foreach_set("uv", np.asarray(uv, float)[corners].ravel())
    if strand is not None:
        data.attributes.new("strand", "FLOAT", "POINT").data.foreach_set("value", np.asarray(strand, float))
    if material:
        data.materials.append(material)
    thing = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(thing)
    return thing


def sweep(path, radius, sides=10):
    """A round tube along a path. Returns points, faces and (length, turn) for each point."""
    path = np.asarray(path, float)
    radius = np.broadcast_to(radius, len(path))
    along = np.gradient(path, axis=0)
    along /= np.linalg.norm(along, axis=1, keepdims=True)
    side = np.cross(along[0], (0, 0, 1) if abs(along[0][2]) < .9 else (1, 0, 0))
    points, uv, far = [], [], 0
    for i, (p, t) in enumerate(zip(path, along)):
        side = side - t * side.dot(t)
        side /= np.linalg.norm(side)
        up = np.cross(t, side)
        far += np.linalg.norm(p - path[i - 1]) if i else 0
        for k in range(sides + 1):
            a = math.tau * k / sides
            points.append(p + (side * math.cos(a) + up * math.sin(a)) * radius[i])
            uv.append((far, k / sides))
    w = sides + 1
    faces = [(i * w + k, i * w + k + 1, (i + 1) * w + k + 1, (i + 1) * w + k) for i in range(len(path) - 1) for k in range(sides)]
    faces += [tuple(range(sides - 1, -1, -1)), tuple((len(path) - 1) * w + k for k in range(sides))]
    return points, faces, uv


def tubes(name, paths, radius, material, sides=8):
    """Many tubes in one object, each with its own `strand` number."""
    points, faces, uv, strand = [], [], [], []
    for i, path in enumerate(paths):
        p, f, u = sweep(path, radius[i] if isinstance(radius, (list, tuple)) else radius, sides)
        faces += [tuple(k + len(points) for k in face) for face in f]
        points += p
        uv += u
        strand += [(math.sin(i * 127.1) * 43758.5453) % 1] * len(p)
    return mesh(name, points, faces, material, uv, strand)


def turned(name, profile, material, at=(0, 0, 0), axis=(0, 0, 1), sides=96, open=False):
    """A part from a lathe. profile: (height, radius) from bottom to top. `open`: no lids, so you can look through it."""
    from mathutils import Vector
    points = [(r * math.cos(math.tau * k / sides), r * math.sin(math.tau * k / sides), z) for z, r in profile for k in range(sides)]
    faces = [(i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k) for i in range(len(profile) - 1) for k in range(sides)]
    if profile[0] != profile[-1] and not open:  # a profile that ends where it began is a ring, with a hole through it
        faces += [tuple(range(sides - 1, -1, -1)), tuple((len(profile) - 1) * sides + k for k in range(sides))]
    thing = mesh(name, points, faces, material)
    thing.location = at
    thing.rotation_euler = Vector(axis).to_track_quat("Z", "Y").to_euler()
    sharpen(thing)
    return thing


def sharpen(thing, angle=35):
    """Round where it is round, crisp where it turns a corner."""
    data = thing.data
    data.set_sharp_from_angle(angle=math.radians(angle))


def box(name, size, material, at=(0, 0, 0), bevel=.02, segments=5):
    x, y, z = (v / 2 for v in size)
    points = [(sx * x, sy * y, sz * z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    thing = mesh(name, points, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], material)
    thing.location = at
    return round_off(thing, bevel, segments)


def slab(name, w, d, h, corner, material, at=(0, 0, 0), bevel=.012, steps=14):
    """A plate with rounded corners, lying flat."""
    ring = []
    for cx, cy, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(steps + 1):
            a = math.radians(start + 90 * i / steps)
            ring.append((cx * (w / 2 - corner) + corner * math.cos(a), cy * (d / 2 - corner) + corner * math.sin(a)))
    k = len(ring)
    points = [(x, y, z) for z in (-h / 2, h / 2) for x, y in ring]
    faces = [tuple(range(k - 1, -1, -1)), tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]
    thing = mesh(name, points, faces, material)
    thing.location = at
    return round_off(thing, bevel, 4)


def round_off(thing, bevel, segments):
    if bevel:
        mod = thing.modifiers.new("edges", "BEVEL")
        mod.width, mod.segments, mod.limit_method, mod.harden_normals = bevel, segments, "ANGLE", True
        mod.angle_limit = math.radians(40)
    return thing


def ball(name, radius, material, at=(0, 0, 0), detail=4):
    import bmesh
    data, b = bpy.data.meshes.new(name), bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=detail, radius=radius)
    b.to_mesh(data)
    b.free()
    data.polygons.foreach_set("use_smooth", [True] * len(data.polygons))
    if material:
        data.materials.append(material)
    thing = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(thing)
    thing.location = at
    return thing


def copies(name, source, places, scales=None):
    """The same mesh in many places, without copying it."""
    out = []
    for i, place in enumerate(places):
        thing = bpy.data.objects.new(f"{name}.{i}", source.data)
        for mod in source.modifiers:
            twin = thing.modifiers.new(mod.name, mod.type)
            for key in ("width", "segments", "limit_method", "harden_normals", "angle_limit"):
                setattr(twin, key, getattr(mod, key))
        thing.location = place
        if scales:
            thing.scale = scales[i] if isinstance(scales[i], tuple) else (scales[i],) * 3
        bpy.context.scene.collection.objects.link(thing)
        out.append(thing)
    return out


def arc(a, b, lift, steps=48, up=(0, 0, 1)):
    """A path from a to b that rises in the middle."""
    a, b, up = (np.asarray(v, float) for v in (a, b, up))
    t = np.linspace(0, 1, steps)[:, None]
    return a + (b - a) * t + up * lift * 4 * t * (1 - t)


def curve(a, b, c, d, steps=48):
    """A Bezier path."""
    t = np.linspace(0, 1, steps)[:, None]
    a, b, c, d = (np.asarray(v, float) for v in (a, b, c, d))
    return (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t ** 2 * c + t ** 3 * d

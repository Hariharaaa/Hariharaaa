"""Writes assets/models/core.glb: the Intelligence Core for the companion site, from the same scripts as the films.

    blender -b --factory-startup --python-exit-code 1 --python blender/workshop/export_web.py

It is a normal GLB with physically based materials, so any viewer opens it. What the site needs to move the parts (which teeth face each
other, how far the iris turns, where a layer goes when the core is taken apart) travels with it in the scene's `extras`.
"""
import json
import math
import struct
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).parent))
import materials as M

OUT = Path(__file__).parents[2] / "assets/models/core.glb"
UNIT = 2.5 / 32767  # positions are whole numbers of this
RAYS, NEAR = 28, .45  # for the soft shadow that is baked into every point

looks = {}


def noted(kind, make, read):
    """Remembers what a material was made of, because the site has its own shader and no node trees."""
    def get(*args, **more):
        material = make(*args, **more)
        looks[material.name] = dict(kind=kind, **read(*args, **more))
        return material
    return get


def surface(color, rough, metallic, grain="", glow=None):
    return dict(color=color, rough=rough, metallic=metallic, grain=grain, glow=glow)


M.metal = noted("metal", M.metal, lambda color=M.TITAN, rough=.30, grain="fine", *_, **__: surface(color, rough, 1, grain))
M.anodized = noted("metal", M.anodized, lambda color="#0D0F12", rough=.36: surface(color, rough, .45))
M.plain = noted("plain", M.plain, lambda color, rough=.5, coat=0, metallic=0, grain=0: surface(color, rough if not coat else rough * .8, metallic))
M.pane = noted("glass", M.pane, lambda *_, **__: surface("#FFFFFF", .04, 0))
M.lamp = noted("lamp", M.lamp, lambda name, color="#FFFFFF", *_: surface("#1A0A05", .3, 0, glow=color))
M.pulse = noted("trace", M.pulse, lambda name, color=M.ORANGE, *_, **__: surface("#C8713F", .28, 1, glow=color))
M.ember = noted("ember", M.ember, lambda *_: surface("#1A0A05", .3, 0, glow="#FF4408"))

from mechanical_core import Core, cradle  # noqa: E402  (after the materials have been wrapped)

APART = {"traces": .34, "locks": .16, "heart": .62, "gears": 1.16, "bearing": 1.46, "ring b": 1.74, "ring a": 2.02, "iris": 2.42, "glass": 2.86}  # like Core.explode, but the housing stays in its cradle


def under(top, skip=()):
    for thing in top.children:
        if thing not in skip:
            yield thing
            yield from under(thing, skip)


def shapes(things, into):
    """The finished meshes, in the space of `into`, as {material: (corners, normals)}: three rows for each triangle."""
    graph, back, out = bpy.context.evaluated_depsgraph_get(), into.inverted(), {}
    for thing in things:
        if thing.type not in ("MESH", "CURVE", "FONT"):
            continue
        ready = thing.evaluated_get(graph)
        mesh = ready.to_mesh()
        mesh.calc_loop_triangles()
        if mesh.loop_triangles:
            place = back @ thing.matrix_world
            points, normals = np.empty(len(mesh.vertices) * 3, "f4"), np.empty(len(mesh.loops) * 3, "f4")
            mesh.vertices.foreach_get("co", points)
            mesh.corner_normals.foreach_get("vector", normals)
            corner, vertex = np.empty(len(mesh.loop_triangles) * 3, "i4"), np.empty(len(mesh.loops), "i4")
            mesh.loop_triangles.foreach_get("loops", corner)
            mesh.loops.foreach_get("vertex_index", vertex)
            m, r = np.array(place), np.array(place.to_3x3().inverted().transposed())
            points, normals = (points.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])[vertex[corner]], (normals.reshape(-1, 3) @ r.T)[corner]
            a, b, c = points[::3], points[1::3], points[2::3]
            real = np.repeat(np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-9, 3) & np.repeat(np.linalg.norm(normals, axis=1).reshape(-1, 3).min(1) > .1, 3)  # no slivers
            out.setdefault(thing.material_slots[0].material.name, []).append((points[real], normals[real] / np.linalg.norm(normals[real], axis=1, keepdims=True)))
        ready.to_mesh_clear()
    return {name: tuple(np.concatenate(x) for x in zip(*parts)) for name, parts in out.items()}


def shade(points, normals, tree, place):
    """How much of the room each point can see: 1 in the open, less in a groove."""
    spin = place.to_3x3()
    turns = np.arange(RAYS) * math.pi * (3 - math.sqrt(5))
    high = np.sqrt((np.arange(RAYS) + .5) / RAYS)
    flat = np.sqrt(1 - high ** 2)
    ways = [Vector((float(a * math.cos(t)), float(a * math.sin(t)), float(h))) for a, t, h in zip(flat, turns, high)]
    out = np.ones(len(points))
    for i, (p, d) in enumerate(zip(points, normals)):
        way = (spin @ Vector(d.tolist())).normalized()
        start, turn = place @ Vector(p.tolist()) + way * .004, way.to_track_quat("Z", "Y").to_matrix()
        blocked = 0
        for ray in ways:
            far = tree.ray_cast(start, turn @ ray, NEAR)[3]
            if far is not None:
                blocked += 1 - far / NEAR
        out[i] = 1 - blocked / RAYS
    return out


class File:
    """Just enough of a GLB writer: whole-number points, one buffer."""

    def __init__(self):
        self.body, self.views, self.accessors, self.meshes, self.nodes, self.materials, self.names = bytearray(), [], [], [], [], [], {}

    def add(self, data, kind, shape, count, target, stride=None, **more):
        while len(self.body) % 4:
            self.body.append(0)
        self.views.append(dict(buffer=0, byteOffset=len(self.body), byteLength=data.nbytes, target=target, **({"byteStride": stride} if stride else {})))
        self.body += data.tobytes()
        self.accessors.append(dict(bufferView=len(self.views) - 1, componentType=kind, count=count, type=shape, **more))
        return len(self.accessors) - 1

    def material(self, name):
        if name not in self.names:
            look = looks[name]
            self.names[name] = len(self.materials)
            glow = look["glow"] and [round(v, 4) for v in M.rgb(look["glow"])[:3]]
            self.materials.append(dict(name=look["kind"], pbrMetallicRoughness=dict(baseColorFactor=[*[round(v, 4) for v in M.rgb(look["color"])[:3]], .18 if look["kind"] == "glass" else 1], metallicFactor=look["metallic"], roughnessFactor=round(look["rough"], 3)),
                                       **({"alphaMode": "BLEND"} if look["kind"] == "glass" else {}), **({"emissiveFactor": glow} if glow else {}), extras=dict(grain=look["grain"])))
        return self.names[name]

    def mesh(self, name, parts, tree, place):
        primitives = []
        for material, (points, normals) in sorted(parts.items()):
            rows = np.concatenate([np.round(points / UNIT), np.round(normals * 127)], axis=1).astype("i2")
            rows, index = np.unique(rows, axis=0, return_inverse=True)
            if len(rows) > 65535 or abs(rows[:, :3]).max() > 32766:
                raise ValueError(f"{name}: too big for whole numbers of this size")
            seen = shade(rows[:, :3] * UNIT, rows[:, 3:] / 127, tree, place)
            n, corners = len(rows), index.reshape(-1).astype("u2")
            a = self.add(np.column_stack([rows[:, :3], np.zeros(n, "i2")]).astype("<i2"), 5122, "VEC3", n, 34962, 8, min=rows[:, :3].min(0).tolist(), max=rows[:, :3].max(0).tolist())
            b = self.add(np.column_stack([rows[:, 3:], np.zeros(n)]).astype("i1"), 5120, "VEC3", n, 34962, 4, normalized=True)
            c = self.add(np.column_stack([np.round(seen * 255)] + [np.zeros(n)] * 3).astype("u1"), 5121, "SCALAR", n, 34962, 4, normalized=True)
            primitives.append(dict(attributes=dict(POSITION=a, NORMAL=b, _SEEN=c), indices=self.add(corners, 5123, "SCALAR", len(corners), 34963), material=self.material(material)))
        self.meshes.append(dict(name=name, primitives=primitives))
        return len(self.meshes) - 1

    def node(self, name, parent=None, mesh=None, at=(0, 0, 0), turn=0.0):
        node = dict(name=name, translation=[round(v, 5) for v in at])
        if turn:
            node["rotation"] = [0, 0, round(math.sin(turn / 2), 6), round(math.cos(turn / 2), 6)]
        if mesh is not None:
            node |= dict(mesh=mesh, scale=[UNIT] * 3)
        self.nodes.append(node)
        if parent is not None:
            self.nodes[parent].setdefault("children", []).append(len(self.nodes) - 1)
        return len(self.nodes) - 1

    def save(self, path, extras):
        roots = sorted(set(range(len(self.nodes))) - {c for n in self.nodes for c in n.get("children", [])})
        while len(self.body) % 4:
            self.body.append(0)
        head = json.dumps(dict(asset=dict(version="2.0", generator="blender/workshop/export_web.py"), extensionsUsed=["KHR_mesh_quantization"], extensionsRequired=["KHR_mesh_quantization"], scene=0, scenes=[dict(nodes=roots, extras=extras)],
                               nodes=self.nodes, meshes=self.meshes, materials=self.materials, accessors=self.accessors, bufferViews=self.views, buffers=[dict(byteLength=len(self.body))]), separators=(",", ":")).encode()
        head += b" " * (-len(head) % 4)
        path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(head) + len(self.body)) + struct.pack("<I4s", len(head), b"JSON") + head + struct.pack("<I4s", len(self.body), b"BIN\0") + self.body)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    looks.clear()
    core, base = Core(), cradle()
    base.location = (0, 0, -2.02)
    for thing in bpy.data.objects:
        if thing.name.startswith("windings"):  # 26 000 triangles of wire, where half do
            thing.modifiers.new("fewer", "DECIMATE").ratio = .5
        for modifier in thing.modifiers:
            if modifier.type == "BEVEL":
                modifier.segments = max(modifier.segments - 1, 1)  # a film shows them, a browser window doesn't
    bpy.context.view_layer.update()
    layers, gears, iris = core.layers, core.gears, core.iris
    movers = [core.balls, core.lens, gears.sun, gears.ring, *gears.planets, *(p for p, _ in iris.holders), *(p for p, *_ in core.locks)]
    solid = [t for t in under(core.body) if t.type == "MESH" and not t.name.startswith(("window", "lens"))]
    points, faces = [], []
    for corners, _ in shapes(solid, Matrix()).values():
        faces += (np.arange(len(corners)).reshape(-1, 3) + len(points)).tolist()
        points += corners.tolist()
    tree, open_air = BVHTree.FromPolygons(points, faces), BVHTree.FromPolygons([(0, 0, 99), (0, 1, 99), (1, 0, 99)], [(0, 1, 2)])

    f = File()

    def put(name, tops, parent=None, at=(0, 0, 0), turn=0.0, skip=(), shadow=tree):
        """One mesh from everything under `tops`, in the space of the first of them."""
        things = [t for top in tops for t in ([top] if top.type == "MESH" else []) + list(under(top, skip))]
        place = tops[0].matrix_world.copy()
        return f.node(name, parent, f.mesh(name, shapes(things, place), shadow, place), at, turn)

    groups = {name: f.node(name) for name in layers}
    for name, layer in layers.items():
        if name != "locks":
            put(f"{name} body", [layer], groups[name], skip=movers)
    put("lens", [core.lens], groups["glass"], shadow=open_air)

    first = put("sun", [gears.sun], groups["gears"])
    put("ring", [gears.ring], groups["gears"], turn=gears.lead)
    first = put("planet", [gears.planets[0]], groups["gears"], gears.planets[0].location, gears.start[0])
    for wheel, start in list(zip(gears.planets, gears.start))[1:]:
        f.node("planet", groups["gears"], f.nodes[first]["mesh"], wheel.location, start)
    first = None
    for pivot, rest in iris.holders:
        at = Vector(pivot.location) + Vector(iris.base.location)
        first = f.node("blade", groups["iris"], f.nodes[first]["mesh"], at, rest) if first else put("blade", [pivot], groups["iris"], at, rest)
    first = None
    for pivot, rest, *_ in core.locks:
        first = f.node("lock", groups["locks"], f.nodes[first]["mesh"], pivot.location, rest) if first else put("lock", [pivot], groups["locks"], pivot.location, rest)
    balls, first = f.node("balls", groups["bearing"]), None
    for ball in core.balls.children:
        first = f.node("ball", balls, f.nodes[first]["mesh"], ball.location) if first else put("ball", [ball], balls, ball.location)

    # the cradle was made standing up, with its front towards -y. Here y is up and the front is towards us
    things, upright = list(under(base)), Matrix.Rotation(math.pi / 2, 4, "X")  # so (x, y, z) reads as (x, z, -y)
    f.node("cradle", None, f.mesh("cradle", shapes(things, upright), BVHTree.FromPolygons(*floor(base)), upright))

    f.save(OUT, dict(teeth=gears.teeth, planets=[round(a, 5) for a in gears.start], lead=round(gears.lead, 5), blades=[round(a, 5) for _, a in iris.holders], shut=round(iris.shut, 5),
                     locks=[round(a, 5) for _, a, *_ in core.locks], apart=APART, port=[round(v, 4) for v in core.port]))
    print(f"EXPORTED {OUT.name}: {OUT.stat().st_size / 1e6:.2f} MB, {sum(f.accessors[p['indices']]['count'] for m in f.meshes for p in m['primitives']) // 3} triangles, {len(f.materials)} materials")


def floor(base):
    """What the cradle casts its own soft shadows on."""
    points, faces = [], []
    for corners, _ in shapes(under(base), Matrix()).values():
        faces += (np.arange(len(corners)).reshape(-1, 3) + len(points)).tolist()
        points += corners.tolist()
    return points, faces


main()

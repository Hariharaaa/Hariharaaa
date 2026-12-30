"""The same world for the site, light enough for a phone: assets/models/world.glb and the storm as a sheet of slices.

    blender -b --factory-startup --python blender/world/export_web.py

This folder is that world, on its own: it shares no code with the films next door. It builds it with fewer points and packs it by hand. Every point carries a `_LOOK`: which material it is, when the signal
gets there, and how much of the room it can see. The materials themselves, in both themes, and the places a visitor can fly to are in the scene's `extras`.
Positions are whole numbers (KHR_mesh_quantization), which halves the file. site/world.js draws it.
"""
import json
import math
import struct
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(ROOT / "blender/world"))
sys.dont_write_bytecode = True

import architecture as town  # noqa: E402
import atmosphere  # noqa: E402
import build_world  # noqa: E402
import financial_network  # noqa: E402
import intelligence_layer  # noqa: E402
import lighting  # noqa: E402
import materials  # noqa: E402
import shapes  # noqa: E402
import spacecraft  # noqa: E402
import terrain  # noqa: E402

OUT = ROOT / "assets/models"
GRID = 7000  # whole-number steps per metre
MOVERS = ("craft", "satellite", "planet", "drone", "gear", "cups")
GLASS = ("sheet", "smoke", "spine", "deck glass")
PLAIN, SIGNAL, CITY, LAND, SEA, GROUND = range(6)  # what the shader does with it


# ---- the materials, noted down while Blender makes them ---------------------------------------------

LOOKS = {}
screen = lambda c: [round(float(v), 4) for v in c[:3]]


def note(make, look):
    def made(*args, **more):
        material = make(*args, **more)
        LOOKS[material.name] = look(*args, **more)
        return material
    return made


def look(color=(0, 0, 0), metal=0.0, rough=.5, glow=(0, 0, 0), kind=PLAIN, pulse=(0, 0, 0)):
    return [*screen(color), round(metal, 3), *screen(glow), round(rough, 3), *pulse, kind]


def listen():
    rgb, m = materials.rgb, materials
    number = lambda v, other: v if isinstance(v, (int, float)) else other
    m.principled = note(m.principled, lambda name, bump=None, **i: look([c * (.22 if i.get("Transmission_Weight") else 1) for c in i.get("Base_Color", (0, 0, 0))[:3]], number(i.get("Metallic", 0), 0), number(i.get("Roughness", .5), .5)))
    m.brushed = note(m.brushed, lambda name="", color="#B9B8B6", rough=.27, *a, **k: look(rgb(color), 1, rough))
    m.matte = note(m.matte, lambda name, color, rough=.6, grain=0.0: look(rgb(color), 0, rough))
    m.lamp = note(m.lamp, lambda name, color="#FFFFFF", strength=1.0: look(glow=[c * strength for c in rgb(color)[:3]]))
    m.ember = note(m.ember, lambda name="", strength=3.0, color=m.ORANGE, body=.7: look([c * body for c in rgb(color)[:3]], 0, .32, [c * strength * .8 for c in rgb(color)[:3]]))
    m.signal = note(m.signal, lambda name="", base=.5, peak=1.0, head=1.6, color=m.ORANGE: look([c * .5 for c in rgb(color)[:3]], 0, .35, rgb(color), SIGNAL, (base, peak, head)))
    m.facade = note(m.facade, lambda dark: look(kind=CITY))
    m.pane = note(m.pane, lambda name, tint=.8, *a, **k: look((tint,) * 3))


# ---- fewer points, same shapes ----------------------------------------------------------------------

def corners(path, slack):
    """The points of a path that matter: leave any other out and it moves by less than `slack`."""
    p, keep, todo = np.asarray(path, float), {0, len(path) - 1}, [(0, len(path) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2:
            continue
        way, rest = p[b] - p[a], p[a + 1:b] - p[a]
        t = np.clip(rest @ way / max(way @ way, 1e-12), 0, 1)
        off = np.linalg.norm(rest - t[:, None] * way, axis=1)
        k = int(off.argmax())
        if off[k] > slack:
            keep.add(a + 1 + k)
            todo += [(a, a + 1 + k), (a + 1 + k, b)]
    return sorted(keep)


def lighten():
    tubes, timed, turned, ball = shapes.tubes, financial_network.timed, shapes.turned, shapes.ball

    def few(paths, slack):
        kept = [corners(p, slack) for p in paths]
        return kept, [[p[i] for i in k] for p, k in zip(paths, kept)]

    def light_tubes(name, paths, radius, material, sides=8):
        if name == "post":  # shading is kept per point, and the ends are hidden inside the joints
            return tubes(name, [np.linspace(p[0], p[1], 9) for p in paths], radius, material, 8)
        return tubes(name, few(paths, .003)[1], radius, material, min(sides, 3 if np.max(radius) < .005 else 8))

    def light_timed(name, paths, radius, material, when, sides=8):
        kept, paths = few(paths, .0016)
        return timed(name, paths, radius, material, [np.asarray(w)[k] for w, k in zip(when, kept)], min(sides, 6))
    shapes.tubes = light_tubes
    for module in (financial_network, build_world, intelligence_layer):
        module.timed = light_timed
    shapes.turned = lambda name, profile, material, at=(0, 0, 0), axis=(0, 0, 1), sides=96: turned(name, profile, material, at, axis, {7: 5, 8: 5}.get(sides, min(sides, 144) if sides > 100 else max(8, sides // 2)))
    shapes.ball = lambda name, radius, material, at=(0, 0, 0), detail=4: ball(name, radius, material, at, min(detail, 4 if radius > 1 else 2))
    land, planet, sea = terrain.land, spacecraft.planet, build_world.ocean.sea

    def light_land(dark):  # keeps the ridges and gives up the flat ground
        thing = land(dark)
        less = thing.modifiers.new("less", "DECIMATE")
        less.ratio = .10
        return thing
    terrain.land = light_land
    build_world.ocean.sea = lambda dark: sea(dark, 180)
    spacecraft.planet = lambda dark, size, at: planet(dark, size, at, 110)


# ---- from Blender's objects to plain lists ----------------------------------------------------------

def base(name):
    return name.split(".")[0]


def owner(thing):
    top = thing
    while top.parent:
        top = top.parent
    return top.name if base(top.name) in MOVERS else None


def gather(ids):
    """Every part, sorted into what stands still and what moves. Points are in the world's own metres; parts that move are measured from where they turn."""
    groups, graph = {}, bpy.context.evaluated_depsgraph_get()
    for thing in bpy.context.scene.objects:
        kind = base(thing.name)
        if thing.type != "MESH" or thing.matrix_world.translation.z < -50 or kind in ("beam", "car", "headlight", "tail light") or not thing.data.materials:
            continue
        material = thing.data.materials[0].name
        clear = kind in GLASS or kind == "deck" and material == "deck"
        holder = owner(thing)
        group = "glass" if clear else holder or ("city" if kind == "city" else "still")
        data = thing.evaluated_get(graph).to_mesh()
        data.calc_loop_triangles()
        m = np.array(thing.matrix_world)
        n, loops = len(data.vertices), len(data.loops)
        points, normals, which, tris = np.empty(n * 3), np.empty(loops * 3), np.empty(loops, int), np.empty(len(data.loop_triangles) * 3, int)
        data.vertices.foreach_get("co", points), data.corner_normals.foreach_get("vector", normals)
        data.loops.foreach_get("vertex_index", which), data.loop_triangles.foreach_get("loops", tris)
        points = points.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
        if kind == "land":  # simplified ground is off by a few millimetres, so it steps down under anything flat
            for x, y in (town.PLAZA, town.DOME, town.LAPTOP):
                points[:, 2] -= .035 * (1 - terrain.smooth(.19, .27, np.hypot(points[:, 0] - x, points[:, 1] - y))) * (points[:, 2] > -.1)
        normals = normals.reshape(-1, 3) @ np.linalg.inv(m[:3, :3])
        normals /= np.linalg.norm(normals, axis=1, keepdims=True) + 1e-12
        when = np.zeros(n)
        if "strand" in data.attributes and data.attributes["strand"].domain == "POINT":
            data.attributes["strand"].data.foreach_get("value", when)
        uv = np.zeros(loops * 2)
        if group == "city":
            data.uv_layers[0].data.foreach_get("uv", uv)
        row = np.column_stack([points[which], normals, np.full(loops, ids[material]), np.clip(when[which], 0, 1), uv.reshape(-1, 2)])
        groups.setdefault(group, []).append(row[tris])
    return {name: np.concatenate(rows) for name, rows in groups.items()}


def weld(rows):
    """Corners that agree on everything become one point."""
    key = np.column_stack([np.round(rows[:, :3] * GRID), np.round(rows[:, 3:6] * 20), rows[:, 6], np.round(rows[:, 7] * 255), rows[:, 8:]]).astype(int)
    _, first, index = np.unique(key, axis=0, return_index=True, return_inverse=True)
    index = index.reshape(-1, 3)
    index = index[(index[:, 0] != index[:, 1]) & (index[:, 1] != index[:, 2]) & (index[:, 0] != index[:, 2])]
    return rows[first], index


def shade(parts):
    """How much of the room each point can see. This is what sets one small thing apart from the next."""
    scene = bpy.context.scene
    for thing in list(scene.objects):
        bpy.data.objects.remove(thing)
    things = {}
    for name, (rows, index) in parts.items():
        if name != "glass":
            things[name] = shapes.mesh(name, rows[:, :3], index)
            things[name].data.color_attributes.new("seen", "FLOAT_COLOR", "POINT")
    scene.cycles.device, scene.cycles.samples = "CPU", 48
    scene.world.light_settings.distance = .30
    scene.render.bake.target = "VERTEX_COLORS"
    for thing in things.values():
        thing.select_set(True)
        bpy.context.view_layer.objects.active = thing
    bpy.ops.object.bake(type="AO")
    out = {}
    for name, thing in things.items():
        seen = np.empty(len(thing.data.vertices) * 4, np.float32)
        thing.data.color_attributes["seen"].data.foreach_get("color", seen)
        out[name] = np.clip(seen[::4], 0, 1)
    return out


# ---- the file ---------------------------------------------------------------------------------------

def upright(p):
    """glTF has y up."""
    p = np.asarray(p, float)
    return np.stack([p[..., 0], p[..., 2], -p[..., 1]], -1)


def pack(parts, seen, pivots, extras):
    views, access, meshes, nodes, body = [], [], [], [], bytearray()

    def store(block, stride, target, **about):
        raw = block.tobytes()
        views.append({"buffer": 0, "byteOffset": len(body), "byteLength": len(raw), "target": target, **({"byteStride": stride} if stride else {})})
        body.extend(raw + b"\0" * (-len(raw) % 4))
        access.append({"bufferView": len(views) - 1, **about})
        return len(access) - 1
    for name, (rows, index) in parts.items():
        pieces, left = [], index
        while len(left):  # 65,535 points at most in one piece, so an index fits in two bytes
            _, first, back = np.unique(left, return_index=True, return_inverse=True)
            rank = np.empty(len(first), int)
            rank[np.argsort(first)] = np.arange(len(first))  # points numbered in the order the triangles use them
            fits = int(np.searchsorted(np.maximum.accumulate(rank[back.reshape(-1, 3)].max(1)), 65535))
            now, left = left[:fits], left[fits:]
            used, local = np.unique(now, return_inverse=True)
            r = rows[used]
            place = np.zeros((len(used), 4), "<i2")
            place[:, :3] = np.round((upright(r[:, :3]) - upright(pivots.get(name, (0, 0, 0)))) * GRID)
            normal = np.zeros((len(used), 4), "i1")
            normal[:, :3] = np.round(upright(r[:, 3:6]) * 127)
            what = np.zeros((len(used), 4), "u1")
            what[:, 0], what[:, 1] = r[:, 6], np.round(r[:, 7] * 255)
            what[:, 2] = np.round((seen[name][used] if name in seen else np.ones(len(used))) * 255)
            attributes = {"POSITION": store(place, 8, 34962, componentType=5122, count=len(used), type="VEC3", min=place[:, :3].min(0).tolist(), max=place[:, :3].max(0).tolist()),
                          "NORMAL": store(normal, 4, 34962, componentType=5120, normalized=True, count=len(used), type="VEC3"), "_LOOK": store(what, 4, 34962, componentType=5121, count=len(used), type="VEC4")}
            if name == "city":
                attributes["TEXCOORD_0"] = store(r[:, 8:].astype("<f4"), 8, 34962, componentType=5126, count=len(used), type="VEC2")
            pieces.append({"attributes": attributes, "indices": store(local.astype("<u2").ravel(), None, 34963, componentType=5123, count=local.size, type="SCALAR")})
        meshes.append({"name": name, "primitives": pieces})
        nodes.append({"name": name, "mesh": len(meshes) - 1, "scale": [1 / GRID] * 3, "translation": [round(float(v), 5) for v in upright(pivots.get(name, (0, 0, 0)))]})
    need = ["KHR_mesh_quantization"]
    head = {"asset": {"version": "2.0", "generator": "blender/export_web.py"}, "extensionsUsed": need, "extensionsRequired": need, "scene": 0, "scenes": [{"nodes": list(range(len(nodes))), "extras": extras}],
            "nodes": nodes, "meshes": meshes, "accessors": access, "bufferViews": views, "buffers": [{"byteLength": len(body)}]}
    text = json.dumps(head, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    whole = struct.pack("<I", len(text)) + b"JSON" + text + struct.pack("<I", len(body)) + b"BIN\0" + bytes(body)
    return b"glTF" + struct.pack("<II", 2, 12 + len(whole)) + whole


def storm(side=112, tall=20, across=5):
    """The cloud in level slices, side by side. Top half: how thick it is. Bottom half: how much light gets there."""
    thick = atmosphere.cloud(side, tall)
    above = np.cumsum(thick[:, :, ::-1], 2)[:, :, ::-1] - thick
    light = np.exp(-.20 * above)
    sheets = []
    for block in (np.clip(thick, 0, 1), light):
        rows = [np.concatenate([block[:, :, k].T for k in range(r, r + across)], 1) for r in range(0, tall, across)]
        sheets.append(np.concatenate(rows, 0))
    sheet = np.concatenate(sheets, 0)
    h, w = sheet.shape
    image = bpy.data.images.new("storm", w, h)
    image.colorspace_settings.name = "Non-Color"
    image.pixels.foreach_set(np.dstack([sheet[::-1]] * 3 + [np.ones_like(sheet)]).astype(np.float32).ravel())
    image.file_format = "WEBP"
    image.save(filepath=str(OUT / "storm.webp"), quality=88)
    return dict(side=side, tall=tall, across=across, half=.74, high=.26)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    listen(), lighten()
    looks = {}
    for theme in ("light", "dark"):  # the dark one last, because its objects are the ones we keep
        LOOKS.clear()
        lighting.studio(theme)
        build_world.world(theme)(0)
        LOOKS.update(land=look(kind=LAND), sea=look(rough=.12, color=materials.rgb("#23394C" if theme == "dark" else "#9DB2C3"), kind=SEA), ground=look(kind=GROUND))
        looks[theme] = dict(LOOKS)
    for name in ("craft", "satellite"):  # these are turned on the way, so they are saved standing upright
        bpy.data.objects[name].rotation_euler, bpy.data.objects[name].location = (0, 0, 0), (0, 0, 0)
    bpy.context.view_layer.update()
    rows, ids = [], {}
    for name in looks["dark"]:
        row = looks["dark"][name], looks["light"][name]
        if row not in rows:
            rows.append(row)
        ids[name] = rows.index(row)
    assert len(rows) < 256
    pivots = {o.name: tuple(o.location) for o in bpy.context.scene.objects if owner(o) == o.name}
    parts = {name: weld(r) for name, r in gather(ids).items()}
    spot = lambda p, up=0.0: [round(float(v), 4) for v in upright((*p[:2], float(terrain.height(*p[:2])) + up))]
    lamp = bpy.data.objects["beam"].location
    way = lambda o: dict(wide=o["wide"], deep=o["deep"], tilt=o["tilt"], middle=o["middle"])
    tip = spot(town.MAST, .62)
    extras = dict(looks=dict(dark=[r[0] for r in rows], light=[r[1] for r in rows]), orbits=dict(craft=way(spacecraft.ORBIT), satellite=way(spacecraft.OUTER)), begin=dict(craft=build_world.CRAFT_AT, satellite=build_world.SATELLITE_AT),
                  places=dict(plaza=spot(town.PLAZA), dome=spot(town.DOME), laptop=spot(town.LAPTOP), hub=spot(town.HUB), lamp=[round(float(v), 4) for v in upright(lamp)], mast=tip, storm=[round(float(v), 4) for v in upright(atmosphere.STORM)]),
                  roads=[[[round(float(c), 3) for c in upright(q)] for q in np.array(town.road(w))[corners(town.road(w), .002)]] for w in (town.COAST_ROAD, town.PASS_ROAD, town.INLAND_ROAD, town.UP_ROAD)],
                  gears=[[2, 24], [-3, 16], [1, 32], [-2, 16]], storm=storm())
    seen = shade(parts)
    (OUT / "world.glb").write_bytes(pack(parts, seen, pivots, extras))
    for name, (r, index) in parts.items():
        print(f"  {name}: {len(r)} points, {len(index)} triangles")
    print(f"SAVED {(OUT / 'world.glb').stat().st_size / 1024:.0f} KB  world.glb: {sum(len(r) for r, _ in parts.values())} points, {sum(len(i) for _, i in parts.values())} triangles, {len(rows)} materials; storm.webp {(OUT / 'storm.webp').stat().st_size / 1024:.0f} KB", flush=True)


main()

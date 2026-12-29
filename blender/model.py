"""The sculpture for the site: a light copy as a GLB, the studio around it as a small picture, and a still for browsers without WebGL 2.

    blender -b --factory-startup --python blender/model.py                # everything
    blender -b --factory-startup --python blender/model.py -- dark light  # only the studio pictures

Writes assets/models/. The GLB is an ordinary one, so any viewer opens it. Positions are whole numbers (KHR_mesh_quantization), which halves the file.
"""
import json
import math
import struct
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).parent.parent
sys.path[:0] = [str(ROOT / "blender"), str(ROOT / "scripts")]
sys.dont_write_bytecode = True

import hero  # noqa: E402
import lighting  # noqa: E402
from materials import rgb  # noqa: E402

OUT = ROOT / "assets/models"
GRID = 8000  # whole-number steps per metre


def model():
    scene = lighting.studio("dark")
    hero.sculpture("dark", fine=2, sides=6, turns=40)
    scene.cycles.device, scene.cycles.samples = "CPU", 128
    parts = {"steel": [], "sleeve": [], "ember": []}
    for thing in [o for o in scene.objects if o.type == "MESH"]:
        if thing.name.endswith("core") or " core" in thing.name:
            continue
        thing.data.color_attributes.new("shade", "FLOAT_COLOR", "POINT")
        thing.select_set(True)
        bpy.context.view_layer.objects.active = thing
        kind = "ember" if thing.name.startswith("call") else "sleeve" if thing.name.startswith("ferrule") else "steel"
        parts[kind].append(thing)
    scene.world.light_settings.distance = .45
    scene.render.bake.target = "VERTEX_COLORS"
    bpy.ops.object.bake(type="AO")  # how much of the room each point can see: this is what separates one cable from the next

    place, normal, shade, runs = [], [], [], {}
    index, count = [], 0
    for kind, things in parts.items():
        begin = len(index)
        for thing in things:
            data = thing.data
            data.calc_loop_triangles()
            turn = np.array(thing.matrix_world)
            points = np.array([v.co for v in data.vertices]) @ turn[:3, :3].T + turn[:3, 3]
            corner = np.array([n.vector for n in data.corner_normals]) @ turn[:3, :3].T
            light = np.array([c.color[0] for c in data.color_attributes["shade"].data])
            strand = np.array([v.value for v in data.attributes["strand"].data]) if "strand" in data.attributes else np.full(len(points), .5)
            seen = {}
            for tri in data.loop_triangles:
                corners = [(data.loops[k].vertex_index, k) for k in tri.loops]
                if kind != "sleeve" and max(light[v] for v, _ in corners) < .03:
                    continue  # the side of a cable that lies against the core, which nobody can see
                for v, k in corners:
                    key = (v, *np.round(corner[k] * 24).astype(int))
                    if key not in seen:
                        seen[key] = count
                        count += 1
                        x, y, z = points[v]
                        a, b, c = corner[k] / np.linalg.norm(corner[k])
                        place.append((round(x * GRID), round(z * GRID), round(-y * GRID), 0))  # glTF has y up
                        normal.append((round(a * 127), round(c * 127), round(-b * 127), 0))
                        shade.append((round(min(light[v], 1) * 255), round(strand[v] * 255), 0, 255))
                    index.append(seen[key])
        runs[kind] = (begin, len(index) - begin)
    assert count < 65536
    place = np.array(place, "<i2")
    blocks = [place, np.array(normal, "i1"), np.array(shade, "u1"), np.array(index, "<u2")]
    views, body = [], b""
    for block, stride in zip(blocks, (8, 4, 4, None)):
        raw = block.tobytes()
        views.append({"buffer": 0, "byteOffset": len(body), "byteLength": len(raw), "target": 34962 if stride else 34963, **({"byteStride": stride} if stride else {})})
        body += raw + b"\0" * (-len(raw) % 4)
    low, high = place[:, :3].min(0).tolist(), place[:, :3].max(0).tolist()
    access = [{"bufferView": 0, "componentType": 5122, "count": count, "type": "VEC3", "min": low, "max": high}, {"bufferView": 1, "componentType": 5120, "normalized": True, "count": count, "type": "VEC3"},
              {"bufferView": 2, "componentType": 5121, "normalized": True, "count": count, "type": "VEC4"}]
    looks = [("steel", rgb("#A6A8AD"), 1, .27), ("sleeve", rgb("#BDBBB7"), 1, .28), ("ember", rgb("#FF6846"), 0, .35)]
    shapes = []
    for i, (kind, *_rest) in enumerate(looks):
        begin, size = runs[kind]
        access.append({"bufferView": 3, "byteOffset": begin * 2, "componentType": 5123, "count": size, "type": "SCALAR"})
        shapes.append({"attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2}, "indices": 3 + i, "material": i})
    head = {"asset": {"version": "2.0", "generator": "blender/model.py"}, "extensionsUsed": ["KHR_mesh_quantization"], "extensionsRequired": ["KHR_mesh_quantization"], "scene": 0, "scenes": [{"nodes": [0]}],
            "nodes": [{"name": "HST", "mesh": 0, "scale": [1 / GRID] * 3}], "meshes": [{"primitives": shapes}],
            "materials": [{"name": name, "pbrMetallicRoughness": {"baseColorFactor": [round(c, 4) for c in color], "metallicFactor": metal, "roughnessFactor": rough}, **({"emissiveFactor": [round(c, 4) for c in color[:3]]} if name == "ember" else {})} for name, color, metal, rough in looks],
            "accessors": access, "bufferViews": views, "buffers": [{"byteLength": len(body)}]}
    text = json.dumps(head, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    whole = struct.pack("<I", len(text)) + b"JSON" + text + struct.pack("<I", len(body)) + b"BIN\0" + body
    (OUT / "hst.glb").write_bytes(b"glTF" + struct.pack("<II", 2, 12 + len(whole)) + whole)
    print(f"SAVED {(OUT / 'hst.glb').stat().st_size / 1024:.0f} KB  hst.glb: {count} points, {len(index) // 3} triangles", flush=True)


def room(theme):
    """What the sculpture sees when it looks around, unrolled into a rectangle. Red is sharp, green is soft, blue is a wide blur, so rough metal needs one look-up."""
    moment = hero.scene(theme, "wide")
    moment(0)
    scene = bpy.context.scene
    bpy.context.view_layer.update()  # so each light knows where it was put
    for thing in list(scene.objects):
        if thing.type == "MESH":
            bpy.data.objects.remove(thing)
    for lamp in [o for o in scene.objects if o.type == "LIGHT" and o.data.type == "AREA" and o.visible_glossy and o.name != "sweep"]:  # the moving light is worked out in the shader
        from materials import lamp as glowing
        from shapes import mesh
        w, h = lamp.data.size / 2, lamp.data.size_y / 2
        sheet = mesh("sheet", [(-w, -h, 0), (w, -h, 0), (w, h, 0), (-w, h, 0)], [(0, 1, 2, 3)], glowing("sheet", "#FFFFFF", lamp.data.energy / (math.pi * 4 * w * h)))
        sheet.matrix_world = lamp.matrix_world.copy()
        lamp.hide_render = True
    eye = bpy.data.cameras.new("eye")
    eye.type, eye.panorama_type = "PANO", "EQUIRECTANGULAR"
    seat = bpy.data.objects.new("eye", eye)
    seat.location, seat.rotation_euler = (.08, 0, 1.4), (math.radians(90), 0, 0)  # the middle of the picture is straight ahead, away from the viewer
    scene.collection.objects.link(seat)
    scene.camera = seat
    w, h = 512, 256
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = w, h, 100
    scene.cycles.device, scene.cycles.samples, scene.render.film_transparent = "CPU", 32, False
    scene.render.image_settings.file_format, scene.render.image_settings.color_depth = "OPEN_EXR", "32"
    path = ROOT / f"renders/room-{theme}.exr"
    path.parent.mkdir(exist_ok=True)
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    image = bpy.data.images.load(str(path))
    pixels = np.empty(w * h * 4, np.float32)
    image.pixels.foreach_get(pixels)
    light = pixels.reshape(h, w, 4)[..., :3].mean(2)  # rows run from the floor up

    # blur over the sphere: every direction is averaged with its neighbours, by the angle between them
    def soft(power, w2, h2):
        small = light.reshape(128, h // 128, 256, w // 256).mean((1, 3))
        def ways(w, h):
            b, a = np.meshgrid((np.arange(h) + .5) / h * np.pi - np.pi / 2, (np.arange(w) + .5) / w * 2 * np.pi - np.pi, indexing="ij")
            return np.stack([np.cos(b) * np.sin(a), np.sin(b), np.cos(b) * np.cos(a)], -1).reshape(-1, 3), np.cos(b).ravel()
        source, area = ways(256, 128)
        target, _ = ways(w2, h2)
        out = np.empty(len(target))
        for i in range(0, len(target), 512):
            weight = np.maximum(target[i:i + 512] @ source.T, 0) ** power * area
            out[i:i + 512] = weight @ small.ravel() / weight.sum(1)
        return np.kron(out.reshape(h2, w2), np.ones((h // h2, w // w2)))
    levels = np.stack([soft(420, 256, 128), soft(40, 128, 64), soft(3, 64, 32)], -1)
    code = np.sqrt(levels / (levels + 1))  # undone in the shader: bright lamps and dark corners both fit in 8 bits
    full = np.concatenate([code, np.ones((h, w, 1))], 2).astype(np.float32)[::2, ::2]
    out = bpy.data.images.new("room", w // 2, h // 2)
    out.pixels.foreach_set(full.ravel())
    out.file_format = "PNG"
    out.save(filepath=str(OUT / f"room-{theme}.png"))
    print(f"SAVED {(OUT / f'room-{theme}.png').stat().st_size / 1024:.0f} KB  room-{theme}.png", flush=True)


OUT.mkdir(parents=True, exist_ok=True)
wanted = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["shape", "dark", "light"]
if "shape" in wanted:
    model()
for name in ("dark", "light"):
    if name in wanted:
        room(name)

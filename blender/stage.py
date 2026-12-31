"""What the project films share: how long they run, glass and gold, threads of light, ripples, a city and the surface of the Moon."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector

import lighting
import materials
import shapes
import station
from materials import rgb

CYAN, ORANGE, BLUE, WHITE = "#45D9FF", "#FF713D", "#367AFF", "#F2F5FA"
BRIGHT = 1.7
DEEP = {ORANGE: "#FF5A1E", CYAN: "#22C8FF"}  # as light, these come out as the two brand colours
FILMS = {}


def film(size, seconds=6, rate=10, samples=32, cuts=("wide",), melt=0):
    """Registers a scene. It returns at(t), which puts everything where it is at moment t, or nothing for a still.

    `melt` is how many seconds the end is mixed into the start, for things that turn slowly and never come round."""
    def keep(make):
        FILMS[make.__name__] = dict(make=make, size=size, seconds=seconds, rate=rate, samples=samples, cuts=cuts, melt=melt)
        return make
    return keep


wave = lambda t, turns=1, start=0.0: math.sin(math.tau * (t * turns + start))
ease = lambda a, b, t: (lambda x: x * x * (3 - 2 * x))(min(max((t - a) / (b - a), 0), 1))


def empty(name="holder", at=(0, 0, 0), parent=None):
    thing = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(thing)
    thing.location, thing.parent = at, parent
    return thing


def unseen(thing, *how):
    """Light and hairlines shouldn't cast shadows or show up twice in glass. In a cloud they'd only leave bright specks."""
    for part in (*(how or ("shadow", "diffuse")), "volume_scatter"):
        setattr(thing, f"visible_{part}", False)
    return thing


def three(at, size=4.0, power=1.0, key="#FFF1E0", fill="#4F8FFF", rim="#DCE8FF", only=None):
    """Sun from the upper left, blue from below, a thin cold rim from behind. `only`: what they light, so a satellite's lamps don't shine on the Earth."""
    at, k = Vector(at), size * size * power
    lights = [lighting.softbox("key", at + Vector((-1.1, -1.2, 1.0)) * size, at, (size * .45, size * .45), 34 * k, key),
              lighting.softbox("fill", at + Vector((.3, -.5, -1.2)) * size, at, (size * 1.2, size * 1.2), 15 * k, fill, seen=False),
              lighting.softbox("rim", at + Vector((1.2, 1.0, .7)) * size, at, (size * .25, size * 1.1), 44 * k, rim)]
    if only:
        lit = bpy.data.collections.new("lit")
        for thing in (only, *only.children_recursive):
            lit.objects.link(thing)
        for light in lights:
            light.light_linking.receiver_collection = lit
    return lights


def spare(light, *things):
    """Keep a studio light off some glass, where its reflection would show up as a pale square."""
    out = bpy.data.collections.new("spared")
    for thing in things:
        for part in (thing, *thing.children_recursive):
            out.objects.link(part)
    for part in out.collection_objects:
        part.light_linking.link_state = "EXCLUDE"
    light.light_linking.receiver_collection = out


def lamp(name, color="#FFFFFF", strength=1.0):
    """Coloured light. Any stronger and orange turns pink, so the glow round it is added in scripts/compose.py."""
    return materials.lamp(name, DEEP.get(color, color), min(strength, BRIGHT))


def glass(name="glass", color="#BFD9FF", rough=.02, ior=1.45):
    return materials.principled(name, Base_Color=rgb(color), Transmission_Weight=1.0, Roughness=rough, IOR=ior, Coat_Weight=.4, Coat_Roughness=.03)


def gold(name="gold", color="#F0B548", rough=.20):
    return materials.brushed(name, color, rough, (3, 3, 220), .10, .4)


def thread(points, width, start=0.0, length=.3, color=CYAN, idle=.10, strength=BRIGHT, name="thread"):
    """A path of light. A pulse sets off at `start` and needs `length` of the loop to get to the end."""
    points = np.asarray(points, float)
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))])
    where, faces, uv = shapes.sweep(points, np.full(len(points), width), 6)
    strand = [start + length * q[0] / max(far[-1], 1e-6) for q in uv]
    strength = min(strength, BRIGHT)
    key = f"{name} {color} {idle} {strength}"
    material = bpy.data.materials.get(key) or station.message(key, DEEP.get(color, color), strength, idle)
    return unseen(shapes.mesh(name, where, faces, material, uv, strand), "shadow", "diffuse")


class Ripple:
    """Rings that open once, when something arrives."""

    def __init__(self, at, out, size, color=CYAN, count=2, width=.05, power=4.0):
        self.size, self.power, self.rings = size, power, []
        for k in range(count):
            circle = [(math.cos(q), math.sin(q), 0) for q in np.linspace(0, math.tau, 73)]
            ring = unseen(shapes.tubes("ripple", [circle], width, lamp(f"ripple {id(self)} {k}", color, 0), 6))
            ring.location, ring.rotation_euler = at, Vector(out).to_track_quat("Z", "Y").to_euler()
            self.rings.append(ring)

    def at(self, t, start, length=.18):
        for k, ring in enumerate(self.rings):
            since = (t - start - k * .05) / length
            alive = 0 < since < 1
            ring.scale = (self.size * (.12 + .88 * max(since, .01) ** .6),) * 3
            glow(ring, self.power * (1 - since) if alive else 0)


def glow(thing, strength):
    thing.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = min(strength, BRIGHT)
    thing.hide_render = strength <= .01  # a lamp that is off would be a black shape


def ring(r, width, material, at=(0, 0, 0), out=(0, 0, 1), arc=(0, 1)):
    a, b = (math.tau * v for v in arc)
    thing = shapes.tubes("ring", [[(r * math.cos(q), r * math.sin(q), 0) for q in np.linspace(a, b, 145)]], width, material, 8)
    thing.location, thing.rotation_euler = at, Vector(out).to_track_quat("Z", "Y").to_euler()
    return thing


def unshadowed(holder):
    """Something small and near the camera, that must not darken the planet far below it."""
    for part in (holder, *holder.children_recursive):
        part.visible_shadow = False
    return holder


def cone(at, to, wide, color=CYAN, strength=.5, name="cone"):
    """A soft beam from a lamp down to the ground: bright at the lamp, gone at the far end."""
    m, n, end = materials.blank(name)
    split = n("ShaderNodeSeparateXYZ", n("ShaderNodeTexCoord", out=2))
    fade = n.math("POWER", n.math("SUBTRACT", 1.0, split), 1.3)
    soft = n.math("POWER", n.math("SUBTRACT", 1.0, n("ShaderNodeLayerWeight", .5, out=1)), 1.5)
    n.plug(end.inputs[0], n("ShaderNodeAddShader", n("ShaderNodeBsdfTransparent"), n("ShaderNodeEmission", rgb(color), n.math("MULTIPLY", n.math("MULTIPLY", fade, soft), strength))))
    at, to = Vector(at), Vector(to)
    far = (to - at).length
    t = np.linspace(0, 1, 16)
    points, faces, uv = shapes.sweep(np.stack([t * 0, t * 0, t * far], 1), .01 * wide + wide * t, 40)
    thing = shapes.mesh(name, points, faces[:-2], m, [(u / far, v) for u, v in uv])
    thing.location, thing.rotation_euler = at, (to - at).to_track_quat("Z", "Y").to_euler()
    return unseen(thing, "shadow", "diffuse", "glossy")


def city(across=26, deep=20, seed=5, gap=.36, tall=1.0):
    """Blocks with a few lit windows."""
    dice, points, faces, uv, strand = random.Random(seed), [], [], [], []
    for i in range(across):
        for j in range(deep):
            if i % 6 == 5 or j % 5 == 4:  # avenues
                continue
            x, y = (i - across / 2) * gap, (j - deep / 2) * gap
            w, d = gap * dice.uniform(.33, .44), gap * dice.uniform(.33, .44)
            h = tall * (.12 + .9 * dice.random() ** 3 * math.exp(-(x * x + y * y) / 14) + .16 * dice.random())
            when, base = 9.0, len(points)  # later than the loop: only some windows are lit
            for z in (0, h):
                points += [(x - w, y - d, z), (x + w, y - d, z), (x + w, y + d, z), (x - w, y + d, z)]
            strand += [when] * 8
            shift, floors = dice.randrange(99) * 40, round(h / .045)
            for k in range(4):
                a, b = base + k, base + (k + 1) % 4
                faces.append((a, b, b + 4, a + 4))
                cols = round((w if k % 2 == 0 else d) * 2 / .042)
                uv += [(shift + k * 9, 1), (shift + k * 9 + cols, 1), (shift + k * 9 + cols, 1 + floors), (shift + k * 9, 1 + floors)]
            faces.append(tuple(range(base + 4, base + 8)))
            uv += [(-9, -9)] * 4
    return shapes.mesh("city", points, faces, materials.facade(True), uv, strand, smooth=False)


def rocks(p, seed=3, craters=140, wide=26.0):
    """Height of the Moon's surface at points (n, 2): bowls with raised rims, on soft ground."""
    from earth import grid_noise
    dice, x, y = random.Random(seed), p[:, 0], p[:, 1]
    out = np.zeros(len(p))
    for k, (size, high) in enumerate(((.16, .62), (.45, .20), (1.3, .055), (4.2, .016), (11, .006))):
        out += high * grid_noise(x * size, y * size, np.full(len(p), k * 7.3), seed + k)
    for _ in range(craters):
        r = .16 + 1.5 * dice.random() ** 6
        a, b = dice.uniform(-wide / 2, wide / 2), dice.uniform(-wide / 2, wide / 2)
        d = np.hypot(x - a, y - b) / r
        near = d < 2.2
        q = d[near]
        out[near] += r * (np.where(q < 1, .20 * q ** 2 - .20, 0) + .075 * np.exp(-((q - 1.02) / .22) ** 2))
    return out


def regolith(name="regolith", color="#8D8B88"):
    m, n, end = materials.blank(name)
    place = n("ShaderNodeTexCoord", out=3)
    grain = n("ShaderNodeTexNoise", named={"Vector": place, "Scale": 26.0, "Detail": 12.0, "Roughness": .72})
    big = n("ShaderNodeTexNoise", named={"Vector": place, "Scale": .8, "Detail": 5.0})
    pebbles = n("ShaderNodeTexVoronoi", named={"Vector": place, "Scale": 15.0, "Randomness": 1.0})
    tint = n("ShaderNodeMix", named={0: n.math("MULTIPLY_ADD", big, .8, -.1), 6: rgb(color), 7: rgb("#6B6966")}, out=2, data_type="RGBA")
    return materials.finish(m, n, end, (n.math("ADD", grain, n.math("MULTIPLY", n.math("LESS_THAN", pebbles, .16), .5)), .9, .035), Base_Color=tint, Roughness=.96, Specular_IOR_Level=.12)


def moon(wide=26.0, steps=520, seed=3, craters=140, flat=None):
    """The ground, and a function that tells how high it is. `flat`: (x, y, r), a place to stand."""
    side = np.linspace(-1, 1, steps)
    side = np.sign(side) * np.abs(side) ** 1.5 * wide / 2  # finer near the middle
    x, y = np.meshgrid(side, side)
    p = np.stack([x.ravel(), y.ravel()], 1)
    z = rocks(p, seed, craters, wide)
    level = 0.0
    if flat:
        level = float(rocks(np.array([[flat[0], flat[1]]]), seed, craters, wide)[0])
        k = np.exp(-((np.hypot(p[:, 0] - flat[0], p[:, 1] - flat[1]) / flat[2]) ** 4))
        z = z * (1 - .85 * k) + level * .85 * k
    faces = [(j * steps + i, j * steps + i + 1, (j + 1) * steps + i + 1, (j + 1) * steps + i) for j in range(steps - 1) for i in range(steps - 1)]
    return shapes.mesh("moon", np.column_stack([p, z]), faces, regolith()), level


def tablet(name, file, wide, high, strength=1.2):
    """A sheet of glass with a drawing lit up in it."""
    m, n, end = materials.blank(name)
    image = bpy.data.images.load(str(file), check_existing=True)
    tex = n("ShaderNodeTexImage", n("ShaderNodeTexCoord", out=2), extension="CLIP")
    tex.node.image = image
    glowing = n("ShaderNodeEmission", tex, strength)
    body = n("ShaderNodeBsdfPrincipled", named={"Base Color": rgb("#0A1322"), "Roughness": .12, "Coat Weight": .8, "Alpha": .72})
    n.plug(end.inputs[0], n("ShaderNodeAddShader", body, glowing))
    a, b = wide / 2, high / 2
    face = shapes.mesh(name, [(-a, 0, -b), (a, 0, -b), (a, 0, b), (-a, 0, b)], [(0, 1, 2, 3)], m, [(0, 0), (1, 0), (1, 1), (0, 1)], smooth=False)
    frame = shapes.tubes("edge", [[(-a, 0, -b), (a, 0, -b), (a, 0, b), (-a, 0, b), (-a, 0, -b)]], wide * .006, materials.brushed("edge", "#C9CED6", .25, (60, 60, 60)), 8)
    frame.parent = face
    return face

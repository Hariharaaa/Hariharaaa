"""Where the astronaut is, when it isn't the hero: the portrait, the control room, the Moon, and one small drifting figure."""
import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Euler, Vector

import astronaut
import earth
import lighting
import materials
import shapes
import sky
import station
from materials import rgb
from stage import BLUE, CYAN, ORANGE, WHITE, Ripple, cone, ease, empty, film, glow, lamp, moon, ring, spare, tablet, thread, three, unseen, wave

TEXTURES = Path(__file__).parent / "textures"


def person(pose, at=(0, 0, 0), turn=(0, 0, 0), size=1.0):
    who = astronaut.build(pose)
    holder = empty("astronaut", at)
    who["body"].parent = holder
    holder.rotation_euler, holder.scale = [math.radians(v) for v in turn], (size,) * 3
    return who, holder


@film((640, 720), 8, 10, 48)
def portrait(cut):
    """The crew photograph. The station's window and the Earth outside slide across the visor."""
    s = sky.space()
    lighting.camera(0, 2, 3.05, (0, 0, 1.40), 70)
    who, holder = person(astronaut.STANDING, turn=(0, 0, -16))
    near = Vector((0, 0, 1.45))
    lighting.softbox("key", near + Vector((-2.0, -2.0, 1.3)), near, (.9, 1.3), 120, "#FFF1E0")
    window = lighting.softbox("window", near + Vector((1.7, -2.3, .5)), near, (.34, 1.7), 34, "#DCEBFF")
    lighting.softbox("rim", near + Vector((1.5, 1.7, .9)), near, (.4, 1.8), 130, "#6FA8FF", seen=False)
    lighting.softbox("rim warm", near + Vector((-1.6, 1.5, .2)), near, (.2, 1.4), 60, ORANGE, seen=False)
    sun = Vector((-.2, .25, .95))
    globe, _ = earth.globe(60, sun, thick=.02, haze=1.0)
    globe.location = near + Vector((-6, -44, -52))
    earth.facing(globe, 78, 10, Vector((.1, .6, .8)), (0, -1, .5))
    for part in globe.children:
        part.visible_camera = part.visible_diffuse = part.visible_shadow = False
    rest = globe.rotation_quaternion.copy()
    # behind: the ring of an airlock, out of the light
    dark = station.hull("airlock", "#39414E", 1.6, .4)
    shapes.turned("airlock", [(0, 1.02), (0, 1.10), (.12, 1.18), (.12, 1.42), (0, 1.55), (0, 3.4)], dark, (0, 2.1, 1.42), (0, -1, 0), 160, open=True)
    light = lamp("airlock light", CYAN, 2)
    unseen(ring(1.13, .010, light, (0, 1.92, 1.42), (0, -1, 0)))
    for k in range(12):
        a = math.tau * k / 12 + .13
        shapes.turned("bolt", [(0, .045), (.04, .04), (.05, .01)], materials.brushed("bolt", "#8A919C", .3), (1.30 * math.cos(a), 1.96, 1.42 + 1.30 * math.sin(a)), (0, -1, 0), 24)
    lighting.softbox("wash", (0, .8, 3.6), (0, 2.1, 1.4), (2, .4), 60, "#8FB8FF", seen=False)
    sky.stars(120, (900, 1000), size=1.0)

    def at(t):
        who["head"].rotation_euler = (math.radians(1.5) * wave(t, 1, .3), 0, math.radians(7) * wave(t))
        holder.rotation_euler = (0, 0, math.radians(-16 + 2.0 * wave(t, 1, .1)))
        holder.location.z = .006 * wave(t, 2)
        window.location = near + Vector((1.7 - .9 * (.5 - .5 * math.cos(math.tau * t)), -2.3, .5 + .15 * wave(t)))
        globe.rotation_quaternion = Euler((0, 0, math.radians(5) * wave(t, 1, .2))).to_quaternion() @ rest
        glow_light = 1.6 + .8 * wave(t, 2)
        light.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = glow_light
    return at


@film((1200, 560), 8, 10, 40)
def control(cut):
    """Mission control: one person at the desk, three screens, and a window on what it is all about."""
    s = sky.space()
    lighting.camera(15, 7, 6.4, (-.72, .35, 1.42), 40)
    eye = s.camera
    who, holder = person(dict(arms=[((.44, .16, 1.20), (.36, .50, 1.18), (-.6, -.1, -1)), ((-.44, .14, 1.20), (-.40, .50, 1.16), (.5, -.1, -1))], legs=astronaut.STANDING["legs"]), at=(.35, -.42, 0), turn=(0, 0, 0))
    holder.rotation_euler = (0, 0, 0)
    dark, metal = materials.principled("desk", Base_Color=rgb("#161D28"), Metallic=.5, Roughness=.38), materials.brushed("desk edge", "#9AA2AE", .3, (3, 200, 200))
    wall, floor = station.hull("room", "#3A4250", 1.1, .4), materials.principled("floor", Base_Color=rgb("#0A0F18"), Roughness=.22, Metallic=.2)
    shapes.box("floor", (24, 16, .1), floor, (0, 2, -.05), 0)
    # the desk is an arc round the person
    q = np.radians(np.linspace(28, 152, 60))
    for r0, r1, z0, z1, m in ((1.02, 1.62, .98, 1.06, dark), (1.50, 1.60, 0, 1.0, dark)):
        points = [(r * math.cos(a) + .35, r * math.sin(a) - .42, z) for a in q for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))]
        faces = [(i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k) for i in range(len(q) - 1) for k in range(4)] + [(0, 1, 2, 3), tuple(len(points) - 4 + k for k in (3, 2, 1, 0))]
        shapes.mesh("desk", points, faces, m, smooth=False)
    shapes.tubes("edge", [[(1.02 * math.cos(a) + .35, 1.02 * math.sin(a) - .42, 1.03) for a in q]], .018, metal, 10)
    unseen(shapes.tubes("under", [[(1.03 * math.cos(a) + .35, 1.03 * math.sin(a) - .42, .965) for a in q]], .008, lamp("under", CYAN, 3), 6))
    dice, keys = random.Random(5), []
    for i, a in enumerate(np.radians(np.linspace(36, 144, 34))):
        for r in (1.16, 1.24, 1.32):
            c = dice.choice((CYAN, CYAN, WHITE, ORANGE, "#22304A", "#22304A"))
            key = shapes.box("key", (.045, .036, .016), lamp(f"key {c}", c, 1.4 if c != "#22304A" else .25), (r * math.cos(a) + .35, r * math.sin(a) - .42, 1.066), .005, 2)
            key.rotation_euler = (0, 0, a)
            keys.append(key)
    screens = []
    for k, (a, w) in enumerate(((136, 1.22), (92, 1.50), (48, 1.22))):
        q0 = math.radians(a)
        face = tablet(f"screen {k}", TEXTURES / f"console{(0, 2, 1)[k]}.png", w, w * .62, 1.9)
        face.location, face.rotation_euler = (1.86 * math.cos(q0) + .35, 1.86 * math.sin(q0) - .42, (1.74, 2.16, 1.74)[k]), (math.radians(-7), 0, q0 - math.pi / 2)
        screens.append(face)
    window = Vector((-2.2, 6.0, 2.15))
    shapes.turned("wall", [(0, 1.92), (0, 14)], wall, window, (0, -1, 0), 160, open=True)
    shapes.turned("frame", [(-.4, 1.80), (.08, 1.80), (.18, 1.90), (.18, 2.10), (.08, 2.18), (0, 2.18)], dark, window, (0, -1, 0), 160, open=True)
    unseen(ring(1.99, .016, lamp("frame light", CYAN, 2.2), window + Vector((0, -.2, 0)), (0, -1, 0)))
    sun = Vector((-.45, .35, .6))
    globe, _ = earth.globe(40, sun, thick=.02, night=6, haze=1.2)
    globe.location = window + Vector((-4, 60, -33))
    earth.facing(globe, 78, 14, Vector((.1, -1, .5)), (0, .4, 1))
    rest = globe.rotation_quaternion.copy()
    earth.sunlight(sun, 3.4)
    lighting.softbox("screens", (.35, 1.0, 1.9), (.35, -.4, 1.4), (2.0, .9), 60, "#9AD8FF", seen=False)
    lighting.softbox("top", (.8, -.9, 4.0), (.3, 0, 1), (2.6, .5), 210, "#E6EFFF")
    spare(lighting.softbox("front", (-1.6, -4.2, 2.6), (.35, -.4, 1.3), (1.2, 1.6), 170, "#FFF1E0"), *screens)
    lighting.softbox("side", (3.6, -1.4, 1.8), (.35, -.4, 1.2), (.3, 2.4), 46, ORANGE, seen=False)
    lighting.softbox("wall light", (2.6, 3.6, 4.6), (1.5, 6, 2), (3, .5), 620, "#6FA8FF", seen=False)
    lighting.softbox("wall light 2", (-5.0, 3.2, 4.8), (-4, 6, 1.5), (3, .5), 420, "#6FA8FF", seen=False)
    sky.stars(300, (1700, 900), size=1.2)

    def at(t):
        lighting.orbit(eye, 15 + 1.8 * wave(t), 7 + .5 * wave(t, 1, .25), 6.4, (-.72, .35, 1.42))
        who["head"].rotation_euler = (math.radians(3 * wave(t, 1, .2)), 0, math.radians(20 * wave(t)))
        for k, arm in enumerate(who["arms"]):
            arm.rotation_euler = (math.radians(2.2) * wave(t, 2, .3 * k), 0, math.radians(2.5) * wave(t, 1, .4 * k))
        for k, face in enumerate(screens):
            node = [x for x in face.data.materials[0].node_tree.nodes if x.type == "EMISSION"][0]
            node.inputs["Strength"].default_value = 1.7 + .5 * wave(t, 1, k * .33)
        globe.rotation_quaternion = Euler((0, 0, math.radians(2.5) * wave(t))).to_quaternion() @ rest
    return at


@film((1200, 620), 12, 10, 48, melt=1.5)
def closing(cut):
    """The Moon. Home is up there, a dish is pointed at it, and somebody else is already on their way out."""
    s = sky.space()
    lighting.camera(0, -3.2, .01, (0, 0, 1.30), 33)
    eye = s.camera
    spot = (1.50, 6.3)
    ground, level = moon(60, 620, 11, 520, (*spot, 2.2))
    ground.location.z = -level
    sun = Vector((-.78, .22, .34)).normalized()
    earth.sunlight(sun, 5.4, .5)
    lighting.softbox("earthshine", (3, 9, 9), (*spot, 1), (5, 5), 380, "#7FAEFF", seen=False)
    lighting.softbox("bounce", (.2, .6, 1.8), (*spot, 1.1), (2.2, 2.2), 120, "#DDE6F5", seen=False)
    pose = dict(arms=[((.42, .05, 1.20), (.47, -.16, 1.02), (-1, 0, 0)), ((-.41, .02, 1.18), (-.52, -.20, 1.12), (.6, 0, -1))], legs=astronaut.STANDING["legs"])
    who, holder = person(pose, (*spot, .02), (0, 0, 152))
    # the radio: a case, a tripod and a dish that looks at Earth
    m = station.paint()
    base = Vector((spot[0] + 1.35, spot[1] - .15, 0))
    shapes.box("case", (.46, .32, .26), m["hull"], base + Vector((.12, -.42, .16)), .03, 4)
    shapes.box("case face", (.38, .012, .18), m["dark"], base + Vector((.12, -.585, .17)), .004, 2)
    bars = [unseen(shapes.box("bar", (.014, .008, 1), lamp("radio", CYAN, 5), base + Vector((-.02 + i * .026, -.596, .17)), 0)) for i in range(11)]
    call = unseen(shapes.ball("call", .020, lamp("call", ORANGE, 4), base + Vector((.29, -.60, .24)), 3))
    shapes.tubes("tripod", [[base + Vector((.42 * math.cos(a), .42 * math.sin(a), .0)), base + Vector((0, 0, .95))] for a in (.4, 2.5, 4.6)], .018, m["metal"], 10)
    home = Vector((3.6, 60, 15.6))
    dish_at = base + Vector((0, 0, 1.02))
    look = (home - dish_at).normalized()
    station.dish(m, dish_at, look, .42)
    shapes.tubes("cable", [shapes.curve(base + Vector((0, 0, .9)), base + Vector((.2, -.1, .3)), base + Vector((.3, -.1, .02)), base + Vector((.12, -.30, .20)), 40)], .010, m["dark"], 8)
    unseen(shapes.ball("tip", .018, m["lamp"], dish_at + look * .44, 3))
    rings = [Ripple(dish_at + look * (.7 + .5 * k), look, .26 + .16 * k, CYAN, 1, .03, 1.6) for k in range(4)]
    globe, clouds = earth.globe(6.6, sun, thick=.03, night=6, haze=1.2)
    globe.location = home
    earth.facing(globe, 70, 12, -home, (.35, 0, 1))
    rest = globe.rotation_quaternion.copy()
    axis = rest @ Vector((0, 0, 1))
    leaver = station.ship(1.7)
    a, b, c, d = Vector((-27, 42, 6.5)), Vector((-12, 40, 7.0)), Vector((2, 46, 11)), Vector((44, 100, 34))
    path = [Vector(p) for p in shapes.curve(a, b, c, d, 240)]
    thread(path, .055, .06, .86, CYAN, .0, 6, "wake")
    three(Vector((0, 47, 14)), 12, .5)
    prints = [(spot[0] - 2.4 + k * .34, spot[1] - 1.5 + .36 * k + (.12 if k % 2 else -.12)) for k in range(6)]
    for x, y in prints:
        mark = shapes.slab("print", .13, .30, .012, .06, materials.principled("print", Base_Color=rgb("#4A4845"), Roughness=1), (x, y, .012), .003)
        mark.rotation_euler = (0, 0, math.radians(-44))
    sky.stars(1500, (2600, 1500), size=1.3)
    from mathutils import Quaternion

    def at(t):
        u = t % 1
        station.tell(u)
        globe.rotation_quaternion = Quaternion(axis, math.radians(16) * t) @ rest
        who["head"].rotation_euler = (math.radians(-13 + 2 * wave(t)), 0, math.radians(5 * wave(t, 1, .3)))
        holder.location.z = .02 + .004 * wave(t, 2)
        for i, bar in enumerate(bars):
            bar.scale.z = .02 + .12 * abs(wave(t, 5, i * .11) * wave(t, 3, i * .23))
        glow(call, 4 if (u * 12) % 2 < 1 else .5)
        for k, r in enumerate(rings):
            r.at((u * 3) % 1, k * .16, .5)
        go = (u - .06) / .86
        leaver.hide_render = not 0 <= go <= 1
        f = min(max(go, 0), 1) * (len(path) - 1)
        j = min(int(f), len(path) - 2)
        leaver.location = path[j].lerp(path[j + 1], f - j)
        leaver.rotation_mode, leaver.rotation_quaternion = "QUATERNION", (path[j + 1] - path[j]).to_track_quat("-Y", "Z")
    return at


@film((360, 360), samples=96)
def drifter(cut):
    """One small figure with nothing behind it, for the contribution galaxy."""
    s = sky.space()
    s.render.film_transparent, s.render.image_settings.color_mode = True, "RGBA"
    lighting.camera(-20, 4, 6, (0, 0, 1.02), 78)
    person(astronaut.FLOATING, turn=(-14, 18, -22))
    three((0, 0, 1), 3, 1.0)

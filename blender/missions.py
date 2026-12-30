"""One short film for each project. What moves is what the project does."""
import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

import astronaut
import earth
import lighting
import materials
import shapes
import sky
import station
import worlds
from materials import rgb
from stage import BLUE, CYAN, ORANGE, WHITE, Ripple, city, cone, ease, empty, film, glass, glow, gold, lamp, moon, ring, spare, tablet, thread, three, unseen, unshadowed, wave

TEXTURES = Path(__file__).parent / "textures"
HALF = (840, 480)
LONG = (1200, 560)


def place(globe, lon, lat, high=1.0):
    """Where a town is, in the scene."""
    a, b = math.radians(lon), math.radians(lat)
    return globe.matrix_world @ (Vector((math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b))) * high)


def over(globe, a, b, lift, steps=70):
    """The great circle between two towns, raised in the middle."""
    middle = globe.matrix_world.translation
    p, q = (place(globe, *v, 1.0008) - middle for v in (a, b))
    size, turn = p.length, p.angle(q)
    out = []
    for i in range(steps + 1):
        t = i / steps
        way = (p * math.sin((1 - t) * turn) + q * math.sin(t * turn)) / math.sin(turn)
        out.append(middle + way.normalized() * size * (1 + lift * 4 * t * (1 - t)))
    return out


# ---- Vantage ---------------------------------------------------------------------------------------

def medal():
    """Struck gold with a ringed planet on it."""
    metal, deep = gold(), gold("deep gold", "#B97A22", .34)
    holder = empty("medal")
    face = (0, -1, 0)
    parts = [shapes.turned("rim", [(-.07, .02), (-.07, .60), (-.05, .64), (.05, .64), (.07, .60), (.07, .55), (.045, .53)], metal, (0, 0, 0), face, 160), shapes.turned("field", [(.045, .53), (.040, .02)], deep, (0, 0, 0), face, 160),
             shapes.turned("back", [(-.045, .53), (-.05, .02)], deep, (0, 0, 0), face, 100)]
    for k in range(48):
        a = math.tau * k / 48
        parts.append(shapes.ball("bead", .014, metal, (.575 * math.cos(a), -.068, .575 * math.sin(a)), 3))
    planet = shapes.ball("planet", .20, metal, (0, -.045, 0), 5)
    planet.scale = (1, .38, 1)
    q = np.linspace(math.radians(148), math.radians(392), 90)
    orbit = np.stack([.40 * np.cos(q), np.full(90, -.085), .115 * np.sin(q)], 1)
    c, s = math.cos(math.radians(20)), math.sin(math.radians(20))
    orbit = np.stack([orbit[:, 0] * c - orbit[:, 2] * s, orbit[:, 1], orbit[:, 0] * s + orbit[:, 2] * c], 1)
    parts += [planet, shapes.tubes("ring", [orbit], .026, metal, 12)]
    whole = station.join(parts, "gold medal")
    whole.parent = holder
    return holder


@film((1200, 680), 8, 12, 48)
def vantage(cut):
    """Three glass planets are three funds. What they hold goes round them. All three hold the same bank, and the threads find it."""
    s = sky.space()
    lighting.camera(-10, 20, 12.2, (-1.75, 0, .50), 46)
    eye = s.camera
    three((0, 0, .4), 5.2, .9)
    prize = medal()
    prize.location, prize.scale = (0, -.2, 1.95), (1.35,) * 3
    lighting.softbox("medal light", (-1.4, -3.4, 2.6), prize.location, (.8, 2.4), 260, "#FFE4B8")
    lighting.softbox("medal edge", (2.6, -1.6, 3.2), prize.location, (.3, 2.6), 220, "#FFD9A0")
    lighting.softbox("medal front", (.2, -5.5, 1.0), prize.location, (3, .9), 160, "#FFF0D8")
    dice, bodies, hearts = random.Random(8), [], []
    tints = ("#A9D4FF", "#B9F3FF", "#C9CCFF")
    metals = [materials.principled(f"holding {i}", Base_Color=rgb(c), Metallic=.9, Roughness=.22) for i, c in enumerate(("#C9CED8", "#6F9BE0", "#E8EAF0", "#3E5C94"))]
    shared = materials.principled("the same bank", Base_Color=rgb("#D9400F"), Roughness=.3, Emission_Color=rgb("#FF5A1E"), Emission_Strength=.8)
    bank = Vector((.08, -2.35, -.62))
    core = shapes.ball("bank", .22, shared, bank, 5)
    ring(.36, .010, lamp("bank ring", ORANGE, 2.6), bank, (.15, -.35, 1))
    hit = Ripple(bank, (.1, -.45, 1), 1.0, ORANGE, 3, .016, 3)
    funds = (((-2.05, -.35, .10), .66), ((2.0, -.25, .16), .60), ((.30, 2.25, -.05), .64))
    for k, (at, r) in enumerate(funds):
        at = Vector(at)
        ball = shapes.ball("fund", r, glass(f"fund glass {k}", tints[k], .015, 1.38), at, 6)
        heart = worlds.gas_giant(f"heart {k}", (("#0E3A8C", "#58A8FF", "#1C62D8", "#CFE9FF"), ("#0B5A6E", "#7DF0FF", "#1596B8", "#E8FDFF"), ("#3B2C8A", "#A79BFF", "#6352D0", "#ECE8FF"))[k], r * .52, at)
        materials.lit(heart.data.materials[0], .55)
        hearts.append(heart)
        for b in (-40, 0, 40):
            z = math.sin(math.radians(b))
            unseen(ring(r * 1.004 * math.cos(math.radians(b)), .0035, lamp("latitude", "#CFE4FF", .9), at + Vector((0, 0, r * z))))
        for j, far in enumerate((r * 1.55, r * 2.02)):
            tilt = Vector((dice.uniform(-.28, .28), dice.uniform(-.28, .28), 1)).normalized()
            unseen(ring(far, .0045, lamp("orbit", "#8FB6E8", .55), at, tilt))
            turn = tilt.to_track_quat("Z", "Y")
            many = 5 + j
            for i in range(many):
                same = j == 0 and i == 0
                bodies.append((shapes.ball("holding", .085 if same else dice.uniform(.040, .082), shared if same else metals[(i + k) % 4], at, 4), at, turn, far, i / many + .13 * k, 1 if j == 0 else -1))
        start = at + (bank - at).normalized() * r * 1.02
        thread(shapes.curve(start, start + Vector((0, -.5, .55)), bank + Vector((0, .3, .8)), bank + (start - bank).normalized() * .23, 90), .011, .16 + k * .07, .26, ORANGE, .16, 5, f"look through {k}")

    bars, high = [], [abs(math.sin(i * .41)) * .5 + .18 * math.sin(i * .19 + 1) + .32 + i * .010 for i in range(46)]
    light, pale = lamp("chart", "#1E8FC8", .42), lamp("chart line", CYAN, .9)
    crest = []
    for i, h in enumerate(high):  # a chart standing in space, curved round everything
        a = math.radians(150 - i * 2.9)
        x, y = 4.5 * math.cos(a), 4.0 * math.sin(a) + .5
        bar = unseen(shapes.box("bar", (.085, .03, 1), light, (x, y, 0), 0))
        bar.rotation_euler = (0, 0, a + math.pi / 2)
        bars.append((bar, h, i))
        crest.append((x * 1.01, y * 1.01, -1.0 + h * 1.15 + .20 + .1 * math.sin(i * .8)))
    unseen(shapes.tubes("crest", [crest], .011, pale, 8))
    unseen(shapes.tubes("foot", [[(4.5 * math.cos(q), 4.0 * math.sin(q) + .5, -1.02) for q in np.linspace(math.radians(152), math.radians(18), 90)]], .007, pale, 6))
    sky.stars(700, (1900, 1150), size=1.25)

    def at(t):
        lighting.orbit(eye, -10 + 5 * wave(t), 20 + 1.6 * wave(t, 1, .25), 12.2, (-1.75, 0, .50))
        station.tell(t)
        prize.rotation_euler = (math.radians(4) * wave(t, 1, .2), 0, math.radians(26) * wave(t, 1, .1))
        prize.location.z = 1.95 + .05 * wave(t, 1, .4)
        for heart in hearts:
            heart.rotation_euler.z = math.tau * t
        for body, middle, turn, far, phase, way in bodies:
            a = math.tau * (way * t + phase)
            body.location = middle + turn @ Vector((far * math.cos(a), far * math.sin(a), 0))
        for bar, h, i in bars:
            now = h * 1.15 * (1 + .10 * wave(t, 1, i * .07))
            bar.scale.z, bar.location.z = now, -1.0 + now / 2
        hot = ease(.40, .50, t) - ease(.80, .96, t)
        glow(core, .8 + .9 * hot)
        core.scale = (1 + .18 * hot,) * 3
        hit.at(t, .44, .30)
    return at


# ---- LEVee -----------------------------------------------------------------------------------------

@film(HALF, 7, 10, 36)
def levee(cut):
    """A storm, the three rules on its way to the coast, and the money that gets there first."""
    from storm import hurricane
    s = sky.space()
    eye = lighting.camera(0, 0, .01, (0, 0, 0), 40)
    sun = Vector((-.90, -.06, .42)).normalized()
    globe, _ = earth.globe(10, sun, thick=.022, night=5, haze=.6)
    globe.location = (1.2, 14.6, -7.6)
    earth.facing(globe, -87, 25.4, (-.5, -7.3, 6.8), (.12, .6, 1))
    earth.sunlight(sun, 4.4)
    bpy.context.view_layer.update()
    middle = Vector(globe.location)
    s.cycles.volume_bounces, s.cycles.sample_clamp_indirect = 3, 1  # a stray bright sample in the cloud turns into a red blob
    storm = hurricane(True, .20, .74)
    at0 = place(globe, -87.4, 22.4, 1.002)
    out = (at0 - middle).normalized()
    lay = out.to_track_quat("Z", "Y")
    storm.location, storm.scale, storm.rotation_mode = at0, (2.1,) * 3, "QUATERNION"
    way = [(-87.0, 23.6), (-86.0, 25.4), (-85.1, 27.2), (-84.3, 28.7), (-83.7, 30.2)]
    path = [place(globe, *a, 1.012) for a in way]
    line = shapes.curve(path[0], path[1], path[3], path[4], 80)
    thread(line, .014, .14, .40, WHITE, .35, 3.2, "forecast")
    marks = []
    for k, f in enumerate((.26, .55, .86)):
        p = Vector(line[int(f * 79)])
        up = (p - middle).normalized()
        light = lamp(f"rule {k}", CYAN, 1)
        marks.append((unseen(ring(.21, .014, light, p, up)), .14 + .40 * f))
    towns = [(-84.3, 30.45), (-82.5, 29.7), (-81.7, 30.4), (-84.4, 33.7)]
    hits = []
    for k, town in enumerate(towns):
        thread(over(globe, way[-1], town, .035 + .01 * k), .018, .58 + .03 * k, .12, ORANGE, .0, 6, f"relief {k}")
        hits.append(Ripple(place(globe, *town, 1.004), place(globe, *town) - middle, .42, ORANGE, 2, .05, 4))
    bird = unshadowed(station.satellite(.74))
    seat = Vector((-2.15, 8.0, 1.12))
    three(seat, 2.6, 2.2, only=bird)
    cone(seat + Vector((.12, .1, -.45)), at0, 1.15, CYAN, .30)
    sky.stars(420, (2000, 1200), size=1.3)
    spin = globe.rotation_quaternion.copy()

    def at(t):
        station.tell(t)
        storm.rotation_quaternion = lay @ Euler((0, 0, math.tau / 3 * t)).to_quaternion()
        bird.location = seat + Vector((.05 * wave(t), 0, .05 * wave(t, 1, .3)))
        bird.rotation_euler = (math.radians(18 + 2 * wave(t, 1, .1)), math.radians(-24), math.radians(28 + 3 * wave(t)))
        for mark, when in marks:
            on = ease(when, when + .03, t) - ease(.90, .99, t)
            glow(mark, .7 + 4.4 * on)
            mark.scale = (1 + .20 * on,) * 3
        for k, hit in enumerate(hits):
            hit.at(t, .69 + .03 * k, .16)
    return at


# ---- Treadle ---------------------------------------------------------------------------------------

@film(HALF, 6, 10, 32)
def treadle(cut):
    """Villages with a phone each. A voice goes up, the order comes back, and the next group hears it too."""
    s = sky.space()
    lighting.camera(0, 0, .01, (0, 0, 0), 38)
    sun = Vector((-.95, .25, .10)).normalized()
    size, far = 400.0, 452.0
    down = math.radians(-54)
    globe, _ = earth.globe(size, sun, True, thick=.012, night=9, haze=.9, dawn=.4)
    globe.location = Vector((0, math.cos(down), math.sin(down))) * far
    toward = -Vector(globe.location).normalized()
    ahead = (Vector((0, 1, 0)) - toward * toward.y).normalized()
    turn = math.radians(9.2)
    earth.facing(globe, 78.4, 11.6, toward * math.cos(turn) + ahead * math.sin(turn), ahead)
    earth.sunlight(sun, 1.2)
    bpy.context.view_layer.update()
    middle = Vector(globe.location)
    homes = [(78.15, 11.66), (76.2, 13.2), (79.9, 13.6), (78.6, 9.4), (76.4, 9.9), (81.2, 15.8), (75.2, 15.9)]
    links = [(0, 1), (0, 2), (0, 3), (3, 4), (2, 5), (1, 6), (4, 1)]
    spots = [place(globe, *h, 1.001) for h in homes]
    hits = [Ripple(p, p - middle, 7.5, CYAN if i else ORANGE, 2, .035, 3.5) for i, p in enumerate(spots)]
    dots = [shapes.ball("group", 1.15, lamp(f"group {i}", ORANGE if i == 0 else CYAN, 3), p, 3) for i, p in enumerate(spots)]
    when = [.02, .22, .20, .24, .44, .42, .44]
    for (a, b), start in zip(links, (.08, .06, .10, .30, .28, .30, .50)):
        thread(over(globe, homes[a], homes[b], .010), .20, start, .14, CYAN, .22, 5, f"link {a}{b}")
    seat = spots[0] + (spots[0] - middle).normalized() * 23
    towards = (Vector((0, 0, 0)) - seat).normalized()
    side = towards.cross(ahead).normalized() * -1
    lift = side.cross(towards) * -1
    bars = []
    for i in range(19):  # a voice, standing over the first village
        bar = unseen(shapes.box("voice", (.62, .62, 1), lamp("voice", WHITE, 2.6), seat, .2, 3))
        bars.append((bar, i))
    frame = Matrix((side, -towards, lift)).transposed().to_quaternion()
    cone(seat - (seat - spots[0]).normalized() * 2, spots[0], 3.6, ORANGE, .5)
    birds = [station.satellite(v) for v in (2.6, 2.0)]
    perches = [Vector((-21, 60, 6.5)), Vector((25, 74, 11))]
    for bird, perch in zip(birds, perches):
        three(perch, 9, 1.4, only=bird)
    cone(perches[0], spots[1], 5, CYAN, .20, "cone a")
    cone(perches[1], spots[2], 5, CYAN, .20, "cone b")
    sky.stars(260, (2100, 1200), size=1.2)

    def at(t):
        station.tell(t)
        for bar, i in bars:
            shape = math.exp(-((i - 9) / 5.2) ** 2)
            tall = .7 + 8.6 * shape * abs(wave(t, 3, i * .083) * wave(t, 2, i * .21))
            bar.location, bar.rotation_mode, bar.rotation_quaternion = seat + side * (i - 9) * 1.25, "QUATERNION", frame
            bar.scale = (1, 1, tall)
        for i, hit in enumerate(hits):
            hit.at(t, when[i], .22)
            glow(dots[i], 2.6 + 4 * (ease(when[i], when[i] + .03, t) - ease(when[i] + .08, when[i] + .3, t)))
        for i, bird in enumerate(birds):
            bird.location = perches[i] + Vector((.4 * wave(t, 1, i * .3), 0, .3 * wave(t, 1, .2 + i * .3)))
            bird.rotation_euler = (.35, (.5, -.45)[i], .3 + .06 * wave(t, 1, i * .5))
    return at


# ---- Finotch ---------------------------------------------------------------------------------------

@film(LONG, 10, 10, 40)
def finotch(cut):
    """A MacBook adrift by a window of the station. The notch opens, the lid closes, and it all starts again."""
    s = sky.space()
    lighting.camera(-13, 12, 12.6, (-1.95, 0, .86), 52)
    eye = s.camera
    laptop = empty("laptop")
    metal = materials.brushed("aluminium", "#B9BCC4", .30, (120, 120, 120), .05, .2)
    key = materials.matte("key", "#101216", .5)
    shapes.slab("base", 3.2, 2.1, .10, .16, metal, (0, -.72, .07), .03).parent = laptop
    shapes.slab("well", 2.66, .92, .02, .05, materials.matte("well", "#08090C", .6), (0, -.36, .1185), .004).parent = laptop
    for row in range(5):
        for k in range(13):
            shapes.slab("key", .172, .146, .022, .024, key, (-1.215 + k * .2025, -.02 - row * .175, .132), .006, 5).parent = laptop
    shapes.slab("trackpad", 1.12, .66, .012, .05, materials.brushed("trackpad", "#A5A8B0", .36, (90, 90, 90), .03, .1), (0, -1.33, .118), .004).parent = laptop
    hinge = empty("hinge", (0, .32, .13), laptop)
    lid = shapes.slab("lid", 3.2, 2.06, .06, .14, metal)
    lid.parent, lid.location = hinge, (0, 1.03, -.02)
    bezel = shapes.slab("bezel", 3.12, 1.98, .012, .10, materials.principled("bezel", Base_Color=rgb("#050608"), Roughness=.16), bevel=.004)
    bezel.parent, bezel.location = hinge, (0, 1.03, .012)
    m, n, end = materials.blank("display")
    slide = n("ShaderNodeMapping", named={"Vector": n("ShaderNodeTexCoord", out=2), "Scale": (.1, .1, 1)})
    slide.node.name = "slide"
    tex = n("ShaderNodeTexImage", slide)
    tex.node.image = bpy.data.images.load(str(TEXTURES / "finotch.png"), check_existing=True)
    power = n("ShaderNodeValue")
    power.node.name = "power"
    n.plug(end.inputs[0], n("ShaderNodeAddShader", n("ShaderNodeEmission", tex, power), n("ShaderNodeBsdfGlossy", named={"Color": (.05, .05, .05, 1), "Roughness": .08})))
    w, h = 1.50, 1.50 * 392 / 620
    face = shapes.mesh("display", [(-w, 1.03 - h, .026), (w, 1.03 - h, .026), (w, 1.03 + h, .026), (-w, 1.03 + h, .026)], [(0, 1, 2, 3)], m, [(0, 0), (1, 0), (1, 1), (0, 1)], smooth=False)
    face.parent = hinge

    # the station round it: a round window with the morning in it, a rail and two soft lamps
    dark, white = materials.principled("wall", Base_Color=rgb("#1A2029"), Metallic=.4, Roughness=.5), station.hull("inner hull", "#8E949E", 1.4, .35)
    sun = Vector((.2, .9, -.12))
    window = Vector((-2.7, 6.2, 1.9))
    shapes.turned("wall", [(0, 2.25), (0, 18)], white, window, (0, -1, 0), 160, open=True)
    shapes.turned("frame", [(-.5, 2.10), (.10, 2.10), (.22, 2.20), (.22, 2.44), (.10, 2.52), (0, 2.52)], dark, window, (0, -1, 0), 160, open=True)
    unseen(ring(2.32, .022, lamp("frame light", CYAN, 2.2), window + Vector((0, -.24, 0)), (0, -1, 0)))
    for k in range(16):
        a = math.tau * k / 16
        shapes.turned("bolt", [(0, .055), (.05, .05), (.06, .01)], materials.brushed("bolt", "#9AA0AA", .3), window + Vector((2.36 * math.cos(a), -.22, 2.36 * math.sin(a))), (0, -1, 0), 24)
    world, _ = earth.globe(60, sun, thick=.02, night=6, haze=1.2)
    world.location = window + Vector((-4, 66, -67))
    earth.facing(world, 78, 14, Vector((0, -1, .9)), (0, .7, 1))
    for z in (-1.9, 5.6):
        shapes.tubes("rail", [[(-9, 5.4, z), (9, 5.4, z)]], .07, materials.principled("rail", Base_Color=rgb("#D9521F"), Roughness=.4), 16)
    three((0, -.4, .9), 4.4, 1.5)
    lighting.softbox("lamp", (1.5, 1.5, 4.4), (0, 0, .4), (3, .4), 260, "#EAF3FF")
    lighting.softbox("wall wash", (3.8, 3.2, 4.5), (2.5, 6, 1), (4, 1), 700, "#6FA8FF", seen=False)
    lighting.softbox("window wash", (-5.5, 2.6, 5.0), (-3, 6.2, 1.8), (3, .6), 520, "#BFD6FF", seen=False)
    note = shapes.box("pen", (.05, .72, .05), materials.principled("pen", Base_Color=rgb(ORANGE), Roughness=.3), (1.95, -.9, 1.65), .02, 4)
    drop = shapes.ball("drop", .10, glass("water", "#DDF1FF", 0, 1.33), (-1.95, -1.3, 1.55), 5)
    sky.stars(300, (1800, 900), size=1.2)

    def at(t):
        frame = round(t * 100) % 100
        where = m.node_tree.nodes["slide"].inputs["Location"]
        where.default_value = (frame % 10 / 10, 1 - (frame // 10 + 1) / 10, 0)
        shut = ease(.58, .69, t) - ease(.73, .86, t)
        hinge.rotation_euler = (math.radians(78 + 100 * shut), 0, 0)
        m.node_tree.nodes["power"].outputs[0].default_value = 1.15 * (1 - ease(.62, .68, t) + ease(.76, .82, t))
        laptop.location = (0, 0, .06 * wave(t))
        laptop.rotation_euler = (math.radians(8 + 1.6 * wave(t, 1, .2)), math.radians(-5 + 1.6 * wave(t, 1, .45)), math.radians(4 + 2.2 * wave(t)))
        lighting.orbit(eye, -13 + 2.2 * wave(t, 1, .3), 12 + .8 * wave(t), 12.6, (-1.95, 0, .86))
        note.rotation_euler, note.location.z = (.5 + math.tau * t, .4, .9), 1.65 + .05 * wave(t, 1, .3)
        drop.scale = (1 + .06 * wave(t, 2), 1 - .06 * wave(t, 2), 1 + .05 * wave(t, 2, .3))
        drop.location.z = 1.55 + .05 * wave(t, 1, .6)
    return at


# ---- Dropwise --------------------------------------------------------------------------------------

@film(LONG, 8, 10, 40)
def dropwise(cut):
    """Requests fall into a drop of water. Some come straight back from cache. The others leave for the small model or the large one."""
    s = sky.space()
    lighting.camera(0, 7, 14.0, (-.45, 0, 0), 50)
    key = three((1.0, 0, 0), 5, 1.0)[0]
    water = materials.principled("water", Base_Color=rgb("#CFEAFF"), Transmission_Weight=1.0, Roughness=0.0, IOR=1.333, Coat_Weight=.2)
    big = shapes.ball("drop", 1.18, water, (.55, 0, 0), 6)
    spare(key, big)
    data = big.data
    rest = np.empty(len(data.vertices) * 3)
    data.vertices.foreach_get("co", rest)
    rest = rest.reshape(-1, 3)
    unit = rest / np.linalg.norm(rest, axis=1)[:, None]
    x, y, z = unit.T
    modes = [(.050, 1, .0, 1.5 * z * z - .5), (.035, 2, .3, x * x - y * y), (.030, 2, .1, x * z * 2), (.018, 3, .5, (5 * z ** 3 - 3 * z) / 2), (.014, 4, .2, x * (5 * z * z - 1))]
    world, _ = earth.globe(34, (-.5, -.2, .85), thick=.02, haze=1.1)
    world.location = (9, 52, -36)
    earth.facing(world, 88, 2, -Vector(world.location), (.1, .3, 1))
    earth.sunlight((-.5, -.2, .85), 3.2)
    small = Vector((3.9, -.1, 1.12))
    large = Vector((4.0, .1, -1.05))
    for at0, r, tint in ((small, .34, "#A9D4FF"), (large, .62, "#7FA8FF")):
        shapes.ball("model", r, glass(f"model {r}", tint, .02, 1.38), at0, 6)
        shapes.ball("model heart", r * .42, lamp(f"model heart {r}", tint, 2.2), at0, 5)
        unseen(ring(r * 1.45, .010, lamp("model ring", CYAN, 1.6), at0, (.2, -.45, 1)))
    dice, beads = random.Random(4), []
    kinds = [("cache", 9)] + [("small", 14)] + [("large", 17)]
    shine = {"cache": lamp("bead cache", CYAN, 4.5), "small": lamp("bead small", WHITE, 2.4), "large": lamp("bead large", "#7FB0FF", 2.8)}
    middle, k = Vector((.55, 0, 0)), 0
    order = [kind for kind, many in kinds for _ in range(many)]
    dice.shuffle(order)
    for k, kind in enumerate(order):
        y0, z0 = dice.uniform(-.3, .3), dice.uniform(-.16, .16)
        come = shapes.curve((-6.4, 1.6, -1.35 + z0), (-4.0, .8, -1.2 + z0), (-1.9, y0, -.42 + z0), middle + Vector((-.55, y0 * .4, z0 * .5)), 40)
        if kind == "cache":
            go = shapes.curve(middle + Vector((-.55, y0 * .4, z0 * .5)), middle + Vector((.9, y0 * .5, .55)), (-1.4, y0, 1.75), (-6.4, 1.2, 1.55 + z0), 60)
        else:
            goal = small if kind == "small" else large
            go = shapes.curve(middle + Vector((-.55, y0 * .4, z0 * .5)), middle + Vector((.9, y0 * .5, 0)), goal + Vector((-1.7, y0, -.25 if kind == "small" else .35)), goal, 60)
        beads.append((shapes.ball("request", dice.uniform(.034, .052), shine[kind], (0, 0, 0), 3), np.vstack([come, go[1:]]), k / len(order), kind))
    drops = [(shapes.ball("droplet", r, water, p, 5), Vector(p), f) for r, p, f in ((.20, (-.95, -.8, 1.12), .1), (.12, (2.1, -1.0, -1.25), .4), (.085, (1.7, -.9, 1.45), .7), (.15, (-1.25, -.4, -1.5), .55))]
    sky.stars(520, (1900, 950), size=1.2)

    def at(t):
        r = 1.18 * (1 + sum(a * math.sin(math.tau * (turns * t + phase)) * shape for a, turns, phase, shape in modes))
        data.vertices.foreach_set("co", (unit * r[:, None]).ravel())
        data.update()
        for bead, path, phase, kind in beads:
            u = (t + phase) % 1
            i = u * (len(path) - 1)
            j = min(int(i), len(path) - 2)
            bead.location = path[j] + (path[j + 1] - path[j]) * (i - j)
            bead.scale = (min(1, u * 12, (1 - u) * 12),) * 3
        for thing, p, f in drops:
            thing.location = p + Vector((.05 * wave(t, 1, f), 0, .08 * wave(t, 1, f + .25)))
            thing.scale = (1 + .05 * wave(t, 3, f), 1, 1 - .05 * wave(t, 3, f))
    return at


# ---- Sakshyam --------------------------------------------------------------------------------------

@film(HALF, 7, 10, 32)
def sakshyam(cut):
    """A city by night, watched area by area and never person by person. Evidence joins up, and a person signs it off."""
    s = sky.space()
    lighting.camera(-24, 31, 15.5, (.1, .1, 1.35), 44)
    city(34, 28, 12, .36, 1.35)
    shapes.box("ground", (60, 60, .1), materials.principled("streets", Base_Color=rgb("#0A0E16"), Roughness=.45), (0, 0, -.05), 0)
    lighting.softbox("moonlight", (-9, -5, 12), (0, 0, 0), (6, 6), 2600, "#6F9CFF", seen=False)
    lighting.softbox("dusk", (10, 12, 5), (0, 0, 0), (12, 2), 700, "#FF9A66", seen=False)
    areas = [(-2.05, .20), (.05, .20), (2.20, .20), (-2.05, -1.62), (.05, -1.62), (2.20, -1.62), (-2.05, 2.0), (.05, 2.0), (2.20, 2.0)]
    pick, frames = 4, []
    for i, (x, y) in enumerate(areas):
        w, d = .98, .84
        c = .20
        corner = [(x + sx * (w - c) + c * math.cos(q), y + sy * (d - c) + c * math.sin(q), .82) for sx, sy, q0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for q in np.radians(np.linspace(q0, q0 + 90, 8))]
        frames.append(unseen(shapes.tubes("area", [corner + corner[:1]], .016, lamp(f"area {i}", ORANGE if i == pick else CYAN, 1), 8)))
    x, y = areas[pick]
    centre = Vector((x, y, 2.0))
    seal = unseen(ring(.30, .030, lamp("seal", WHITE, 0), centre, (-.3, -.8, .55)))
    tick = unseen(shapes.tubes("tick", [[(-.13, 0, 0), (-.03, -.10, 0), (.15, .12, 0)]], .030, lamp("tick", WHITE, 0), 8))
    tick.location, tick.rotation_euler = centre, seal.rotation_euler
    proofs = [((-2.6, 1.0, 1.55), .30), ((2.3, .5, 1.9), .34), ((-1.3, -2.5, 1.2), .38), ((1.9, -2.3, 1.35), .42)]
    pins = []
    for i, (p, when) in enumerate(proofs):
        thread(shapes.arc(p, centre, .35, 40), .014, when, .10, CYAN, .0, 6, f"proof {i}")
        pins.append((unseen(shapes.ball("proof", .075, lamp(f"pin {i}", CYAN, 0), p, 3)), when))
        unseen(shapes.tubes("stem", [[(p[0], p[1], .05), p]], .005, lamp("stem", CYAN, .5), 5))
    bird = station.satellite(1.15)
    perch = Vector((-2.7, 1.2, 3.75))
    three(perch, 3, 1.4, only=bird)
    beam = cone(perch + Vector((0, 0, -.5)), (0, 0, 0), 1.6, CYAN, .55)
    sky.stars(200, (2000, 1200), size=1.2)

    def at(t):
        station.tell(.5)
        for m in bpy.data.materials:
            if m.name.startswith(("proof", "thread")) and "now" in m.node_tree.nodes:
                m.node_tree.nodes["now"].outputs[0].default_value = t
        aim = Vector((2.6 * wave(t), 1.5 * wave(t, 2, .1), 0))
        beam.rotation_euler = (aim - beam.location).to_track_quat("Z", "Y").to_euler()
        bird.location = perch + Vector((0, 0, .05 * wave(t)))
        bird.rotation_euler = (.42, .10 + .05 * wave(t), .5)
        alarm, signed = ease(.24, .30, t) - ease(.90, .99, t), ease(.62, .68, t) - ease(.90, .99, t)
        for i, area in enumerate(frames):
            near = math.exp(-((areas[i][0] - aim.x) ** 2 + (areas[i][1] - aim.y) ** 2) / 1.6)
            glow(area, .45 + 1.8 * near if i != pick else .45 + 4.0 * alarm)
        for pin, when in pins:
            glow(pin, 5 * (ease(when - .04, when, t) - ease(.90, .99, t)))
        glow(seal, 5 * signed)
        glow(tick, 5 * signed)
        seal.scale = (1.5 - .5 * signed,) * 3
    return at


# ---- Kavrix ----------------------------------------------------------------------------------------

@film(HALF, 6, 10, 32)
def kavrix(cut):
    """A drone over a square. Where people stand too close together the ground and the people light up."""
    from props import crowd, drone
    s = sky.space()
    lighting.camera(-16, 21, 8.2, (.10, .1, .86), 58)
    m, n, end = materials.blank("square")
    where = n("ShaderNodeTexCoord", out=3)
    away = n("ShaderNodeVectorMath", n("ShaderNodeVectorMath", where, (.12, -.05, 0), operation="SUBTRACT"), operation="LENGTH", out=1)
    ripple = n("ShaderNodeTexNoise", named={"Vector": where, "Scale": 3.0, "Detail": 3.0})
    heat = n.ramp(n.math("ADD", away, n.math("MULTIPLY_ADD", ripple, .5, -.25)), (0, rgb("#FF713D")), (.42, rgb("#C23A12")), (.75, rgb("#2B1A3A")), (1.0, rgb("#0B1220")))
    tiles = n("ShaderNodeTexBrick", named={"Vector": where, "Color1": rgb("#1A212D"), "Color2": rgb("#151B26"), "Mortar": rgb("#2C3748"), "Scale": 5.0, "Mortar Size": .012, "Brick Width": .5, "Row Height": .5}, offset=0.0)
    alarm = n("ShaderNodeValue")
    alarm.node.name = "alarm"
    fade = n("ShaderNodeMapRange", named={"Value": away, "From Min": .1, "From Max": .95, "To Min": 1.0, "To Max": 0.0}, interpolation_type="SMOOTHSTEP")
    materials.finish(m, n, end, None, Base_Color=tiles, Roughness=.42, Emission_Color=heat, Emission_Strength=n.math("MULTIPLY", n.math("MULTIPLY", fade, alarm), 1.1))
    shapes.box("square", (30, 30, .1), m, (0, 0, -.05), 0)
    person = [(0, .026), (.004, .030), (.07, .021), (.105, .019), (.112, .010), (.118, .013), (.133, .021), (.150, .0205), (.163, .012), (.168, .002)]
    calm = shapes.turned("person", person, materials.principled("person", Base_Color=rgb("#A9B6C9"), Roughness=.5), (0, 0, -9), sides=16)
    hot = materials.principled("in danger", Base_Color=rgb("#D9400F"), Roughness=.5, Emission_Color=rgb("#FF5A1E"), Emission_Strength=.5)
    warm = shapes.turned("person in danger", person, hot, (0, 0, -9), sides=16)
    people = crowd(620)
    limit = sorted((near for _, near in people), reverse=True)[110]
    dice = random.Random(2)
    walkers = [(thing, Vector(thing.location), dice.random()) for thing in shapes.copies("person", calm, [(x * 1.15, y * 1.15, 0) for (x, y), near in people if near <= limit], [1.3] * 999)]
    shapes.copies("danger", warm, [(x * 1.15, y * 1.15, 0) for (x, y), near in people if near > limit], [1.3] * 999)
    metal, graphite = materials.brushed("drone body", "#D4D8DF", .28, (60, 60, 60)), materials.brushed("drone dark", "#2B313B", .34, (90, 90, 10))
    seat = Vector((-.62, -.70, 1.86))
    craft = drone(metal, graphite, lamp("lens", CYAN, 6), seat)
    craft.scale = (1.35,) * 3
    three(seat, 2.4, 2.6)
    lighting.softbox("street", (3, 3.5, 4), (0, 0, 0), (3, 3), 260, "#7FAEFF", seen=False)
    blades = [o for o in s.objects if o.name.startswith("blade")]
    start = [b.rotation_euler.z for b in blades]
    lens = seat + Vector((0, -.25, -.18))
    corners = [Vector((.14 + x * .98, -.06 + y * .86, .015)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    line = lamp("view", CYAN, 1.4)
    unseen(shapes.tubes("view", [[lens, c] for c in corners] + [corners + corners[:1]], .0045, line, 6))
    sheet, sn, send = materials.blank("sheet of light")
    split = sn("ShaderNodeSeparateXYZ", sn("ShaderNodeTexCoord", out=2))
    sn.plug(send.inputs[0], sn("ShaderNodeAddShader", sn("ShaderNodeBsdfTransparent"), sn("ShaderNodeEmission", rgb(CYAN), sn.math("MULTIPLY_ADD", sn.math("POWER", split.node.outputs[1], 2.0), .40, .03))))
    scan = unseen(shapes.mesh("scan", [(0, 0, 0)] * 3, [(0, 1, 2)], sheet, [(.5, 0), (0, 1), (1, 1)], smooth=False), "shadow", "diffuse", "glossy")
    edge = unseen(shapes.tubes("scan edge", [[(-1, 0, 0), (1, 0, 0)]], .010, lamp("scan edge", CYAN, 6), 6))
    sky.stars(120, (2000, 1200), size=1.1)

    def at(t):
        sway = Vector((.05 * wave(t), .04 * wave(t, 1, .3), .04 * wave(t, 2)))
        craft.location = seat + sway
        craft.rotation_euler = (math.radians(6 + 2 * wave(t, 1, .1)), math.radians(-4 + 2.5 * wave(t)), math.radians(-20 + 3 * wave(t, 1, .4)))
        for blade, a in zip(blades, start):
            blade.rotation_euler.z = a + math.tau * 9 * t + t * 60 * 1.1
        u = .5 + .5 * wave(t, 1, -.25)
        a, b = corners[0].lerp(corners[3], u), corners[1].lerp(corners[2], u)
        for v, p in zip(scan.data.vertices, (lens + sway * .5, a, b)):
            v.co = p
        scan.data.update()
        edge.location, edge.scale = (a + b) / 2, ((b - a).length / 2, 1, 1)
        up = .55 + .45 * wave(t, 1, -.1)
        m.node_tree.nodes["alarm"].outputs[0].default_value = up
        hot.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .15 + .55 * up
        for thing, p, f in walkers:
            thing.location = p + Vector((.02 * wave(t, 1, f), .02 * wave(t, 1, f + .25), 0))
    return at


# ---- Dusk ------------------------------------------------------------------------------------------

@film(LONG, 8, 10, 40)
def dusk(cut):
    """On the dark side of the Moon: the scores stay inside the sphere. Only a proof passes the ring, and the pass lights up."""
    s = sky.space()
    lighting.camera(-6, 6, 13.4, (-1.0, 0, 1.75), 46)
    ground, level = moon(30, 460, 5, 170, (.8, 0, 3.0))
    ground.location.z = -level
    earth.sunlight((.86, .46, .13), 3.4, .6)
    lighting.softbox("earthlight", (-7, -6, 7), (0, 0, 0), (7, 7), 420, "#6E9CFF", seen=False)
    metal, dark = materials.brushed("pillar", "#8A919C", .3, (60, 60, 200)), materials.principled("base", Base_Color=rgb("#151B26"), Metallic=.6, Roughness=.38)
    vault = Vector((-1.35, .3, 1.55))
    shapes.turned("stand", [(0, .72), (.06, .70), (.10, .34), (.42, .22), (.60, .34), (.66, .50), (.62, .50)], dark, (vault.x, vault.y, 0), (0, 0, 1), 96)
    shapes.ball("vault", .86, glass("vault glass", "#C9DBFF", .16, 1.25), vault, 6)
    bars = []
    for i in range(13):  # memory, hands, speech: moving, and too frosted to read
        a = math.tau * i / 13
        bars.append((shapes.box("score", (.055, .055, 1), lamp(f"score {i % 3}", (BLUE, CYAN, "#9AB8FF")[i % 3], 2.2), vault + Vector((.36 * math.cos(a), .36 * math.sin(a), 0)), .02, 3), i))
    for k, r in enumerate((.92, .98)):
        ring(r, .018, metal, vault, (.35 if k else -.3, .2, 1))
    gate = Vector((.55, .1, 1.62))
    hoops = [ring(.52 + .10 * k, (.030, .016, .012)[k], lamp(f"hoop {k}", CYAN, 1), gate, (1, -.12, 0)) for k in range(3)]
    for hoop in hoops:
        unseen(hoop)
    marks = []
    for k in range(3):
        for j in range(3 + k):
            a = math.tau * j / (3 + k)
            r = .52 + .10 * k
            stud = shapes.ball("stud", .034, metal, (r * math.cos(a), r * math.sin(a), 0), 3)
            stud.parent = hoops[k]
            marks.append(stud)
    shapes.turned("gate stand", [(0, .46), (.05, .44), (.08, .14), (.84, .07), (.86, .02)], dark, (gate.x, gate.y, 0), (0, 0, 1), 64)
    card = tablet("pass", TEXTURES / "pass.png", 2.35, 1.55, 1.5)
    seat = Vector((2.72, .15, 1.78))
    three((1.6, 0, 1.6), 4.2, .55)
    shapes.turned("card stand", [(0, .60), (.06, .58), (.09, .20), (.62, .10), (.64, .02)], dark, (seat.x, seat.y, 0), (0, 0, 1), 64)
    thread(shapes.curve(vault + Vector((.86, 0, 0)), vault + Vector((1.2, 0, .05)), gate + Vector((-.4, 0, 0)), gate, 60), .013, .20, .16, CYAN, .12, 7, "claim")
    thread(shapes.curve(gate, gate + Vector((.35, 0, 0)), seat + Vector((-1.6, 0, 0)), seat + Vector((-1.18, 0, 0)), 60), .013, .50, .12, ORANGE, .12, 7, "proof")
    hit = Ripple(seat + Vector((-1.18, 0, 0)), (1, -.4, 0), .7, ORANGE, 2, .03, 4)
    shine = [node for node in card.data.materials[0].node_tree.nodes if node.type == "EMISSION"][0]
    world, _ = earth.globe(1.35, (.86, .46, .13), thick=.03, night=6)
    world.location = (3.6, 24, 5.1)
    earth.facing(world, 60, 10, (.2, -1, -.2), (.2, 0, 1))
    sky.stars(620, (1900, 950), size=1.2)

    def at(t):
        station.tell(t)
        for bar, i in bars:
            bar.scale.z = .34 + .52 * abs(wave(t, 1 + i % 3, i * .17))
        locked = ease(.36, .48, t) - ease(.88, .99, t)
        for k, hoop in enumerate(hoops):
            q = Vector((1, -.12, 0)).to_track_quat("Z", "Y")
            hoop.rotation_mode, hoop.rotation_quaternion = "QUATERNION", q @ Euler((0, 0, (1 - locked) * (1.9 - .7 * k) * (-1) ** k + .06 * wave(t, 1, k * .3))).to_quaternion()
            glow(hoop, 1.1 + 3.6 * locked)
        passed = ease(.60, .68, t) - ease(.90, .99, t)
        shine.inputs["Strength"].default_value = .75 + 1.35 * passed
        hit.at(t, .60, .22)
        card.location = seat + Vector((0, 0, .03 * wave(t)))
        card.rotation_euler = (math.radians(-4), 0, math.radians(-13 + 2 * wave(t, 1, .2)))
    return at


# ---- Yonder ----------------------------------------------------------------------------------------

@film(LONG, 8, 10, 40)
def yonder(cut):
    """Half of this planet has been worked out. The other half is still the grid it comes from."""
    import half_planet
    s = sky.space()
    lighting.camera(4, 5, 10.8, (-.95, 0, .1), 46)
    s.world.node_tree.nodes["Background"].inputs[1].default_value = 1.6
    globe = half_planet.planet(True)
    globe.location, globe.scale = (1.35, 0, -.15), (1.06,) * 3
    shapes.ball("air", half_planet.SIZE * 1.15, half_planet.air(True), globe.location, detail=6)
    earth.sunlight(half_planet.SUN, 4.2, .6)
    far = worlds.gas_giant("far giant", ("#D9B48A", "#A86B45", "#F0DCC0", "#7E4A35"), 2.7, (-5.6, 34, 6.6), True)
    small = shapes.ball("moon", .24, materials.principled("small moon", Base_Color=rgb("#9FA6B2"), Roughness=.9), (0, 0, 0), 5)
    visitor = station.ship(.30)
    three((-1.0, -2.4, .6), 2.6, .7)
    orbit = lambda a: Vector((1.35, 0, -.15)) + Euler((math.radians(-24), math.radians(12), 0)).to_quaternion() @ Vector((2.55 * math.cos(a), 2.55 * math.sin(a), 0))
    unseen(shapes.tubes("orbit", [[orbit(a) for a in np.linspace(0, math.tau, 200)]], .006, lamp("orbit", CYAN, 1.2), 6))
    path = [Vector(p) for p in shapes.curve((-8.4, 3.6, 1.9), (-3.2, -1.2, 1.4), (-1.3, -3.3, .5), (.9, -3.2, -.55), 200)]
    path += [Vector(p) for p in shapes.curve((.9, -3.2, -.55), (3.1, -3.1, -1.6), (5.5, -.8, -1.6), (7.4, 2.4, -1.0), 200)[1:]]
    trail = thread(path, .012, .02, .90, ORANGE, .10, 5, "flight")
    dice = random.Random(9)
    rocks = [(shapes.ball("rock", r, materials.principled("rock", Base_Color=rgb("#7C756E"), Roughness=.9), p, 3), Vector(p), f) for r, p, f in ((dice.uniform(.03, .10), (dice.uniform(-4.5, 4.5), dice.uniform(-1, 4), dice.uniform(-2.3, 2.3)), dice.random()) for _ in range(12))]
    sky.stars(2200, (1900, 950), size=1.15)

    def at(t):
        station.tell(t)
        globe.rotation_euler = half_planet.TILT.copy()
        globe.rotation_euler.rotate_axis("X", math.radians(7) * wave(t))
        small.location = orbit(math.tau * t + 2.2)
        u = min(t / .92 + .02, 1) * (len(path) - 1)
        j = min(int(u), len(path) - 2)
        here = path[j].lerp(path[j + 1], u - j)
        ahead = (path[min(j + 3, len(path) - 1)] - path[max(j - 3, 0)]).normalized()
        visitor.location = here
        visitor.rotation_mode, visitor.rotation_quaternion = "QUATERNION", ahead.to_track_quat("-Y", "Z") @ Euler((0, math.radians(18 * wave(t)), 0)).to_quaternion()
        for rock, p, f in rocks:
            rock.location = p + Vector((.05 * wave(t, 1, f), 0, .05 * wave(t, 1, f + .3)))
            rock.rotation_euler = (math.tau * t, f, 0)
    return at


# ---- Trust-Pay -------------------------------------------------------------------------------------

def coin(size=.26):
    metal = gold("coin", "#FFD27A", .30)
    metal.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = rgb("#C98A2A")
    metal.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .45
    thing = shapes.turned("coin", [(-.03, .02), (-.03, .9), (-.10, 1.0), (.10, 1.0), (.03, .9), (.03, .02)], metal, (0, 0, 0), (0, -1, 0), 72)
    thing.scale = (size,) * 3
    return thing


@film(HALF, 6, 10, 32)
def trustpay(cut):
    """Money leaves one satellite and only reaches the other through the gate that knows what it is for."""
    s = sky.space()
    lighting.camera(0, 8, 10, (0, 0, .15), 47)
    sun = Vector((-.6, -.35, .7)).normalized()
    world, _ = earth.globe(40, sun, thick=.02, haze=1.1)
    world.location = (6, 58, -43)
    earth.facing(world, 78, 18, -Vector(world.location), (-.2, .3, 1))
    earth.sunlight(sun, 3.4)
    three((0, 0, .3), 4.6, .8)
    left, right = station.satellite(1.35), station.satellite(1.35)
    a, b = Vector((-2.75, 0, .75)), Vector((2.75, .3, -.05))
    gate = Vector((.05, -.25, .55))
    hexagon = [(.86 * math.cos(math.radians(60 * k + 30)), .86 * math.sin(math.radians(60 * k + 30)), 0) for k in range(7)]
    metal, light = station.hull("gate hull", "#C9CED8", 3), lamp("gate light", CYAN, 1)
    door = empty("gate", gate)
    outer = shapes.tubes("gate", [hexagon], .085, metal, 14)
    inner = unseen(shapes.tubes("gate light", [[(x * .86, y * .86, 0) for x, y, _ in hexagon]], .022, light, 8))
    for part in (outer, inner):
        part.parent = door
    m, n, end = materials.blank("film of light")
    seen = n("ShaderNodeValue")
    seen.node.name = "film"
    n.plug(end.inputs[0], n("ShaderNodeAddShader", n("ShaderNodeBsdfTransparent"), n("ShaderNodeEmission", rgb(CYAN), n.math("MULTIPLY", seen, .35))))
    pane = unseen(shapes.mesh("film", [(x * .84, y * .84, 0) for x, y, _ in hexagon[:6]], [tuple(range(6))], m), "shadow", "diffuse", "glossy")
    pane.parent = door
    door.rotation_euler = Vector((1, -.42, -.12)).to_track_quat("Z", "X").to_euler()
    way = np.vstack([shapes.curve(a + Vector((.5, -.3, 0)), a + Vector((1.1, -.5, .1)), gate + Vector((-1.0, .1, .1)), gate, 60), shapes.curve(gate, gate + Vector((1.0, -.1, -.1)), b + Vector((-1.2, -.6, .1)), b + Vector((-.5, -.35, 0)), 60)[1:]])
    unseen(shapes.tubes("way", [way], .006, lamp("way", CYAN, .8), 6))
    coins = [(coin(), k / 4) for k in range(4)]
    halo = [unseen(ring(.33, .013, lamp(f"stamp {k}", ORANGE, 0), (0, 0, 0), (0, -1, 0))) for k in range(4)]
    hit = Ripple(gate, (1, -.42, -.12), .84, ORANGE, 1, .03, 4)
    sky.stars(420, (2000, 1200), size=1.25)

    def at(t):
        left.location, right.location = a + Vector((0, 0, .06 * wave(t))), b + Vector((0, 0, .06 * wave(t, 1, .4)))
        left.rotation_euler = (.25, -.10 + .04 * wave(t), .62)
        right.rotation_euler = (.20, .16 + .04 * wave(t, 1, .3), -.75)
        nearest = 1.0
        for k, (thing, phase) in enumerate(coins):
            u = (t + phase) % 1
            i = u * (len(way) - 1)
            j = min(int(i), len(way) - 2)
            p = Vector(way[j] + (way[j + 1] - way[j]) * (i - j))
            big = min(1, u * 10, (1 - u) * 10)
            thing.location, thing.scale = p, (.26 * big,) * 3
            thing.rotation_euler = (math.radians(90), 0, .2 + .7 * wave(u, 2))
            halo[k].location, halo[k].scale, halo[k].rotation_euler = p, (max(big, .01),) * 3, (math.radians(90), 0, .2 + .7 * wave(u, 2))
            glow(halo[k], 5 * ease(.49, .53, u))
            nearest = min(nearest, abs(u - .5))
        flash = math.exp(-(nearest / .05) ** 2)
        m.node_tree.nodes["film"].outputs[0].default_value = .35 + 2.2 * flash
        glow(inner, 1.4 + 4.5 * flash)
        hit.at((t * 4) % 1, 0, .5)  # a coin goes through every quarter of the loop
    return at


# ---- DHRW ------------------------------------------------------------------------------------------

@film(HALF, 8, 10, 36)
def dhrw(cut):
    """A research station with one patient's records round it. The ring opens for whoever that patient lets in."""
    s = sky.space()
    lighting.camera(-14, 13, 11.6, (0, 0, .05), 50)
    sun = Vector((-.6, -.5, .6)).normalized()
    three((0, 0, 0), 4.6, 1.0)
    m = station.paint()
    body = empty("clinic")
    for k in range(4):  # four labs in a cross
        q = Euler((0, math.radians(90 * k), 0)).to_quaternion()
        parts = station.module(m, 1.15, 2.35, .36, 20 + k, 1, (0, .01))
        parts.append(shapes.turned("neck", [(.86, .26), (1.18, .26)], m["dark"], sides=64, open=True))
        parts.append(shapes.turned("cap", [(2.35, .30), (2.45, .24), (2.47, .02)], m["orange"] if k == 0 else m["dark"], sides=64))
        lab = station.join(parts, "lab")
        lab.parent, lab.rotation_mode, lab.rotation_quaternion = body, "QUATERNION", q
    hoop = shapes.turned("hoop", [(-.30, .98), (-.34, 1.04), (-.30, 1.12), (.30, 1.12), (.34, 1.04), (.30, .98), (-.30, .98)], m["hull"], (0, 0, 0), (0, -1, 0), 128)
    hoop.parent = body
    unseen(ring(1.13, .022, m["cyan"], (0, -.20, 0), (0, -1, 0))).parent = body
    shapes.turned("glass", [(-.26, .97), (-.28, .02)], materials.pane("front", .9, .7, .03), (0, 0, 0), (0, 1, 0), 96).parent = body
    helix, white = empty("helix"), materials.principled("strand", Base_Color=rgb(WHITE), Roughness=.25, Emission_Color=rgb("#BFE4FF"), Emission_Strength=.5)
    turns, high = 1.5, .80
    ladder = np.linspace(-1, 1, 90)
    strands = [[(.24 * math.cos(math.pi * turns * z + p), .24 * math.sin(math.pi * turns * z + p), z * high) for z in ladder] for p in (0, math.pi)]
    shapes.tubes("strand", strands, .034, white, 12).parent = helix
    for i in range(17):
        z = -.94 + 1.88 * i / 16
        p, q = (Vector((.24 * math.cos(math.pi * turns * z + v), .24 * math.sin(math.pi * turns * z + v), z * high)) for v in (0, math.pi))
        shapes.tubes("rung", [[p, q]], .017, lamp("rung a" if i % 4 else "rung b", CYAN if i % 4 else ORANGE, 2.4), 8).parent = helix
    helix.scale = (1.25, 1.25, 1.02)
    pages, count = [], 8  # two kinds of page, and the ring turns by two places, so the loop closes
    for i in range(count):
        page = tablet(f"record {i}", TEXTURES / f"record{i % 2 * 2}.png", .62, .87, 1.4)
        pages.append((page, i / count))
    unseen(ring(3.05, .008, lamp("track", CYAN, .9), (0, 0, 0), (0, .10, 1)))
    door = Vector((0, -3.05, -.02))
    lock = [unseen(ring(.60, .013, lamp(f"lock {k}", ORANGE, 1), door, (0, -1, 0), (k / 2 + .03, k / 2 + .47))) for k in range(2)]
    sky.stars(520, (2000, 1200), size=1.25)

    def at(t):
        body.rotation_euler = (math.radians(3 * wave(t)), math.radians(6 * wave(t, 1, .2)), math.radians(5 * wave(t, 1, .4)))
        helix.rotation_euler = (0, 0, math.pi * 2 * t)
        near = 0
        for page, f in pages:
            a = math.tau * (f + 2 * t / count) - math.pi / 2
            page.location = (3.05 * math.cos(a), 3.05 * math.sin(a), -.02 - .30 * math.sin(a) * .33)
            page.rotation_euler = (0, 0, a + math.pi / 2)
            near = max(near, math.exp(-((math.degrees(a + math.pi / 2) + 180) % 360 - 180) ** 2 / 120))
        for half in lock:
            half.scale = (1 + .18 * (1 - near),) * 3
            glow(half, 1.2 + 4.2 * near)
    return at


# ---- Valtrix ---------------------------------------------------------------------------------------

@film(HALF, 7, 10, 36)
def valtrix(cut):
    """An observatory for companies: a lens passes over a field of figures, and what it finds stands out."""
    s = sky.space()
    lighting.camera(-24, 22, 13.2, (0, 0, 1.0), 52)
    three((0, 0, .8), 5.2, 1.5)
    lighting.softbox("strip", (-1.0, -4.5, 4.6), (0, 0, 1.6), (4, .5), 300, "#EAF3FF")
    dark = materials.principled("deck", Base_Color=rgb("#121823"), Metallic=.55, Roughness=.34)
    shapes.turned("deck", [(-.34, .4), (-.30, 2.2), (-.12, 2.66), (-.04, 2.70), (0, 2.66), (0, .01)], dark, sides=180)
    unseen(ring(2.60, .016, lamp("deck light", CYAN, 2.2), (0, 0, .012)))
    unseen(ring(2.05, .005, lamp("deck line", CYAN, .8), (0, 0, .008)))
    columns = []
    for i in range(11):
        for j in range(7):
            x, y = (i - 5) * .36, (j - 3) * .42
            if x * x + y * y > 2.0 ** 2:
                continue
            h = .22 + .62 * (i / 10) ** 1.3 + .34 * abs(math.sin(i * 1.7 + j * 2.3)) + .15 * math.sin(j + i * .6)
            star = (i, j) in ((8, 2), (6, 4), (3, 1))
            light = materials.principled(f"figure {i}{j}", Base_Color=rgb("#FFB08A" if star else "#5F92E8"), Roughness=.25, Emission_Color=rgb(ORANGE if star else BLUE), Emission_Strength=.2, Transmission_Weight=.35, IOR=1.3)
            columns.append((shapes.box("figure", (.20, .20, 1), light, (x, y, 0), .02, 3), x, y, h, star))
    lens = empty("lens")
    metal = materials.brushed("lens ring", "#C9CED8", .24, (3, 3, 220))
    shapes.turned("lens ring", [(-.05, .66), (-.05, .76), (.05, .76), (.05, .66), (-.05, .66)], metal, sides=128).parent = lens
    unseen(ring(.655, .012, lamp("lens light", CYAN, 4))).parent = lens
    pane = shapes.ball("lens glass", .65, glass("lens glass", "#E4F2FF", .0, 1.35), detail=6)
    pane.parent, pane.scale = lens, (1, 1, .10)
    cone((0, 0, 0), (0, 0, -1.8), .72, CYAN, .5).parent = lens
    arm = shapes.tubes("arm", [[(0, .76, 0), (0, 1.25, -.25), (0, 1.6, -1.25)]], .045, metal, 16)
    arm.parent = lens
    spark = [(x, 1.95 - .10 * abs(x), 1.55 + .085 * i + .17 * math.sin(i * 1.3)) for i, x in enumerate(np.linspace(-1.95, 1.95, 15))]
    thread([Vector(spark[int(k / 8)]).lerp(Vector(spark[min(int(k / 8) + 1, 14)]), k / 8 % 1) for k in range(113)], .018, .04, .80, WHITE, .40, 4, "trend")
    for p in spark[::2]:
        unseen(shapes.ball("reading", .035, lamp("reading", CYAN, 3), (p[0], p[1], p[2]), 3))
    sky.stars(480, (2000, 1200), size=1.25)

    def at(t):
        station.tell(t)
        look = Vector((1.35 * wave(t), .80 * wave(t, 2, .08), 0))
        lens.location = look + Vector((0, 0, 1.86))
        lens.rotation_euler = (math.radians(-8), math.radians(8 * wave(t, 1, .25)), 0)
        for thing, x, y, h, star in columns:
            near = math.exp(-((x - look.x) ** 2 + (y - look.y) ** 2) / .28)
            now = h * (1 + .05 * wave(t, 1, x * .3 + y * .2)) + .10 * near
            thing.scale.z, thing.location.z = now, now / 2
            thing.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = (.30 if star else .05) + near * (1.3 if star else .55)
    return at


# ---- DisasterReliefRail ----------------------------------------------------------------------------

@film(HALF, 6, 10, 32)
def disasterreliefrail(cut):
    """Aid as light on a map: it leaves a wallet, crosses the network, and every arrival is confirmed."""
    s = sky.space()
    lighting.camera(0, 0, .01, (0, 0, 0), 44)
    sun = Vector((-.86, .05, .50)).normalized()
    globe, _ = earth.globe(10, sun, thick=.024, night=7, haze=1.1)
    globe.location = (.2, 20.5, -4.4)
    earth.facing(globe, 98, 11, -Vector(globe.location) + Vector((0, 0, 3)), (.1, .3, 1))
    earth.sunlight(sun, 3.4)
    bpy.context.view_layer.update()
    middle = Vector(globe.location)
    home = (80.27, 13.08)
    towns = [((90.4, 23.8), .10), ((121.0, 14.6), .16), ((95.3, 5.5), .13), ((85.3, 27.7), .20), ((106.8, -6.2), .24), ((120.2, 23.0), .28), ((74.3, 31.5), .22)]
    wallet = place(globe, *home, 1.005)
    unseen(shapes.ball("wallet", .15, lamp("wallet", CYAN, 5), wallet, 4))
    unseen(ring(.34, .026, lamp("wallet ring", CYAN, 3), wallet, wallet - middle))
    leave = Ripple(wallet, wallet - middle, 1.1, CYAN, 2, .035, 3)
    ends = []
    for k, (town, start) in enumerate(towns):
        gap = math.dist(home, town) / 45
        thread(over(globe, home, town, .05 + .10 * gap), .017, start, .10 + .16 * gap, CYAN, .22, 6, f"route {k}")
        p = place(globe, *town, 1.004)
        dot = unseen(shapes.ball("region", .11, lamp(f"region {k}", ORANGE, 2), p, 3))
        ends.append((dot, Ripple(p, p - middle, .72, ORANGE, 2, .024, 4), unseen(ring(.27, .026, lamp(f"confirmed {k}", WHITE, 0), p, p - middle)), start + .10 + .16 * gap))
    bird = unshadowed(station.satellite(.8))
    perch = Vector((2.75, 9.2, 1.75))
    three(perch, 2.4, 1.6, only=bird)
    cone(perch, place(globe, 121, 14.6), .9, CYAN, .22)
    sky.stars(420, (2000, 1200), size=1.3)

    def at(t):
        station.tell(t)
        leave.at(t, .03, .22)
        for dot, hit, seal, when in ends:
            sure = ease(when, when + .05, t) - ease(.90, .99, t)
            hit.at(t, when, .24)
            glow(dot, 1.4 + 1.6 * (.5 + .5 * wave(t, 3, when)) * (1 - sure) + 3 * sure)
            glow(seal, 4 * sure)
            seal.scale = (1.7 - .7 * sure,) * 3
        bird.location = perch + Vector((0, 0, .05 * wave(t)))
        bird.rotation_euler = (.30, .42 + .04 * wave(t, 1, .2), -.5)
    return at

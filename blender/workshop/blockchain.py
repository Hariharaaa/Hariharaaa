"""The vault and the machines behind it: Dusk, Yonder, Trust-Pay, DHRW, Valtrix and DisasterReliefRail."""
import math
import random

import instruments as I
import lighting
import materials as M
import numpy as np
import shapes as S
from animation import ease, film, hold, route, wave
from gears import gear

TAU, CARD, CUTS = math.tau, (840, 560), ("dark", "light")


# ---- the vault ---------------------------------------------------------------------------------------

@film((1200, 640), 10, 10, 40, CUTS)
def vault(cut):
    """A round door. Its rings line up, the bolts draw back, it swings open and light comes out."""
    theme = "light" if cut == "light" else "dark"
    dark = theme == "dark"
    lighting.studio(theme, .15 if dark else 0)
    import camera
    eye = camera.Camera(-20, 3, 15.6, (.10, 0, 0), 60, (-.13, 0), stop=.30, focus=(0, -.6, 0))
    wall = M.dark_steel("x") if dark else M.titanium("x")
    edge = S.circle(1.92, 128)
    outer = [(max(-7, min(7, 12 * math.cos(a))), max(-4, min(4, 12 * math.sin(a)))) for a in (TAU * k / 128 for k in range(128))]
    front = I.face(None, (0, 0, 0))
    S.annulus("wall", outer, edge, .5, wall, front, (0, 0, -.25), .02)
    for x in (-5.0, -3.2, 3.2, 5.0):
        S.box("seam", (.014, 8, .01), M.void(), front, (x, 0, .001), 0)
    S.screws("rivets", [(x + s * .16, y, 0) for x in (-5.0, -3.2, 3.2, 5.0) for s in (-1, 1) for y in np.arange(-3, 3.1, .5)], .042, M.steel(), M.void(), front)
    S.ringed("frame", 1.92, 2.34, -.10, .16, M.titanium("turned"), front, c=.03, sides=192)
    S.ringed("frame line", 2.02, 2.045, .158, .166, M.signal_orange(), front, c=.002, sides=192)
    S.screws("frame bolts", [(x, y, .16) for _, x, y in S.around(24, 2.19)], .055, M.steel(), M.void(), front)
    S.ringed("tunnel", 1.90, 1.94, -2.6, -.10, M.dark_steel("turned"), front, c=.01, sides=160)
    for k in range(5):
        S.ringed("tunnel lamp", 1.86, 1.89, -.55 - k * .45, -.50 - k * .45, M.lamp(f"tunnel {k}", "#FFD9AC", .55), front, c=.004, sides=128)
    S.rod("far wall", 1.9, -2.7, -2.6, M.anodized(), front, sides=96)
    seal = S.empty("seal", (0, 0, -2.58), front)
    for q, w in ((1.05, .04), (.72, .02)):
        S.ringed("seal", q, q + w, 0, .03, M.lamp("seal light", M.ORANGE, 1.15), seal, sides=96)
    for a, x, y in S.around(6, .88):
        S.box("seal bar", (.24, .03, .02), M.lamp("seal light", M.ORANGE, 1.15), seal, (x, y, .01), 0).rotation_euler.z = a
    # the door, on a hinge at the right
    hinge = S.empty("hinge", (2.12, .12, 0), front)
    for y in (-.62, .62):
        S.rod("knuckle", .13, -.30, .30, M.titanium("turned"), front, (2.12, y, .12), (0, 1, 0))
        S.box("strap", (.72, .34, .10), M.cast(), hinge, (-.36, y - .12, .0), .02)
    door = S.empty("door", (-2.12, -.12, 0), hinge)
    S.turned("door body", [(1.84, -.42), (1.88, -.06), (1.88, .02), (1.80, .08), (1.62, .08)] + [(1.60, .05), (.001, .05)], M.dark_steel("turned"), door, sides=192)
    S.ringed("rim", 1.63, 1.80, .06, .15, M.titanium("turned"), door, c=.02, sides=192)
    S.screws("rim bolts", [(x, y, .15) for _, x, y in S.around(18, 1.715)], .040, M.steel(), M.void(), door)
    bolts = []
    for a, x, y in S.around(9, 1, TAU / 36):
        b = S.empty("bolt", parent=door)
        S.rod("bolt", .070, 1.55, 2.0, M.steel(), b, (0, 0, -.18), (x, y, 0))
        bolts.append((b, x, y))
    rings = []
    for k, (r1, r2, teeth) in enumerate(((1.26, 1.52, 60), (.92, 1.18, 45), (.60, .84, 30))):
        ring = S.empty("ring", parent=door)
        S.ringed("lock ring", r1, r2, .06, .20 + .05 * k, (M.titanium, M.cast, M.titanium)[k]("turned") if k != 1 else M.metal("#8F969E", .3, "turned"), ring, c=.016, sides=192)
        S.many("marks", [S.block((.05 if j % 5 else .09, .010, .004), ((r2 - .06) * math.cos(a), (r2 - .06) * math.sin(a), .202 + .05 * k), a) for j, (a, *_) in enumerate(S.around(teeth, 1))], M.void(), ring)
        slot = S.box("key slot", (r2 - r1 - .06, .10, .02), M.lamp(f"slot {k}", M.ORANGE, .2), ring, ((r1 + r2) / 2 - .02, 0, .195 + .05 * k), .004)
        S.many("grips", [S.block((.03, .035, .05), ((r1 + .03) * math.cos(a), (r1 + .03) * math.sin(a), .20 + .05 * k), a) for a, *_ in S.around(24, 1)], M.dark_steel(), ring, .004)
        rings.append((ring, slot))
    wheel = S.empty("wheel", (0, 0, .30), door)
    S.turned("wheel hub", [(.26, -.22), (.26, .06), (.20, .12), (.10, .12), (.08, .08), (.001, .08)], M.titanium("turned"), wheel)
    S.ringed("wheel ring", .27, .285, -.01, .01, M.signal_orange(), wheel, c=.002)
    for a, x, y in S.around(5, 1):
        S.rod("wheel arm", .035, .18, .50, M.steel(), wheel, axis=(x, y, 0))
        S.ball("wheel knob", .068, M.anodized(), wheel, (x * .52, y * .52, 0), 4)
    size = 1.0 if dark else .55
    lighting.softbox("key", (-5, -7, 5), (0, 0, 0), (2.2, 4), 900 * size, "#FFE9D2")
    lighting.softbox("strip", (.5, -4.5, 5.2), (0, 0, .4), (9, .7), 620 * size)
    lighting.softbox("side", (6, -5, .5), (0, 0, 0), (1.0, 5), 260 * size, "#E6ECF3")
    lighting.softbox("fill", (-1, -9, 0), (0, 0, 0), (7, 5), 210 * size, "#F3F1EE", seen=False)
    lighting.softbox("mirror", (4.6, -9, 1.6), (0, 0, .2), (3.6, 1.6), 170 * size, "#FFF3E4")  # what the turned metal reflects towards us
    lighting.softbox("mirror low", (2.2, -9, -4.5), (0, 0, -.4), (5, 1.0), 90 * size, "#FFE2C4")
    inside = lighting.softbox("inside", (0, 2.3, 0), (0, -2, 0), (2.4, 2.4), 0, "#FF9A4A", seen=False)
    goal = 90

    def at(t):
        lined = [hold(.04 + .08 * k, .20 + .08 * k, .90 - .03 * k, .995 - .03 * k, t) for k in range(3)]
        for k, (ring, slot) in enumerate(rings):
            ring.rotation_euler.z = math.radians(goal - (150, -210, 250)[k] * (1 - lined[k]))
            M.glow(slot, .15 + 1.45 * (lined[k] > .995))
        free = hold(.40, .47, .84, .90, t)
        wheel.rotation_euler.z = math.radians(-216) * free
        for b, x, y in bolts:
            b.location = (-x * .26 * free, -y * .26 * free, 0)
        open_ = hold(.48, .66, .72, .85, t)
        hinge.rotation_euler.y = math.radians(74) * open_
        inside.data.energy = (240 if dark else 120) * open_
        seal.rotation_euler.z = TAU / 6 * t
        eye.move(2.5 * wave(t, 1, .15), .6 * wave(t), -1.3 * open_)
    return at


# ---- Dusk: the scores go in, one yes comes out ---------------------------------------------------------

@film(CARD, 8, 10, 36, CUTS)
def dusk(cut):
    theme, eye, light = I.stage(cut, -14, 16, 9.8, (0, -.1, 1.12), 62, stop=.28, focus=(0, -.8, 1.1), size=2.8, seed=71)
    I.plinth(4.5, 2.1, .24, "DUSK", at=(0, -.1, 0), size=.14)
    z = 1.30
    axis = S.empty("axis", (0, 0, z))
    axis.rotation_euler.y = TAU / 4  # +z runs to the right
    metal = M.titanium("turned")
    S.ringed("glass", .68, .72, -.92, .92, M.frosted("#E9ECEF" if theme == "light" else "#C9CED6", .34), axis, sides=160)
    for s in (-1, 1):
        S.ringed("end", .30, .86, s * .92 - .09, s * .92 + .09, metal, axis, c=.02, sides=160)
        S.ringed("end line", .861, .867, s * .92 - .012, s * .92 + .012, M.signal_orange(), axis, c=.001, sides=160)
        S.screws("end screws", [(x, y, 1.01) for _, x, y in S.around(12, .72)], .030, M.steel(), M.void(), S.turn(S.empty("side", parent=axis), (0, 0, s)))
        S.box("foot", (.16, .90, .52), M.cast(), None, (s * .92, 0, .56), .02, .03)
    rings = []
    for k, x in enumerate((-.46, 0, .46)):
        ring = S.empty("ring", (0, 0, x), axis)
        S.ringed("cipher ring", .77, .93, -.15, .15, M.anodized() if k != 1 else M.dark_steel("turned"), ring, c=.014, sides=160)
        S.many("teeth", [S.block((.03, .035, .30), (.935 * math.cos(a), .935 * math.sin(a), 0), a) for a, *_ in S.around(48, 1)], M.titanium(), ring, .004)
        rings.append((ring, S.box("slot", (.02, .12, .22), M.lamp(f"slot {k}", M.ORANGE, .15), ring, (.955, 0, 0), .003)))
    # the way in on the left, the way out on the right
    for x0, x1 in ((-2.12, -1.0), (1.0, 2.12)):
        for y in (-.30, .30):
            S.rod("rail", .022, x0, x1, M.steel(), None, (0, y, z - .06), (1, 0, 0))
        S.box("rail end", (.08, .78, .10), M.titanium(), None, (x0 if x0 < 0 else x1, 0, z - .06), .01)
        S.rod("rail post", .035, .30, z - .1, M.titanium(), None, ((x0 if x0 < 0 else x1), 0, 0))
    sheet = S.empty("sheet", (0, 0, z))
    S.box("sheet", (.86, .56, .022), M.plain("#F1EFE9", .5), sheet, bevel=.005, corner=.03)
    rows = []
    for k, (words, y) in enumerate((("MEMORY", .13), ("STEADY HANDS", .0), ("SPEECH", -.13))):
        S.letters(words, .062, M.void(), sheet, (-.38, y, .0115), "strong", .002, .02, "start")
        rows.append(S.block((.20 + .05 * k, .034, .002), (.24 - .025 * k, y + .022, .0125)))
    S.many("scores", rows, M.void(), sheet)  # blacked out. Nobody outside gets to see them
    seal = S.empty("seal", (1.62, 0, z + .02))
    S.plate("seal body", [(.27 * math.cos(TAU * k / 6), .27 * math.sin(TAU * k / 6)) for k in range(6)], .06, M.platinum("turned"), seal, bevel=.012)
    tick = S.tubes("tick", [S.bend([(-.11, .0, .034), (-.03, -.08, .034), (.13, .10, .034)], .01)], .018, M.lamp("tick", M.GREEN, 1.2), seal)
    beacon = S.empty("beacon", (0, 0, z + .93))
    S.box("beacon foot", (.34, .24, .09), M.cast(), beacon, (0, 0, .10), .014)
    S.ringed("beacon collar", .085, .115, .14, .19, metal, beacon)
    S.box("bridge", (1.9, .20, .06), M.anodized(), None, (0, 0, z + 1.0), .012)
    for s in (-1, 1):
        S.box("bridge leg", (.07, .20, .34), M.anodized(), None, (s * .92, 0, z + .90), .012)
    amber = S.turned("waiting", [(.08, .17), (.08, .28), (.05, .33), (.001, .34)], M.lamp("waiting", M.AMBER, .8), beacon)
    green = S.turned("yes", [(.081, .17), (.081, .281), (.051, .331), (.001, .341)], M.lamp("yes", M.GREEN, 1.4), beacon)
    inside = lighting.softbox("inside", (0, 0, z + .5), (0, 0, z), (1.4, .5), 0, "#FF7A2E", seen=False)

    def at(t):
        x = route([(0, -1.62), (.04, -1.62), (.24, 0), (.78, 0), (1, 0)], t)[0]
        sheet.location.x = x
        S.show(sheet, not .32 < t < .93)
        if t >= .93:  # the next one is laid on the rails
            sheet.location = (-1.62, 0, z + .55 * (1 - ease(.93, 1.0, t)))
        else:
            sheet.location.z = z
        spin = (ease(.24, .60, t), ease(.27, .64, t), ease(.30, .68, t))
        for k, (ring, slot) in enumerate(rings):
            ring.rotation_euler.z = math.radians(180 + (360, -360, 720)[k] * spin[k])
            M.glow(slot, .15 + 1.4 * hold(.60 + .04 * k, .63 + .04 * k, .90, .95, t))
        inside.data.energy = 90 * hold(.24, .34, .64, .70, t)
        ok = .70 < t < .95
        S.show(green, ok), S.show(amber, not ok)
        M.glow(amber, .25 + .9 * hold(.24, .30, .66, .70, t) * (.7 + .3 * wave(t, 12)))
        out = ease(.70, .80, t)
        seal.location = (.55 + 1.07 * out, 0, z + .02 + .75 * ease(.92, .985, t))
        S.show(seal, .70 < t < .985)
        eye.move(2.2 * wave(t), .7 * wave(t, 1, .25), 0)
    return at


# ---- Yonder: an orrery -------------------------------------------------------------------------------------

def planet_skin(name, colors, bands=False):
    material, n, end = M.blank(name)
    place = n("ShaderNodeTexCoord", out=3)
    if bands:
        place = n("ShaderNodeMapping", named={"Vector": place, "Scale": (1.2, 1.2, 9)})
    cloud = n("ShaderNodeTexNoise", named={"Vector": place, "Scale": 3.0 if bands else 7.0, "Detail": 8.0, "Roughness": .6})
    tint = n.ramp(cloud, *[(.30 + .40 * i / (len(colors) - 1), M.rgb(c)) for i, c in enumerate(colors)])
    return M.finish(material, n, end, (cloud, .4, .02), Base_Color=tint, Roughness=.55, Coat_Weight=.4)


@film(CARD, 10, 10, 36, CUTS)
def yonder(cut):
    theme, eye, light = I.stage(cut, 11, 14, 10.9, (0, 0, 1.55), 62, stop=.28, focus=(0, -.9, 1.5), size=3.0, seed=83)
    I.plinth(3.2, 2.5, .24, "YONDER", at=(0, 0, 0), size=.14)
    brass, steel = M.brass(), M.steel()
    # the clockwork: three gear pairs carry three arms, each with its own number of turns in a loop
    S.rod("table", 1.02, .30, .38, M.anodized(), None, sides=128)
    S.ringed("table ring", 1.02, 1.06, .31, .37, M.titanium("turned"), None, sides=160)
    S.many("table scale", [S.block((.05 if k % 5 else .09, .006, .004), (.95 * math.cos(a), .95 * math.sin(a), .382), a) for k, (a, *_) in enumerate(S.around(120, 1))], M.lamp("table scale", M.PORCELAIN, .55))
    layers, arms = ((60, .62, 24, 1), (48, .50, 36, 2), (36, .376, 48, 3)), []
    for k, (teeth, r, small, turns) in enumerate(layers):
        z = .46 + k * .085
        module = 2 * r / teeth
        wheel = gear(teeth, r, .045, brass if k != 1 else M.copper(), None, (0, 0, z), hub=.22, spokes=6, rim=.82)
        a = -.5 + k * 1.9
        d = r + module * small / 2
        mate = gear(small, module * small / 2, .045, M.titanium("turned"), None, (d * math.cos(a), d * math.sin(a), z), hub=.34, spokes=5)
        S.rod("mate shaft", .022, .36, z + .05, steel, None, (d * math.cos(a), d * math.sin(a), 0), sides=24)
        arms.append((wheel, mate, teeth, small, turns, a))
    S.rod("column", .055, .38, 1.66, steel, None, sides=48)
    sun = S.ball("lamp", .20, M.ember("sun", 1.0), None, (0, 0, 1.72), 4)
    for q in (-1, 1):
        S.ringed("lamp ring", .215, .235, 1.72 + q * .07 - .008, 1.72 + q * .07 + .008, brass, None, sides=96)
    skins = (("rust", ("#6E2A14", "#C8622E", "#E9A86A"), False, .085, .50), ("sea", ("#123B4A", "#2F7C8C", "#D9D2B8"), False, .125, .78), ("gas", ("#7A5A3C", "#D9B98C", "#F0E3CC"), True, .185, 1.12))
    planets = []
    for k, (name, colors, bands, size, r) in enumerate(skins):
        arm = S.empty("arm", (0, 0, 0))
        z = .86 + k * .10
        S.ringed("arm collar", .056, .10, z - .035, z + .035, brass, arm, sides=48)
        S.tubes("arm", [S.bend([(.08, 0, z), (r, 0, z), (r, 0, 1.72 - size)], .10, 10)], .014, brass, arm, sides=12)
        world = S.empty("world", (r, 0, 1.72), arm)
        S.ball(name, size, planet_skin(name, colors, bands), world, detail=5)
        if name == "gas":
            tilt = S.empty("tilt", parent=world)
            tilt.rotation_euler.x = .42
            for a, b in ((1.35, 1.62), (1.68, 1.98)):
                S.ringed("ring", size * a, size * b, -.002, .002, M.metal("#D9B98C", .4, "turned"), tilt, c=.0005, sides=128)
        if name == "sea":
            moon = S.empty("moon arm", parent=world)
            S.rod("moon rod", .006, .12, .22, steel, moon, axis=(1, 0, 0), sides=12)
            S.ball("moon", .032, M.plain("#B9BDC2", .7), moon, (.24, 0, 0), 3)
        planets.append((arm, world))
    # the sphere: glass, with stars set by the same sum every time
    middle = (0, 0, 1.72)
    sphere = S.ball("sphere", 1.46, M.pane(.97, .01, shine=.35), None, middle, 6)
    dice, stars = random.Random(640), [[], [], []]
    for _ in range(620):
        z, a = dice.uniform(-.86, 1), dice.uniform(0, TAU)
        q, s = math.sqrt(1 - z * z), dice.choice((.006, .006, .008, .011))
        stars[dice.randrange(3)].append(S.block((s, s, s), (1.44 * q * math.cos(a), 1.44 * q * math.sin(a), 1.72 + 1.44 * z), a))
    for k, group in enumerate(stars):
        S.many("stars", group, M.lamp(f"stars {k}", ("#FFFFFF", "#FFE3C2", "#CFE0F5")[k], 1.5) if theme == "dark" else M.plain("#3A4048", .5))
    for axis, size in (((0, 0, 1), 1.475), ((math.sin(.41), 0, math.cos(.41)), 1.475)):
        S.ringed("circle", size, size + .035, -.018, .018, brass if axis[0] else M.titanium("turned"), None, middle, sides=192).rotation_euler = __import__("mathutils").Vector(axis).to_track_quat("Z", "Y").to_euler()
    for a, x, y in S.around(4, 1.0, TAU / 8):
        S.tubes("cradle", [S.curve((x * 1.02, y * 1.02, .36), (x * 1.3, y * 1.3, .75), (x * 1.50, y * 1.50, 1.25), (x * 1.49, y * 1.49, 1.72))], .022, M.titanium(), sides=16)
    for name in ("key", "top", "fill"):  # they would lie on the sphere as pale squares. The rim light stays, it draws the outline
        if name in light:
            lighting.spare(light[name], sphere)
    lighting.softbox("sun light", (0, -.02, 1.95), (0, 0, 1.0), (.5, .5), 20, "#FFC890", seen=False)

    def at(t):
        for wheel, mate, teeth, small, turns, a in arms:
            w = TAU * turns * t * (-1 if small == 36 else 1)
            wheel.rotation_euler.z = w
            # a tooth of the wheel at the angle a must meet a gap of its mate
            mate.rotation_euler.z = a + math.pi + math.pi / small + (a * teeth % TAU) / small - w * teeth / small
        for k, (arm, world) in enumerate(planets):
            arm.rotation_euler.z = TAU * (3, 2, 1)[k] * t + (.4, 2.6, 4.3)[k]
            world.rotation_euler.z = TAU * 3 * t
        M.heat(sun, 1 + .06 * wave(t, 3))
        eye.move(3.0 * wave(t), .9 * wave(t, 1, .25), 0)
    return at


# ---- Trust-Pay: a token only fits the gate it was made for ------------------------------------------------

@film(CARD, 8, 10, 36, CUTS)
def trustpay(cut):
    theme, eye, light = I.stage(cut, -12, 31, 9.0, (.05, -.1, .58), 62, stop=.28, focus=(0, -.5, .8), size=2.8, seed=92)
    I.plinth(4.4, 2.9, .24, "TRUST-PAY", at=(0, -.1, 0), size=.13)
    top = .30
    S.box("table", (4.1, 2.45, .06), M.anodized(), None, (0, .05, top + .03), .012, .06)
    top += .06
    steel, copper = M.steel(), M.copper()
    lanes, kinds = ((.78, "BOOKS"), (.05, "FOOD"), (-.68, "HEALTH")), (3, 4, 6)
    fork = -.55
    trunk = [(-1.92, .05), (fork, .05)]
    ends = []
    for (y, words), sides in zip(lanes, kinds):
        path = S.bend([(fork - .3, .05, 0), (fork + .18, .05, 0), (.12, y, 0), (1.55, y, 0)] if y != .05 else [(fork - .3, .05, 0), (.4, .05, 0), (1.55, y, 0)], .22, 12)
        for s in (-1, 1):
            normal = np.cross(np.gradient(path, axis=0), (0, 0, 1))
            normal /= np.linalg.norm(normal, axis=1, keepdims=True)
            side = path + normal * s * .13 + (0, 0, top + .035)
            S.tubes("rail", [side[side[:, 0] > fork + .02]], .014, steel, sides=12)
        ends.append((path, y, words, sides))
        # the gate, with the hole that this kind of token fits
        gate = S.empty("gate", (.62, y, top))
        for s in (-1, 1):
            S.box("gate post", (.10, .07, .52), M.titanium("z"), gate, (0, s * .22, .26), .012)
        S.box("gate head", (.14, .52, .11), M.dark_steel("y"), gate, (0, 0, .55), .014)
        bin_ = S.empty("till", (1.72, y, top))
        S.box("till", (.50, .60, .20), M.plain("#17191D", .75, grain=.1), bin_, (0, 0, .10), .016, .04)
        S.box("till slot", (.03, .30, .10), M.void(), bin_, (-.215, 0, .12), .003)
        S.letters(words, .118, M.plain("#F1F0EB", .5), bin_, (.0, -.038, .201), "strong", .004, .03)
    for s in (-1, 1):
        S.rod("rail", .014, trunk[0][0], fork + .04, steel, None, (0, .05 + s * .13, top + .035), (1, 0, 0), sides=12)
    # doors and lamps of the gates
    doors = []
    for path, y, words, sides in ends:
        leaf = S.empty("leaf", (.62, y, top + .24))
        S.box("leaf", (.028, .36, .40), M.signal_orange(), leaf, (0, 0, 0), .006)
        lamp = I.lens_lamp(S.empty("lamp", (.62, y, top + .605)), r=.045)
        ok = I.lens_lamp(S.empty("lamp", (.62, y - .0, top + .606)), r=.0455, color=M.GREEN)
        doors.append((leaf, lamp, ok))
    # the points that send a token down its lane
    switch = S.empty("switch", (fork, .05, top + .05))
    S.box("tongue", (.42, .05, .05), copper, switch, (.21, 0, 0), .012)
    S.rod("pivot", .07, -.04, .06, steel, switch)
    # the maker of tokens: it stamps a purpose into each
    press = S.empty("press", (-1.62, .05, top))
    for s in (-1, 1):
        S.box("press post", (.12, .08, .92), M.titanium("z"), press, (0, s * .30, .46), .012)
    S.box("press head", (.34, .74, .18), M.dark_steel("y"), press, (0, 0, .96), .018)
    S.box("press line", (.344, .744, .012), M.signal_orange(), press, (0, 0, .92), .001)
    ram = S.empty("ram", (0, 0, .70), press)
    S.rod("ram", .10, 0, .30, steel, ram)
    S.rod("die", .145, -.05, .02, M.titanium("turned"), ram)
    tokens = []
    for path, y, words, sides in ends:
        token = S.empty("token", (0, 0, 0))
        S.annulus("token", S.circle(.150, 60), [(.062 * math.cos(TAU * round(k / 60 * sides) / sides), .062 * math.sin(TAU * round(k / 60 * sides) / sides)) for k in range(60)], .045, M.gold("fine"), token, bevel=.004)
        S.ringed("token ring", .112, .122, .020, .027, M.signal_orange(), token, c=.001, sides=72)
        tokens.append(token)
    # the log: a strip that gets a line for every step
    log = S.empty("log", (0, -1.02, top))
    S.box("log", (3.5, .24, .05), M.void(), log, (0, 0, .025), .008, .03)
    S.annulus("log rim", S.rounded(3.56, .30, .04), S.rounded(3.48, .22, .03), .07, M.titanium("x"), log, (0, 0, .035), .006)
    marks = [S.box("entry", (.30, .10, .012), M.lamp(f"entry {k}", M.AMBER if k % 3 else M.ORANGE, 0), log, (-1.55 + k * .3875, 0, .056), .002) for k in range(9)]
    order = (0, 1, 2)

    def at(t):
        for k, token in enumerate(tokens):
            u = (t * 3 - k) % 3  # each has a third of the loop to itself
            path, y, words, sides = ends[k]
            show = u < 1
            S.show(token, show and u <= .93)
            if not show:
                continue
            go = ease(.26, .90, u)
            total = 1.35 + 2.1
            x = -1.62 + go * total * .985
            if x < path[0][0]:
                where = (x, .05)
            else:
                far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
                along = (x - path[0][0]) / (1.79 - path[0][0]) * (far[-1] + .22)
                where = (np.interp(along, far, path[:, 0]) + max(0, along - far[-1]), np.interp(along, far, path[:, 1]))
            token.location = (*where, top + .075)
            token.rotation_euler.z = -go * 9
        third = (t * 3) % 1
        now = int(t * 3) % 3
        ram.location.z = .70 - .52 * hold(.04, .13, .16, .24, third)
        for k, (leaf, lamp, ok) in enumerate(doors):
            open_ = hold(.50, .58, .80, .92, third) if k == now else 0
            leaf.location.z = top + .24 - .37 * open_
            M.glow(lamp, .5 if open_ < .5 else 0)
            S.show(lamp, open_ <= .5), S.show(ok, open_ > .5)
            M.glow(ok, 1.5)
        turn = [math.atan2(y - .05, .67) for y, _ in lanes]
        before = turn[(now - 1) % 3]
        switch.rotation_euler.z = before + (turn[now] - before) * ease(.10, .30, third)
        for k, mark in enumerate(marks):
            own = k // 3 * (1 / 3) + (.05, .20, .30)[k % 3]
            M.glow(mark, 1.3 * hold(own, own + .02, .965, .995, t))
        eye.move(1.8 * wave(t), .6 * wave(t, 1, .25), 0)
    return at


# ---- DHRW: records that only open with the patient's key -------------------------------------------------------

@film(CARD, 8, 10, 36, CUTS)
def dhrw(cut):
    theme, eye, light = I.stage(cut, 15, 18, 9.8, (0, -.15, 1.12), 62, stop=.28, focus=(0, -.8, 1.1), size=2.8, seed=101)
    I.plinth(3.9, 2.5, .24, "DHRW", at=(0, -.1, 0), size=.14)
    top = .30
    dark, metal, steel = M.anodized(), M.titanium("x"), M.steel()
    cabinet = S.empty("cabinet", (-.45, .25, top))
    S.box("cabinet", (2.7, 1.3, .30), M.cast(), cabinet, (0, 0, .15), .03, .08)
    S.box("back", (2.7, .30, 1.72), M.cast(), cabinet, (0, .50, 1.02), .03)
    S.box("cabinet line", (2.704, 1.304, .012), M.signal_orange(), cabinet, (0, 0, .24), .001, .08)
    S.box("hood", (2.7, .86, .10), M.cast(), cabinet, (0, .22, 1.84), .03)
    for s in (-1, 1):
        S.box("cross", (.30 if s > 0 else .10, .012, .10 if s > 0 else .30), M.signal_orange(), cabinet, (0, .342, 1.58), .004)
    names, cells = ("BLOOD", "HEART", "SCANS", "NOTES", "DRUGS"), []
    for k, words in enumerate(names):
        x = (k - 2) * .50
        S.ringed("socket", .175, .215, .29, .38, M.titanium("turned"), cabinet, (x, -.25, 0), sides=80)
        cell = S.empty("cell", (x, -.25, .32), cabinet)
        S.ringed("tube", .135, .148, .06, .86, M.pane(.94), cell, sides=80)
        S.rod("cell foot", .160, 0, .08, metal, cell, sides=72)
        S.rod("cell cap", .160, .84, .98, dark, cell, sides=72)
        S.ringed("cap line", .1605, .164, .90, .915, M.signal_orange(), cell, c=.001, sides=72)
        for j in range(3):  # the records: thin plates with something written on them
            plate = S.box("record", (.17, .010, .62), M.platinum(), cell, (0, (j - 1) * .055, .46), .003)
        writing = S.many("writing", [S.block((.11 * (.5 + .5 * ((i * 7 + k * 3) % 5) / 4), .002, .012), (0, -.0615, .24 + i * .05)) for i in range(9)], M.lamp(f"writing {k}", M.ORANGE, .12), cell)
        S.box("label", (.44, .012, .13), M.anodized(), cabinet, (x, -.652, .125), .004)
        S.letters(words, .078, M.plain("#F1F0EB", .5), I.face(cabinet, (x, -.6595, .097)), style="strong", deep=.004, track=.03)
        jaws = []
        for s in (-1, 1):
            jaw = S.empty("jaw", (x, -.25, .62), cabinet)
            band = S.mesh("jaw", *jaw_shape(s), M.dark_steel(), jaw, angle=40)
            S.soften(band, .006)
            jaws.append((jaw, s))
        lamp = I.lens_lamp(I.face(cabinet, (x, .34, 1.26)), r=.035)
        ok = I.lens_lamp(I.face(cabinet, (x, .3395, 1.26)), r=.0352, color=M.GREEN)
        cells.append((cell, writing, jaws, lamp, ok, x))
    # the patient's key on the right
    lock = S.empty("lock", (1.42, -.52, top))
    S.box("lock body", (.62, .62, .62), M.dark_steel("x"), lock, (0, 0, .31), .03, .06)
    S.letters("PATIENT", .085, M.plain("#F1F0EB", .5), I.face(lock, (0, -.3115, .10)), style="strong", deep=.004, track=.05)
    front = I.face(lock, (0, -.31, .38))
    S.ringed("escutcheon", .10, .17, 0, .04, M.titanium("turned"), front, sides=80)
    S.rod("plug", .10, 0, .03, M.brass(), front, sides=64)
    key = S.empty("key", (0, 0, 0), front)
    S.box("key blade", (.10, .024, .30), M.brass(), key, (0, 0, .10), .003)
    S.plate("key bow", S.rounded(.30, .22, .10), .035, M.signal_orange(), holder := S.empty("bow", (0, 0, .33), key), bevel=.010)
    holder.rotation_euler = (TAU / 4, 0, 0)
    S.tubes("cable", [S.curve((1.42, -.20, top + .3), (1.42, .3, top + .3), (1.35, .55, top + .25), (.95, .55, top + .2))], .03, M.rubber(), sides=14)
    pulse = S.tubes("signal", [S.dense(S.bend([(1.42 - .32, -.45, top + .012), (1.04, -.75, top + .012), (-1.6, -.75, top + .012)], .06))], .014, M.pulse("signal", M.ORANGE, .05, 1.5, stay=.86), when=[(.23, .10)])
    chosen = 1  # the record that is asked for

    def at(t):
        M.tell(t)
        push = hold(.04, .11, .90, .97, t)
        key.location.z = .30 * (1 - push)
        key.rotation_euler.z = math.radians(-90) * hold(.13, .22, .80, .88, t)
        for k, (cell, writing, jaws, lamp, ok, x) in enumerate(cells):
            free = k == chosen
            open_ = hold(.32, .37, .76, .81, t) if free else 0
            for jaw, s in jaws:
                jaw.location.x = x + s * .10 * open_
            up = hold(.38, .52, .62, .76, t) if free else 0
            cell.location.z = .32 + .62 * up
            cell.rotation_euler.z = TAU * ease(.40, .74, t) if free else 0
            M.glow(writing, .10 + 1.4 * up)
            lit = free and .34 < t < .81
            S.show(lamp, not lit), S.show(ok, lit)
            M.glow(lamp, .7), M.glow(ok, 1.5)
        eye.move(2.0 * wave(t), .7 * wave(t, 1, .25), 0)
    return at


def jaw_shape(s, r1=.166, r2=.228, h=.09, steps=30):
    """Half of a clamp: a thick arc. s: which side."""
    points, faces = [], []
    for a in np.linspace(-1.36, 1.36, steps):
        for r, z in ((r1, -h / 2), (r2, -h / 2), (r2, h / 2), (r1, h / 2)):
            points.append((s * r * math.cos(a), r * math.sin(a) * s, z))
    for i in range(steps - 1):
        for j in range(4):
            faces.append((4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j))
    return points, [f[::-1] for f in faces] + [(0, 1, 2, 3), tuple(4 * steps - 1 - j for j in range(4))]


# ---- Valtrix: a machine that measures --------------------------------------------------------------------------

@film(CARD, 8, 10, 36, CUTS)
def valtrix(cut):
    theme, eye, light = I.stage(cut, -14, 24, 9.9, (0, -.05, .92), 62, stop=.28, focus=(0, -.4, .9), size=2.8, seed=112)
    I.plinth(4.0, 2.9, .24, "VALTRIX", at=(0, -.05, 0), size=.14)
    top, nx, ny, gap = .30, 13, 7, .235
    S.box("block", (nx * gap + .22, ny * gap + .22, .16), M.dark_steel("x"), None, (0, .16, top + .08), .016, .05)
    S.box("block line", (nx * gap + .224, ny * gap + .224, .012), M.signal_orange(), None, (0, .16, top + .05), .001, .05)
    dice = random.Random(3)
    posts = []
    for i in range(nx):
        for j in range(ny):
            x, y = (i - (nx - 1) / 2) * gap, .16 + (j - (ny - 1) / 2) * gap
            post = S.empty("post", (x, y, top + .16))
            if posts:
                for part in posts[0][0].children:
                    S.copy(part, part.location, post)
            else:
                S.rod("post", .078, -.62, .0, M.titanium("turned"), post, sides=48, c=.012)
                S.ringed("post ring", .0785, .082, -.05, -.035, M.void(), post, c=.001, sides=48)
            cap = S.rod("cap", .060, .0, .006, M.lamp(f"cap {i} {j}", M.ORANGE, 0), post, sides=40, c=.001)
            posts.append((post, cap, i, j, dice.random()))
    bridge = S.empty("bridge", (0, .16, top))
    deep = ny * gap / 2 + .28
    for s in (-1, 1):
        S.rod("rail", .028, -1.82, 1.82, M.steel(), None, (0, .16 + s * deep, top + .10), (1, 0, 0))
        for x in (-1.82, 1.82):
            S.box("rail end", (.10, .10, .20), M.titanium(), None, (x, .16 + s * deep, top + .08), .01)
        S.box("leg", (.13, .08, 1.22), M.cast(), bridge, (0, s * deep, .70), .014)
        S.box("shoe", (.26, .14, .12), M.cast(), bridge, (0, s * deep, .12), .016)
    S.box("beam", (.18, 2 * deep + .14, .15), M.cast(), bridge, (0, 0, 1.33), .018)
    S.box("beam line", (.184, 2 * deep + .144, .012), M.signal_orange(), bridge, (0, 0, 1.30), .001)
    head = S.empty("head", (0, 0, 1.20), bridge)
    S.box("carriage", (.24, .30, .22), M.anodized(), head, (0, 0, .02), .016, .03)
    probe = S.empty("probe", (0, 0, 0), head)
    S.rod("quill", .040, -.42, .20, M.steel(), probe)
    S.rod("probe rod", .010, -.62, -.40, M.titanium(), probe, sides=20)
    S.ball("ruby", .026, M.lamp("ruby", M.ORANGE, 1.5), probe, (0, 0, -.63), 4)
    needle = I.gauge(.30, I.face(None, (-1.46, -1.22, .62), 20), words="VALUE", marks=("", "", "", "", ""), warm=2)
    S.box("gauge foot", (.34, .20, .10), M.titanium(), None, (-1.46, -1.18, .34), .012)
    show = I.Flaps(("ANALYSE", "MONITOR"), .20, I.face(None, (.42, -1.22, .47), 16), colors=[M.lamp("word", M.PORCELAIN, .75)] * 2)
    S.box("display foot", (1.5, .24, .06), M.titanium("x"), None, (.42, -1.18, .33), .012, .04)
    stops = [(1, 5), (4, 2), (6, 5), (9, 1), (11, 4)]

    def high(i, j, own, t):
        """The posts rise and fall like a landscape that comes round again."""
        return .30 + .13 * math.sin(i * .55 + TAU * t) + .10 * math.sin(j * .8 - TAU * t + i * .3) + .05 * math.sin(TAU * (2 * t + own))

    def at(t):
        level = {}
        for post, cap, i, j, own in posts:
            level[i, j] = high(i, j, own, t)
            post.location.z = top + .16 + level[i, j]
        way, n = [], len(stops)
        slot = .80 / n
        touched = {}
        for k, (i, j) in enumerate(stops):
            a = .06 + k * slot
            touched[i, j] = hold(a + slot * .50, a + slot * .56, .90, .96, t)
            way += [(a + slot * .34, (i - (nx - 1) / 2) * gap, (j - (ny - 1) / 2) * gap), (a + slot * .78, (i - (nx - 1) / 2) * gap, (j - (ny - 1) / 2) * gap)]
        home = (-1.55, 0)
        x, y = route([(0, *home), (.05, *home), *way, (.975, *home), (1, *home)], t)
        bridge.location.x, head.location.y = x, y
        down = 0
        for k, (i, j) in enumerate(stops):
            a = .06 + k * slot
            near = hold(a + slot * .36, a + slot * .50, a + slot * .62, a + slot * .76, t)
            down += near * (1.20 - .16 - level[i, j] - .655 - .012)
        probe.location.z = -down
        for post, cap, i, j, own in posts:
            M.glow(cap, 1.5 * touched.get((i, j), 0))
        I.point(needle, .42 + .22 * wave(t) + .08 * wave(t, 3, .2))
        show.at(ease(.44, .54, t) + 3 * ease(.93, .998, t))
        eye.move(2.0 * wave(t), .7 * wave(t, 1, .25), 0)
    return at


# ---- DisasterReliefRail: aid on a track with glass walls ----------------------------------------------------------

@film(CARD, 8, 10, 36, CUTS)
def disasterreliefrail(cut):
    theme, eye, light = I.stage(cut, 14, 28, 9.7, (0, -.05, .62), 62, stop=.28, focus=(0, -.5, .8), size=2.8, seed=123)
    I.plinth(4.4, 3.0, .24, "DISASTER RELIEF RAIL", at=(0, -.05, 0), size=.12)
    top = .36
    S.box("table", (4.1, 2.56, .06), M.anodized(), None, (0, .06, .33), .012, .06)
    steel, copper = M.steel(), M.copper()
    # an oval line, all of it in view
    b_, straight = .80, .95
    count = 400
    loop = []
    for k in range(count):
        u = k / count * (4 * straight + TAU * b_)
        if u < 2 * straight:
            loop.append((-straight + u, -b_))
        elif u < 2 * straight + math.pi * b_:
            q = (u - 2 * straight) / b_ - TAU / 4
            loop.append((straight + b_ * math.cos(q), b_ * math.sin(q)))
        elif u < 4 * straight + math.pi * b_:
            loop.append((straight - (u - 2 * straight - math.pi * b_), b_))
        else:
            q = (u - 4 * straight - math.pi * b_) / b_ + TAU / 4
            loop.append((-straight + b_ * math.cos(q), b_ * math.sin(q)))
    loop = np.array(loop) + (0, .06)
    total = 4 * straight + TAU * b_

    def spot(f):
        k = (f % 1) * count
        i, j = int(k) % count, (int(k) + 1) % count
        p = loop[i] * (1 - k % 1) + loop[j] * (k % 1)
        d = loop[j] - loop[i]
        return p, math.atan2(d[1], d[0])

    d = np.roll(loop, -1, 0) - np.roll(loop, 1, 0)
    normal = np.stack([-d[:, 1], d[:, 0]], 1) / np.linalg.norm(d, axis=1, keepdims=True)
    for s in (-1, 1):
        side = loop + normal * s * .10
        S.tubes("rail", [np.column_stack([np.vstack([side, side[:2]]), np.full(count + 2, top + .06)])], .014, steel, sides=10)
    S.many("sleepers", [S.block((.035, .30, .022), (*loop[k], top + .022), math.atan2(d[k][1], d[k][0])) for k in range(0, count, 8)], M.dark_steel(), None, .003)
    S.tubes("ledger", [S.dense(np.column_stack([np.vstack([loop, loop[:1]]), np.full(count + 1, top + .03)]), .03)], .008, M.pulse("ledger", M.ORANGE, .10, 1.4, .30), when=[(0, 1)])
    # the fund: a glass tower that fills the wagons
    fund = S.empty("fund", (-.55, -b_ + .06, top))
    for x in (-.24, .24):
        for y in (-.24, .24):
            S.box("tower post", (.045, .045, 1.02), M.titanium("z"), fund, (x, y, .51), .008)
    S.box("tower floor", (.56, .56, .05), M.cast(), fund, (0, 0, .56), .012)
    S.box("tower roof", (.60, .60, .07), M.cast(), fund, (0, 0, 1.03), .016)
    S.box("tower line", (.604, .604, .012), M.signal_orange(), fund, (0, 0, 1.01), .001)
    for s in (-1, 1):
        S.box("tower glass", (.42, .012, .42), M.pane(.94), fund, (0, s * .24, .79), 0)
        S.box("tower glass", (.012, .42, .42), M.pane(.94), fund, (s * .24, 0, .79), 0)
    dice = random.Random(6)
    S.many("parcels", [S.block((.105, .105, .105), ((i - 1) * .12, (j - 1) * .12, .645 + k * .112), dice.uniform(-.1, .1)) for i in range(3) for j in range(3) for k in range(2 if (i + j) % 2 else 3)], M.plain("#C98A4B", .7, grain=.3), fund, .006)
    chute = S.empty("chute", (0, 0, .535), fund)
    S.box("hatch", (.22, .22, .02), M.signal_orange(), chute, bevel=.003)
    # three places that receive
    places = []
    for f, name in ((.44, "1"), (.60, "2"), (.79, "3")):
        p, a = spot(f)
        n_ = np.array((math.sin(a), -math.cos(a)))
        q = p + n_ * .42
        home = S.empty("home", (*q, top))
        home.rotation_euler.z = a
        S.box("platform", (.62, .38, .09), M.titanium("x"), home, (0, 0, .045), .012, .03)
        S.box("hut", (.26, .20, .20), M.platinum(), home, (-.14, -.05, .19), .010, .02)
        S.plate("roof", [(-.17, 0), (.17, 0), (0, .12)], .25, M.anodized(), r_ := S.empty("roof", (-.14, -.05, .29), home), bevel=.006)
        r_.rotation_euler = (TAU / 4, 0, 0)
        lamp = S.box("hut light", (.09, .008, .10), M.lamp(f"home {name}", M.ORANGE, 0), home, (-.14, .054, .18), 0)
        beacon = I.lens_lamp(S.empty("beacon", (.20, -.10, .09), home), r=.038, color=M.GREEN)
        parcel = S.box("aid", (.11, .11, .11), M.plain("#C98A4B", .7, grain=.3), home, (.13, .08, .145), .006)
        places.append((f, lamp, beacon, parcel, home))
    # the wagon: glass sides, so everyone can see what is in it
    wagon = S.empty("wagon", (0, 0, 0))
    S.box("wagon floor", (.42, .24, .04), M.dark_steel(), wagon, (0, 0, .06), .008, .03)
    S.box("wagon line", (.424, .244, .010), M.signal_orange(), wagon, (0, 0, .05), .001, .03)
    for s in (-1, 1):
        S.box("wagon glass", (.40, .008, .13), M.pane(.94), wagon, (0, s * .112, .145), 0)
        S.box("wagon glass", (.008, .224, .13), M.pane(.94), wagon, (s * .20, 0, .145), 0)
        for x in (-1, 1):
            S.box("wagon post", (.014, .014, .15), steel, wagon, (x * .20, s * .112, .145), .002)
    wheels = []
    for x in (-.13, .13):
        for s in (-1, 1):
            w = S.empty("wheel", (x, s * .10, .035), wagon)
            S.rod("wheel", .042, -.012, .012, steel, w, axis=(0, 1, 0), sides=40)
            S.box("wheel mark", (.05, .026, .010), M.signal_orange(), w, (0, 0, 0), 0)
            wheels.append(w)
    load = [S.box("load", (.105, .105, .105), M.plain("#C98A4B", .7, grain=.3), wagon, ((k - 1) * .122, 0, .135), .006) for k in range(3)]
    lantern = S.ball("lantern", .022, M.lamp("lantern", M.ORANGE, 1.6), wagon, (.215, 0, .10), 3)
    first = (.95 - .55) / total  # where the tower stands on the line

    def at(t):
        M.tell(t)
        stops = [(0, first), (.17, first), (.33, .44), (.40, .44), (.50, .60), (.57, .60), (.68, .79), (.75, .79), (.96, 1 + first), (1, 1 + first)]
        f = route(stops, t)[0]
        p, a = spot(f)
        wagon.location, wagon.rotation_euler.z = (*p, top + .055), a
        for w in wheels:
            w.rotation_euler.y = f * total / .042
        chute.location.x = .24 * hold(.02, .05, .13, .16, t)
        for k, box in enumerate(load):
            own = .05 + k * .028
            fall = ease(own, own + .035, t)
            gone = (.40, .57, .75)[2 - k] - .045
            box.location.z = .135 + .34 * (1 - fall)
            S.show(box, own < t < gone)
        for (f0, lamp, beacon, parcel, home), arrive in zip(places, (.355, .525, .705)):
            k = hold(arrive, arrive + .03, .93, .97, t)
            S.show(parcel, k >= .02)
            parcel.location.z = .145 + .10 * (1 - k)
            M.glow(lamp, 1.5 * k), M.glow(beacon, 1.5 * k)
        eye.move(2.0 * wave(t), .7 * wave(t, 1, .25), 0)
    return at

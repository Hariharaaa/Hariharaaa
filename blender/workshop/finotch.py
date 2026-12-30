"""Finotch: an arm slides a MacBook into place, the lid opens and the notch goes to work."""
import math
from pathlib import Path

import instruments as I
import lighting
import materials as M
import shapes as S
from animation import ease, film, hold, mix, wave
from mathutils import Vector
from robotic_arm import Arm

SHEET, FRAMES, COLUMNS = Path(__file__).parent / "textures/finotch.png", 120, 10  # the same numbers as in scripts/draw_textures.py
KEYS = ([("esc", 1.5), *[("", 1)] * 12, ("", 1)], [*[(c, 1) for c in "`1234567890-="], ("", 1.5)], [("", 1.5), *[(c, 1) for c in "QWERTYUIOP[]"], ("", 1)],
        [("", 1.75), *[(c, 1) for c in "ASDFGHJKL;'"], ("", 1.75)], [("", 2.3), *[(c, 1) for c in "ZXCVBNM,./"], ("", 2.2)], [("", 1), ("", 1), ("", 1), ("", 1.25), ("", 5), ("", 1.25), ("", 1), ("", 1), ("", 1), ("", 1)])


def display():
    """The screen: one frame of the sheet at a time, behind glass that mirrors the room a little."""
    material, n, end = M.blank("display")
    slide = n("ShaderNodeMapping", named={"Vector": n("ShaderNodeTexCoord", out=2), "Scale": (1 / COLUMNS, COLUMNS / FRAMES, 1)})
    slide.node.name = "slide"
    picture = n("ShaderNodeTexImage", slide)
    picture.node.image = M.bpy.data.images.load(str(SHEET), check_existing=True)
    power = n("ShaderNodeValue")
    power.node.name = "power"
    return M.finish(material, n, end, Base_Color=(.003, .003, .004, 1), Roughness=.09, Coat_Weight=.5, Coat_Roughness=.02, Emission_Color=picture, Emission_Strength=power)


def macbook():
    """Built from the outside in: a brushed body, a black well with every key in its row, a trackpad, and a lid on a real hinge."""
    laptop = S.empty("laptop")
    metal = M.metal("#B4B8BE", .30, "fine", .035)
    S.plate("base", S.rounded(3.2, 2.2, .17), .105, metal, laptop, (0, -1.1, .0525), .028, 4)
    S.plate("notch for a finger", S.rounded(.44, .05, .024), .02, M.void(), laptop, (0, -2.196, .100), .002)
    S.plate("well", S.rounded(2.72, 1.06, .05), .008, M.plain("#0A0B0D", .55), laptop, (0, -.70, .1035), .002)
    key, ink = M.plain("#14161A", .5, grain=.05), M.lamp("key letters", "#E8E6E2", .5)
    pitch = 2.66 / 14.5
    y = -.232
    for row, keys in enumerate(KEYS):
        high = pitch * (.62 if row == 0 else .98)
        step = 2.66 / sum(w for _, w in keys)
        x = -1.33
        for c, w in keys:
            wide = w * step
            S.plate("key", S.rounded(wide * .0 + wide - .020, high - .020, .018, 4), .020, key, laptop, (x + wide / 2, y - high / 2, .118), .004, 2)
            if len(c) == 1:
                S.letters(c, .062, ink, laptop, (x + wide / 2, y - high / 2 - .022, .1285), "text", .001)
            x += wide
        y -= high
    S.plate("trackpad", S.rounded(1.20, .74, .045), .006, M.metal("#A6AAB1", .38, "fine", .02), laptop, (0, -1.74, .1045), .003)
    for s in (-1, 1):
        S.many("speaker", [S.block((.010, .010, .002), (s * (1.43 + (k % 4) * .024), -.22 - k // 4 * .024, .1058)) for k in range(150)], M.void(), laptop)
    hinge = S.empty("hinge", (0, .0, .115), laptop)
    S.rod("hinge bar", .034, -1.18, 1.18, M.plain("#15171A", .4), laptop, (0, -.002, .098), (1, 0, 0))
    S.plate("lid", S.rounded(3.2, 2.12, .15), .052, metal, hinge, (0, 1.075, -.026), .018, 4)
    S.plate("bezel", S.rounded(3.13, 2.05, .12), .010, M.plain("#040506", .14, coat=.5), hinge, (0, 1.075, .004), .003)
    material, w, h = display(), 1.515, 1.515 * 470 / 744
    S.mesh("display", [(-w, 1.085 - h, .0095), (w, 1.085 - h, .0095), (w, 1.085 + h, .0095), (-w, 1.085 + h, .0095)], [(0, 1, 2, 3)], material, hinge, uv=[(0, 0), (1, 0), (1, 1), (0, 1)], smooth=False)
    S.plate("logo", S.rounded(.36, .12, .06), .004, M.platinum(), hinge, (0, 1.075, -.0535), .001)
    return laptop, hinge, material


@film((1200, 700), 12, 10, 44, ("dark", "light"))
def finotch(cut):
    theme, eye, light = I.stage(cut, -10, 14, 11.4, (.18, -.55, 1.13), 62, stop=.30, focus=(0, -.35, 1.3), size=2.8, seed=21)
    # a measuring table with stops and soft feet
    I.plinth(4.5, 3.0, .20, "FINOTCH", at=(0, -.95, 0), size=.115)
    top = .26
    S.box("mat", (4.2, 2.7, .02), M.rubber(), None, (0, -.95, top + .01), .004, .06)
    S.many("scale", [S.block((.005, .06 if k % 5 else .11, .002), (-1.9 + k * .05, -2.24, top + .021)) for k in range(77)], M.lamp("scale", M.PORCELAIN, .4))
    for x in (-1.3, 1.3):
        for y in (-.35, -1.65):
            S.rod("foot", .10, 0, .115, M.titanium("turned"), None, (x, y, top + .02))
            S.rod("foot pad", .085, 0, .125, M.rubber(), None, (x, y, top + .02))
    for y in (-.45, -1.55):  # stops with a sprung roller
        S.box("stop", (.16, .22, .27), M.dark_steel(), None, (-1.86, y, top + .14), .014)
        S.rod("stop roller", .045, -.07, .07, M.signal_orange(), None, (-1.755, y, top + .19), (0, 0, 1))
        S.rod("stop screw", .022, -.06, .20, M.steel(), None, (-1.98, y, top + .19), (1, 0, 0))
    laptop, hinge, material = macbook()
    arm = Arm((3.05, .55, 0), math.pi, "gripper")
    picture = material.node_tree.nodes["slide"].inputs["Location"]
    glow = lighting.softbox("screen light", (0, -.42, 1.4), (0, -1.6, .3), (2.6, 1.4), 0, "#FFB488", seen=False)
    high, edge = top + .145, 1.60

    def at(t):
        frame = round(t * FRAMES) % FRAMES
        picture.default_value = (frame % COLUMNS / COLUMNS, 1 - (frame // COLUMNS + 1) * COLUMNS / FRAMES, 0)
        # it slides in against the stops, and at the end the arm draws it back to where it began
        off = .62 * (1 - ease(.015, .085, t) + ease(.955, 1.0, t))
        laptop.location = (off, .0, high)
        shut = 1 - hold(.125, .235, .885, .945, t)
        hinge.rotation_euler.x = math.radians(72 + 108 * shut)
        on = hold(.155, .20, .895, .92, t)
        material.node_tree.nodes["power"].outputs[0].default_value = 1.25 * on
        glow.data.energy = 9 * on * (1.0 if theme == "dark" else .3)
        held = Vector((edge + off + .03, -1.15, high + .075))
        apart, away = held + Vector((.42, 0, .05)), Vector((2.05, -.95, 1.92))
        k, far = ease(.088, .115, t) - ease(.920, .948, t), ease(.105, .20, t) - ease(.83, .93, t)
        where = Vector(mix(mix(held, apart, k), away, far))
        arm.reach(where, (Vector((-1, 0, 0)) * (1 - far) + Vector((-.45, -.1, -1)) * far).normalized(), (0, 0, 1), math.radians(90) * (1 - far))
        arm.grip(.105 + .05 * k)
        eye.move(2.4 * wave(t, 1, .1), .7 * wave(t), -.75 * hold(.24, .36, .80, .93, t), (0, 0, .03 * hold(.24, .36, .80, .93, t)))
    return at

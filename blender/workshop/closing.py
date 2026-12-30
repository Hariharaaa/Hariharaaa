"""The last thing on the page: back at the first machine. The robots look it over once more, and it prints a card.

Twelve seconds. The card goes back in, both arms check the core with their lights, the gears turn, the iris opens, and a new card comes out.
The arms return to where they stand by, and one orange lamp stays on.
"""
import math

import camera
import instruments as I
import lighting
import materials as M
import shapes as S
from animation import ease, film, hold, route, wave
from build_workshop import bench, hall
from hero import FRONT, MIDDLE, lamps, machines, spot
from mathutils import Vector
from mechanical_core import Core

CUTS = {"wide": dict(size=(1200, 720), yaw=9, pitch=9, far=14.3, look=(-.72, 0, 1.68), lens=62, shift=(0, 0), card=(-2.62, -2.30), turn=9),
        "tall": dict(size=(720, 1000), yaw=7, pitch=14, far=14.9, look=(0, -.6, 1.62), lens=62, shift=(0, 0), card=(.0, -2.86), turn=5)}
CUTS |= {f"{name}-light": shot for name, shot in CUTS.items()}
CARD_W, CARD_H = 2.30, 1.30


def printer(x, y, turn):
    """A small machine that pushes a metal card out of its top. Returns the card and the two lamps."""
    base = S.empty("printer", (x, y, 0))
    base.rotation_euler.z = math.radians(turn)
    S.box("printer foot", (CARD_W + .60, .84, .06), M.anodized(), base, (0, 0, .03), .012, .08)
    S.box("printer body", (CARD_W + .44, .70, .42), M.dark_steel("x"), base, (0, 0, .27), .03, .07)
    S.box("printer line", (CARD_W + .444, .704, .016), M.signal_orange(), base, (0, 0, .14), .002, .074)
    S.box("printer top", (CARD_W + .30, .44, .05), M.titanium("x"), base, (0, .02, .50), .014, .04)
    S.box("printer slot", (CARD_W + .06, .09, .006), M.void(), base, (0, .02, .5265), 0)
    for s in (-1, 1):
        S.rod("press roller", .050, -CARD_W / 2, CARD_W / 2, M.rubber(), base, (0, .02 + s * .085, .545), (1, 0, 0))
        S.box("roller end", (.08, .30, .12), M.titanium(), base, (s * (CARD_W / 2 + .07), .02, .56), .012)
    front = I.face(base, (0, -.351, .27))
    S.screws("printer screws", [(a * (CARD_W / 2 + .13), b * .13, 0) for a in (-1, 1) for b in (-1, 1)], .024, M.steel(), M.void(), front)
    S.many("vents", [S.block((.024, .15, .004), (-.95 + k * .065, .0, .001)) for k in range(12)], M.void(), front)
    busy, ready = I.lens_lamp(front, (.72, 0, 0), .040, M.AMBER), I.lens_lamp(front, (.92, 0, 0), .040, M.ORANGE)
    line = S.box("print head", (CARD_W + .02, .012, .010), M.lamp("print head", M.ORANGE, 0), base, (0, -.075, .60), 0)
    card = I.face(base, (0, .02, .56), 7)
    middle = S.empty("card", (0, CARD_H / 2, 0), card)
    S.plate("card", S.rounded(CARD_W, CARD_H, .05), .030, M.plain("#D6D8DB", .36, grain=.10), middle, bevel=.006)
    ink, z, left = M.plain("#0B0D10", .6), .0152, -CARD_W / 2 + .14
    S.letters("Harihara Srinivas T", .205, ink, middle, (left, .335, z), "display", .003, -.01, "start")
    S.letters("AI Systems Engineer • Full-Stack Developer", .086, M.plain("#B5380C", .5), middle, (left, .185, z), "strong", .003, 0, "start")
    S.many("rule", [S.block((CARD_W - .28, .006, .003), (0, .095, z))], ink, middle)
    S.letters("“Have an interesting problem?", .104, ink, middle, (left, -.115, z), "text", .003, 0, "start")
    S.letters("Let’s build something together.”", .104, ink, middle, (left, -.275, z), "text", .003, 0, "start")
    S.many("mark", [S.block((.20, .020, .003), (left + .10, -.47, z))], M.signal_orange(), middle)
    return middle, busy, ready, line


@film({cut: shot["size"] for cut, shot in CUTS.items()}, 12, 12, 44, tuple(CUTS))
def closing(cut="wide"):
    shot, theme = CUTS[cut], "light" if "light" in cut else "dark"
    dark = theme == "dark"
    lighting.studio(theme, .15 if dark else 0)
    bench(theme)
    rows = hall(theme)
    base, core, left, right = machines(("scanner", "scanner"))
    light = lamps(base, core, left, right, theme)
    x, y = shot["card"]
    card, busy, ready, head = printer(x, y, shot["turn"])
    lighting.softbox("card light", (x - 1.6, y - 3.4, 3.4), (x, y, 1.0), (1.6, 1.0), 120 if dark else 40, "#FFEEDC", seen=False)
    eye = camera.Camera(shot["yaw"], shot["pitch"], shot["far"], shot["look"], shot["lens"], shot["shift"], stop=.16, focus=(0, -1.2, MIDDLE))
    strong = light["top"].data.energy
    rest = Vector((-1.62, -1.10, 3.30)), Vector((1.62, -1.10, 3.30))  # where the arms stand by
    first, second = [spot(1.30, math.radians(a), .85) for a in (150, 196, 214)], [spot(1.30, math.radians(a), .85) for a in (30, -16, -34)]

    def at(t):
        M.tell(t)
        for k, row in enumerate(rows):
            M.glow(row, 1.05 + .30 * wave(t, 1, k * .1))
        # the core: closed while it is looked at, then it opens
        iris = 1 - hold(.05, .15, .50, .64, t)
        heart = .28 + .72 * (1 - hold(.05, .16, .48, .64, t))
        core.at(Core.TURNS * ease(.02, .98, t), iris, .05 + .95 * heart + .04 * wave(t, 6) * heart, math.radians(60) * ease(.05, .95, t), -math.radians(48) * hold(.08, .30, .60, .92, t), [1] * 6, 1)
        out = 1 - hold(.045, .125, .60, .84, t)  # how far the card is
        light["heart"].data.energy, light["plate"].data.energy = 300 * heart, 70 * (1 - out if "tall" in cut else 1)  # there the card stands in this lamp, which would wash its words out
        light["top"].data.energy, light["scan"].data.energy = strong, 0
        # the arms look it over, one on each side
        for arm, home, stops, late in ((left, rest[0], first, 0), (right, rest[1], second, .03)):
            route_ = [(0, *home), (.06 + late, *home), (.18 + late, *stops[0]), (.24 + late, *stops[0]), (.34 + late, *stops[1]), (.38 + late, *stops[1]), (.46 + late, *stops[2]), (.50 + late, *stops[2]), (.66 + late, *home), (1, *home)]
            here = Vector(route(route_, t))
            near = hold(.06 + late, .18 + late, .50 + late, .66 + late, t)
            s = 1 if arm is left else -1
            aim = (Vector((s * .42, 1, -.28)) * (1 - near) + (Vector((0, 0, MIDDLE)) - here).normalized() * near).normalized()
            tool, arm.tool = arm.tool, .24  # reach() is told where the lens is, not what it looks at
            arm.reach(here, aim)
            arm.tool = tool
        # the card
        card.location.y = CARD_H / 2 - (CARD_H + .10) * (1 - out)
        S.show(card, out > .004)
        M.glow(head, 1.6 * hold(.57, .60, .83, .86, t))
        M.glow(busy, .08 + 1.3 * hold(.55, .58, .83, .86, t))
        M.glow(ready, 1.4)
        eye.move(1.3 * wave(t), .5 * wave(t, 1, .2), 0)
    return at

"""The HST sculpture. Its shape is the one in scripts/draw_mark.py: five bundles of wire, and one of them is lit."""
import math
import random

import bpy

import lighting
import materials
import shapes
from draw_mark import R, frames, tubes

UNIT = .01  # the mark is 280 units tall, so 2.8 metres here
WIRES = 22
LAY = .0021  # how much a bundle twists along its length, like rope
SECONDS, RATE = 7, 15


def world(x, y, z=0.0):
    """The mark stands on the floor: its y is up, its z comes towards us."""
    return x * UNIT, -z * UNIT, (y + 140) * UNIT


def strands(path, wires=WIRES, seed=1, size=R):
    """One bundle as separate cables, touching each other round a hidden core."""
    dice = random.Random(seed)
    ring = size / (1 + math.sin(math.pi / wires))
    points = frames(path)
    out = []
    for w in range(wires):
        loose, drift = dice.uniform(-.35, .25), dice.uniform(-.012, .012)
        track = []
        for x, y, tx, ty, far in points:
            a = math.tau * w / wires + far * LAY + drift * math.sin(far / 40 + w)
            r = ring + loose
            track.append((x - ty * math.cos(a) * r, y + tx * math.cos(a) * r, math.sin(a) * r))
        out.append(track)
    return out, size - ring


def ferrule(at, way, material, long=15, wide=1.13, turns=96):
    """A machined sleeve on the end of a bundle: chamfered, with one groove cut into it."""
    r, u = R * wide * UNIT, UNIT
    profile = [(-long * u, r * .90), (-long * u, r * .985), (-(long - .7) * u, r), (-9.6 * u, r), (-9.2 * u, r * .975), (-8.2 * u, r * .975), (-7.8 * u, r), (-.8 * u, r), (0, r * .97), (0, r * .84), (-2.2 * u, r * .80), (-2.2 * u, r * .52), (-1.2 * u, r * .49), (-1.2 * u, r * .20), (-2.4 * u, r * .16), (-2.4 * u, r * .02)]
    x, y, z = world(*at)
    return shapes.turned("ferrule", profile, material, (x, y, z), (way[0], 0, way[1]), turns)


def sculpture(theme, fine=1, sides=10, turns=96):
    """Builds the mark and returns the material of the crossbar, so its light can be turned up and down.

    `fine`, `sides` and `turns` make a lighter copy for the web.
    """
    steel, sleeve, core, lit = materials.cable(color="#A6A8AD" if theme == "dark" else "#8D8F95"), materials.brushed("sleeve", "#BDBBB7" if theme == "dark" else "#9A9A9C", .26, (240, 240, 4)), materials.matte("core", "#050506", .9), materials.ember("crossbar", 1.0)
    parts = []
    for i, tube in enumerate(tubes()):
        path, call = tube["path"], tube["name"] == "call"
        size = R * .84 if call else R
        if call:  # it stops at the skin of the H, inside the two sleeves
            path = [(x, y) for x, y in path if -246 + R * .8 < x < -112 - R * .8]
        if tube["name"] == "stem":
            path = [(x, min(y, 117 - R * .8)) for x, y in path if y < 117]
        if fine > 1:  # straight runs need few points, bends need more
            path = path[:-1:fine if tube["name"] == "one" else fine * 2] + path[-1:]
        runs, thick = strands(path, seed=i + 1, size=size)
        parts.append(shapes.tubes(tube["name"], [[world(*p) for p in run] for run in runs], thick * UNIT, lit if call else steel, sides))
        parts.append(shapes.tubes(tube["name"] + " core", [[world(x, y) for x, y in path]], (size - thick * 1.1) * UNIT, lit if call else core, 24))
    ends = [((-246, -140), (0, -1)), ((-246, 140), (0, 1)), ((-112, -140), (0, -1)), ((-112, 140), (0, 1)), ((168, -140), (0, -1)), ((262, 117), (1, 0))]
    start = frames(next(t["path"] for t in tubes() if t["name"] == "one"))[0]
    ends.append(((start[0], start[1]), (-start[2], -start[3])))
    parts += [ferrule((x + 3 * a, y + max(3 * b, 0)), (a, b), sleeve, turns=turns) for (x, y), (a, b) in ends]
    # where the crossbar meets the H, and where the stem of the T meets its bar
    parts += [ferrule((-246 + R * .86, 0), (-1, 0), sleeve, 9, .98, turns), ferrule((-112 - R * .86, 0), (1, 0), sleeve, 9, .98, turns), ferrule((168, 117 - R * .9), (0, 1), sleeve, 13, 1.1, turns)]
    return lit


def scene(theme, cut="wide"):
    """Returns a function that sets the scene for a moment `t` of the loop, from 0 to 1. t=0 is the still."""
    s = lighting.studio(theme, .15 if theme == "dark" else 0)
    dark = theme == "dark"
    lit = sculpture(theme)
    middle = (.08, 0, 1.4)
    lights = lighting.three_lights(theme, middle, 3.4, .40 if dark else .62)
    lighting.softbox("side", (6.5, -4.2, 2.2), middle, (.8, 4), 62 if dark else 90)
    lighting.floor(theme, (0, .1), 0, 1.6, 4.6, (.8, 1.25), .17 if dark else .3)
    sweep = lighting.softbox("sweep", (0, -3, 4), middle, (.34, 4.2), 0)
    if cut == "wide":
        s.render.resolution_x, s.render.resolution_y = 1440, 648
        eye = dict(pitch=9, far=15, look=(.08, 0, 1.32), lens=53, shift=(-.215, .012))
    else:
        s.render.resolution_x, s.render.resolution_y = 880, 1180
        eye = dict(pitch=9, far=15, look=(.08, 0, 1.32), lens=74, shift=(0, .152))
    glow = bpy.data.lights.new("glow", "POINT")  # what the crossbar throws onto the metal and the floor around it
    glow.color, glow.shadow_soft_size = materials.rgb(materials.VERMILION)[:3], .2
    spill = bpy.data.objects.new("glow", glow)
    spill.location, spill.visible_glossy = world(-179, 0, 44), False
    s.collection.objects.link(spill)
    base = 26
    seat = lighting.camera(base, **eye, stop=2.2, focus=(-.6, -.2, 1.4))
    level = lit.node_tree.nodes["level"].outputs[0]

    def at(t):
        turn = math.tau * t
        lighting.orbit(seat, base + 4.2 * math.sin(turn), eye["pitch"] + 1.1 * math.sin(turn * 2) * .5, eye["far"], eye["look"])
        # the light starts out over the S, crosses to the H and comes back the way it went
        a = math.radians(8 - 62 * math.sin(turn))
        lighting.aim(sweep, (middle[0] + 4.4 * math.sin(a), -4.0 * math.cos(a), 3.1), middle)
        sweep.data.energy = (170 if dark else 120) * (.8 + .2 * math.cos(turn))
        glow.energy = (14 if dark else 6) * (1 + .8 * (.5 - .5 * math.cos(turn)))
        level.default_value = (.62 if dark else .55) + (.5 if dark else .3) * (.5 - .5 * math.cos(turn)) ** 1.5
    at(0)
    return at

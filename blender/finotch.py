"""Finotch: a small laptop whose notch has opened into a panel, with the focus timer running."""
import math

import bpy

import architecture
import build_world
import lighting
import materials
import shapes


def scene(theme, cut="square"):
    dark = theme == "dark"
    s = lighting.studio(theme)
    middle = (0, 0, 1.0)
    lights = lighting.three_lights(theme, middle, 2.9, .40 if dark else .46)
    lights["top"].visible_glossy = dark
    lighting.floor(theme, (0, -.4), -.25, 2.6, 4.3, (1, 1.05), .18 if dark else .32)
    ground = shapes.turned("ground", [(-.10, 2.36), (-.02, 2.36), (0, 2.34), (0, .01)], materials.matte("ground", "#1B1E1C" if dark else "#DADCD8", .7, .1), (0, -.40, 0), sides=180)
    before = set(bpy.data.objects)
    build_world.bezel(dark, 2.36, .06, -.005, .24)
    for part in set(bpy.data.objects) - before:
        part.location.y = ground.location.y
    ring = [(2.02 * math.cos(math.radians(a)), 2.02 * math.sin(math.radians(a)) - .40) for a in (12, 24, 33, 47, 62, 80, 97, 118, 134, 146, 158, 171)]
    architecture.grove(dark, ring + [(x * .93, y * .96 + .08) for x, y in ring[1::3]], 8.5)
    metal = materials.brushed("aluminium", "#B9BABE" if dark else "#B2B3B8", .30, (120, 120, 120), .05, .2)
    bright = materials.brushed("bar", "#E8E8EA", .24, (90, 90, 90), .03, .1)
    screen = materials.principled("screen", Base_Color=materials.rgb("#08090B"), Roughness=.16, Coat_Weight=.5, Coat_Roughness=.05)
    panel = materials.principled("panel", Base_Color=materials.rgb("#0E1013"), Roughness=.36)
    key = materials.matte("key", "#15161A", .5)
    lit = materials.ember("timer", 1.15)

    # the base: keys and trackpad
    shapes.slab("base", 3.2, 2.1, .10, .16, metal, (0, -.72, .07), .03)
    shapes.slab("well", 2.66, .92, .02, .05, materials.matte("well", "#0C0D10", .6), (0, -.36, .1185), .004)
    for row in range(5):
        for k in range(13):
            shapes.slab("key", .172, .146, .022, .024, key, (-1.215 + k * .2025, -.02 - row * .175, .132), .006, 5)
    shapes.slab("trackpad", 1.12, .66, .012, .05, materials.brushed("trackpad", "#A5A6AA", .36, (90, 90, 90), .03, .1), (0, -1.33, .118), .004)

    # the lid, tipped back on its hinge
    hinge = bpy.data.objects.new("hinge", None)
    s.collection.objects.link(hinge)
    hinge.location, hinge.rotation_euler = (0, .32, .13), (math.radians(90 - 13), 0, 0)

    def up(thing, x, y, z, turn=0):
        """Places a part on the lid: x across, y up the screen, z out of it."""
        thing.parent, thing.location, thing.rotation_euler = hinge, (x, y, z), (0, 0, turn)
        return thing
    up(shapes.slab("lid", 3.2, 2.06, .06, .14, metal), 0, 1.03, -.02)
    up(shapes.slab("glass", 3.10, 1.96, .012, .10, screen, bevel=.004), 0, 1.03, .012)
    for k in range(9):  # a landscape in thin lines, so the screen isn't empty
        line = [(-1.44 + 2.88 * i / 90, .30 + k * .062 + .16 * math.exp(-((i / 90 - .30 - .03 * k) / .13) ** 2) * (1 - k / 12) + .20 * math.exp(-((i / 90 - .72 + .02 * k) / .10) ** 2) * (1 - k / 12), 0) for i in range(91)]
        up(shapes.tubes("hill", [line], .0035, materials.lamp("hill", "#8D929C", .30), 6), 0, 0, .022)

    # the notch, open
    top = 1.99
    up(shapes.slab("open notch", 2.16, .98, .10, .15, panel, bevel=.02), 0, top - .49, .068)
    up(shapes.slab("notch", .52, .13, .11, .04, panel, bevel=.01), 0, top - .05, .072)
    ring = [(math.cos(a), math.sin(a)) for a in (math.radians(90 - 360 * i / 120) for i in range(121))]
    left = 82  # of 120: how much of the ring is still to run
    up(shapes.tubes("rest", [[(x * .29, y * .29, 0) for x, y in ring[left:]]], .020, materials.matte("rest", "#33363D", .4), 12), .60, top - .53, .125)
    up(shapes.tubes("timer", [[(x * .29, y * .29, 0) for x, y in ring[:left + 1]]], .036, lit, 16), .60, top - .53, .135)
    for i in range(3):
        up(shapes.slab("task", (.30, .22, .26)[i] * .8, .034, .02, .016, bright, bevel=.005), .60, top - .45 - i * .08, .125)
    tall = (.10, .22, .34, .26, .44, .30, .18, .38, .24, .12, .20)
    for i, h in enumerate(tall):
        up(shapes.slab("bar", .044, h, .045, .021, bright, bevel=.008, steps=6), -.80 + i * .088, top - .47, .135)
    up(shapes.slab("lyric", .62, .042, .02, .02, materials.matte("lyric", "#8C8F97", .5), bevel=.005), -.52, top - .80, .125)
    s.render.resolution_x = s.render.resolution_y = 720
    lighting.camera(-25, 16, 14, (0, -.26, .80), 82, (0, 0), 7, (0, .2, 1.6))

"""Kavrix: a crowd seen from a drone. Where people stand too close together, the model lights up."""
import math
import random

import architecture
import build_world
import lighting
import materials
import shapes


def crowd(count=560, seed=26, spread=.40, square=False):
    """Where everyone stands, and how packed it is there. Nobody stands inside anybody else."""
    dice = random.Random(seed)
    spots, tries = [], 0
    while len(spots) < count and tries < 90000:
        tries += 1
        if len(spots) < count * .45:  # the knot in the middle
            a, r = dice.uniform(0, math.tau), abs(dice.gauss(0, spread))
            x, y = .12 + r * math.cos(a) * 1.15, -.05 + r * math.sin(a)
        else:
            a, r = dice.uniform(0, math.tau), 1.92 * math.sqrt(dice.random())
            x, y = r * math.cos(a), r * math.sin(a)
        if math.hypot(x, y) < 1.86 and not (square and y > .92) and all((x - p) ** 2 + (y - q) ** 2 > .066 ** 2 for p, q in spots):
            spots.append((x, y))
    near = [sum((x - p) ** 2 + (y - q) ** 2 < .20 ** 2 for p, q in spots) - 1 for x, y in spots]
    return list(zip(spots, near))


def drone(metal, dark_metal, lit, at):
    import bpy
    holder = bpy.data.objects.new("drone", None)
    bpy.context.scene.collection.objects.link(holder)
    parts = [shapes.slab("body", .30, .42, .10, .09, metal, (0, 0, 0), .03), shapes.slab("belly", .20, .28, .06, .06, dark_metal, (0, 0, -.07), .02), shapes.ball("eye", .058, dark_metal, (0, -.17, -.095), 4), shapes.ball("lens", .026, lit, (0, -.217, -.108), 3)]
    for x in (-1, 1):
        for y in (-1, 1):
            end = (x * .42, y * .40, .03)
            parts.append(shapes.tubes("arm", [[(x * .10, y * .14, 0), (x * .30, y * .30, .02), end]], .022, metal, 14))
            parts.append(shapes.turned("motor", [(-.05, .040), (.03, .046), (.045, .038), (.055, .012)], dark_metal, end, sides=40))
            parts.append(shapes.turned("guard", [(-.018, .222), (-.018, .238), (.018, .238), (.018, .222), (-.018, .222)], metal, end, sides=72))
            for k in range(2):
                blade = shapes.box("blade", (.21, .030, .005), dark_metal, (end[0], end[1], .06), 0)
                blade.rotation_euler = (0, 0, x * y + .5 + k * math.pi / 2)
                parts.append(blade)
    for part in parts:
        part.parent = holder
    holder.location, holder.rotation_euler = at, (math.radians(5), math.radians(-4), math.radians(-18))
    return holder


def scene(theme, cut="square"):
    dark = theme == "dark"
    s = lighting.studio(theme)
    middle = (0, 0, .5)
    lighting.three_lights(theme, middle, 2.9, .40 if dark else .42)
    lighting.floor(theme, (0, 0), -.26, 2.1, 3.3, (1, 1.1), .24 if dark else .34)
    metal = materials.brushed("titanium", "#C4C3C1" if dark else "#97989D", .25, (60, 60, 60))
    graphite = materials.brushed("graphite", "#3B3D43" if dark else "#55575E", .34, (90, 90, 10))
    lit = materials.ember("danger", 1.05 if dark else .9)
    shapes.turned("plaza", [(-.14, 2.02), (-.02, 2.05), (0, 2.03), (0, .01)], materials.matte("plaza", "#1A1C21" if dark else "#DCDDE1", .42, .1), sides=160)
    build_world.bezel(dark, 2.05, .055, -.01, .24)
    architecture.houses(dark, [(-1.12, 1.22, .34, .34, .52), (-.70, 1.40, .30, .36, .96), (-.28, 1.50, .32, .32, .66), (.14, 1.46, .34, .40, 1.28), (.56, 1.44, .30, .32, .80), (.98, 1.26, .32, .34, .46)])
    architecture.grove(dark, [(-1.42, 1.02), (-.92, 1.05), (-.49, 1.12), (-.08, 1.14), (.35, 1.12), (.78, 1.10), (1.28, 1.02), (1.44, .92)], 6.5)
    person = [(0, .026), (.004, .030), (.07, .021), (.105, .019), (.112, .010), (.118, .013), (.133, .021), (.150, .0205), (.163, .012), (.168, .002)]
    calm, warm = shapes.turned("person", person, metal, (0, 0, -9), sides=18), shapes.turned("person in danger", person, lit, (0, 0, -9), sides=18)
    people = crowd(square=True)
    limit = sorted((near for _, near in people), reverse=True)[95]
    shapes.copies("person", calm, [(x, y, 0) for (x, y), near in people if near <= limit], [1.28] * len(people))
    shapes.copies("danger", warm, [(x, y, 0) for (x, y), near in people if near > limit], [1.28] * len(people))
    eye = (-.55, -.55, 1.72)
    drone(metal, graphite, lit, eye)
    beam = materials.lamp("beam", "#FF5733", .75)
    frame = [(.12 + x * .82, -.05 + y * .72, .012) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    shapes.tubes("view", [[(eye[0], eye[1] - .15, eye[2] - .12), p] for p in frame], .0045, beam, 6)
    shapes.tubes("frame", [[frame[i], tuple(a + (b - a) * .16 for a, b in zip(frame[i], frame[j]))] for i in range(4) for j in ((i + 1) % 4, (i - 1) % 4)], .012, beam, 8)
    s.render.resolution_x = s.render.resolution_y = 720
    lighting.camera(-14, 33, 14, (0, .06, .52), 95, (0, 0), 7, (0, -.3, .1))

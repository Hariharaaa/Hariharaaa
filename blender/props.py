"""Small parts for the project films: a crowd, and the drone that watches it."""
import math
import random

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

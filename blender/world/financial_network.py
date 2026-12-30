"""Vantage, under everything else: three funds as sheets of glass. A hundred wires, a thousand rupees each, run down from their holdings to the companies.

The numbers are the ones in the README's puzzle: 50, 30 and 20 lines, and 6 + 3 + 3 of them end in the same bank.
"""
import math

import numpy as np

import materials
import shapes

FUNDS = [(50, 6), (30, 3), (20, 3)]
COMPANIES = [9, 7, 8, 6, 10, 5, 9, 6, 8, 7, 7, 6]  # lines that end in each company around the bank
SHARED = sum(common for _, common in FUNDS)
assert sum(COMPANIES) + SHARED == sum(lines for lines, _ in FUNDS) == 100
SHEETS = [(-1.24, 1.42), (-1.52, 1.16), (-1.80, .90)]  # height and radius
BASE, RING = -2.16, .44
BANK = (0.0, 0.0, BASE + .13)
ENTERS, MEETS = .13, .36  # when the signal touches the first holding, and when it is all in one place


def holdings(fund):
    """The dots on one sheet, evenly spread, the way seeds sit in a sunflower."""
    lines, r = FUNDS[fund][0], SHEETS[fund][1] * .90
    return [(r * math.sqrt((k + .6) / lines) * math.cos(2.39996 * k + fund), r * math.sqrt((k + .6) / lines) * math.sin(2.39996 * k + fund)) for k in range(lines)]


def seat(i):
    a = math.tau * (i + .5) / len(COMPANIES)
    return RING * math.cos(a), RING * math.sin(a)


def routes():
    """Which holding goes where: (fund, place, company or None for the bank)."""
    left, out = list(COMPANIES), []
    for f, (lines, common) in enumerate(FUNDS):
        spots = holdings(f)
        by_side = sorted(range(lines), key=lambda k: math.atan2(spots[k][1], spots[k][0]) + math.pi * (math.hypot(*spots[k]) < .001))
        chosen = {by_side[round((k + .5) * lines / common)] for k in range(common)}
        out += [(f, spots[k], None) for k in sorted(chosen)]
        for k in (k for k in range(lines) if k not in chosen):  # each of the rest goes to the nearest company that still has room
            i = min((i for i, room in enumerate(left) if room), key=lambda i: math.dist(seat(i), (spots[k][0] * .4, spots[k][1] * .4)))
            left[i] -= 1
            out.append((f, spots[k], i))
    assert not any(left)
    return out


def network(dark, fine=44, sides=6, sheets=True):
    metal = materials.brushed("fittings", "#B9BABD" if dark else "#8B8D93", .26, (4, 200, 200))
    wire = materials.lamp("wire", "#B9C9E2", .42) if dark else materials.matte("wire", "#76808F", .4)
    thread, bank = materials.signal("shared wire", .55, 1.1, 2.2), materials.signal("bank", .9, 1.3, 1.6)
    crystal = materials.principled("crystal", Base_Color=materials.rgb("#DCE4F0"), Transmission_Weight=.85, Roughness=.04, IOR=1.52)
    if sheets:
        glass = materials.pane("sheet", .90 if dark else .95, .8, .12, "#E4EBF5")
        for z, r in SHEETS:
            shapes.turned("sheet", [(-.013, r - .008), (-.008, r), (.008, r), (.013, r - .008)], glass, (0, 0, z), sides=140)
            shapes.turned("hoop", [(-.017, r), (-.017, r + .013), (.017, r + .013), (.017, r), (-.017, r)], metal, (0, 0, z), sides=140)
    plain, bright, bright_when, beads, hot = [], [], [], [], []
    used = [0] * (len(COMPANIES) + 1)
    for f, (x, y), i in routes():
        z = SHEETS[f][0]
        a, q = 2.39996 * used[i if i is not None else -1], .035
        used[i if i is not None else -1] += 1
        if i is None:
            ex, ey, ez = .030 * math.cos(a), .030 * math.sin(a), BANK[2] + .07
        else:
            ex, ey, ez = seat(i)[0] + q * math.cos(a) * .6, seat(i)[1] + q * math.sin(a) * .6, BASE + .05 + COMPANIES[i] * .012
        path = shapes.curve((x, y, z), (x * .98, y * .98, z - .34), (ex * 1.4, ey * 1.4, ez + .40), (ex, ey, ez), fine)
        if i is None:
            begin = ENTERS + .035 * f + .010 * (used[-1] % 5)
            bright.append(path)
            bright_when.append(np.linspace(begin, MEETS, fine))
            hot.append((x, y, z + .018, begin))
        else:
            plain.append(path)
            beads.append((x, y, z + .018))
    shapes.tubes("wires", plain, .0032, wire, sides)
    timed("shared wires", bright, .0068, thread, bright_when, 8)
    bead = shapes.turned("bead", [(-.032, .011), (.004, .017), (.010, .013), (.022, .002)], metal, (0, 0, -90), sides=12)
    shapes.copies("bead", bead, beads)
    for x, y, z, when in hot:
        timed_solid(shapes.turned("holding", [(-.034, .016), (.004, .024), (.012, .018), (.028, .003)], thread, (x, y, z), sides=16), when)

    # the companies: cut crystals round the bank, as tall as the money that ends there
    shapes.turned("base", [(-.05, .30), (-.012, .60), (.0, .605), (.012, .60), (.016, .58), (.016, .001)], metal, (0, 0, BASE), sides=120)
    shapes.turned("groove", [(.0165, .53), (.0165, .536), (.020, .536), (.020, .53), (.0165, .53)], thread, (0, 0, BASE), sides=120)
    for i, size in enumerate(COMPANIES):
        x, y = seat(i)
        gem = shapes.turned("company", [(.016, .034), (.030, .042), (.030 + size * .010, .042), (.052 + size * .012, .006)], crystal, (x, y, BASE), sides=6)
        gem.data.polygons.foreach_set("use_smooth", [False] * len(gem.data.polygons))
        shapes.turned("collar", [(.014, .050), (.026, .050), (.028, .044), (.028, .036)], metal, (x, y, BASE), sides=32)
    heart = shapes.turned("bank", [(-.105, .040), (-.07, .082), (.055, .082), (.095, .034), (.10, .004)], bank, BANK, sides=8)
    heart.data.polygons.foreach_set("use_smooth", [False] * len(heart.data.polygons))
    timed_solid(heart, MEETS - .02)
    shapes.turned("claw", [(.012, .125), (.034, .125), (.040, .110), (.040, .094), (.012, .094), (.012, .125)], metal, (0, 0, BASE), sides=64)
    shapes.turned("tip", [(-.42, .002), (-.40, .010), (-.24, .026), (-.20, .055), (-.16, .060), (-.14, .050), (-.10, .070), (-.05, .24), (-.04, .30)], metal, (0, 0, BASE), sides=80)


def timed(name, paths, radius, material, when, sides=8):
    """Tubes whose `strand` is the moment the signal passes each point."""
    points, faces, uv, strand = [], [], [], []
    for path, times in zip(paths, when):
        p, f, u = shapes.sweep(path, radius, sides)
        faces += [tuple(k + len(points) for k in face) for face in f]
        points += p
        uv += u
        strand += list(np.repeat(times, sides + 1))
    return shapes.mesh(name, points, faces, material, uv, strand)


def timed_solid(thing, when):
    data = thing.data
    data.attributes.new("strand", "FLOAT", "POINT").data.foreach_set("value", [when] * len(data.vertices))
    return thing

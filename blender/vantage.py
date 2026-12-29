"""Vantage: three funds as sheets of glass. A hundred wires, a thousand rupees each, run down from their holdings to the companies.

The numbers are the ones in the README's puzzle: 50, 30 and 20 lines, and 6 + 3 + 3 of them end in the same bank.
"""
import math

import lighting
import materials
import shapes

FUNDS = [(50, 6), (30, 3), (20, 3)]
COMPANIES = [7, 5, 9, 6, 12, 8, 6, 10, 5, 9, 7, 6, 10]  # lines that end in each company; the fifth is the bank
BANK = 4
LEVELS = (3.05, 2.12, 1.19)
WIDE, DEEP = 4.3, 2.0
assert sum(COMPANIES) == sum(lines for lines, _ in FUNDS) == 100 and COMPANIES[BANK] == sum(c for _, c in FUNDS)


def seat(i):
    """Where company i stands on the base."""
    return -WIDE / 2 + .3 + i * (WIDE - .6) / (len(COMPANIES) - 1), 0.0


def holdings(fund, lines):
    """A tidy grid of holdings in one sheet of glass."""
    across = {50: 13, 30: 10, 20: 10}[lines]
    rows = math.ceil(lines / across)
    return [(-WIDE / 2 + .32 + (k % across) * (WIDE - .64) / (across - 1), (k // across - (rows - 1) / 2) * .42) for k in range(lines)]


def wires():
    """Which holding goes to which company. The shared bank first, then the rest in order, so few wires cross."""
    left = [c if i != BANK else 0 for i, c in enumerate(COMPANIES)]
    out = []
    for f, (lines, common) in enumerate(FUNDS):
        spots = holdings(f, lines)
        chosen = {round((k + .5) * lines / common) for k in range(common)}
        rest = sorted((k for k in range(lines) if k not in chosen), key=lambda k: spots[k][0])
        need, total = len(rest), sum(left)
        exact = [c * need / total for c in left]
        share = [int(e) for e in exact]
        for i in sorted(range(len(left)), key=lambda i: share[i] - exact[i])[:need - sum(share)]:
            share[i] += 1
        left = [a - b for a, b in zip(left, share)]
        targets = [i for i, count in enumerate(share) for _ in range(count)]
        out += [(f, spots[k], BANK, True) for k in sorted(chosen)] + [(f, spots[k], i, False) for k, i in zip(rest, targets)]
    assert not any(left)
    return out


def scene(theme, cut="wide"):
    dark = theme == "dark"
    s = lighting.studio(theme)
    middle = (0, 0, 1.7)
    lights = lighting.three_lights(theme, middle, 3.2, .34 if dark else .5)
    lights["rim"].visible_glossy = False  # it would show up in the glass as a hard white shape
    lighting.softbox("side", (5.5, -5.5, 1.2), middle, (1, 3), 90 if dark else 60)
    lighting.softbox("wash", (-1.5, 7.5, 5.2), middle, (9, 2.2), 95 if dark else 40, "#E8EDF6", 120)
    lighting.floor(theme, (0, 0), -.2, 2.3, 5.4, (.85, 1.3), .2 if dark else .32)

    metal = materials.brushed("titanium", "#B4B3B1" if dark else "#97979B", .26, (4, 200, 200))
    wire = materials.cable("wire", "#F0F1F4" if dark else "#83858C", .3)
    lit, hot = materials.ember("bank", 1.0), materials.ember("hot wire", 1.15 if dark else .9)
    glass = materials.pane("sheet", .70 if dark else .88, .55 if dark else .8, .32)
    graphite = materials.matte("base", "#15171B" if dark else "#D9DADF", .38, .1)

    shapes.slab("base", WIDE + .3, 1.25, .16, .16, graphite, (0, 0, -.11), .03)
    for lines_at in LEVELS:
        shapes.slab("sheet", WIDE, DEEP, .055, .14, glass, (0, 0, lines_at), .014)
        for x in (-1, 1):  # the posts that hold the sheets
            for y in (-1, 1):
                shapes.turned("clamp", [(-.075, .055), (-.07, .062), (.07, .062), (.075, .055)], metal, (x * (WIDE / 2 - .13), y * (DEEP / 2 - .13), lines_at), sides=48)
    for x in (-1, 1):
        for y in (-1, 1):
            shapes.turned("post", [(-.18, .024), (LEVELS[0] + .16, .024), (LEVELS[0] + .18, .018)], metal, (x * (WIDE / 2 - .13), y * (DEEP / 2 - .13), 0), sides=32)

    tops = []
    for i, size in enumerate(COMPANIES):  # as tall as the money that ends there
        x, y = seat(i)
        high = .07 + size * .040
        tops.append(high)
        r = .118
        part = lit if i == BANK else metal
        shapes.turned("company", [(-.03, r), (high - .018, r), (high, r - .018), (high, r * .55), (high - .02, r * .5), (high - .02, .01)], part, (x, y, 0), sides=64)
        shapes.turned("foot", [(-.03, r + .035), (.012, r + .035), (.022, r + .026)], metal, (x, y, 0), sides=64)

    plain, bright, beads, hot_beads, used = [], [], [], [], [0] * len(COMPANIES)
    for f, (x, y), i, shared in wires():
        a = 2.39996 * used[i]
        spread = .075 * math.sqrt(used[i] / COMPANIES[i])
        used[i] += 1
        ex, ey, ez = seat(i)[0] + spread * math.cos(a), seat(i)[1] + spread * math.sin(a), tops[i] - .02
        z = LEVELS[f]
        path = shapes.curve((x, y, z), (x, y, z - .55), (ex, ey, ez + .55 + .12 * (2 - f)), (ex, ey, ez), 40)
        (bright if shared else plain).append(path)
        (hot_beads if shared else beads).append((x, y, z + .03))
    shapes.tubes("wires", plain, .0072, wire, 6)
    shapes.tubes("shared wires", bright, .0125, hot, 8)
    bead = shapes.turned("bead", [(-.02, .034), (.012, .034), (.022, .026), (.022, .004)], metal, (0, 0, -9), sides=28)
    ember = shapes.turned("hot bead", [(-.02, .042), (.016, .042), (.028, .032), (.028, .004)], lit, (0, 0, -9), sides=28)
    shapes.copies("bead", bead, beads)
    shapes.copies("hot bead", ember, hot_beads)

    if cut == "wide":
        s.render.resolution_x, s.render.resolution_y = 1600, 760
        lighting.camera(-24, 16, 15, (0, 0, 1.45), 55, (-.170, .012), 5.6, (seat(BANK)[0], -.3, 1.2))
    else:
        s.render.resolution_x, s.render.resolution_y = 880, 1180
        lighting.camera(-24, 16, 15, (0, 0, 1.45), 69, (0, .02), 5.6, (seat(BANK)[0], -.3, 1.2))


def labels(cut):
    """The left edge of each sheet, where its fund is named."""
    return {f"fund{f}": lighting.on_paper((-WIDE / 2, DEEP / 2, z)) for f, z in enumerate(LEVELS)}

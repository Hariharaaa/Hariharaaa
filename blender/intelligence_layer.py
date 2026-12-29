"""The machine under the land: a processor, its modules, a gear train that keeps time, and three gates the signal has to pass, one after the other."""
import math
import random

import bpy
import numpy as np

import materials
import shapes
from financial_network import BANK, MEETS, SHEETS, timed, timed_solid
from materials import rgb

DECK, LID, RADIUS = -.90, -.36, 1.68  # the glass it stands on, the underside of the land, and how wide it is
GATES = (-128, -98, -68)  # degrees; -90 faces the viewer
TRACK, LEVEL = 1.40, DECK + .165  # the arc the gates stand on
WAKES, PASSES, SURFACE = .41, (.455, .500, .545), .590
SPINE = .045  # the signal rises beside the axis


def on_arc(degrees, r=TRACK, z=LEVEL):
    return r * math.cos(math.radians(degrees)), r * math.sin(math.radians(degrees)), z


def path_of_signal(hub):
    """One line from the bank to the shore, with the moment it reaches each point."""
    up = [(0, 0, z) for z in np.linspace(BANK[2] + .08, DECK + .12, 40)]
    a, b = np.array(on_arc(GATES[0] - 34)), np.array(on_arc(GATES[2] + 30))
    out = shapes.curve((0, 0, DECK + .14), (0, 0, DECK + .24), a * (.55, .55, 1), a, 40)
    arc = [on_arc(d) for d in np.linspace(GATES[0] - 34, GATES[2] + 30, 90)]
    rise = shapes.curve(b, b * (1.04, 1.04, 1) + (0.06, .06, .10), (hub[0] * 1.5, hub[1] * 1.5, LID - .12), (hub[0], hub[1], LID), 40)
    path = [*up, *map(tuple, out), *arc[1:], *map(tuple, rise[1:]), (hub[0], hub[1], .02)]
    first, last = PASSES[0], PASSES[2]
    pace = (last - first) / (GATES[2] - GATES[0])
    when = [*np.linspace(MEETS, WAKES, 40), *np.linspace(WAKES, first - 34 * pace, 40), *np.linspace(first - 34 * pace, last + 30 * pace, 90)[1:], *np.linspace(last + 30 * pace, SURFACE, 40)[1:], SURFACE + .008]
    return path, when


def gear(name, teeth, radius, thick, material, at):
    """Straight-cut teeth, five spokes and a hub."""
    outer, step = [], math.tau / teeth
    for k in range(teeth):
        for share, r in ((.0, radius * .90), (.22, radius * .90), (.32, radius * 1.05), (.62, radius * 1.05), (.72, radius * .90)):
            a = step * (k + share)
            outer.append((r * math.cos(a), r * math.sin(a)))
    m = len(outer)
    inner = [(radius * .72 * math.cos(math.tau * k / m), radius * .72 * math.sin(math.tau * k / m)) for k in range(m)]
    points = [(x, y, z) for z in (0, thick) for ring in (outer, inner) for x, y in ring]
    faces = []
    for k in range(m):
        q = (k + 1) % m
        faces += [(k, q, 2 * m + q, 2 * m + k), (m + q, m + k, 3 * m + k, 3 * m + q), (2 * m + k, 2 * m + q, 3 * m + q, 3 * m + k), (q, k, m + k, m + q)]
    body = shapes.mesh(name, points, faces, material, smooth=False)
    body.location = at
    for k in range(5):
        spoke = shapes.box("spoke", (radius * .74, radius * .10, thick * .7), material, (0, 0, 0), 0)
        spoke.parent = body
        a = math.tau * k / 5
        spoke.location, spoke.rotation_euler = (radius * .38 * math.cos(a), radius * .38 * math.sin(a), thick / 2), (0, 0, a)
    hub = shapes.turned("hub", [(-.02, radius * .16), (thick + .016, radius * .16), (thick + .020, radius * .12), (thick + .020, .002)], material, (0, 0, 0), sides=28)
    hub.parent = body
    return body


def traces(material, count=54, seed=2):
    """Circuit paths on the deck: out from the processor, with the usual 45 degree bends."""
    dice, runs = random.Random(seed), []
    for k in range(count):
        a = math.tau * k / count
        way = np.array([math.cos(a), math.sin(a)])
        side = np.array([-way[1], way[0]]) * dice.choice((-1, 1))
        p = way * .36
        run = [p]
        for _ in range(dice.randint(2, 4)):
            run.append(run[-1] + way * dice.uniform(.10, .28))
            run.append(run[-1] + (way + side) * dice.uniform(.02, .07))
        run = [q for q in run if np.linalg.norm(q) < RADIUS * .93]
        if len(run) > 2:
            runs.append([(x, y, DECK + .0225) for x, y in run])
    shapes.tubes("traces", runs, .0030, material, 4)
    pad = shapes.turned("pad", [(0, .010), (.004, .010), (.005, .007), (.005, .001)], material, (0, 0, -90), sides=12)
    shapes.copies("pad", pad, [(x, y, DECK + .020) for x, y, _ in (r[-1] for r in runs)])


def machine(dark, hub):
    """Everything between the land and the glass deck. Returns the gears with their turns per loop."""
    metal = materials.brushed("titanium", "#BFC1C6" if dark else "#93959B", .27, (3, 220, 220))
    ceramic = materials.principled("ceramic", Base_Color=rgb("#0E0F12" if dark else "#2A2C31"), Roughness=.24, Coat_Weight=.5, Coat_Roughness=.08)
    glass = materials.pane("deck", .90 if dark else .95, .8, .10, "#E4EBF5")
    gold = materials.principled("trace", Base_Color=rgb("#C9A27A" if dark else "#A9835B"), Metallic=1.0, Roughness=.3)
    awake = materials.signal("module light", .30, 1.5, 1.2, materials.AMBER)
    shapes.turned("deck", [(-.02, RADIUS - .01), (-.012, RADIUS), (.012, RADIUS), (.02, RADIUS - .01)], glass, (0, 0, DECK), sides=160)
    shapes.turned("deck hoop", [(-.026, RADIUS), (-.026, RADIUS + .018), (.026, RADIUS + .018), (.026, RADIUS), (-.026, RADIUS)], metal, (0, 0, DECK), sides=160)
    traces(gold)

    # the processor
    z = DECK + .02
    turn = math.radians(24)
    for size, thick, up, material, bevel in ((.62, .030, .015, ceramic, .008), (.44, .040, .050, metal, .010), (.30, .030, .085, ceramic, .006)):
        shapes.slab("chip", size, size, thick, .03, material, (0, 0, z + up), bevel, 6).rotation_euler = (0, 0, turn)
    for i in range(6):
        for j in range(6):
            x, y = (i - 2.5) * .042, (j - 2.5) * .042
            if math.hypot(x, y) < .05:
                continue
            cell = shapes.box("cell", (.030, .030, .012), awake, (x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn), z + .103), 0)
            cell.rotation_euler = (0, 0, turn)
            timed_solid(cell, WAKES + .006 * math.hypot(i - 2.5, j - 2.5))

    # modules: finned coolers, memory in rows, cylinders
    dice = random.Random(5)
    ring = [(d, .78 + .16 * (k % 2)) for k, d in enumerate(range(0, 360, 24))]
    for k, (d, r) in enumerate(ring):
        a = math.radians(d + 7)
        x, y = r * math.cos(a), r * math.sin(a)
        holder = bpy.data.objects.new("module", None)
        bpy.context.scene.collection.objects.link(holder)
        holder.location, holder.rotation_euler = (x, y, z), (0, 0, a)
        parts = []
        if k % 3 == 0:
            parts.append(shapes.box("body", (.19, .17, .05), ceramic, (0, 0, .025), .004, 2))
            parts += [shapes.box("fin", (.18, .006, .085), metal, (0, -.07 + .02 * j, .09), 0) for j in range(8)]
        elif k % 3 == 1:
            parts += [shapes.box("memory", (.018, .20, .10), ceramic, (-.06 + .04 * j, 0, .055), .002, 1) for j in range(4)]
            parts += [shapes.box("edge", (.020, .20, .008), metal, (-.06 + .04 * j, 0, .108), 0) for j in range(4)]
        else:
            parts += [shapes.turned("capacitor", [(0, .026), (.10, .026), (.108, .022), (.108, .002)], metal if j % 2 else ceramic, ((j % 3 - 1) * .062, (j // 3 - .5) * .07, 0), sides=28) for j in range(6)]
        for part in parts:
            part.parent = holder
        dot = shapes.box("status", (.012, .034, .006), awake, (x * 1.0 + .13 * math.cos(a), y + .13 * math.sin(a), z + .003), 0)
        dot.rotation_euler = (0, 0, a)
        timed_solid(dot, WAKES + .010 + .05 * dice.random())

    # fibre from the modules up into the land
    fibre = materials.lamp("fibre", "#C5D6F0", .50) if dark else materials.matte("fibre", "#5A6475", .4)
    runs = []
    for d, r in ring:
        a = math.radians(d + 7)
        for j in range(5):
            b, q = a + (j - 2) * .035, r + dice.uniform(-.05, .05)
            p = np.array([q * math.cos(b), q * math.sin(b)])
            e = p * dice.uniform(.50, .70) if j % 2 else p * dice.uniform(1.2, 1.45)
            runs.append(shapes.curve((*p, z + .10), (*p, z + .30), (*e, LID - .24), (*e, LID), 26))
    shapes.tubes("fibres", runs, .0036, fibre, 6)

    # the gates: each one is a ring the signal goes through, and it stays dark until its own condition is met
    for d, when in zip(GATES, PASSES):
        x, y, up = on_arc(d)
        way = (-math.sin(math.radians(d)) * .75 + .66 * math.cos(math.radians(d)), math.cos(math.radians(d)) * .75 + .66 * math.sin(math.radians(d)), 0)  # turned to the viewer, or it would be seen edge on
        shapes.turned("gate", [(-.020, .100), (-.020, .122), (-.012, .130), (.012, .130), (.020, .122), (.020, .100), (-.020, .100)], metal, (x, y, up), way, 72)
        light = shapes.turned("gate light", [(-.011, .088), (-.011, .0995), (.011, .0995), (.011, .088), (-.011, .088)], materials.signal("gate light", .16, 2.0, 2.6), (x, y, up), way, 72)
        timed_solid(light, when)
        shapes.turned("foot", [(0, .07), (.012, .07), (.018, .055), (.022, .020), (.050, .016)], metal, (x, y, DECK + .02), sides=40)
        for side in (-1, 1):
            a = math.radians(d) + side * .055
            shapes.turned("pin", [(.0, .010), (.075, .010), (.080, .006)], metal, (1.40 * math.cos(a), 1.40 * math.sin(a), DECK + .02), sides=16)

    path, when = path_of_signal(hub)
    timed("signal", [path], .0085, materials.signal("signal", .50, 1.2, 3.0), [when], 10)
    shapes.tubes("spine", [[(0, 0, SHEETS[-1][0] - .10), (0, 0, DECK - .02)]], .032, materials.pane("spine", .9, .8, .05), 24)

    gears = []
    for teeth, x, y, up, turns in ((24, 1.12, -.66, .05, 2), (16, 1.12 + .2333 * math.cos(-.35), -.66 + .2333 * math.sin(-.35), .05, -3), (32, -1.05, -.70, .06, 1), (16, -1.05 + .28 * math.cos(3.9), -.70 + .28 * math.sin(3.9), .06, -2)):
        body = gear("gear", teeth, .0058 * teeth, .026, metal, (x, y, z + up))
        shapes.turned("axle", [(0, .012), (up + .055, .012), (up + .060, .008)], metal, (x, y, z), sides=20)
        gears.append((body, turns, teeth))
    return gears

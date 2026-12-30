"""The world: orbit, land, machine and network, held together by one frame and one orange signal.

`world(theme)` builds it and returns `at(t)`, which sets everything that moves for a moment of the loop, 0 to 1. The end meets the beginning:
wheels turn whole teeth, the storm a third of a turn, cars move up one place, and the lights fade back to where they were.

    0.00-0.13  studio light travels over the glass          0.41-0.59  the machine wakes and three gates open in turn
    0.13-0.36  a hundred wires, and twelve meet in one bank   0.60-0.80  the city lights up, and the signal leaves for orbit
"""
import math

import bpy
import numpy as np
from mathutils import Vector

import architecture as town
import atmosphere
import financial_network
import intelligence_layer as mind
import materials
import ocean
import shapes
import spacecraft as sky
import terrain
from financial_network import SHEETS, timed

SECONDS, RATE = 10, 12
CRAFT_AT, SATELLITE_AT = .565, .12  # where on their orbits they are when the loop begins


def bezel(dark, R, thick=.055, top=-.045, deep=.240):
    """The machined ring round every piece of this world, with a scale of 360 degrees and a longer mark every ten."""
    metal, low = materials.brushed("bezel", "#C4C5C9" if dark else "#A5A7AD", .24, (3, 3, 240)), top - deep
    shapes.turned("bezel", [(low, R - .012), (low, R + thick - .015), (low + .015, R + thick), (top - .015, R + thick), (top, R + thick - .015), (top, R - .012), (low, R - .012)], metal, sides=300)
    marks = []
    for d in range(0, 360, 2):
        a, long = math.radians(d), deep * (.31 if d % 10 == 0 else .15)
        marks.append([((R + thick + .0005) * math.cos(a), (R + thick + .0005) * math.sin(a), z) for z in (top - .03, top - .03 - long)])
    shapes.tubes("scale", marks, .0026, materials.matte("mark", "#111317" if dark else "#3A3D44", .5), 4)
    return metal


def frame(dark):
    """The tray that holds the land, and the posts between the levels."""
    metal, deep = bezel(dark, terrain.R), materials.brushed("tray", "#5C5F66" if dark else "#A9ABB0", .33, (3, 3, 200))
    shapes.turned("tray", [(mind.LID, 1.10), (mind.LID, 1.72), (-.300, 1.94), (-.286, 1.985), (-.270, 1.985), (-.270, .001)], deep, sides=200)
    shapes.turned("under", [(mind.LID - .002, 1.72), (mind.LID - .002, .001)], deep, sides=120)
    shapes.turned("bed", [(-.269, 1.984), (-.268, .001)], materials.matte("bed", "#16181C" if dark else "#D4D6DB", .55), sides=160)
    levels = [(mind.LID, 1.60), (mind.DECK, 1.60), *((z, r - .05) for z, r in SHEETS), (financial_network.BASE, .54)]
    for k in range(6):
        a = math.tau * (k + .5) / 6
        spots = [(r * math.cos(a), r * math.sin(a), z) for z, r in levels]
        for p, q in zip(spots, spots[1:]):
            shapes.tubes("post", [[p, q]], .0105, metal, 14)
        for x, y, z in spots[1:-1]:
            shapes.turned("joint", [(-.040, .014), (-.034, .023), (.034, .023), (.040, .014)], metal, (x, y, z), sides=24)


def routes(dark):
    """Where the signal goes once it is ashore: to the relief sites, to the mast, and from its tip to the satellite."""
    ways, when = [], []
    ends = [town.UP_ROAD, town.INLAND_ROAD, town.COAST_ROAD, town.PASS_ROAD]
    starts = [.600, .628, .600, .690]
    for points, begin in zip(ends, starts):
        way = town.road(points, .0062)
        if points is town.COAST_ROAD:  # it comes ashore in the middle of this one
            k = min(range(len(way)), key=lambda i: math.dist(way[i][:2], town.HUB))
            ways += [way[k::-1], way[k:]]
            when += [np.linspace(begin, begin + .04, k + 1), np.linspace(begin, begin + .10, len(way) - k)]
        else:
            ways.append(way)
            when.append(np.linspace(begin, begin + .09, len(way)))
    x, y, top = town.mast(dark)
    z = float(terrain.height(x, y))
    link = town.road([place for place in (town.HUB, terrain.place(-.30, -.47), town.MAST)], .0062)
    ways.append([*link, (x, y, z + .02), (x, y, top)])
    when.append([*np.linspace(.600, .660, len(link)), .662, .700])
    timed("routes", ways, .0044, materials.signal("route", .42, 1.1, 2.4), when, 6)
    for tx, ty in town.TOWNS:
        gx, gy, _ = town.on_ground(tx, ty)
        gz = max(float(terrain.height(gx + .05 * math.cos(a), gy + .05 * math.sin(a))) for a in np.linspace(0, math.tau, 13))  # level on a slope
        far = min(((math.dist(p[:2], (tx, ty)), w) for way, times in zip(ways, when) for p, w in zip(way, times)))[1]
        ring = shapes.turned("relief", [(.004, .040), (.004, .047), (.010, .047), (.010, .040), (.004, .040)], materials.signal("relief", .5, 1.6, 2.4), (gx, gy, gz), sides=40)
        financial_network.timed_solid(ring, far)
        metal = bpy.data.materials["bezel"]
        shapes.turned("site", [(-.09, .044), (.0, .044), (.006, .036), (.012, .036), (.016, .030), (.016, .012), (.070, .010), (.074, .002)], metal, (gx, gy, gz), sides=32)
    return x, y, top


def hide(*names):
    """Leaves things out of a close-up that would only cross it."""
    for thing in bpy.context.scene.objects:
        if thing.name.split(".")[0] in names or (thing.parent and thing.parent.name.split(".")[0] in names):
            thing.hide_render = True


def world(theme):
    dark = theme == "dark"
    terrain.land(dark), terrain.wires(dark), terrain.trees(dark)
    ocean.sea(dark), ocean.foam(dark), ocean.boats(dark)
    town.city(dark), town.streets(dark), town.harbour(dark)
    ways = [town.road(w) for w in (town.COAST_ROAD, town.PASS_ROAD, town.INLAND_ROAD, town.UP_ROAD)]
    town.ribbon("road", [[(x, y, z + .001) for x, y, z in w] for w in ways], .0145, bpy.data.materials["street"])
    drive = town.cars(dark, ways)
    beam = atmosphere.beam(dark, town.lighthouse(dark))
    cups = [town.station(dark, *spot, afloat=i == 2) for i, spot in enumerate(town.STATIONS)]
    drone = town.plaza(dark)
    town.observatory(dark), town.pavilion(dark)
    storm = atmosphere.hurricane(dark)
    frame(dark)
    gears = mind.machine(dark, town.HUB)
    financial_network.network(dark)
    tip = Vector(routes(dark))

    sky.tracks(dark)
    lander, moon = sky.craft(dark, 1.15), sky.satellite(dark, .95)
    sky.planet(dark, .235, (1.86, 1.15, 1.42))
    # the last stretch: from the mast to the satellite, wherever it is by then
    goal = sky.orbit(sky.OUTER, SATELLITE_AT + .80)
    middle = (tip + goal) / 2 + Vector((0, 0, .95))
    link = [tuple(p) for p in shapes.curve(tip, tip + Vector((0, 0, .55)), middle, goal, 70)]
    timed("uplink", [link], .0028, materials.signal("uplink", .0, .75, 2.6), [np.linspace(.70, .80, 70)], 6)

    hover = drone.location.copy()
    nows = [node.outputs[0] for m in bpy.data.materials if m.use_nodes for node in m.node_tree.nodes if node.name == "now"]

    def at(t):
        for value in nows:
            value.default_value = t
        for body, a in ((lander, CRAFT_AT + t), (moon, SATELLITE_AT + t)):
            way = sky.ORBIT if body is lander else sky.OUTER
            here, ahead = sky.orbit(way, a), sky.orbit(way, a + .004)
            body.location = here
            if body is lander:  # it leans into the way it is going
                body.rotation_euler = ((ahead - here).normalized() * .8 + Vector((0, 0, 1))).to_track_quat("Z", "Y").to_euler()
            else:
                body.rotation_euler = (.35, 0, .5 + .25 * math.sin(math.tau * t))
        for body, turns, teeth in gears:
            body.rotation_euler = (0, 0, math.tau * turns / 8 * t + (0 if turns > 0 else math.pi / teeth))
        storm.rotation_euler = (0, 0, math.tau / atmosphere.ARMS * t)
        beam.rotation_euler = (0, 0, -.55 + math.pi * t)
        for i, c in enumerate(cups):
            c.rotation_euler = (0, 0, math.tau / 3 * t * (5 + i))
        drone.location = hover + Vector((.030 * math.sin(math.tau * t), .022 * math.sin(math.tau * 2 * t), .012 * math.cos(math.tau * t)))
        drive(t)
    return at

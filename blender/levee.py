"""LEVee, from the air: the hurricane, its forecast track, and the three checks that have to pass before money reaches the coast."""
import bpy
import numpy as np
from mathutils import Vector

import architecture as town
import build_world
import lighting
import materials
import shapes
from atmosphere import STORM
from terrain import place

CHECKS = (.34, .56, .78)


def track(t):
    """The forecast: from the eye to the shore, t from 0 to 1."""
    end = (*town.HUB, .05)
    return shapes.curve((STORM[0], STORM[1], .16), (*place(.95, -.62), .17), (*place(.45, -.86), .15), end, 240)[round(t * 239)]


def forecast(dark):
    """The likeliest track, the cone it could wander into, and a ring for each check."""
    metal, lit = materials.brushed("ring", "#C4C5C9" if dark else "#8F9197", .24, (60, 60, 60)), materials.ember("check", 1.5 if dark else 1.0)
    shapes.tubes("track", [[tuple(track(t)) for t in np.linspace(.12, 1, 120)]], .0042, lit, 8)
    dashes = []
    for side in (-1, 1):
        edge = []
        for t in np.linspace(.12, .97, 120):
            a, b = Vector(track(max(t - .01, 0))), Vector(track(min(t + .01, 1)))
            across = Vector((-(b - a).y, (b - a).x, 0)).normalized()
            edge.append(tuple(Vector(track(t)) + across * side * (.03 + .20 * t) + Vector((0, 0, -.03))))
        dashes += [edge[i:i + 6] for i in range(0, 114, 9)]
    shapes.tubes("cone", dashes, .0026, materials.lamp("cone", "#E6E9EF", .8) if dark else materials.matte("cone", "#34373F", .5), 6)
    for t in CHECKS:
        x, y, z = track(t)
        way = tuple((Vector(track(t - .02)) - Vector(track(t + .02))).normalized() + Vector((-.35, -1.0, .35)))  # turned to the viewer, or they'd be seen edge on
        shapes.turned("ring", [(-.012, .076), (-.012, .088), (-.008, .093), (.008, .093), (.012, .088), (.012, .076), (-.012, .076)], metal, (x, y, z), way, 72)
        shapes.turned("light", [(-.007, .067), (-.007, .0755), (.007, .0755), (.007, .067), (-.007, .067)], lit, (x, y, z), way, 72)
        shapes.turned("pin", [(-z - .02, .005), (-.090, .005)], metal, (x, y, z), sides=16)


def scene(theme, cut="wide"):
    dark = theme == "dark"
    s = lighting.studio(theme, .15 if dark else 0)
    if dark:
        s.world.node_tree.nodes["Background"].inputs[1].default_value = 1.6
    s.cycles.volume_bounces = 8
    build_world.world(theme)(.79)
    build_world.hide("orbit", "uplink", "satellite", "planet")
    forecast(dark)
    lighting.world_lights(theme).data.energy = 0
    craft = bpy.data.objects["craft"]
    craft.location, craft.scale = (1.52, .85, 1.02), (.62,) * 3
    if cut == "wide":
        s.render.resolution_x, s.render.resolution_y = 1600, 760
        lighting.camera(-13, 31, 9, (.10, -.30, .06), 80, (-.232, .012), 1.8, (.1, -.6, .1))
    else:
        s.render.resolution_x, s.render.resolution_y = 880, 1180
        lighting.camera(-13, 31, 9, (.16, -.34, .06), 74, (0, .012), 1.8, (.1, -.6, .1))


def labels(cut):
    """The top of each ring, where its number goes."""
    return {f"check{i}": lighting.on_paper(Vector(track(t)) + Vector((0, 0, .10))) for i, t in enumerate(CHECKS)}

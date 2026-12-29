"""Vantage, from close up: the glass under the world, where twelve of a hundred wires end in the same bank."""
import bpy

import build_world
import financial_network as net
import lighting
from financial_network import SHEETS


def scene(theme, cut="wide"):
    dark = theme == "dark"
    s = lighting.studio(theme, .15 if dark else 0)
    if dark:
        s.world.node_tree.nodes["Background"].inputs[1].default_value = 1.6
    build_world.world(theme)(.40)
    build_world.hide("orbit", "uplink", "satellite", "planet", "craft")
    lighting.world_lights(theme).data.energy = 0
    lighting.softbox("front", (-3.4, -4.6, -1.0), (0, 0, -1.7), (.5, 3), 60 if dark else 46)
    lighting.softbox("low", (.4, -2.4, -3.6), (0, 0, -1.8), (2.4, 1.0), 26 if dark else 20, "#E3ECFF", seen=False)
    if cut == "wide":
        s.render.resolution_x, s.render.resolution_y = 1600, 760
        lighting.camera(-14, 11, 7.6, (0, 0, -1.66), 62, (-.215, .006), 1.6, (0, -.30, net.BANK[2]))
    else:
        s.render.resolution_x, s.render.resolution_y = 880, 1180
        lighting.camera(-14, 11, 7.6, (0, 0, -1.70), 72, (0, .0), 1.6, (0, -.30, net.BANK[2]))
    bpy.context.view_layer.update()


def labels(cut):
    """The left edge of each sheet, where its fund is named."""
    from mathutils import Vector
    side = bpy.context.scene.camera.matrix_world.to_3x3() @ Vector((-1, 0, 0))
    return {f"fund{f}": lighting.on_paper(side * (r + .015) + Vector((0, 0, z))) for f, (z, r) in enumerate(SHEETS)}

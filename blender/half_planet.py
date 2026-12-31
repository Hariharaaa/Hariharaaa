"""Yonder: one planet, half of it still arithmetic. The bare grid turns into ground where the orange line crosses it.

Heights come from the same kind of layered noise the game uses, worked out from each point's coordinates. Nothing is painted by hand.
"""
import math

import bpy
import numpy as np
from mathutils import Euler, Vector, noise

import lighting
import materials
import shapes
from materials import rgb

SIZE = 1.5
SUN = Vector((-.62, -.52, .60)).normalized()
TILT = Euler((math.radians(-16), math.radians(20), 0))
CUT = .10  # where the ground stops, along the planet's own x


def height(p):
    """Ground level above the sphere, for a direction p."""
    v = Vector(p)
    bend = Vector((noise.noise(v * 1.6 + Vector((5, 1, 2))), noise.noise(v * 1.6 + Vector((9, 4, 1))), noise.noise(v * 1.6 + Vector((2, 8, 6))))) * .55
    land = noise.fractal(v * 1.45 + bend, 1.0, 2.0, 10)
    ridge = 1 - abs(noise.fractal(v * 4.6 + bend * 2, 1.05, 2.1, 7))
    level = min(max(land + .10, 0), .9)
    shelf = level * level * (3 - 2 * level) if level < 1 else 1
    return level * .018 + shelf * max(ridge, 0) ** 4 * .058


def ground(dark):
    """Colour from height, the way a survey map does it: sea, shore, plain, rock, snow."""
    material, n, end = materials.blank("ground")
    high = n("ShaderNodeAttribute", attribute_name="strand", out=2)
    fine = n("ShaderNodeTexNoise", named={"Vector": n("ShaderNodeTexCoord", out=3), "Scale": 26.0, "Detail": 8.0, "Roughness": .7})
    mixed = n.math("ADD", high, n.math("MULTIPLY_ADD", fine, .16, -.08))
    color = n.ramp(mixed, (.0, rgb("#B59C6A")), (.04, rgb("#3E6B45")), (.20, rgb("#4F6A3E")), (.40, rgb("#8A7450")), (.60, rgb("#8E857C")), (.80, rgb("#EEF1F5")))
    sea = n.math("LESS_THAN", high, .004)
    n.plug(end.inputs[0], n("ShaderNodeBsdfPrincipled", named={"Base Color": n("ShaderNodeMix", named={0: sea, 6: color, 7: rgb("#0C3A66")}, out=2, data_type="RGBA"), "Roughness": n.math("MULTIPLY_ADD", sea, -.62, .86),
                           "Normal": n("ShaderNodeBump", named={"Height": fine, "Strength": n.math("MULTIPLY_ADD", sea, -.42, .45), "Distance": .012})}))
    return material


def air(dark):
    """Thin air that scatters blue light forward, thicker near the ground."""
    material = bpy.data.materials.new("air")
    material.use_nodes = True
    material.node_tree.nodes.clear()
    n = materials.Nodes(material.node_tree)
    end = material.node_tree.nodes.new("ShaderNodeOutputMaterial")
    far = n("ShaderNodeVectorMath", n("ShaderNodeTexCoord", out=3), operation="LENGTH", out=1)
    thick = n("ShaderNodeMapRange", named={"Value": far, "From Min": SIZE, "From Max": SIZE * 1.085, "To Min": 1.0, "To Max": 0.0})
    n.plug(end.inputs[1], n("ShaderNodeVolumeScatter", (.55, .72, 1.0, 1), n.math("MULTIPLY", n.math("POWER", thick, 3.0), .95 if dark else .8), .35))
    return material


def planet(dark, wide=1100):
    """Half ground, half grid, and the orange line where one turns into the other."""
    holder = bpy.data.objects.new("planet", None)
    bpy.context.scene.collection.objects.link(holder)
    holder.rotation_euler = TILT

    # the half that has been worked out
    tall = wide // 2
    points, level = [], []
    for j in range(tall + 1):
        b = math.pi * (j / tall - .5)
        for i in range(wide + 1):
            a = -math.acos(max(-1, min(1, CUT / max(math.cos(b), 1e-6)))) if abs(CUT) < math.cos(b) else 0
            reach = 2 * (math.pi + a)  # the arc of this circle that lies left of the cut
            q = -a + reach * i / wide
            p = (math.cos(b) * math.cos(q), math.cos(b) * math.sin(q), math.sin(b))
            up = height(p)
            level.append(up / .062)
            r = SIZE * (1 + up)
            points.append((p[0] * r, p[1] * r, p[2] * r))
    faces = [(j * (wide + 1) + i, j * (wide + 1) + i + 1, (j + 1) * (wide + 1) + i + 1, (j + 1) * (wide + 1) + i) for j in range(tall) for i in range(wide)]
    land = shapes.mesh("ground", points, faces, ground(dark), strand=level)
    land.parent = holder

    # the half that is still numbers: a grid, already at the right height
    line = materials.lamp("line", "#6FD8FF", .7)
    if not dark:
        line = materials.matte("line", "#3A3D45", .5)
    grid = []

    def ring(points):
        run = []
        for p in points:
            if p[0] > CUT - .002:
                run.append(tuple(c * SIZE * (1 + height(p)) for c in p))
            elif len(run) > 2:
                grid.append(run)
                run = []
            else:
                run = []
        if len(run) > 2:
            grid.append(run)
    for k in range(-8, 9):
        b = math.radians(k * 10)
        ring([(math.cos(b) * math.cos(q), math.cos(b) * math.sin(q), math.sin(b)) for q in np.linspace(-math.pi, math.pi, 420)])
    for k in range(36):
        q = math.radians(k * 10)
        ring([(math.cos(b) * math.cos(q), math.cos(b) * math.sin(q), math.sin(b)) for b in np.linspace(-math.pi / 2, math.pi / 2, 260)])
    shapes.tubes("grid", grid, .0036, line, 6).parent = holder
    inside = shapes.ball("inside", SIZE * .985, materials.principled("inside", Base_Color=rgb("#0A0C0F" if dark else "#DDDFE4"), Roughness=.35, Alpha=.90 if dark else .55), detail=6)
    inside.parent = holder

    lit = materials.lamp("edge", "#FF5A1E", 1.7)
    seam = []
    for q in np.linspace(0, math.tau, 900):
        w = math.sqrt(1 - CUT * CUT)
        p = (CUT, w * math.cos(q), w * math.sin(q))
        r = SIZE * (1.002 + height(p))
        seam.append(tuple(c * r for c in p))
    shapes.tubes("edge", [seam], .0105, lit, 10).parent = holder
    return holder

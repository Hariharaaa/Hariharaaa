"""Yonder: one planet, half of it still arithmetic. The bare grid turns into ground where the orange line crosses it.

Heights come from the same kind of layered noise the game uses, worked out from each point's coordinates. Nothing is painted by hand.
"""
import math
import random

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
    color = n.ramp(mixed, (.0, rgb("#23272C")), (.03, rgb("#47474A")), (.22, rgb("#66656A" if dark else "#77767A")), (.52, rgb("#8E8C8C")), (.80, rgb("#E9E9EB")))
    sea = n.math("LESS_THAN", high, .004)
    n.plug(end.inputs[0], n("ShaderNodeBsdfPrincipled", named={"Base Color": n("ShaderNodeMix", named={0: sea, 6: color, 7: rgb("#0D1116")}, out=2, data_type="RGBA"), "Roughness": n.math("MULTIPLY_ADD", sea, -.62, .86),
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


def craft(metal, dark_metal, lit, at, heading, size=1.0):
    """A small lander of our own: a pod, a collar, two panels, four legs and an engine bell."""
    parts = [shapes.turned("pod", [(-.05, .055), (-.03, .072), (.03, .070), (.075, .046), (.098, .022), (.102, .004)], metal, sides=48),
             shapes.turned("collar", [(-.075, .080), (-.070, .086), (-.050, .086), (-.045, .078)], dark_metal, sides=48),
             shapes.turned("bell", [(-.135, .040), (-.120, .034), (-.090, .017), (-.075, .020)], dark_metal, sides=40),
             shapes.turned("flame", [(-.133, .032), (-.130, .032), (-.128, .004)], lit, sides=32),
             shapes.ball("window", .021, lit, (0, -.060, .035), 3)]
    for side in (-1, 1):
        parts.append(shapes.box("panel", (.20, .004, .085), dark_metal, (side * .215, 0, 0), .002, 2))
        parts += [shapes.box("rib", (.003, .008, .089), metal, (side * (.125 + .06 * k), 0, 0), 0) for k in range(4)]
        parts.append(shapes.tubes("arm", [[(side * .06, 0, 0), (side * .12, 0, 0)]], .006, metal, 10))
        parts += [shapes.tubes("leg", [[(side * .055, y * .055, -.05), (side * .085, y * .085, -.10), (side * .115, y * .115, -.165)]], .0045, metal, 8) for y in (-1, 1)]
        parts += [shapes.ball("pad", .014, metal, (side * .115, y * .115, -.168), 2) for y in (-1, 1)]
    holder = bpy.data.objects.new("craft", None)
    bpy.context.scene.collection.objects.link(holder)
    for part in parts:
        part.parent = holder
    holder.location, holder.rotation_euler, holder.scale = at, heading, (size,) * 3
    return holder


def scene(theme, cut="wide"):
    dark = theme == "dark"
    s = lighting.studio(theme)
    if dark:  # space: almost no light but the sun
        s.world.node_tree.nodes["Background"].inputs[1].default_value = .35
    holder = bpy.data.objects.new("planet", None)
    s.collection.objects.link(holder)
    holder.rotation_euler = TILT

    # the half that has been worked out
    wide, tall = 1100, 550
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
    line = materials.lamp("line", "#DDE2EA" if dark else "#2C2F36", .62 if dark else .0)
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

    lit = materials.ember("edge", 1.5 if dark else 1.0)
    seam = []
    for q in np.linspace(0, math.tau, 900):
        w = math.sqrt(1 - CUT * CUT)
        p = (CUT, w * math.cos(q), w * math.sin(q))
        r = SIZE * (1.002 + height(p))
        seam.append(tuple(c * r for c in p))
    shapes.tubes("edge", [seam], .0105, lit, 10).parent = holder
    if dark:
        shapes.ball("air", SIZE * 1.085, air(dark), detail=6)

    # the way round it, and the lander on it
    metal, dull = materials.principled("hull", Base_Color=rgb("#D4D4D8" if dark else "#B4B5BA"), Metallic=.55, Roughness=.36), materials.principled("panels", Base_Color=rgb("#5A5E68" if dark else "#3A3D45"), Metallic=.7, Roughness=.33)
    tilt = Euler((math.radians(17), math.radians(-14), 0)).to_matrix()
    path = [tuple(tilt @ Vector((2.42 * math.cos(a), 2.05 * math.sin(a), 0))) for a in np.linspace(0, math.tau, 500)]
    here = 283  # out on the left, clear of the planet
    trail = path[here - 104:here - 7]
    shapes.tubes("orbit", [path], .0042, materials.lamp("orbit", "#C7CAD1" if dark else "#7A7C85", .42 if dark else .3), 6)
    shapes.tubes("trail", [trail], .0085, lit, 8)
    craft(metal, dull, lit, path[here], (math.radians(14), math.radians(-38), math.radians(24)), 1.75)

    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy, sun.angle, sun.color = 4.6 if dark else 3.0, math.radians(1.2), (1, .965, .92)
    lighting_sun = bpy.data.objects.new("sun", sun)
    lighting_sun.rotation_euler = SUN.to_track_quat("Z", "Y").to_euler()
    s.collection.objects.link(lighting_sun)
    lighting.softbox("rim", (4.6, 3.4, 2.2), (0, 0, 0), (1.2, 5), 260 if dark else 60, "#DCE6FF")
    lighting.softbox("fill", (3, -6, 1), (0, 0, 0), (4, 4), 26 if dark else 40, seen=False)

    lighting.softbox("lander", (-6, -6, 3), path[here], (3, 3), 150 if dark else 50)

    if cut == "wide":
        s.render.resolution_x, s.render.resolution_y = 1600, 760
        lighting.camera(4, 6, 15, (0, 0, 0), 65, (-.192, 0))
    else:
        s.render.resolution_x, s.render.resolution_y = 880, 1180
        lighting.camera(4, 6, 15, (.02, 0, 0), 67, (0, 0))

    # stars: worked out from their number, like everything else
    dice = random.Random(640)
    star = shapes.ball("star", .01, materials.lamp("star", "#FFFFFF" if dark else "#8A8C94", 1.0 if dark else .28), (0, 60, -90), 1)
    spots, sizes = [], []
    for _ in range(520 if dark else 190):
        spot, size = (dice.uniform(-22, 16), 22 + dice.uniform(0, 4), dice.uniform(-13, 13)), .7 + 2.6 * dice.random() ** 5
        x, y = lighting.on_paper(spot)
        if not (x < .36 and (y < .36 or y > .66) if cut == "wide" else y < .25 or y > .80):  # not behind the lettering
            spots.append(spot)
            sizes.append(size)
    shapes.copies("star", star, spots, sizes)

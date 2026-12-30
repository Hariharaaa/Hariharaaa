"""What flies: the lander, a satellite, the paths they follow, and Yonder's planet, half of which is still a grid."""
import math

import bpy
import numpy as np
from mathutils import Euler, Vector

import materials
import shapes
from materials import rgb

ORBIT = dict(wide=2.62, deep=2.34, tilt=(17, -15), middle=(0, 0, .28))
OUTER = dict(wide=2.30, deep=2.46, tilt=(-21, 24), middle=(0, 0, .40))


def orbit(way, a):
    """A point on an orbit, for an angle in turns."""
    a *= math.tau
    turn = Euler((math.radians(way["tilt"][0]), math.radians(way["tilt"][1]), 0)).to_matrix()
    return turn @ Vector((way["wide"] * math.cos(a), way["deep"] * math.sin(a), 0)) + Vector(way["middle"])


def metals(dark):
    return (materials.principled("craft hull", Base_Color=rgb("#D4D4D8" if dark else "#B4B5BA"), Metallic=.55, Roughness=.34),
            materials.principled("craft panels", Base_Color=rgb("#5A5E68" if dark else "#3A3D45"), Metallic=.7, Roughness=.33))


def group(name, parts):
    holder = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(holder)
    for part in parts:
        part.parent = holder
    return holder


def craft(dark, size=1.0):
    """The lander: a pod, a collar, two panels, four legs and an engine bell."""
    metal, dull = metals(dark)
    lit = materials.ember("engine", 2.4 if dark else 1.6)
    parts = [shapes.turned("pod", [(-.05, .055), (-.03, .072), (.03, .070), (.075, .046), (.098, .022), (.102, .004)], metal, sides=48),
             shapes.turned("collar", [(-.075, .080), (-.070, .086), (-.050, .086), (-.045, .078)], dull, sides=48),
             shapes.turned("bell", [(-.135, .040), (-.120, .034), (-.090, .017), (-.075, .020)], dull, sides=40),
             shapes.turned("flame", [(-.133, .032), (-.130, .032), (-.128, .004)], lit, sides=32),
             shapes.ball("window", .021, lit, (0, -.060, .035), 3)]
    for side in (-1, 1):
        parts.append(shapes.box("panel", (.20, .004, .085), dull, (side * .215, 0, 0), .002, 2))
        parts += [shapes.box("rib", (.003, .008, .089), metal, (side * (.125 + .06 * k), 0, 0), 0) for k in range(4)]
        parts.append(shapes.tubes("arm", [[(side * .06, 0, 0), (side * .12, 0, 0)]], .006, metal, 10))
        parts += [shapes.tubes("leg", [[(side * .055, y * .055, -.05), (side * .085, y * .085, -.10), (side * .115, y * .115, -.165)]], .0045, metal, 8) for y in (-1, 1)]
        parts += [shapes.ball("foot", .014, metal, (side * .115, y * .115, -.168), 2) for y in (-1, 1)]
    holder = group("craft", parts)
    holder.scale = (size,) * 3
    return holder


def satellite(dark, size=1.0):
    metal, dull = metals(dark)
    parts = [shapes.box("box", (.07, .07, .10), metal, (0, 0, 0), .006, 2), shapes.turned("dish", [(0, .004), (.008, .022), (.024, .044), (.022, .044), (.006, .020), (.003, .003)], metal, (0, -.04, .02), (0, -1, .3), 32),
             shapes.tubes("boom", [[(0, 0, .05), (0, 0, .11)]], .003, metal, 6), shapes.ball("light", .009, materials.lamp("beacon", "#FFB86B", 5 if dark else 2.5), (0, 0, .115), 2)]
    for side in (-1, 1):
        parts += [shapes.box("wing", (.17, .003, .062), dull, (side * .135, 0, 0), 0), shapes.tubes("strut", [[(side * .03, 0, 0), (side * .06, 0, 0)]], .004, metal, 6)]
    holder = group("satellite", parts)
    holder.scale = (size,) * 3
    return holder


def tracks(dark):
    """The two orbits, as fine as a hair."""
    line = materials.lamp("orbit", "#C7CEDA", .50) if dark else materials.matte("orbit", "#8B8E96", .5)
    for way, r in ((ORBIT, .0042), (OUTER, .0028)):
        shapes.tubes("orbit", [[tuple(orbit(way, a)) for a in np.linspace(0, 1, 361)]], r, line, 6)


def planet(dark, size, at, wide=360):
    """Yonder's planet, small. The same ground as in the close-up."""
    import yonder
    holder = yonder.planet(dark, wide)
    holder.location, holder.scale = at, (size / yonder.SIZE,) * 3
    return holder

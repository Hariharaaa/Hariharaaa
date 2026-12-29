"""The seal beside the award: turned metal, engraved like a banknote. A drawing of its own, not a copy of the real trophy."""
import math

import lighting
import materials
import shapes
from materials import blank, finish, rgb


def engraved(dark):
    """Fine lines that weave round the centre, cut into the metal."""
    material, n, end = blank("engraved")
    place = n("ShaderNodeTexCoord", out=3)
    split = n("ShaderNodeSeparateXYZ", place)
    x, y = split, split.node.outputs[1]
    r = n("ShaderNodeVectorMath", place, operation="LENGTH", out=1)
    a = n.math("ARCTAN2", y, x)
    cut = None
    for petals, way in ((12, 1), (12, -1)):
        wave = n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", a, float(petals * way))), .085)
        lines = n.math("PINGPONG", n.math("ADD", r, wave), .052)
        groove = n("ShaderNodeMapRange", named={"Value": lines, "From Min": .0, "From Max": .012, "To Min": 0.0, "To Max": 1.0})
        cut = groove if cut is None else n.math("MINIMUM", cut, groove)
    band = n("ShaderNodeMapRange", named={"Value": r, "From Min": 1.13, "From Max": 1.15, "To Min": 0.0, "To Max": 1.0})
    cut = n.math("MAXIMUM", cut, band)
    color = n("ShaderNodeMix", named={0: cut, 6: rgb("#3A3B40" if dark else "#4A4B52"), 7: rgb("#C9C8C6" if dark else "#A5A6AB")}, out=2, data_type="RGBA")
    return finish(material, n, end, (cut, .5, .02), Base_Color=color, Metallic=1.0, Roughness=.27, Anisotropic=.4)


def scene(theme, cut="square"):
    dark = theme == "dark"
    s = lighting.studio(theme)
    middle = (0, 0, 1.4)
    lighting.three_lights(theme, middle, 3.0, .62 if dark else .55)
    lighting.softbox("face", (-3.2, -5.2, 3.4), middle, (.7, 4), 95 if dark else 60)
    lighting.floor(theme, (0, 0), 0, 1.6, 3.2, (1, 1.1), .16 if dark else .3)
    metal = materials.brushed("rim", "#C4C3C1" if dark else "#9A9BA0", .22, (3, 3, 260))
    lit = materials.ember("heart", 1.1 if dark else .95)
    way = (0, -math.cos(math.radians(9)), math.sin(math.radians(9)))
    at = (0, 0, 1.44)
    disc = shapes.turned("disc", [(-.12, 1.30), (.055, 1.30), (.055, .30), (.03, .28), (.03, .01)], engraved(dark), at, way, 200)
    shapes.turned("rim", [(-.14, 1.28), (-.14, 1.40), (-.12, 1.42), (.08, 1.42), (.10, 1.40), (.10, 1.32), (.085, 1.305), (.05, 1.30), (-.14, 1.28)], metal, at, way, 200)
    for k in range(120):  # a milled edge
        a = math.tau * k / 120
        tooth = shapes.box("tooth", (.020, .036, .15), metal, (1.425 * math.cos(a), 1.425 * math.sin(a), -.02), .004, 2)
        tooth.rotation_euler = (0, 0, a)
        tooth.parent = disc
    shapes.turned("heart", [(.03, .20), (.075, .20), (.10, .17), (.10, .01)], lit, at, way, 96)
    shapes.turned("collar", [(.03, .215), (.03, .27), (.085, .27), (.095, .26), (.095, .225), (.085, .215), (.03, .215)], metal, at, way, 96)
    shapes.slab("stand", 1.5, .62, .16, .10, materials.matte("stand", "#15171B" if dark else "#CFD0D5", .35, .1), (0, .06, .08), .03)
    s.render.resolution_x = s.render.resolution_y = 720
    lighting.camera(-26, 8, 14, (0, 0, 1.40), 98, (0, 0))

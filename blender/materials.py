"""Everything in the pictures is made of these few materials."""
import bpy

ORANGE = "#FF5733"  # the signal
AMBER = "#FFB86B"  # lit windows


def rgb(code, alpha=1.0):
    """A screen colour as the linear light Blender works in."""
    out = [int(code[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return (*[c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in out], alpha)


class Nodes:
    """A short way to write a node tree: n("ShaderNodeMath", a, b, operation="ADD") returns the node, and any input can be another node."""

    def __init__(self, tree):
        self.tree = tree

    def __call__(self, kind, *inputs, out=0, named=None, **settings):
        node = self.tree.nodes.new(kind)
        for key, value in settings.items():
            setattr(node, key, value)
        for key, value in [*enumerate(inputs), *(named or {}).items()]:
            if value is not None:
                self.plug(node.inputs[key], value)
        return node.outputs[out]

    def plug(self, socket, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, socket)
        else:
            socket.default_value = value

    def math(self, operation, *inputs, **settings):
        return self("ShaderNodeMath", *inputs, operation=operation, **settings)

    def ramp(self, value, *stops):
        """stops: (position, grey or colour)"""
        node = self.tree.nodes.new("ShaderNodeValToRGB")
        self.plug(node.inputs[0], value)
        items = node.color_ramp.elements
        while len(items) < len(stops):
            items.new(.5)
        for item, (at, color) in zip(items, stops):
            item.position, item.color = at, color if isinstance(color, tuple) else (color, color, color, 1)
        return node.outputs[0]


def blank(name):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    material.node_tree.nodes.clear()
    n = Nodes(material.node_tree)
    end = material.node_tree.nodes.new("ShaderNodeOutputMaterial")
    return material, n, end


def principled(name, bump=None, **inputs):
    """inputs use Blender's own labels with underscores: Base_Color, Transmission_Weight and so on."""
    material, n, end = blank(name)
    return finish(material, n, end, bump, **inputs)


def finish(material, n, end, bump=None, **inputs):
    named = {key.replace("_", " "): value for key, value in inputs.items()}
    if bump:
        named["Normal"] = n("ShaderNodeBump", named={"Height": bump[0], "Strength": bump[1], "Distance": bump[2]})
    n.plug(end.inputs[0], n("ShaderNodeBsdfPrincipled", named=named))
    return material


def brushed(name="titanium", color="#B9B8B6", rough=.27, grain=(3, 260, 260), scratch=.10, aniso=.55, coord="Object"):
    """Metal with the fine lines a machine leaves, cloudy patches, and a few places where it was handled."""
    material, n, end = blank(name)
    place = n("ShaderNodeTexCoord", out=("Generated", "Normal", "UV", "Object").index(coord))
    lines = n("ShaderNodeTexNoise", named={"Vector": n("ShaderNodeMapping", named={"Vector": place, "Scale": grain}), "Scale": 1.0, "Detail": 3.0})
    cloud = n("ShaderNodeTexNoise", named={"Vector": place, "Scale": 2.3, "Detail": 5.0, "Roughness": .62})
    roughness = n.math("ADD", n.math("MULTIPLY_ADD", cloud, .26, rough - .13), n.math("MULTIPLY_ADD", lines, .14, -.07), use_clamp=True)
    tint = n("ShaderNodeMix", named={0: n.ramp(cloud, (.35, 0.0), (.7, 1.0)), 6: rgb(color), 7: tuple(c * .78 for c in rgb(color)[:3]) + (1,)}, out=2, data_type="RGBA")
    return finish(material, n, end, (lines, scratch, .002), Base_Color=tint, Metallic=1.0, Roughness=roughness, Anisotropic=aniso)


def cable(name="cable", color="#C9C9CB", rough=.24):
    """Drawn wire. Each strand differs a little from the next (the `strand` attribute), and the drawing die left lines along it."""
    material, n, end = blank(name)
    strand = n("ShaderNodeAttribute", attribute_name="strand", out=2)
    uv = n("ShaderNodeTexCoord", out=2)
    along = n("ShaderNodeTexNoise", named={"Vector": n("ShaderNodeMapping", named={"Vector": uv, "Scale": (1.5, 34, 1)}), "Scale": 1.0, "Detail": 3.0})
    worn = n("ShaderNodeTexNoise", named={"Vector": n("ShaderNodeTexCoord", out=3), "Scale": 5.5, "Detail": 6.0, "Roughness": .6})
    roughness = n.math("ADD", n.math("MULTIPLY_ADD", strand, .10, rough - .11), n.math("MULTIPLY_ADD", worn, .13, -.03), use_clamp=True)
    shade = n.math("MULTIPLY_ADD", strand, .30, .78)
    tint = n("ShaderNodeMix", named={0: 1.0, 6: rgb(color), 7: n("ShaderNodeCombineColor", shade, shade, shade)}, out=2, data_type="RGBA", blend_type="MULTIPLY")
    return finish(material, n, end, (along, .06, .003), Base_Color=tint, Metallic=1.0, Roughness=roughness, Anisotropic=.5)


def ember(name="ember", strength=3.0, color=ORANGE, body=.7):
    """The one lit thing in every picture. Brightest where it faces us, so it still has a shape."""
    material, n, end = blank(name)
    facing = n("ShaderNodeLayerWeight", .35, out=1)
    level = n("ShaderNodeValue")
    level.default_value = strength
    level.node.name = "level"
    power = n.math("MULTIPLY", level, n.ramp(facing, (0.0, 1.0), (.5, .55), (1.0, .16)))
    return finish(material, n, end, Base_Color=tuple(c * body for c in rgb(color)[:3]) + (1,), Roughness=.32, Emission_Color=rgb(color), Emission_Strength=power, Coat_Weight=.6, Coat_Roughness=.12)


def lamp(name, color="#FFFFFF", strength=1.0):
    """Plain light, for hairlines and small points."""
    return principled(name, Base_Color=(0, 0, 0, 1), Specular_IOR_Level=0.0, Emission_Color=rgb(color), Emission_Strength=strength)


def lit(material, strength):
    """Lets a surface shine a little in its own colours."""
    tree, skin = material.node_tree, material.node_tree.nodes["Principled BSDF"]
    tree.links.new(skin.inputs["Base Color"].links[0].from_socket, skin.inputs["Emission Color"])
    skin.inputs["Emission Strength"].default_value = strength
    return material


def smoked(name="smoked glass", color="#6F757F", rough=.04, density=1.0):
    return principled(name, Base_Color=rgb(color), Transmission_Weight=1.0, Roughness=rough, IOR=1.46, Coat_Weight=.3 * density)


def matte(name, color, rough=.6, grain=0.0):
    material, n, end = blank(name)
    bump = None
    if grain:
        bump = (n("ShaderNodeTexNoise", named={"Vector": n("ShaderNodeTexCoord", out=3), "Scale": 180.0, "Detail": 4.0}), grain, .004)
    return finish(material, n, end, bump, Base_Color=rgb(color), Roughness=rough)


def pane(name, tint=.80, shine=.9, rough=.035, color="#FFFFFF"):
    """Thin plate glass. Light goes straight through, so what is behind it stays exactly where it is."""
    material, n, end = blank(name)
    away = n("ShaderNodeNewGeometry", out=6)  # leaving the glass at a flat angle would be a perfect mirror, which hides what is behind it
    fresnel = n.math("MULTIPLY", n("ShaderNodeFresnel", 1.5), n.math("SUBTRACT", 1.0, away))
    clear = n("ShaderNodeBsdfTransparent", tuple(c * tint for c in rgb(color)[:3]) + (1,))
    gloss = n("ShaderNodeBsdfGlossy", named={"Color": (shine, shine, shine, 1), "Roughness": rough})
    n.plug(end.inputs[0], n("ShaderNodeMixShader", fresnel, clear, gloss))
    return material


def clock(n):
    """The moment of the loop, 0 to 1. build_world.py turns it in every material at once."""
    now = n("ShaderNodeValue")
    now.node.name = "now"
    return now


def lit_up(n, now, arrive, ease=.035):
    """0 before the signal reaches this point, 1 after, and back to 0 before the loop closes."""
    since = n.math("SUBTRACT", now, arrive)
    rise = n("ShaderNodeMapRange", named={"Value": since, "From Min": 0.0, "From Max": ease}, interpolation_type="SMOOTHSTEP")
    rest = n("ShaderNodeMapRange", named={"Value": now, "From Min": .84, "From Max": .985, "To Min": 1.0, "To Max": 0.0}, interpolation_type="SMOOTHSTEP")
    head = n("ShaderNodeMapRange", named={"Value": since, "From Min": .0, "From Max": .09, "To Min": 1.0, "To Max": 0.0}, interpolation_type="SMOOTHSTEP")
    return n.math("MULTIPLY", rise, rest), n.math("MULTIPLY", rise, head)


def signal(name="signal", base=.5, peak=1.0, head=1.6, color=ORANGE):
    """The orange thread. Each point's `strand` is the moment the signal gets there."""
    material, n, end = blank(name)
    on, front = lit_up(n, clock(n), n("ShaderNodeAttribute", attribute_name="strand", out=2), .02)
    power = n.math("ADD", n.math("MULTIPLY_ADD", on, peak, base), n.math("MULTIPLY", front, head))
    facing = n("ShaderNodeLayerWeight", .35, out=1)
    power = n.math("MULTIPLY", power, n.ramp(facing, (0.0, 1.0), (.5, .62), (1.0, .22)))
    return finish(material, n, end, Base_Color=tuple(c * .5 for c in rgb(color)[:3]) + (1,), Roughness=.35, Emission_Color=rgb(color), Emission_Strength=power)


def facade(dark):
    """Walls with windows. A window is on or off by its own number, and the block brightens when the signal arrives."""
    material, n, end = blank("city")
    split = n("ShaderNodeSeparateXYZ", n("ShaderNodeAttribute", attribute_name="UVMap", out=1))
    u, v = split, split.node.outputs[1]
    arrive = n("ShaderNodeAttribute", attribute_name="strand", out=2)
    cell = n("ShaderNodeCombineXYZ", n.math("FLOOR", u), n.math("FLOOR", v), 0.0)
    chance = n("ShaderNodeTexWhiteNoise", named={"Vector": cell}, out=0, noise_dimensions="2D")
    inside = n.math("MULTIPLY", n.math("LESS_THAN", n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", u), .5)), .33), n.math("LESS_THAN", n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", v), .5)), .30))
    inside = n.math("MULTIPLY", inside, n.math("GREATER_THAN", v, 0.0))  # roofs have none
    on, _ = lit_up(n, clock(n), arrive, .05)
    share = n.math("MULTIPLY_ADD", on, .24, .17 if dark else .13)
    glow = n.math("MULTIPLY", inside, n.math("LESS_THAN", chance, share))
    power = n.math("MULTIPLY", glow, n.math("MULTIPLY_ADD", chance, 3.2, .8 if dark else .7))
    wall = n("ShaderNodeMix", named={0: inside, 6: rgb("#7D8189" if dark else "#DADBDF"), 7: rgb("#20242B" if dark else "#7C828D")}, out=2, data_type="RGBA")
    return finish(material, n, end, Base_Color=wall, Metallic=n.math("MULTIPLY_ADD", inside, .1, .25), Roughness=n.math("MULTIPLY_ADD", inside, -.32, .46), Emission_Color=rgb(AMBER), Emission_Strength=power)

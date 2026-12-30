"""What the workshop is made of: machined metal, glass, ceramic, rubber, carbon fibre and light."""
import zlib

import bpy

INK, GRAPHITE, STEEL, TITAN, PLATINUM, PORCELAIN = "#070809", "#111317", "#262B31", "#A7ADB5", "#D9DDE2", "#F5F5F7"
ORANGE, AMBER, GREEN = "#FF5A1F", "#FFAC44", "#65D6A6"
DEEP = {ORANGE: "#FF4A10", AMBER: "#FF9A2E", GREEN: "#3FD193"}  # as light these come out as the brand's colours
BRIGHT = 1.7  # any stronger and orange turns pink, so the glow round a lamp is added in scripts/compose.py


def rgb(code, alpha=1.0):
    """A screen colour as the linear light Blender works in."""
    out = [int(code[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return (*[c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in out], alpha)


class Nodes:
    """A short way to write a node tree: n("ShaderNodeMath", a, b, operation="ADD") returns the socket, and any input can be another socket."""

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
        node = self.tree.nodes.new("ShaderNodeValToRGB")
        self.plug(node.inputs[0], value)
        items = node.color_ramp.elements
        while len(items) < len(stops):
            items.new(.5)
        for item, (at, color) in zip(items, stops):
            item.position, item.color = at, color if isinstance(color, tuple) else (color, color, color, 1)
        return node.outputs[0]

    def blend(self, factor, a, b):
        return self("ShaderNodeMix", named={0: factor, 6: a, 7: b}, out=2, data_type="RGBA")


def blank(name):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    material.node_tree.nodes.clear()
    return material, Nodes(material.node_tree), material.node_tree.nodes.new("ShaderNodeOutputMaterial")


def finish(material, n, end, bump=None, **inputs):
    named = {key.replace("_", " "): value for key, value in inputs.items()}
    if bump:
        named["Normal"] = n("ShaderNodeBump", named={"Height": bump[0], "Strength": bump[1], "Distance": bump[2]})
    n.plug(end.inputs[0], n("ShaderNodeBsdfPrincipled", named=named))
    return material


def once(make):
    """Each material is made one time per scene, however often it is asked for."""
    def get(*args, **more):
        key = f"{make.__name__} {zlib.crc32(repr((args, sorted(more.items()))).encode()):08x}"
        found = bpy.data.materials.get(key)
        if found:
            return found
        out = make(*args, **more)
        out.name = key
        return out
    return get


@once
def metal(color=TITAN, rough=.30, grain="fine", scratch=.05, aniso=0.0, coat=0.0):
    """Machined metal. grain: `fine` is bead blasted, `turned` has rings from a lathe, `x`, `y` or `z` is brushed that way."""
    material, n, end = blank("metal")
    place = n("ShaderNodeTexCoord", out=3)
    if grain == "turned":
        split = n("ShaderNodeSeparateXYZ", place)
        r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", split, split), n.math("MULTIPLY", split.node.outputs[1], split.node.outputs[1])))
        lines = n("ShaderNodeTexNoise", named={"Vector": n("ShaderNodeCombineXYZ", n.math("MULTIPLY", r, 150.0), n.math("MULTIPLY", split.node.outputs[2], 60.0), 0.0), "Scale": 1.0, "Detail": 3.0})
    else:
        stretch = {"x": (3, 200, 200), "y": (200, 3, 200), "z": (200, 200, 3)}.get(grain, (90, 90, 90))
        lines = n("ShaderNodeTexNoise", named={"Vector": n("ShaderNodeMapping", named={"Vector": place, "Scale": stretch}), "Scale": 1.0, "Detail": 3.0})
    cloud = n("ShaderNodeTexNoise", named={"Vector": place, "Scale": 2.1, "Detail": 6.0, "Roughness": .62})
    fine = n("ShaderNodeTexNoise", named={"Vector": n("ShaderNodeMapping", named={"Vector": place, "Scale": (9, 70, 26), "Rotation": (.4, .3, .9)}), "Scale": 1.0, "Detail": 2.0})
    worn = n("ShaderNodeMapRange", named={"Value": fine, "From Min": .66, "From Max": .72})  # a few hairline scratches from handling
    roughness = n.math("ADD", n.math("ADD", n.math("MULTIPLY_ADD", cloud, .20, rough - .10), n.math("MULTIPLY_ADD", lines, .12, -.06)), n.math("MULTIPLY", worn, .07), use_clamp=True)
    c = rgb(color)
    tint = n.blend(n.ramp(cloud, (.35, 0.0), (.7, 1.0)), c, tuple(v * .82 for v in c[:3]) + (1,))
    return finish(material, n, end, (lines, scratch, .002), Base_Color=tint, Metallic=1.0, Roughness=roughness, Anisotropic=aniso, Coat_Weight=coat, Coat_Roughness=.15)


@once
def anodized(color="#0D0F12", rough=.36):
    """Black anodized aluminium: a dark skin that still has the metal's sheen at the edges."""
    material, n, end = blank("anodized")
    place = n("ShaderNodeTexCoord", out=3)
    grain = n("ShaderNodeTexNoise", named={"Vector": place, "Scale": 140.0, "Detail": 3.0})
    cloud = n("ShaderNodeTexNoise", named={"Vector": place, "Scale": 2.6, "Detail": 5.0})
    return finish(material, n, end, (grain, .035, .002), Base_Color=rgb(color), Metallic=.45, Roughness=n.math("MULTIPLY_ADD", cloud, .18, rough - .09), Specular_IOR_Level=.6)


@once
def plain(color, rough=.5, coat=0.0, metallic=0.0, grain=0.0):
    material, n, end = blank("plain")
    bump = (n("ShaderNodeTexNoise", named={"Vector": n("ShaderNodeTexCoord", out=3), "Scale": 160.0, "Detail": 3.0}), grain, .003) if grain else None
    return finish(material, n, end, bump, Base_Color=rgb(color), Roughness=rough, Coat_Weight=coat, Coat_Roughness=.08, Metallic=metallic)


titanium = lambda grain="fine": metal(TITAN, .30, grain, aniso=.5 if grain in "xyz" else 0)
platinum = lambda grain="fine": metal(PLATINUM, .24, grain, aniso=.5 if grain in "xyz" else 0)
steel = lambda: metal("#C6CBD2", .13, "turned", .03)
dark_steel = lambda grain="fine": metal("#3D3F43", .34, grain, aniso=.5 if grain in "xyz" else 0)
copper = lambda: metal("#C8713F", .22, "fine", .04)
brass = lambda: metal("#D9A24A", .22, "fine", .04)
gold = lambda grain="turned": metal("#F0B548", .20, grain, .06)
rubber = lambda: plain("#0B0C0E", .72, grain=.12)
ceramic = lambda: plain("#F4F1EA", .16, coat=.6)
cast = lambda: metal("#AEB4BB", .36, "fine", .09, coat=.25)  # the arms' shells: cast aluminium, blasted and lacquered
porcelain = lambda: plain("#DADCDF", .30, coat=.35, grain=.02)
signal_orange = lambda: plain("#FF4D12", .34, coat=.4)
void = lambda: plain("#020303", .8)


@once
def carbon(scale=26.0):
    """Woven carbon fibre under clear lacquer: a two by two twill whose threads catch the light in turn."""
    material, n, end = blank("carbon")
    place = n("ShaderNodeSeparateXYZ", n("ShaderNodeMapping", named={"Vector": n("ShaderNodeTexCoord", out=3), "Scale": (scale,) * 3}))
    u, v = n.math("ADD", place, place.node.outputs[2]), n.math("ADD", place.node.outputs[1], place.node.outputs[2])
    over = n.math("LESS_THAN", n.math("FLOORED_MODULO", n.math("ADD", n.math("FLOOR", u), n.math("FLOOR", v)), 4.0), 2.0)
    fold = lambda x: n.math("SINE", n.math("MULTIPLY", n.math("FRACT", x), 3.1416))
    high = n("ShaderNodeMix", named={0: over, 2: fold(u), 3: fold(v)})
    tint = n.blend(over, rgb("#0A0B0D"), rgb("#1B1D21"))
    return finish(material, n, end, (high, .35, .01), Base_Color=tint, Metallic=.6, Roughness=.42, Coat_Weight=1.0, Coat_Roughness=.05)


@once
def pane(tint=.86, rough=.03, color="#FFFFFF", shine=.45):
    """Thin optical glass. Light goes straight through, so what is behind it stays where it is."""
    material, n, end = blank("pane")
    away = n("ShaderNodeNewGeometry", out=6)
    fresnel = n.math("MULTIPLY", n("ShaderNodeFresnel", 1.5), n.math("SUBTRACT", 1.0, away))
    clear = n("ShaderNodeBsdfTransparent", tuple(c * tint for c in rgb(color)[:3]) + (1,))
    n.plug(end.inputs[0], n("ShaderNodeMixShader", fresnel, clear, n("ShaderNodeBsdfGlossy", named={"Color": (shine, shine, shine, 1), "Roughness": rough})))
    return material


@once
def glass(color="#EAF0F4", rough=.02, ior=1.46):
    material, n, end = blank("glass")
    return finish(material, n, end, Base_Color=rgb(color), Transmission_Weight=1.0, Roughness=rough, IOR=ior)


@once
def frosted(color="#DFE3E8", rough=.45):
    """Acrylic that lets light through and blurs what is behind it."""
    material, n, end = blank("frosted")
    return finish(material, n, end, Base_Color=rgb(color), Transmission_Weight=.75, Roughness=rough, IOR=1.4)


def lamp(name, color="#FFFFFF", strength=1.0):
    """Coloured light with nothing else on it. Not shared, because most of them switch on and off by themselves."""
    material, n, end = blank(name)
    return finish(material, n, end, Base_Color=(0, 0, 0, 1), Specular_IOR_Level=0.0, Emission_Color=rgb(DEEP.get(color, color)), Emission_Strength=min(strength, BRIGHT))


def ember(name="ember", strength=1.0):
    """The heart of the core. It is hottest where it faces us, so it still has a shape when it is lit."""
    material, n, end = blank(name)
    level = n("ShaderNodeValue")
    level.node.name = "level"
    level.default_value = strength
    facing = n("ShaderNodeLayerWeight", .70, out=1)
    swirl = n("ShaderNodeTexNoise", named={"Vector": n("ShaderNodeTexCoord", out=3), "Scale": 5.0, "Detail": 4.0})
    heat = n.math("MULTIPLY_ADD", swirl, .30, n.math("SUBTRACT", .86, facing))
    color = n.ramp(heat, (.10, rgb("#A81C00")), (.42, rgb("#FF4408")), (.72, rgb("#FF7A1C")), (1.0, rgb("#FFC070")))
    power = n.math("MULTIPLY", level, n.ramp(heat, (.1, .30), (.6, .85), (1.0, 1.0)))
    return finish(material, n, end, Base_Color=rgb("#1A0A05"), Roughness=.25, Coat_Weight=.6, Emission_Color=color, Emission_Strength=n.math("MULTIPLY", power, 1.9))


def heat(thing, level):
    thing.data.materials[0].node_tree.nodes["level"].outputs[0].default_value = level


def glow(thing, strength):
    """Turns a lamp up or down. Off, it is dark glass."""
    thing.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = min(max(strength, 0), BRIGHT)


def pulse(name, color=ORANGE, idle=.05, strength=1.5, tail=.10, body=None, stay=None):
    """A copper trace that a signal runs through. Each point's `strand` is the moment the signal gets there; tell() sets the time.

    `stay`: the moment the whole trace goes dark again. Without it only the pulse itself is bright."""
    material, n, end = blank(name)
    now = n("ShaderNodeValue")
    now.node.name = "now"
    since = n.math("SUBTRACT", now, n("ShaderNodeAttribute", attribute_name="strand", out=2))
    if stay is None:
        since = n.math("FLOORED_MODULO", since, 1.0)
        level = n("ShaderNodeMapRange", named={"Value": since, "From Min": 0.0, "From Max": tail, "To Min": 1.0, "To Max": 0.0}, interpolation_type="SMOOTHSTEP")
    else:
        rise = n("ShaderNodeMapRange", named={"Value": since, "From Min": 0.0, "From Max": .02})
        fall = n("ShaderNodeMapRange", named={"Value": now, "From Min": stay, "From Max": stay + .07, "To Min": 1.0, "To Max": 0.0}, interpolation_type="SMOOTHSTEP")
        level = n.math("MULTIPLY", rise, fall)
    power = n.math("MULTIPLY_ADD", level, strength, idle)
    c = rgb(body or "#C8713F")
    return finish(material, n, end, Base_Color=c, Metallic=1.0 if body is None else 0.0, Roughness=.26, Emission_Color=rgb(DEEP.get(color, color)), Emission_Strength=power)


def tell(t):
    """The moment of the loop, 0 to 1, for every pulse at once."""
    for material in bpy.data.materials:
        node = material.node_tree and material.node_tree.nodes.get("now")
        if node:
            node.outputs[0].default_value = t


@once
def bench(color="#3E444C", pitch=.30, hole=.034, rough=.30):
    """The assembly table: dark brushed metal with a grid of threaded holes, like the bed of an optical bench."""
    material, n, end = blank("bench")
    place = n("ShaderNodeTexCoord", out=3)
    split = n("ShaderNodeSeparateXYZ", place)
    near = lambda v: n.math("SUBTRACT", n.math("FRACT", n.math("DIVIDE", v, pitch)), .5)
    a, b = near(split), near(split.node.outputs[1])
    far = n.math("MULTIPLY", n.math("SQRT", n.math("ADD", n.math("MULTIPLY", a, a), n.math("MULTIPLY", b, b))), pitch)
    inside = n("ShaderNodeMapRange", named={"Value": far, "From Min": hole * .80, "From Max": hole * .84, "To Min": 1.0, "To Max": 0.0})
    rim = n("ShaderNodeMapRange", named={"Value": far, "From Min": hole * .82, "From Max": hole * 1.12})
    lines = n("ShaderNodeTexNoise", named={"Vector": n("ShaderNodeMapping", named={"Vector": place, "Scale": (2.2, 190, 1)}), "Scale": 1.0, "Detail": 3.0})
    cloud = n("ShaderNodeTexNoise", named={"Vector": place, "Scale": .9, "Detail": 7.0, "Roughness": .64})
    high = n.math("MULTIPLY_ADD", lines, .012, rim)
    c = rgb(color)
    tint = n.blend(inside, n.blend(cloud, c, tuple(v * 1.5 for v in c[:3]) + (1,)), (.0005, .0005, .0006, 1))
    rough_ = n.math("ADD", n.math("MULTIPLY_ADD", cloud, .26, rough - .13), n.math("MULTIPLY_ADD", lines, .10, -.05), use_clamp=True)
    return finish(material, n, end, (high, .30, .008), Base_Color=tint, Metallic=n.math("SUBTRACT", .85, inside, use_clamp=True), Roughness=rough_, Specular_IOR_Level=.4)


def screen(name, file, strength=1.1, clip=True):
    """A display with a drawing lit up in it. The mesh needs a UV map."""
    material, n, end = blank(name)
    image = n("ShaderNodeTexImage", n("ShaderNodeTexCoord", out=2), extension="CLIP" if clip else "REPEAT")
    image.node.image = bpy.data.images.load(str(file), check_existing=True)
    return finish(material, n, end, Base_Color=(.004, .005, .006, 1), Roughness=.10, Coat_Weight=.6, Coat_Roughness=.03, Emission_Color=image, Emission_Strength=strength)


def veil(name, color=ORANGE, strength=1.2, thick=.75):
    """Light on glass: clear when it is off, a lit sheet when it is on. heat() sets how much of it there is."""
    material, n, end = blank(name)
    level = n("ShaderNodeValue")
    level.node.name = "level"
    level.default_value = 0
    n.plug(end.inputs[0], n("ShaderNodeMixShader", n.math("MULTIPLY", level, thick), n("ShaderNodeBsdfTransparent"), n("ShaderNodeEmission", rgb(DEEP.get(color, color)), strength)))
    return material

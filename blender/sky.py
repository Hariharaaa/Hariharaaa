"""Deep space: stars, a faint band of dust, and where the sun is."""
import math
import random

import bpy
from mathutils import Vector

import lighting
import materials
import shapes
from materials import rgb

FAR = 3000


def space(theme="dark", dust=1.0):
    """An empty scene in space. Almost no light but what is put there."""
    s = lighting.studio("dark")
    tree = s.world.node_tree
    tree.nodes.clear()
    n = materials.Nodes(tree)
    way = n("ShaderNodeTexCoord", out=0)
    band = n("ShaderNodeVectorMath", way, Vector((.42, .30, .86)).normalized(), operation="DOT_PRODUCT", out=1)
    band = n("ShaderNodeMapRange", named={"Value": n.math("ABSOLUTE", band), "From Min": 0.0, "From Max": .42, "To Min": 1.0, "To Max": 0.0}, interpolation_type="SMOOTHSTEP")
    cloud = n("ShaderNodeTexNoise", named={"Vector": way, "Scale": 3.2, "Detail": 9.0, "Roughness": .62, "Distortion": .5})
    glow = n.math("MULTIPLY", n.ramp(cloud, (.46, 0.0), (.86, 1.0)), n.math("MULTIPLY_ADD", band, .85, .15))
    color = n("ShaderNodeMix", named={0: glow, 6: rgb("#030508"), 7: rgb("#141F38")}, out=2, data_type="RGBA")
    n.plug(tree.nodes.new("ShaderNodeOutputWorld").inputs[0], n("ShaderNodeBackground", color, 1.0 * dust))
    s.render.film_transparent = False
    c = s.cycles  # space is mostly black, so light needs few bounces, and a film hides the rest
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 5, 1, 3, 4, 14
    s.render.image_settings.color_mode, s.render.image_settings.color_depth = "RGB", "16"
    return s


def stars(count=900, wide=(1500, 1000), seed=640, size=1.0):
    """In front of the camera, far behind everything else. A few are large, most are dust."""
    bpy.context.view_layer.update()
    dice, eye = random.Random(seed), bpy.context.scene.camera
    turn = eye.matrix_world.to_3x3()
    kinds = [shapes.ball("star", 1.0, materials.lamp(f"star {c}", c, p), (0, 0, 9000), 1) for c, p in (("#F2F5FA", 1.6), ("#BFD6FF", 1.8), ("#FFD9B0", 1.5))]
    for kind in kinds:
        kind.visible_diffuse = kind.visible_glossy = False
    spots = [(eye.location + turn @ Vector((dice.uniform(-wide[0], wide[0]), dice.uniform(-wide[1], wide[1]), -FAR)), size * (.42 + .5 * dice.random() ** 2 + 2.3 * dice.random() ** 14)) for _ in range(count)]
    for k, kind in enumerate(kinds):
        mine = spots[k::3] if k else spots[0::3]
        for thing in shapes.copies("star", kind, [p for p, _ in mine], [r for _, r in mine]):
            thing.visible_diffuse = thing.visible_glossy = thing.visible_shadow = False
    eye.data.clip_end = FAR * 2


def direction(yaw, height):
    """A direction from the camera's place: yaw to the right of straight ahead (+y), height above level. Degrees."""
    a, b = math.radians(yaw), math.radians(height)
    return Vector((math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b)))

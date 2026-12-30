"""The worlds on the way out, one for each section heading: made from noise, except Earth, which has its real coastlines."""
import math

import bpy
from mathutils import Vector

import earth
import lighting
import materials
import shapes
import sky
from materials import rgb
from stage import film, ring, unseen


def rock(name, low, high, dust=None, scale=2.2, rough=.7, craters=0.0, bump=.6):
    m, n, end = materials.blank(name)
    place = n("ShaderNodeTexCoord", out=3)
    big = n("ShaderNodeTexNoise", named={"Vector": place, "Scale": scale, "Detail": 14.0, "Roughness": rough, "Distortion": .3})
    tint = n.ramp(big, (.32, rgb(low)), (.62, rgb(high)))
    if dust:
        patches = n("ShaderNodeTexNoise", named={"Vector": place, "Scale": scale * .55, "Detail": 6.0, "Roughness": .6})
        tint = n("ShaderNodeMix", named={0: n.ramp(patches, (.46, 0.0), (.62, .85)), 6: tint, 7: rgb(dust)}, out=2, data_type="RGBA")
    level = big
    for size in (5.0, 11.0, 24.0) if craters else ():
        cell = n("ShaderNodeTexVoronoi", named={"Vector": place, "Scale": size, "Randomness": 1.0})
        bowl = n.ramp(cell, (0, 0.0), (.20, .25), (.27, 1.0), (.36, .55), (1, .55))
        level = n.math("ADD", level, n.math("MULTIPLY", bowl, craters))
    return materials.finish(m, n, end, (level, bump, .05), Base_Color=tint, Roughness=.95, Specular_IOR_Level=.1)


def banded(name, colors, stretch=9.0, swirl=1.0):
    """Gas: belts that shear past each other."""
    m, n, end = materials.blank(name)
    place = n("ShaderNodeTexCoord", out=3)
    curl = n("ShaderNodeTexNoise", named={"Vector": n("ShaderNodeMapping", named={"Vector": place, "Scale": (1.6, 1.6, 6.0)}), "Scale": 1.7, "Detail": 10.0, "Roughness": .62, "Distortion": 1.2 * swirl})
    split = n("ShaderNodeSeparateXYZ", place)
    lat = n.math("ADD", n.math("MULTIPLY", split.node.outputs[2], stretch * .1), n.math("MULTIPLY_ADD", curl, .15 * swirl, 0))
    belts = n("ShaderNodeTexNoise", named={"Vector": n("ShaderNodeCombineXYZ", 0.0, 0.0, lat), "Scale": 5.2, "Detail": 3.2, "Roughness": .66})
    stops = [(.28 + .44 * i / (len(colors) - 1), rgb(c)) for i, c in enumerate(colors)]
    return materials.finish(m, n, end, None, Base_Color=n.ramp(belts, *stops), Roughness=.8, Specular_IOR_Level=.1)


def gas_giant(name, colors, r, at, rings=False, tilt=(24, -20)):
    ball = shapes.ball(name, r, banded(name, colors), at, 7)
    ball.rotation_euler = [math.radians(v) for v in (*tilt, 0)]
    if rings:
        m, n, end = materials.blank(name + " rings")
        far = n("ShaderNodeVectorMath", n("ShaderNodeTexCoord", out=3), operation="LENGTH", out=1)
        gaps = n("ShaderNodeTexNoise", named={"Vector": n("ShaderNodeCombineXYZ", far, 0.0, 0.0), "Scale": 22.0 / r, "Detail": 9.0, "Roughness": .78})
        cassini = n.math("GREATER_THAN", n.math("ABSOLUTE", n.math("SUBTRACT", far, r * 1.98)), r * .035)
        dense = n.math("MULTIPLY", n.ramp(gaps, (.34, .04), (.60, .92)), cassini)
        n.plug(end.inputs[0], n("ShaderNodeMixShader", dense, n("ShaderNodeBsdfTransparent"), n("ShaderNodeBsdfDiffuse", rgb("#D9C3A2"))))
        disc = shapes.turned("rings", [(0, r * 1.32), (0, r * 2.35)], m, at, sides=256, open=True)
        disc.rotation_euler = ball.rotation_euler
    return ball


def halo(r, at, sun, color="#6FA8FF", strength=1.0, thick=.03):
    """A thin air for worlds that have one."""
    m, n, end = materials.blank("halo")
    normal, seen = n("ShaderNodeNewGeometry", out=1), n("ShaderNodeNewGeometry", out=4)
    facing = n.math("ABSOLUTE", n("ShaderNodeVectorMath", normal, seen, operation="DOT_PRODUCT", out=1))
    lit = n("ShaderNodeMapRange", named={"Value": n("ShaderNodeVectorMath", n("ShaderNodeVectorMath", n("ShaderNodeTexCoord", out=3), operation="NORMALIZE"), tuple(Vector(sun).normalized()), operation="DOT_PRODUCT", out=1), "From Min": -.05, "From Max": .7})
    rim = n.math("MULTIPLY", n.math("POWER", n.math("SUBTRACT", 1.0, facing), 3.0), n("ShaderNodeMapRange", named={"Value": facing, "From Min": 0.0, "From Max": math.sqrt(2 * thick) * .9}))
    n.plug(end.inputs[0], n("ShaderNodeAddShader", n("ShaderNodeBsdfTransparent"), n("ShaderNodeEmission", rgb(color), n.math("MULTIPLY", n.math("MULTIPLY", rim, lit), 2.4 * strength))))
    m.use_backface_culling = True
    return unseen(shapes.ball("halo", r * (1 + thick), m, at, 6), "shadow", "diffuse", "glossy")


NAMES = ("orbit", "moon", "mars", "jupiter", "saturn", "neptune", "home")


@film((760, 330), samples=96, cuts=NAMES)
def world(cut):
    """The world stands at the right and fades out to the left, where the heading is."""
    sky.space()
    lighting.camera(0, 0, .01, (0, 0, 0), 60)
    sun = Vector((.55, -.62, .46)).normalized() if cut not in ("home", "orbit") else Vector((-.45, -.7, .5)).normalized()
    earth.sunlight(sun, 5.2, .5)
    at, r = Vector((3.1, 16, -1.7)), 3.5
    if cut in ("orbit", "home"):
        globe, _ = earth.globe(r if cut == "orbit" else 2.0, sun, thick=.026, night=6)
        globe.location = at if cut == "orbit" else (3.4, 16, .1)
        earth.facing(globe, 80, 14, -globe.location, (.2, .1, 1))
        if cut == "home":
            shapes.ball("moon", .42, rock("moon", "#6F6E6C", "#B4B2AD", None, 2.4, .7, .5), (.3, 15, 1.0), 6)
    elif cut == "moon":
        shapes.ball("moon", r, rock("moon", "#5F5F60", "#B9B7B2", "#4A4B4F", 1.5, .68, .55, .8), at, 7).rotation_euler = (.4, 1.1, .3)
    elif cut == "mars":
        shapes.ball("mars", r, rock("mars", "#7A3318", "#D07A42", "#4C241A", 1.3, .70, .25, .5), at, 7).rotation_euler = (.2, .5, 1.0)
        halo(r, at, sun, "#FFB48A", .8)
    elif cut == "jupiter":
        gas_giant("jupiter", ("#8C5A3C", "#E8D3B4", "#C08A5E", "#F4E8D4", "#A06844", "#E2C49C"), r, at, tilt=(8, -14))
    elif cut == "saturn":
        gas_giant("saturn", ("#B99A6C", "#EAD9B2", "#D2B585", "#F3E8CC"), 1.75, (3.0, 16, -.1), True, (22, -18))
    elif cut == "neptune":
        gas_giant("neptune", ("#1C3FA8", "#3F74E8", "#2B57CC", "#78A6FF"), 2.6, (3.3, 16, -.7), tilt=(28, -26))
        halo(2.6, (3.3, 16, -.7), sun, "#7FB4FF", 1.0)
    sky.stars(260, (1300, 640), size=1.3)

"""The studio every picture is taken in: the room, the lights, the floor, the camera and the render settings.

Nothing behind the object is rendered. The floor fades out to transparent, so the picture sits on the README's own plate colour.
"""
import math

import bpy
from mathutils import Vector

from materials import Nodes, blank, rgb


def studio(theme, exposure=0.0):
    """An empty scene with a room for metal to mirror. Dark: a black room with one pale ceiling. Light: a white room with dark panels."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    world = scene.world = bpy.data.worlds.new("room")
    world.use_nodes = True
    world.node_tree.nodes.clear()
    n = Nodes(world.node_tree)
    way = n("ShaderNodeSeparateXYZ", n("ShaderNodeTexCoord", out=0))
    height = n("ShaderNodeSeparateXYZ", n("ShaderNodeTexCoord", out=0), out=2)
    if theme == "dark":
        sky = n.ramp(n.math("MULTIPLY_ADD", height, .5, .5), (.0, .004), (.5, .010), (.72, .035), (1.0, .10))
    else:  # white metal in a white room has no shape, so the room gets dark panels to mirror
        panels = n("ShaderNodeTexWave", named={"Vector": n("ShaderNodeTexCoord", out=0), "Scale": .62, "Distortion": 0.0, "Phase Offset": 1.1}, out=1)
        wall = n.ramp(panels, (.34, .03), (.60, .85))
        roof = n.ramp(height, (.0, 0.0), (.55, 1.0))
        sky = n("ShaderNodeMix", named={0: roof, 6: wall, 7: (.95, .95, .97, 1)}, out=2, data_type="RGBA")
    n.plug(world.node_tree.nodes.new("ShaderNodeOutputWorld").inputs[0], n("ShaderNodeBackground", sky, 1.0))

    scene.render.engine = "CYCLES"
    gpu = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("METAL", "OPTIX", "CUDA", "HIP", "ONEAPI"):
        try:
            gpu.compute_device_type = kind
        except TypeError:
            continue
        gpu.get_devices()
        if any(d.type == kind for d in gpu.devices):
            for d in gpu.devices:
                d.use = d.type == kind
            scene.cycles.device = "GPU"
            break
    cycles = scene.cycles
    cycles.use_adaptive_sampling, cycles.adaptive_threshold = True, .015
    cycles.use_denoising, cycles.denoiser = True, "OPENIMAGEDENOISE"
    cycles.denoising_use_gpu = True
    cycles.max_bounces, cycles.glossy_bounces, cycles.transmission_bounces, cycles.transparent_max_bounces = 10, 6, 10, 16
    cycles.sample_clamp_indirect, cycles.blur_glossy = 6, .4
    cycles.caustics_reflective = cycles.caustics_refractive = False
    cycles.volume_biased = True  # the default way of tracing clouds and air leaves bright green and red sparks
    scene.render.film_transparent = True
    scene.render.use_persistent_data = True
    scene.render.image_settings.file_format, scene.render.image_settings.color_mode = "PNG", "RGBA"
    scene.view_settings.view_transform, scene.view_settings.look = "Khronos PBR Neutral", "None"  # keeps the vermilion the brand's vermilion
    scene.view_settings.exposure = exposure
    return scene


def softbox(name, at, to, size, power, color="#FFFFFF", spread=170, seen=True):
    """A rectangular studio light. Metal mirrors its shape, which is most of what makes metal look like metal."""
    data = bpy.data.lights.new(name, "AREA")
    data.shape, data.size, data.size_y, data.energy, data.color = "RECTANGLE", *size, power, rgb(color)[:3]
    data.spread = math.radians(spread)
    thing = bpy.data.objects.new(name, data)
    aim(thing, at, to)
    thing.visible_glossy, thing.visible_camera = seen, False
    bpy.context.scene.collection.objects.link(thing)
    return thing


def aim(thing, at, to):
    thing.location = at
    thing.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()


def three_lights(theme, middle, size, power=1.0):
    """Key from the upper left, a long strip along the top, and a cold rim behind that draws the outline."""
    x, y, z = middle
    k = size * size * power
    dark = theme == "dark"
    return dict(
        top=softbox("top", (x, y - .1 * size, z + 1.25 * size), middle, (1.9 * size, .5 * size), (62 if dark else 60) * k),
        key=softbox("key", (x - 1.35 * size, y - 1.25 * size, z + .75 * size), middle, (.5 * size, 1.5 * size), (46 if dark else 40) * k),
        rim=softbox("rim", (x + 1.2 * size, y + 1.15 * size, z + .7 * size), middle, (.35 * size, 1.6 * size), (75 if dark else 30) * k, "#EAF0FF"))


def world_lights(theme, strength=1.0):
    """For the miniature world: a low sun from the left for the mountains, tall strips for the metal rims, and light inside the machine. Returns the strip that travels."""
    dark, k = theme == "dark", strength * (1 if theme == "dark" else .62)
    softbox("key", (-6.2, -2.6, 4.6), (0, .2, .2), (1.6, 1.6), 560 * k, "#FFF1E2")
    softbox("top", (.6, 1.6, 6.2), (0, 0, 0), (5.5, 2.4), 170 * k, "#E6EEFF")
    softbox("rim", (5.6, 5.0, 1.8), (.4, 0, -.2), (1.1, 4.2), 620 * k, "#CFE0FF")
    softbox("horizon", (1.5, 10, 2.5), (.5, 0, 0), (17, 2.6), (190 if dark else 300) * k, "#C9DAF5")  # what the sea and the glass mirror
    softbox("back", (-5.4, 5.2, .6), (0, 0, -.6), (.8, 4.4), 420 * k, "#DCE6FF")
    softbox("left", (-4.6, -5.4, -.9), (0, 0, -1.0), (.55, 4.4), 150 * k, "#F3F6FF")
    softbox("right", (5.6, -4.0, -.8), (0, 0, -1.0), (.40, 4.4), 190 * k, "#E8F0FF")
    softbox("machine", (0, 0, -.375), (0, 0, -2), (2.4, 2.4), 13 * k, "#DCE8FF", 175, False)
    for z, r in ((-.94, 1.9), (-2.75, 1.0)):
        softbox("network", (0, 0, z), (0, 0, -1.6), (r, r), (15 if z > -2 else 8) * k, "#E3ECFF", 170, False)
    return softbox("sweep", (0, -6, 2.2), (0, 0, -.4), (.30, 5.0), 0, "#FFFFFF")


def floor(theme, middle=(0, 0), z=0.0, solid=1.0, fade=4.0, squash=(1, 1), rough=.2, color=None):
    """A polished floor that is only there near the object. `solid` and `fade` are where it starts and stops fading."""
    material, n, end = blank("floor")
    from shapes import mesh
    spot = n("ShaderNodeTexCoord", out=3)
    far = n("ShaderNodeVectorMath", n("ShaderNodeMapping", named={"Vector": spot, "Scale": (*squash, 1)}), operation="LENGTH", out=1)
    here = n("ShaderNodeMapRange", named={"Value": far, "From Min": solid, "From Max": fade, "To Min": 1.0, "To Max": 0.0}, interpolation_type="SMOOTHSTEP")
    cloud = n("ShaderNodeTexNoise", named={"Vector": spot, "Scale": 1.7, "Detail": 6.0, "Roughness": .6})
    surface = n("ShaderNodeBsdfPrincipled", named={"Base Color": rgb(color or ("#0B0C0F" if theme == "dark" else "#F5F5F7")), "Roughness": n.math("MULTIPLY_ADD", cloud, .16, rough - .08), "Specular IOR Level": .5 if theme == "dark" else .3})
    n.plug(end.inputs[0], n("ShaderNodeMixShader", here, n("ShaderNodeBsdfTransparent"), surface))
    size = fade * 1.3 / min(squash)
    thing = mesh("floor", [(-size, -size, 0), (size, -size, 0), (size, size, 0), (-size, size, 0)], [(0, 1, 2, 3)], material)
    thing.location = (*middle, z)
    apart = bpy.data.collections.new("not on the floor")  # the rim light is for edges: mirrored in the floor it is only a white patch
    apart.objects.link(thing)
    apart.collection_objects[0].light_linking.link_state = "EXCLUDE"
    for light in bpy.context.scene.objects:
        if light.type == "LIGHT" and light.name.split(".")[0] in ("rim", "wash", "side"):
            light.light_linking.receiver_collection = apart
    return thing


def camera(yaw, pitch, far, look, lens=70, shift=(0, 0), stop=None, focus=None):
    """yaw 0 looks at the front, positive yaw steps to the right of it. `stop` turns on depth of field."""
    data = bpy.data.cameras.new("camera")
    data.lens, data.shift_x, data.shift_y = lens, *shift
    data.clip_end = 1000
    thing = bpy.data.objects.new("camera", data)
    bpy.context.scene.collection.objects.link(thing)
    bpy.context.scene.camera = thing
    orbit(thing, yaw, pitch, far, look)
    if stop:
        data.dof.use_dof, data.dof.aperture_fstop = True, stop
        data.dof.focus_distance = (Vector(focus or look) - thing.location).length
    return thing


def orbit(thing, yaw, pitch, far, look):
    a, b = math.radians(yaw), math.radians(pitch)
    at = Vector(look) + far * Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)))
    aim(thing, at, look)


def on_paper(point):
    """Where a point in the scene lands in the picture, as fractions from the top left. Labels are placed with it."""
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    x, y, _ = world_to_camera_view(bpy.context.scene, bpy.context.scene.camera, Vector(point))
    return round(x, 4), round(1 - y, 4)

"""The room, its lamps, the camera and the render settings. Dark is the workshop at night; light is the same room with everything on."""
import math

import bpy
from mathutils import Vector

import materials as M
from materials import Nodes, rgb


def studio(theme="dark", exposure=0.0, room=1.0):
    """An empty scene with a room for metal to mirror."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    world = scene.world = bpy.data.worlds.new("room")
    world.use_nodes = True
    world.node_tree.nodes.clear()
    n = Nodes(world.node_tree)
    height = n("ShaderNodeSeparateXYZ", n("ShaderNodeTexCoord", out=0), out=2)
    up = n.math("MULTIPLY_ADD", height, .5, .5)
    sky = n.ramp(up, (.0, .006), (.5, .022), (.74, .06), (1.0, .16)) if theme == "dark" else n.ramp(up, (.0, .30), (.45, .62), (.75, .95), (1.0, 1.0))
    n.plug(world.node_tree.nodes.new("ShaderNodeOutputWorld").inputs[0], n("ShaderNodeBackground", sky, room))
    render(scene)
    scene.view_settings.exposure = exposure
    return scene


def render(scene):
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
    cycles.use_adaptive_sampling, cycles.adaptive_threshold = True, .02
    cycles.use_denoising, cycles.denoiser, cycles.denoising_use_gpu = True, "OPENIMAGEDENOISE", True
    cycles.max_bounces, cycles.diffuse_bounces, cycles.glossy_bounces, cycles.transmission_bounces, cycles.transparent_max_bounces = 8, 2, 4, 8, 12
    cycles.sample_clamp_indirect, cycles.sample_clamp_direct, cycles.blur_glossy = 4, 12, .6
    cycles.caustics_reflective = cycles.caustics_refractive = False
    cycles.volume_biased = True
    scene.render.use_persistent_data = True
    scene.render.image_settings.file_format, scene.render.image_settings.color_mode = "PNG", "RGB"
    scene.view_settings.view_transform, scene.view_settings.look = "Khronos PBR Neutral", "None"  # keeps the orange the brand's orange


def softbox(name, at, to, size, power, color="#FFFFFF", spread=170, seen=True, only=None):
    """A rectangular studio light. Metal mirrors its shape, which is most of what makes metal look like metal."""
    data = bpy.data.lights.new(name, "AREA")
    data.shape, data.size, data.size_y, data.energy, data.color = "RECTANGLE", *size, power, rgb(color)[:3]
    data.spread = math.radians(spread)
    thing = bpy.data.objects.new(name, data)
    aim(thing, at, to)
    thing.visible_glossy, thing.visible_camera = seen, False
    bpy.context.scene.collection.objects.link(thing)
    if only:
        lit = bpy.data.collections.new("lit")
        for part in only:
            for x in (part, *part.children_recursive):
                lit.objects.link(x)
        thing.light_linking.receiver_collection = lit
    return thing


def aim(thing, at, to):
    thing.location = at
    thing.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()


def spare(light, *things):
    """Keep a light off some parts, where its reflection would show up as a pale square. Once for each light."""
    out = bpy.data.collections.new("spared")
    for thing in things:
        for part in (thing, *thing.children_recursive):
            out.objects.link(part)
    for part in out.collection_objects:
        part.light_linking.link_state = "EXCLUDE"
    light.light_linking.receiver_collection = out


def product(middle, size=3.0, power=1.0, theme="dark", warm="#FFE9D2", cold="#E6ECF3", only=None):
    """Lamps for one machine on the bench: a warm key from the upper left, a long strip overhead, and a cold rim that draws its outline.

    `only`: the machine itself, so the orange edge light doesn't spill onto the bench."""
    out = {}
    at, k = Vector(middle), size * size * power * (1.25 if theme == "dark" else .55)
    if theme == "dark":  # so the side that faces us isn't black
        out["fill"] = softbox("fill", at + Vector((-.35, -2.4, .9)) * size, at, (size * 1.6, size * .9), 7 * k, "#F3F1EE", seen=False)
    return out | dict(
        key=softbox("key", at + Vector((-1.15, -1.15, 1.05)) * size, at, (size * .5, size * .9), 26 * k, warm),
        top=softbox("top", at + Vector((.1, -.05, 1.5)) * size, at, (size * 1.8, size * .22), 26 * k, "#FFFFFF"),
        rim=softbox("rim", at + Vector((1.15, 1.10, .75)) * size, at, (size * .25, size * 1.4), 44 * k, cold),
        low=softbox("low", at + Vector((.9, -1.4, .2)) * size, at, (size * .35, size * .9), 5 * k, cold),
        edge=softbox("edge", at + Vector((-1.3, .9, .4)) * size, at, (size * .14, size * 1.2), 9 * k, "#FF9A5C", only=only))

"""The first picture on the page: sunrise over the Indian Ocean, from beside the station.

Fifteen seconds. The sun clears the horizon, a satellite passes, the station's windows light up one by one, a signal goes down
to Chennai, and everything drifts back to where it was.
"""
import math

import bpy
from mathutils import Euler, Matrix, Vector

import astronaut
import earth
import lighting
import materials
import shapes
import sky
import station
from sky import direction
from stage import ease, film, wave

HOME = (80.27, 13.08)  # Chennai
CUTS = {
    "wide": dict(size=(1200, 720), lens=35, limb=(-5.2, 13), sun=(-1.0, -5.6), body=(.90, 4.12, -1.10), lean=(-9, -15, -30), dock=(22.0, 74, 11.8), turn=(58, -25, 8), scale=2.75),
    "tall": dict(size=(720, 1000), lens=40, limb=(-14.5, 4), sun=(-6.5, -14.4), body=(.10, 4.7, -1.62), lean=(-9, -12, -30), dock=(9.5, 80, 2.6), turn=(58, -25, 8), scale=2.1),
}


@film({cut: shot["size"] for cut, shot in CUTS.items()}, 15, 12, 40, ("wide", "tall"))
def hero(cut="wide"):
    shot = CUTS[cut]
    s = sky.space()
    eye = lighting.camera(0, 0, .01, (0, 0, 0), shot["lens"])
    seat = Vector((0, 0, 0))

    # Earth: close enough to fill the foot of the picture. `limb` is where its edge crosses the middle.
    size, far = 400.0, 540.0
    middle = direction(shot["limb"][1], shot["limb"][0] - math.degrees(math.asin(size / far))) * far
    sun = direction(*shot["sun"])
    world, cloud = earth.globe(size, sun, True, thick=.0145, night=7.5, haze=1.25)
    world.location = middle
    below = -middle.normalized()
    ahead = Vector((0, 1, 0))
    ahead = (ahead - below * ahead.dot(below)).normalized()
    spin = math.radians(24)
    earth.facing(world, 78.6, 13.0, below * math.cos(spin) + ahead * math.sin(spin), ahead)
    rest = world.rotation_quaternion.copy()
    lamp = earth.sunlight(sun, 7.5, .5)

    # the station, high and to the right
    dock = direction(shot["dock"][0], shot["dock"][2]) * shot["dock"][1]
    base, ring, wings = station.station()
    base.location, base.scale = dock, (shot["scale"],) * 3
    base.rotation_euler = [math.radians(v) for v in shot["turn"]]

    # the visitor
    who = astronaut.build(astronaut.FLOATING)
    body = who["body"]
    holder = bpy.data.objects.new("drift", None)
    s.collection.objects.link(holder)
    centre = Vector((0, 0, 1.05))
    body.parent, body.location = holder, -centre
    holder.location = Vector(shot["body"]) + centre
    lean = Euler([math.radians(v) for v in shot["lean"]])

    near = Vector(holder.location)  # a copy: the holder itself moves
    lighting.softbox("key", near + Vector((-3.4, -3.2, 2.3)), near, (1.5, 1.5), 190, "#FFF3E4", seen=False)
    lighting.softbox("earthshine", near + Vector((-.4, .6, -3.6)), near, (4.5, 4.5), 120, "#4F8FFF", seen=False)
    lighting.softbox("station light", near + Vector((2.6, 1.6, 2.4)), near, (.5, 2.2), 170, "#DCE8FF", seen=False)
    lighting.softbox("dock light", dock + Vector((-26, -34, 16)), dock, (14, 14), 26000, "#E6EEFF", seen=False)
    lighting.softbox("dock shine", dock + Vector((0, -6, -40)), dock, (40, 40), 15000, "#4F8FFF", seen=False)

    # what the visor mirrors is behind the camera: the day side of the planet, which only mirrors can see
    before = set(bpy.data.materials)
    mirror, _ = earth.globe(2000, (-.15, .62, .77), thick=.012, haze=1.0)
    for m in set(bpy.data.materials) - before:
        for node in m.node_tree.nodes:
            if node.name.startswith("sun"):
                node.name = "fixed sun"
    mirror.location = near + Vector((-.22, -.50, -.84)).normalized() * 2016
    earth.facing(mirror, 78, 8, near - mirror.location, (.2, .3, 1))
    for part in mirror.children:
        part.visible_camera = part.visible_diffuse = part.visible_shadow = False

    # the satellite's path, and the signal
    bird = station.satellite(1.0)
    a, b = (direction(-7, 19) * 34, direction(34, -5.0) * 34) if cut == "wide" else (direction(-20, 5.5) * 44, direction(19, -5.5) * 44)

    bpy.context.view_layer.update()
    lon, lat = (math.radians(v) for v in HOME)
    place = world.matrix_world @ (Vector((math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat))) * 1.0005)
    start = dock + (place - dock).normalized() * 6
    line = [start + (place - start) * (i / 260) for i in range(261)]
    thick = [(p - seat).length * .00062 for p in line]
    points, faces, uv = shapes.sweep(line, thick, 6)
    message = shapes.mesh("message", points, faces, station.message(), uv, [.47 + .10 * u for u, _ in ((q[0] / (place - start).length, 0) for q in uv)])
    message.visible_shadow = message.visible_diffuse = message.visible_glossy = False
    out = (place - middle).normalized()
    rings = []
    for k in range(3):
        circle = [(math.cos(q) * 1.0, math.sin(q) * 1.0, 0) for q in [math.tau * i / 72 for i in range(73)]]
        rings.append(shapes.tubes("ripple", [circle], .035, materials.lamp(f"ripple {k}", "#45D9FF", 0), 6))
        rings[-1].location, rings[-1].rotation_euler = place + out * .3, out.to_track_quat("Z", "Y").to_euler()

    sky.stars(1000, (2300, 1500) if cut == "wide" else (1500, 2000), size=1.35)

    def at(t):
        station.tell(t)
        rise = ease(0, .22, t) - ease(.80, 1.0, t)
        now = direction(shot["sun"][0], shot["sun"][1] + 1.55 * rise)
        earth.shine(now)
        lamp.rotation_euler = now.to_track_quat("Z", "Y").to_euler()
        lamp.data.energy = 5.0 + 4.0 * rise
        world.rotation_quaternion = (Matrix.Rotation(math.radians(1.5) * wave(t), 4, below.cross(ahead)) @ rest.to_matrix().to_4x4()).to_quaternion()
        cloud.rotation_euler = (0, 0, math.radians(.35) * wave(t, 1, .2))
        eye.location = seat + Vector((.10 * wave(t), .05 * (1 - math.cos(math.tau * t)), .03 * wave(t, 1, .25)))
        eye.rotation_euler = Euler((math.radians(90 + .25 * wave(t, 1, .1)), 0, math.radians(-.5 * wave(t))))
        ring.rotation_euler = (0, 0, math.radians(90) * t)
        for k, wing in enumerate(wings):
            wing.rotation_euler = (math.radians(90 + 9 * wave(t, 1, .25 * (k % 2))), 0, 0)
        holder.rotation_euler = Euler((lean.x + math.radians(3.2) * wave(t, 1, .15), lean.y + math.radians(3.0) * wave(t), lean.z + math.radians(9) * wave(t, 1, -.12)))
        holder.location = near + Vector((.02 * wave(t, 1, .4), 0, .045 * wave(t, 1, .1)))
        who["head"].rotation_euler = (math.radians(3) * wave(t, 1, .3), 0, math.radians(8) * wave(t, 1, .02))
        for k, arm in enumerate(who["arms"]):
            arm.rotation_euler = (math.radians(5) * wave(t, 1, .2 + .3 * k), math.radians(3.5) * wave(t, 1, .45 * k), 0)
        for k, leg in enumerate(who["legs"]):
            leg.rotation_euler = (math.radians(4) * wave(t, 1, .55 + .22 * k), 0, 0)
        pass_by = (t - .18) / .36
        bird.location = a + (b - a) * pass_by + Vector((0, 0, 1.5)) * (1 - (2 * pass_by - 1) ** 2)
        bird.rotation_euler = (.5, .35 + 1.1 * t, .7)
        bird.hide_render = not -.1 < pass_by < 1.1
        for k, ripple in enumerate(rings):
            since = (t - .575 - k * .045) / .15
            alive = 0 < since < 1
            ripple.hide_render = not alive
            ripple.scale = (2 + 13 * max(since, .01),) * 3
            ripple.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.2 * (1 - since) if alive else 0
    return at

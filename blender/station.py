"""What people have put in orbit: the research station, the satellites, and the small ship that visits.

The station is a spine with a turning ring round it: laboratories on the spine, homes in the ring, a telescope at one end.
"""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector

import materials
import shapes
from materials import rgb


def hull(name, color="#D9DCE1", panel=6.0, dirt=.5):
    """Painted metal in plates: thin gaps, every plate a slightly different white, streaks where things vented."""
    m, n, end = materials.blank(name)
    place = n("ShaderNodeTexCoord", out=3)
    plates = n("ShaderNodeTexBrick", named={"Vector": n("ShaderNodeMapping", named={"Vector": place, "Rotation": (math.pi / 2, 0, 0)}), "Color1": (1, 1, 1, 1), "Color2": (.62, .64, .68, 1), "Mortar": (.12, .13, .15, 1), "Scale": panel, "Mortar Size": .012, "Mortar Smooth": .2, "Bias": -.35, "Brick Width": .9, "Row Height": .42})
    wear = n("ShaderNodeTexNoise", named={"Vector": place, "Scale": 4.0, "Detail": 8.0, "Roughness": .7})
    tint = n("ShaderNodeMix", named={0: 1.0, 6: rgb(color), 7: plates}, out=2, data_type="RGBA", blend_type="MULTIPLY")
    tint = n("ShaderNodeMix", named={0: n.math("MULTIPLY", n.ramp(wear, (.40, 0.0), (.72, 1.0)), dirt), 6: tint, 7: rgb("#6D6F75")}, out=2, data_type="RGBA")
    return materials.finish(m, n, end, (plates.node.outputs[1], .5, -.01), Base_Color=tint, Metallic=.35, Roughness=n.math("MULTIPLY_ADD", wear, .3, .30))


def cells(name="solar cells"):
    """Solar panels: deep blue tiles with silver threads."""
    m, n, end = materials.blank(name)
    uv = n("ShaderNodeTexCoord", out=2)
    grid = n("ShaderNodeTexBrick", named={"Vector": uv, "Color1": rgb("#0F2454"), "Color2": rgb("#17357A"), "Mortar": rgb("#B9A06A"), "Scale": 1.0, "Mortar Size": .035, "Mortar Smooth": .1, "Bias": 0.0, "Brick Width": 1.0, "Row Height": 1.0}, offset=0.0)
    return materials.finish(m, n, end, None, Base_Color=grid, Metallic=.55, Roughness=.24, Coat_Weight=.8, Coat_Roughness=.08)


def foil(name="foil", color="#C79A4B"):
    m, n, end = materials.blank(name)
    crumple = n("ShaderNodeTexVoronoi", named={"Vector": n("ShaderNodeTexCoord", out=3), "Scale": 34.0, "Randomness": 1.0})
    return materials.finish(m, n, end, (crumple, .8, .01), Base_Color=rgb(color), Metallic=1.0, Roughness=.26)


def windows(name="windows", strength=7.0):
    """Lit from inside. Each window's `strand` is the moment in the loop it switches on; the clock is turned from outside."""
    m, n, end = materials.blank(name)
    on, front = materials.lit_up(n, materials.clock(n), n("ShaderNodeAttribute", attribute_name="strand", out=2), .012)
    level = n.math("MULTIPLY_ADD", n.math("ADD", on, n.math("MULTIPLY", front, .8)), strength, strength * .10)
    return materials.finish(m, n, end, None, Base_Color=rgb("#0B0E14"), Roughness=.12, Emission_Color=rgb("#FFD9A0"), Emission_Strength=level)


def tell(now):
    """Sets the clock in every material that has one."""
    for m in bpy.data.materials:
        if m.use_nodes and "now" in m.node_tree.nodes:
            m.node_tree.nodes["now"].outputs[0].default_value = now


def paint():
    return dict(hull=hull("station hull"), dark=materials.principled("station dark", Base_Color=rgb("#2A2F38"), Metallic=.7, Roughness=.42), metal=materials.brushed("station metal", "#A9AEB6", .32, (40, 40, 40)), cells=cells(), foil=foil(),
                glass=windows(), orange=materials.principled("station orange", Base_Color=rgb("#D9521F"), Roughness=.45), lamp=materials.lamp("station lamp", "#FF713D", 14), white=materials.lamp("station white lamp", "#F4F8FF", 12), cyan=materials.lamp("station cyan lamp", "#45D9FF", 8))


def join(things, name):
    """One object out of many, so a big model stays quick."""
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    points, faces, mats, index, smooth, uv, strand, sharp = [], [], [], [], [], [], [], []
    for thing in things:
        data = bpy.data.meshes.new_from_object(thing.evaluated_get(depsgraph))
        base, where = len(points), thing.matrix_world
        points += [tuple(where @ v.co) for v in data.vertices]
        slot = []
        for m in data.materials:
            if m not in mats:
                mats.append(m)
            slot.append(mats.index(m))
        level = data.attributes.get("strand")
        strand += [d.value for d in level.data] if level else [0.0] * len(data.vertices)
        layer = data.uv_layers.active
        for p in data.polygons:
            faces.append(tuple(base + v for v in p.vertices))
            index.append(slot[p.material_index] if slot else 0)
            smooth.append(p.use_smooth)
            uv += [tuple(layer.data[i].uv) if layer else (0, 0) for i in p.loop_indices]
        bpy.data.meshes.remove(data)
    out = bpy.data.meshes.new(name)
    out.from_pydata(points, [], faces)
    for m in mats:
        out.materials.append(m)
    out.polygons.foreach_set("material_index", index)
    out.polygons.foreach_set("use_smooth", smooth)
    out.uv_layers.new().data.foreach_set("uv", [c for pair in uv for c in pair])
    out.attributes.new("strand", "FLOAT", "POINT").data.foreach_set("value", strand)
    out.set_sharp_from_angle(angle=math.radians(35))
    for thing in things:
        bpy.data.objects.remove(thing)
    whole = bpy.data.objects.new(name, out)
    bpy.context.scene.collection.objects.link(whole)
    return whole


def plane(name, corner, across, up, tiles, material):
    a, u, v = (np.asarray(x, float) for x in (corner, across, up))
    return shapes.mesh(name, [a, a + u, a + u + v, a + v], [(0, 1, 2, 3)], material, [(0, 0), (tiles[0], 0), tiles, (0, tiles[1])], smooth=False)


def truss(a, b, wide, material, bays=12, r=.006):
    """An open lattice beam."""
    a, b = Vector(a), Vector(b)
    along = (b - a) / bays
    side = along.cross(Vector((0, 0, 1)) if abs(along.normalized().z) < .9 else Vector((1, 0, 0))).normalized() * wide / 2
    up = along.cross(side).normalized() * wide / 2
    corner = [side + up, side - up, -side - up, -side + up]
    rods = [[a + c, b + c] for c in corner]
    for i in range(bays + 1):
        ring = [a + along * i + c for c in corner]
        rods += [[ring[k], ring[(k + 1) % 4]] for k in range(4)]
        if i < bays:
            rods += [[ring[k], a + along * (i + 1) + corner[(k + 1 + i % 2 * 2) % 4]] for k in range(4)]
    return shapes.tubes("truss", rods, r, material, 6)


def module(m, z0, z1, r, seed, rows=1, lit=(.42, .60)):
    """One can on the spine: ribs, boxes, rails, and a row of windows."""
    dice, parts, h = random.Random(seed), [], z1 - z0
    parts.append(shapes.turned("can", [(z0, r * .62), (z0 + .03, r * .92), (z0 + .05, r), (z1 - .05, r), (z1 - .03, r * .92), (z1, r * .62)], m["hull"], sides=72))
    for z in (z0 + .06, (z0 + z1) / 2, z1 - .06):
        parts.append(shapes.turned("rib", [(z - .012, r), (z - .012, r * 1.045), (z + .012, r * 1.045), (z + .012, r), (z - .012, r)], m["dark"], sides=72))
    for _ in range(int(16 * h / .5)):
        a, z = dice.uniform(0, math.tau), dice.uniform(z0 + .09, z1 - .09)
        size = (dice.uniform(.015, .035), dice.uniform(.03, .10), dice.uniform(.03, .10))
        box = shapes.box("box", size, m[dice.choice(("hull", "dark", "metal", "foil"))], (r * 1.01 * math.cos(a), r * 1.01 * math.sin(a), z), .004, 2)
        box.rotation_euler = (0, 0, a)
        parts.append(box)
    count = int(r * 40)
    for row in range(rows):
        z = z0 + h * (row + 1) / (rows + 1) + .035
        for k in range(count):
            a = math.tau * k / count
            if dice.random() < .82:
                parts.append(window(m, Vector((r * 1.004 * math.cos(a), r * 1.004 * math.sin(a), z)), Vector((math.cos(a), math.sin(a), 0)), .040, .034, dice.uniform(*lit)))
    for a in (.5, 2.4, 4.2):
        parts.append(shapes.tubes("rail", [[(r * 1.05 * math.cos(a), r * 1.05 * math.sin(a), z0 + .1), (r * 1.05 * math.cos(a), r * 1.05 * math.sin(a), z1 - .1)]], .005, m["orange"], 6))
    return parts


def window(m, at, out, w, h, when):
    side = Vector((0, 0, 1)).cross(out)
    side = side.normalized() if side.length > .01 else Vector((1, 0, 0))
    up = out.cross(side)
    at = at + out * .002
    points = [at - side * w / 2 - up * h / 2, at + side * w / 2 - up * h / 2, at + side * w / 2 + up * h / 2, at - side * w / 2 + up * h / 2]
    return shapes.mesh("window", points, [(0, 1, 2, 3)], m["glass"], strand=[when] * 4, smooth=False)


def dish(m, at, out, r):
    parts = [shapes.turned("dish", [(0, .006), (.02 * r / .2, r * .35), (.07 * r / .2, r * .75), (.12 * r / .2, r), (.112 * r / .2, r), (.062 * r / .2, r * .74), (.012 * r / .2, r * .34), (.004, .004)], m["hull"], at, out, 56)]
    tip = Vector(at) + Vector(out).normalized() * r * .95
    parts.append(shapes.ball("feed", r * .07, m["dark"], tip, 3))
    turn = Vector(out).to_track_quat("Z", "Y")
    parts.append(shapes.tubes("legs", [[Vector(at) + turn @ Vector((r * .85 * math.cos(a), r * .85 * math.sin(a), r * .5)), tip] for a in (0, 2.1, 4.2)], r * .012, m["metal"], 6))
    return parts


def station():
    """Returns (holder, ring, wings). Axis along z, about 9 units long and 5.6 across the ring; panels reach 7 to each side."""
    m = paint()
    holder = bpy.data.objects.new("station", None)
    bpy.context.scene.collection.objects.link(holder)

    # the spine
    parts = []
    for z0, z1, r, seed, rows in ((-3.1, -2.15, .40, 1, 1), (-2.10, -1.0, .52, 2, 2), (.98, 2.05, .52, 3, 2), (2.10, 2.85, .40, 4, 1)):
        parts += module(m, z0, z1, r, seed, rows)
    parts += module(m, -.95, .93, .34, 5, 2, (.36, .48))
    parts.append(shapes.turned("hub", [(-.30, .36), (-.28, .60), (-.20, .66), (.20, .66), (.28, .60), (.30, .36)], m["dark"], sides=96))
    parts.append(shapes.turned("hub band", [(-.06, .664), (-.05, .676), (.05, .676), (.06, .664)], m["orange"], sides=96))
    for z, s in ((-3.1, -1), (2.85, 1)):
        parts.append(shapes.turned("collar", [(0, .30), (.05, .32), (.12, .26), (.20, .26), (.22, .22), (.22, .02)], m["dark"], (0, 0, z), (0, 0, s), 64))
    # the telescope: an open barrel looking up
    parts.append(shapes.turned("barrel", [(3.05, .30), (3.10, .47), (3.16, .50), (4.55, .50), (4.60, .54), (4.66, .54), (4.66, .49)], m["foil"], sides=96))
    parts.append(shapes.turned("inside", [(3.32, .02), (3.30, .44), (4.655, .488), (4.655, .492)], m["dark"], sides=96))
    parts += [shapes.turned("barrel rib", [(z - .015, .50), (z - .015, .53), (z + .015, .53), (z + .015, .50), (z - .015, .50)], m["dark"], sides=96) for z in (3.4, 3.8, 4.2)]
    parts.append(shapes.turned("eye", [(0, .40), (.02, .30), (.03, .02)], materials.principled("mirror", Base_Color=rgb("#8FC7E8"), Metallic=1.0, Roughness=.06, Emission_Color=rgb("#45D9FF"), Emission_Strength=.25), (0, 0, 3.34), sides=64))
    # engines and tanks at the other end
    for k in range(6):
        a = math.tau * k / 6
        parts.append(shapes.turned("tank", [(-.42, .02), (-.38, .12), (-.28, .165), (.28, .165), (.38, .12), (.42, .02)], m["foil"] if k % 2 else m["hull"], (.42 * math.cos(a), .42 * math.sin(a), -3.55), sides=48))
    for k in range(3):
        a = math.tau * k / 3 + .5
        parts.append(shapes.turned("bell", [(0, .06), (-.08, .07), (-.16, .13), (-.30, .19), (-.30, .175), (-.16, .115), (-.08, .05)], m["dark"], (.24 * math.cos(a), .24 * math.sin(a), -4.0), sides=48))
    # the beam that carries the panels, and radiators
    for side in (-1, 1):
        parts.append(truss((side * .5, 0, -1.55), (side * 3.5, 0, -1.55), .26, m["metal"], 14, .010))
        parts.append(truss((side * .5, 0, 1.52), (side * 3.5, 0, 1.52), .26, m["metal"], 14, .010))
        for z in (-1.55, 1.52):
            for k in range(3):
                x = side * (.95 + k * .34)
                parts.append(plane("radiator", (x - .14, .16, z), (.28, 0, 0), (0, 1.15, 0), (4, 14), m["hull"]))
        parts += dish(m, Vector((side * .5, -.55, 2.5 * side)), (side * .5, -1, .35 * side), .36)
        parts.append(shapes.ball("beacon", .035, m["lamp"], (side * 3.55, 0, -1.55), 3))
        parts.append(shapes.ball("beacon", .035, m["lamp"], (side * 3.55, 0, 1.52), 3))
    parts += [shapes.ball("beacon", .04, m["white"], (0, .0, 4.72), 3), shapes.tubes("mast", [[(.45, -.2, 2.6), (.75, -.35, 3.4)], [(-.40, .25, -2.8), (-.8, .45, -3.5)]], .012, m["metal"], 8), shapes.ball("beacon", .028, m["lamp"], (.75, -.35, 3.42), 3)]
    body = join(parts, "station body")
    body.parent = holder

    # the ring
    parts, big, count = [], 2.55, 24
    for k in range(count):
        a, b = math.tau * k / count, math.tau * (k + 1) / count
        gap = .012
        dice = random.Random(k % 6 + 40)  # the ring looks the same after a quarter turn, so a quarter turn is a whole loop
        rows = []
        for a2 in np.linspace(a + gap, b - gap, 7):
            out = Vector((math.cos(a2), math.sin(a2), 0))
            section = [(-.17, -.25), (-.21, -.16), (-.21, .16), (-.17, .25), (.17, .25), (.23, .15), (.23, -.15), (.17, -.25)]
            rows.append([tuple(out * (big + r) + Vector((0, 0, z))) for r, z in section])
        c = len(rows[0])
        points = [p for row in rows for p in row]
        faces = [(i * c + j, i * c + (j + 1) % c, (i + 1) * c + (j + 1) % c, (i + 1) * c + j) for i in range(6) for j in range(c)] + [tuple(range(c)), tuple(6 * c + j for j in reversed(range(c)))]
        parts.append(shapes.mesh("home", points, faces, m["hull"] if k % 6 else m["dark"], smooth=False))
        middle = (a + b) / 2
        out = Vector((math.cos(middle), math.sin(middle), 0))
        when = .40 + .030 * (k % 6)
        for j in range(5):
            q = a + (b - a) * (j + .5) / 5
            o = Vector((math.cos(q), math.sin(q), 0))
            for z in (-.07, .06):
                if dice.random() < .8:
                    parts.append(window(m, o * (big + .231) + Vector((0, 0, z)), o, .075, .055, when + dice.uniform(0, .03)))
                if dice.random() < .5:
                    parts.append(window(m, o * (big - .211) + Vector((0, 0, z)), -o, .06, .05, when + dice.uniform(0, .03)))
            for z in (-1, 1):
                if dice.random() < .7:
                    slope = Vector((o.x * .001, o.y * .001, z))
                    parts.append(window(m, o * (big + .0) + Vector((0, 0, z * .2505)), slope, .06, .045, when + dice.uniform(0, .03)))
        for _ in range(3):
            q = dice.uniform(a, b)
            box = shapes.box("box", (dice.uniform(.03, .09), dice.uniform(.05, .16), dice.uniform(.03, .06)), m[dice.choice(("dark", "metal", "foil", "hull"))], ((big + dice.uniform(-.14, .14)) * math.cos(q), (big + dice.uniform(-.14, .14)) * math.sin(q), dice.choice((-1, 1)) * .262), .006, 2)
            box.rotation_euler = (0, 0, q)
            parts.append(box)
        if k % 6 == 3:
            parts.append(shapes.ball("beacon", .032, m["lamp"], out * (big + .27), 3))
    for z in (-.27, .27):
        parts.append(shapes.tubes("rim", [[(big * math.cos(a), big * math.sin(a), z) for a in np.linspace(0, math.tau, 181)]], .018, m["orange"] if z > 0 else m["metal"], 8))
    for k in range(4):
        a = math.tau * k / 4 + math.tau / 48
        o = Vector((math.cos(a), math.sin(a), 0))
        parts.append(truss(o * .62, o * (big - .2), .24, m["metal"], 9, .011))
        parts.append(shapes.tubes("lift", [[o * .62, o * (big - .2)]], .070, m["hull"], 20))
    ring = join(parts, "station ring")
    ring.parent = holder

    # the wings: eight blankets of cells that follow the sun
    wings = []
    for side in (-1, 1):
        for z in (-1.55, 1.52):
            parts = []
            for way in (-1, 1):
                for lane in (-1, 1):
                    parts.append(plane("cells", (lane * .06, 0, way * .16), (lane * .82, 0, 0), (0, 0, way * 2.7), (6, 20), m["cells"]))
                    parts.append(shapes.box("edge", (.80, .02, .03), m["metal"], (lane * .47, 0, way * 2.875), .004, 2))
                    parts.append(shapes.box("edge", (.80, .02, .04), m["metal"], (lane * .47, 0, way * .15), .004, 2))
                parts.append(shapes.tubes("mast", [[(0, 0, 0), (0, 0, way * 2.9)]], .020, m["metal"], 8))
            wing = join(parts, "wing")
            wing.parent, wing.location = holder, (side * 3.0, 0, z)
            wing.data = wing.data
            wings.append(wing)
    for wing, z in zip(wings, (-1.55, 1.52, -1.55, 1.52)):  # stand them out sideways: long way across the spine
        wing.rotation_euler = (math.radians(90), 0, 0)
    return holder, ring, wings


def message(name="message", color="#45D9FF", strength=5.0, idle=.0):
    """A thread of light that isn't there until something is sent along it. `strand` is when the signal gets to each point."""
    m, n, end = materials.blank(name)
    since = n.math("SUBTRACT", materials.clock(n), n("ShaderNodeAttribute", attribute_name="strand", out=2))
    head = n("ShaderNodeMapRange", named={"Value": since, "From Min": 0.0, "From Max": .055, "To Min": 1.0, "To Max": 0.0}, interpolation_type="SMOOTHSTEP")
    there = n.math("ADD", n.math("MULTIPLY", n.math("GREATER_THAN", since, 0.0), head), idle, use_clamp=True)
    n.plug(end.inputs[0], n("ShaderNodeMixShader", there, n("ShaderNodeBsdfTransparent"), n("ShaderNodeEmission", rgb(color), strength)))
    return m


def satellite(size=1.0):
    """A small Earth-watcher: gold box, two wings, a dish and a lens."""
    m = paint()
    parts = [shapes.box("box", (.5, .5, .72), m["foil"], (0, 0, 0), .02, 3), shapes.box("deck", (.54, .54, .05), m["dark"], (0, 0, .38), .01, 2), shapes.box("deck", (.54, .54, .05), m["dark"], (0, 0, -.38), .01, 2),
             shapes.turned("lens", [(0, .17), (.16, .16), (.20, .18), (.20, .14), (.06, .12), (.05, .01)], m["metal"], (0, 0, -.40), (0, 0, -1), 48), shapes.turned("glass", [(0, .12), (.01, .01)], m["cyan"], (0, 0, -.47), (0, 0, -1), 32), shapes.ball("beacon", .03, m["lamp"], (.2, -.2, .46), 3)]
    parts += dish(m, Vector((0, -.27, .18)), (0, -1, .15), .24)
    for side in (-1, 1):
        parts.append(shapes.tubes("arm", [[(side * .25, 0, 0), (side * .55, 0, 0)]], .022, m["metal"], 8))
        for k in range(3):
            parts.append(plane("cells", (side * (.55 + k * .56), 0, -.30), (side * .53, 0, 0), (0, 0, .60), (4, 4), m["cells"]))
            parts.append(shapes.box("back", (.54, .012, .61), m["dark"], (side * (.815 + k * .56), .010, 0), 0))
    whole = join(parts, "satellite")
    whole.scale = (size,) * 3
    return whole


def ship(size=1.0):
    """The visitor: a blunt white capsule with a service section and two short wings. Nose along -y."""
    m = paint()
    ahead = (0, -1, 0)
    parts = [shapes.turned("cabin", [(-.10, .46), (0, .50), (.12, .50), (.46, .34), (.72, .20), (.80, .16), (.84, .05)], m["hull"], (0, 0, 0), ahead, 96), shapes.turned("band", [(-.02, .502), (-.01, .512), (.05, .512), (.06, .502)], m["orange"], (0, 0, 0), ahead, 96),
             shapes.turned("service", [(-1.0, .40), (-.98, .47), (-.10, .47), (-.08, .44)], m["dark"], (0, 0, 0), ahead, 96), shapes.turned("skirt", [(-.95, .475), (-.90, .490), (-.70, .490), (-.65, .475)], m["foil"], (0, 0, 0), ahead, 96),
             shapes.turned("bell", [(-1.0, .14), (-1.08, .15), (-1.35, .30), (-1.35, .275), (-1.08, .12)], m["metal"], (0, 0, 0), ahead, 64), shapes.turned("fire", [(-1.10, .10), (-1.09, .02)], materials.lamp("fire", "#7FD8FF", 26), (0, 0, 0), ahead, 32)]
    for a in (-.55, 0, .55):
        out = Vector((math.sin(a), -.42, math.cos(a))).normalized()
        parts.append(window(m, Vector((math.sin(a) * .425, -.27, math.cos(a) * .425)), out, .16, .13, .0))
    for side in (-1, 1):
        parts.append(shapes.tubes("arm", [[(side * .44, .55, 0), (side * .72, .55, 0)]], .024, m["metal"], 8))
        for k in range(3):
            parts.append(plane("cells", (side * (.72 + k * .46), .30, 0), (side * .44, 0, 0), (0, .52, 0), (4, 5), m["cells"]))
            parts.append(shapes.box("back", (.45, .53, .012), m["dark"], (side * (.94 + k * .46), .56, -.010), 0))
        parts.append(shapes.ball("beacon", .03, m["lamp"], (side * 2.10, .56, .02), 3))
    whole = join(parts, "ship")
    whole.scale = (size,) * 3
    return whole

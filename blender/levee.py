"""LEVee: a tabletop model of a coast with a hurricane on its way, the forecast track, and the three checks that must pass before money moves."""
import math
import random
import tempfile
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector, noise

import lighting
import materials
import shapes
from materials import rgb

WIDE, DEEP = 5.6, 3.5
SEA = .0
STORM = (1.38, -.10, .56)  # the eye
TOWNS = [(-1.95, -1.05), (-1.66, -.22), (-1.98, .52), (-1.52, 1.18)]  # four responders, as in the replay
LANDFALL = (-1.02, .02)


def coast(y):
    """Where the shore is, for each y."""
    return -1.02 + .30 * math.sin(y * 1.5 + .6) + .16 * noise.noise((y * 1.9, 3.1, 0)) + .05 * noise.noise((y * 7, 1.1, 0))


def ground(x, y):
    """Land climbs inland. The sea bed drops away the other way."""
    inland = coast(y) - x
    rough = noise.fractal((x * 1.5, y * 1.5, 4.2), 1.0, 2.0, 8)
    ridge = (1 - abs(noise.fractal((x * 1.25 + 7, y * 1.25, 1.3), 1.0, 2.1, 7)))
    if inland < 0:
        return max(inland * .30 + .05 * rough * min(-inland, 1), -.42)
    grow = min(inland / 1.7, 1)
    return .018 * min(inland / .06, 1) + grow ** 1.5 * (.16 + .55 * max(ridge, 0) ** 3 + .22 * rough) + .012 * rough * min(inland * 3, 1)


def model(land):
    """The land as a solid block with straight cut sides, the way a museum would build it."""
    nx, ny = 520, 330
    xs, ys = np.linspace(-WIDE / 2, WIDE / 2, nx), np.linspace(-DEEP / 2, DEEP / 2, ny)
    points = [(x, y, ground(x, y)) for y in ys for x in xs]
    faces = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    rim = [i for i in range(nx)] + [j * nx + nx - 1 for j in range(1, ny)] + [(ny - 1) * nx + i for i in range(nx - 2, -1, -1)] + [j * nx for j in range(ny - 2, 0, -1)]
    base = len(points)
    points += [(points[k][0], points[k][1], -.62) for k in rim]
    m = len(rim)
    faces += [(rim[i], base + i, base + (i + 1) % m, rim[(i + 1) % m]) for i in range(m)]
    thing = shapes.mesh("land", points, faces, land)
    shapes.sharpen(thing, 60)
    return thing


def contours(dark):
    """Ground with survey lines on it, every 5 centimetres of the model."""
    material, n, end = materials.blank("land")
    place = n("ShaderNodeTexCoord", out=3)
    z = n("ShaderNodeSeparateXYZ", place, out=2)
    facing = n("ShaderNodeSeparateXYZ", n("ShaderNodeNewGeometry", out=1), out=2)
    wave = n.math("PINGPONG", z, .03)
    slope = n.math("SQRT", n.math("SUBTRACT", 1.0, n.math("MULTIPLY", facing, facing)))
    line = n.math("LESS_THAN", wave, n.math("MULTIPLY_ADD", slope, .0042, .0004))
    line = n.math("MULTIPLY", n.math("MULTIPLY", line, n.math("GREATER_THAN", z, .012)), n.math("GREATER_THAN", facing, .06))
    fine = n("ShaderNodeTexNoise", named={"Vector": place, "Scale": 60.0, "Detail": 6.0})
    base = n.ramp(z, (.0, rgb("#1B1E23" if dark else "#A2A4AB")), (.55, rgb("#4A4D54" if dark else "#D9DADE")))
    color = n("ShaderNodeMix", named={0: line, 6: base, 7: rgb("#A9ACB3" if dark else "#7B7E86")}, out=2, data_type="RGBA")
    return materials.finish(material, n, end, (fine, .16, .01), Base_Color=color, Roughness=.62)


def water(dark):
    material, n, end = materials.blank("water")
    place = n("ShaderNodeTexCoord", out=3)
    small = n("ShaderNodeTexNoise", named={"Vector": n("ShaderNodeMapping", named={"Vector": place, "Scale": (1, 2.2, 1)}), "Scale": 9.0, "Detail": 7.0, "Roughness": .58})
    return materials.finish(material, n, end, (small, .22, .05), Base_Color=rgb("#0E1319" if dark else "#9AA3AE"), Roughness=.10, Transmission_Weight=.55 if dark else .5, IOR=1.33, Alpha=1.0)


def hurricane(dark):
    """A cloud worked out cell by cell: rain bands on a logarithmic spiral, a wall round the eye, and a ragged top."""
    import openvdb
    nx, ny, nz = 300, 300, 56
    half, high = 1.62, .50
    x, y, z = np.meshgrid(np.linspace(-half, half, nx), np.linspace(-half, half, ny), np.linspace(0, 1, nz), indexing="ij")
    r = np.hypot(x, y) + 1e-6
    a = np.arctan2(y, x)

    def soft(shape, seed):
        """Smooth noise: random numbers on a coarse grid, read back in between."""
        coarse = np.random.default_rng(seed).random(shape).astype(np.float32)
        for axis, size in enumerate((nx, ny, nz)):
            spot = np.linspace(0, coarse.shape[axis] - 1.001, size)
            low = spot.astype(int)
            f = spot - low
            f = (f * f * (3 - 2 * f)).reshape([-1 if k == axis else 1 for k in range(3)])
            coarse = np.take(coarse, low, axis) * (1 - f) + np.take(coarse, low + 1, axis) * f
        return coarse
    rough = .5 * soft((16, 16, 5), 1) + .28 * soft((38, 38, 9), 2) + .16 * soft((84, 84, 16), 3) + .10 * soft((170, 170, 28), 4)
    wind = a + 2.1 * np.log(r / .1)
    bands = .5 + .5 * np.cos(2 * wind + 2.2 * (rough - .5))
    fine = .5 + .5 * np.cos(7 * wind + 5 * (rough - .5))
    reach = np.clip((half * .97 - r) / .80, 0, 1)
    eye = np.clip((r - .075) / .035, 0, 1)
    wall = np.exp(-((r - .15) / .085) ** 2)
    body = ((.10 + .90 * bands) * (.6 + .4 * fine) * reach ** .6 + 1.1 * wall + .55 * np.exp(-(r / .42) ** 2)) * eye
    top = np.clip(.30 + .50 * np.exp(-(r / .40) ** 2) + .30 * (rough - .5) * 2, .08, 1)
    shape = np.clip((top - z) / .16, 0, 1) * np.clip(z / .07, 0, 1)
    density = np.clip(body - 1.05 * np.clip(.86 - rough, 0, 1) * (1 - .6 * wall), 0, 1.4) * shape
    density[density < .012] = 0
    grid = openvdb.FloatGrid()
    grid.copyFromArray(density.astype(np.float32))
    grid.name = "density"
    grid.transform = openvdb.createLinearTransform([[2 * half / nx, 0, 0, 0], [0, 2 * half / ny, 0, 0], [0, 0, high / nz, 0], [-half, -half, 0, 1]])
    path = Path(tempfile.mkdtemp()) / "storm.vdb"
    openvdb.write(str(path), grids=[grid])
    data = bpy.data.volumes.new("storm")
    data.filepath = str(path)
    material = bpy.data.materials.new("cloud")
    material.use_nodes = True
    material.node_tree.nodes.clear()
    n = materials.Nodes(material.node_tree)
    end = material.node_tree.nodes.new("ShaderNodeOutputMaterial")
    thick = n("ShaderNodeAttribute", attribute_name="density", out=2)
    n.plug(end.inputs[1], n("ShaderNodeVolumePrincipled", named={"Color": (.93, .94, .96, 1), "Density": n.math("MULTIPLY", thick, 34.0 if dark else 30.0), "Anisotropy": .25}))
    data.materials.append(material)
    thing = bpy.data.objects.new("storm", data)
    thing.location = (STORM[0], STORM[1], STORM[2] - .24)
    bpy.context.scene.collection.objects.link(thing)
    return thing


def track(t):
    """The forecast: from the eye to the shore, t from 0 to 1."""
    return shapes.curve((STORM[0], STORM[1], .30), (.75, -.62, .30), (-.25, -.42, .24), (*LANDFALL, .10), 200)[round(t * 199)]


def scene(theme, cut="wide"):
    dark = theme == "dark"
    s = lighting.studio(theme)
    s.cycles.volume_bounces, s.cycles.volume_step_rate = 6, 1.0
    middle = (0, 0, .2)
    lights = lighting.three_lights(theme, middle, 3.4, .40 if dark else .36)
    lights["rim"].visible_glossy = False
    lighting.softbox("wash", (3.5, 6.5, 2.6), middle, (6, 1.6), 150 if dark else 50, "#DFE8F6", 130)
    lighting.floor(theme, (0, 0), -.80, 2.5, 4.9, (.78, 1.55), .22 if dark else .34)

    metal = materials.brushed("titanium", "#BDBCBA" if dark else "#8F9095", .24, (4, 200, 200))
    lit = materials.ember("check", 1.15 if dark else .95)
    line = materials.lamp("forecast", "#E6E9EF", .75) if dark else materials.matte("forecast", "#34373F", .5)
    shapes.slab("tray", WIDE + .22, DEEP + .22, .16, .06, materials.brushed("tray", "#7C7D82" if dark else "#A6A7AB", .3, (3, 220, 220)), (0, 0, -.70), .02)
    model(contours(dark))
    shapes.box("sea", (WIDE - .004, DEEP - .004, .60), water(dark), (0, 0, SEA - .30), .003, 2)
    hurricane(dark)

    # the forecast: the likeliest track, and the cone it could wander into
    way = [tuple(track(t)) for t in np.linspace(.10, 1, 90)]
    shapes.tubes("track", [way], .0085, lit, 8)
    dashes = []
    for side in (-1, 1):
        edge = []
        for t in np.linspace(.12, 1, 120):
            a, b = Vector(track(max(t - .01, 0))), Vector(track(min(t + .01, 1)))
            across = Vector((-(b - a).y, (b - a).x, 0)).normalized()
            edge.append(tuple(Vector(track(t)) + across * side * (.05 + .62 * t) + Vector((0, 0, -.02))))
        dashes += [edge[i:i + 6] for i in range(0, 114, 9)]
    shapes.tubes("cone", dashes, .0052, line, 6)

    # three checks stand on the track; all of them have to pass
    for t in (.40, .60, .80):
        x, y, z = track(t)
        shapes.turned("pin", [(-.34, .012), (-.215, .012)], metal, (x, y, z), sides=20)
        way = tuple((Vector(track(t - .02)) - Vector(track(t + .02))).normalized() + Vector((-.75, -.95, 0)))  # turned a little to the viewer, or they'd be seen edge on
        shapes.turned("ring", [(-.028, .185), (-.028, .216), (-.018, .226), (.018, .226), (.028, .216), (.028, .185), (-.028, .185)], metal, (x, y, z), way, 72)
        shapes.turned("light", [(-.016, .160), (-.016, .184), (.016, .184), (.016, .160), (-.016, .160)], lit, (x, y, z), way, 72)

    # the money goes out ahead of the storm, to four groups on the shore
    hub = (LANDFALL[0] - .02, LANDFALL[1], .10)
    shapes.ball("landfall", .045, lit, hub, 4)
    for x, y in TOWNS:
        z = ground(x, y)
        shapes.tubes("payment", [shapes.arc(hub, (x, y, z + .27), .34, 60)], .0075, lit, 8)
        shapes.turned("town", [(-.05, .085), (.02, .085), (.03, .074), (.03, .046), (.20, .046), (.21, .038)], metal, (x, y, z), sides=48)
        shapes.turned("cap", [(.215, .044), (.215, .054), (.255, .054), (.268, .042), (.268, .004)], lit, (x, y, z), sides=48)

    if cut == "wide":
        s.render.resolution_x, s.render.resolution_y = 1600, 760
        lighting.camera(-20, 31, 16, (0, 0, -.05), 53, (-.182, .0), 6.3, (-.2, 0, .1))
    else:
        s.render.resolution_x, s.render.resolution_y = 880, 1180
        lighting.camera(-20, 31, 16, (0, 0, -.05), 60, (0, 0), 6.3, (-.2, 0, .1))


def labels(cut):
    """The top of each ring, where its number goes."""
    return {f"check{i}": lighting.on_paper(Vector(track(t)) + Vector((0, 0, .24))) for i, t in enumerate((.40, .60, .80))}

"""Weather and sky: the hurricane, the lighthouse beam, low cloud, and the stars."""
import math
import random
import tempfile
from functools import lru_cache
from pathlib import Path

import bpy
import numpy as np

import materials
import shapes
from terrain import place

STORM = (*place(1.10, -.16), .20)
ARMS = 3  # the cloud looks the same after a third of a turn, so a third of a turn is a whole loop


def soft(coarse, spots):
    """Smooth noise: random numbers on a coarse grid, read back in between."""
    out, low, part = 0, [], []
    for v, size in zip(spots, coarse.shape):
        v = np.clip(v * (size - 1), 0, size - 1.001)
        k = v.astype(int)
        f = v - k
        low.append(k)
        part.append(f * f * (3 - 2 * f))
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                out = out + coarse[low[0] + i, low[1] + j, low[2] + k] * (part[0] if i else 1 - part[0]) * (part[1] if j else 1 - part[1]) * (part[2] if k else 1 - part[2])
    return out


@lru_cache
def cloud(side=260, tall=44, half=.74):
    """How thick the storm is, cell by cell: rain bands on a logarithmic spiral, a wall round the eye, a ragged top."""
    x, y, z = np.meshgrid(np.linspace(-half, half, side), np.linspace(-half, half, side), np.linspace(0, 1, tall), indexing="ij")
    r, a = np.hypot(x, y) / half + 1e-6, np.arctan2(y, x)
    wind = a + 1.9 * np.log(r / .06)
    u, v = np.cos(ARMS * wind), np.sin(ARMS * wind)  # noise read on a circle repeats itself with every arm
    rough = 0
    for size, share, seed in ((5, .46, 1), (11, .28, 2), (24, .16, 3), (50, .10, 4)):
        rough = rough + share * soft(np.random.default_rng(seed).random((size, size, size)), ((u * .5 + .5) * .5 + r * .5, (v * .5 + .5) * .5 + z * .2, np.clip(r * .8 + z * .2, 0, 1)))
    grain = 0  # finer billows, repeated for each arm
    for k in range(ARMS):
        t = math.tau * k / ARMS
        gx, gy = x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t)
        for size, share, seed in ((22, .55, 7), (46, .45, 8)):
            grain = grain + share / ARMS * soft(np.random.default_rng(seed).random((size, size, 9)), (gx / half / 2 + .5, gy / half / 2 + .5, z))
    rough = .55 * rough + .45 * np.clip((grain - .5) * 1.9 + .5, 0, 1)
    bands = .5 + .5 * np.cos(ARMS * wind + 2.4 * (rough - .5))
    eye, wall = np.clip((r - .045) / .03, 0, 1), np.exp(-((r - .115) / .06) ** 2)
    body = ((.06 + .94 * bands ** 1.3) * np.clip((.97 - r) / .72, 0, 1) ** .7 + 1.1 * wall + .6 * np.exp(-(r / .28) ** 2)) * eye
    top = np.clip(.26 + .52 * np.exp(-(r / .30) ** 2) + .5 * (rough - .5), .07, 1)
    thick = np.clip(body - 1.15 * np.clip(.80 - rough, 0, 1) * (1 - .6 * wall), 0, 1.4) * np.clip((top - z) / .15, 0, 1) * np.clip(z / .08, 0, 1)
    thick[thick < .012] = 0
    return thick.astype(np.float32)


def hurricane(dark, high=.26, half=.74):
    import openvdb
    thick = cloud()
    grid = openvdb.FloatGrid()
    grid.copyFromArray(thick)
    grid.name = "density"
    a, b, c = thick.shape
    grid.transform = openvdb.createLinearTransform([[2 * half / a, 0, 0, 0], [0, 2 * half / b, 0, 0], [0, 0, high / c, 0], [-half, -half, 0, 1]])
    path = Path(tempfile.mkdtemp()) / "storm.vdb"
    openvdb.write(str(path), grids=[grid])
    data = bpy.data.volumes.new("storm")
    data.filepath = str(path)
    material = bpy.data.materials.new("cloud")
    material.use_nodes = True
    material.node_tree.nodes.clear()
    n = materials.Nodes(material.node_tree)
    end = material.node_tree.nodes.new("ShaderNodeOutputMaterial")
    n.plug(end.inputs[1], n("ShaderNodeVolumePrincipled", named={"Color": (.985, .99, 1, 1), "Density": n.math("MULTIPLY", n("ShaderNodeAttribute", attribute_name="density", out=2), 46.0 if dark else 34.0), "Anisotropy": .2}))
    data.materials.append(material)
    thing = bpy.data.objects.new("storm", data)
    thing.location = STORM
    bpy.context.scene.collection.objects.link(thing)
    return thing


def beam(dark, at, reach=1.15):
    """Two soft cones of light from the lamp of the lighthouse. Returns the holder to turn."""
    material, n, end = materials.blank("beam")
    split = n("ShaderNodeSeparateXYZ", n("ShaderNodeTexCoord", out=2))
    far, facing = split, n("ShaderNodeLayerWeight", .5, out=1)
    fade = n.math("MULTIPLY", n.math("POWER", n.math("SUBTRACT", 1.0, far), 2.2), n.math("POWER", n.math("SUBTRACT", 1.0, facing), 1.6))
    glow = n("ShaderNodeEmission", materials.rgb("#FFD9A6"), n.math("MULTIPLY", fade, .85 if dark else .5))
    n.plug(end.inputs[0], n("ShaderNodeAddShader", n("ShaderNodeBsdfTransparent"), glow))
    holder = bpy.data.objects.new("beam", None)
    bpy.context.scene.collection.objects.link(holder)
    holder.location = at
    for side in (-1, 1):
        t = np.linspace(0, 1, 24)
        path = np.stack([side * (.02 + t * reach), 0 * t, .012 * t], 1)
        points, faces, uv = shapes.sweep(path, .010 + .085 * t, 40)
        cone = shapes.mesh("beam", points, faces[:-2], material, [(u / reach, v) for u, v in uv])
        cone.parent, cone.visible_shadow, cone.visible_glossy = holder, False, False
    return holder



def stars(dark, clear, count=420, far=46, wide=(30, 17), seed=640):
    """Worked out from their number, like the ones in Yonder. `clear` says where the lettering is."""
    import lighting
    from mathutils import Vector
    bpy.context.view_layer.update()
    dice, eye = random.Random(seed), bpy.context.scene.camera
    star = shapes.ball("star", .012, materials.lamp("star", "#FFFFFF" if dark else "#8A8C94", .9 if dark else .25), (0, 0, -400), 1)
    turn, spots, sizes = eye.matrix_world.to_3x3(), [], []
    for _ in range(count):
        spot = eye.location + turn @ Vector((dice.uniform(-wide[0], wide[0]), dice.uniform(-wide[1], wide[1]), -far - dice.uniform(0, 8)))
        size = .7 + 2.6 * dice.random() ** 6
        if not clear(*lighting.on_paper(spot)):
            spots.append(spot)
            sizes.append(size)
    return shapes.copies("star", star, spots, sizes)

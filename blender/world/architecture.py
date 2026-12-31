"""Everything people built on the land: the city, its roads and harbour, the lighthouse, the weather stations, and three landmarks that stand for Kavrix, Finotch and Dusk."""
import math
import random

import bpy
import numpy as np

import materials
import shapes
from materials import rgb
from terrain import ALONG, R, SEAWARD, height, inland, place, solid

CENTRE = (-.27, -.60)  # downtown, in coast terms
HUB = place(-.02, -.60)  # where the signal comes ashore
LIGHTHOUSE = place(.40, .30)
MAST = place(-.60, -.38)
STATIONS = [place(.02, -.28), place(-.10, .62), place(.50, -.86)]  # the last one is a buoy
TOWNS = [place(-.98, -1.02), place(-.62, .12), place(-.02, .98)]  # where the relief goes
PLAZA, DOME, LAPTOP = place(-.50, -1.27), place(-.93, -.52), place(-.12, -1.42)
BLOCK = .118
CITY_WAKES, CITY_DONE = .60, .80  # when the first and the last building light up


def on_ground(x, y, up=0.0):
    return x, y, max(float(height(x, y)), 0) + up


def lots(seed=3):
    """Every building: where it stands, its footprint and height. A grid along the coast, tallest downtown."""
    dice, out = random.Random(seed), []
    for i in range(-9, 5):
        for j in range(-17, 9):
            s0, w0 = i * BLOCK, j * BLOCK
            x, y = place(s0, w0)
            near = math.hypot((s0 - CENTRE[0]) / .30, (w0 - CENTRE[1]) / .46)
            if inland(x, y) < .085 or math.hypot(x, y) > R * .93 or solid(x, y) < .10 or height(x, y) > .15 or near > 2.5 + dice.uniform(-.5, .3):
                continue
            if min(math.dist((x, y), p) - r for p, r in ((PLAZA, .27), (DOME, .22), (LAPTOP, .13), (HUB, .05), (MAST, .07), *((t, .08) for t in TOWNS))) < 0:
                continue
            tall = .035 + .52 * math.exp(-(near * 1.12) ** 2) * dice.uniform(.16, 1.08) + .035 * dice.random()
            if tall > .17:
                out.append((s0, w0, dice.uniform(.046, .076), dice.uniform(.046, .076), tall))
            else:  # smaller houses share a block
                for a in (-1, 1):
                    for b in (-1, 1):
                        if dice.random() < .92 - .26 * near:
                            out.append((s0 + a * .024, w0 + b * .024, dice.uniform(.026, .040), dice.uniform(.026, .040), tall * dice.uniform(.55, 1.05)))
    return out


def arrival(s, w):
    """The moment the signal reaches a building: it spreads out from where it came ashore."""
    far = math.hypot(s + .02, w + .60)
    return CITY_WAKES + (CITY_DONE - CITY_WAKES) * min(far / 1.25, 1)


class Blocks:
    """Boxes with windows, all in one mesh. The UVs count windows, so every pane is the same size."""

    def __init__(self, windows=128.0, seed=12):
        self.windows, self.dice = windows, random.Random(seed)
        self.points, self.faces, self.uv, self.strand = [], [], [], []

    def add(self, corners, low, high, wake):
        points, uv, faces, shift = self.points, self.uv, self.faces, self.dice.randrange(400)
        for k in range(4):
            (x1, y1), (x2, y2) = corners[k], corners[(k + 1) % 4]
            wide, floors, m = max(round(math.dist((x1, y1), (x2, y2)) * self.windows), 1), max(round((high - low) * self.windows * .86), 1), len(points)
            points.extend([(x1, y1, low), (x2, y2, low), (x2, y2, high), (x1, y1, high)])
            uv.extend([(shift + k * 40, .001), (shift + k * 40 + wide, .001), (shift + k * 40 + wide, floors), (shift + k * 40, floors)])
            faces.append((m, m + 1, m + 2, m + 3))
        m = len(points)
        points.extend([(x, y, high) for x, y in corners])
        uv.extend([(0, -1)] * 4)
        faces.append((m, m + 1, m + 2, m + 3))
        self.strand.extend([wake] * 20)

    def build(self, dark):
        thing = shapes.mesh("city", self.points, self.faces, materials.facade(dark), self.uv, self.strand, smooth=False)
        thing.data.uv_layers[0].name = "UVMap"
        return thing


def city(dark, roofs=True):
    """One mesh for the whole town."""
    blocks = Blocks()
    dice = blocks.dice

    def block(s, w, a, b, low, high, wake):
        blocks.add([place(s + p * a / 2, w + q * b / 2) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], low, high, wake)

    tops = []
    for s, w, a, b, tall in lots():
        x, y = place(s, w)
        low, wake = on_ground(x, y)[2] - .012, arrival(s, w)
        if tall > .24:  # towers step back as they rise
            first, second = dice.uniform(.45, .62), dice.uniform(.78, .9)
            block(s, w, a, b, low, low + tall * first, wake)
            block(s, w, a * .80, b * .80, low, low + tall * second, wake)
            block(s, w, a * .56, b * .56, low, low + tall, wake)
            tops.append((x, y, low + tall, wake))
        else:
            block(s, w, a, b, low, low + tall, wake)
            if roofs and tall > .07:
                block(s + a * dice.uniform(-.2, .2), w + b * dice.uniform(-.2, .2), a * .34, b * .34, low, low + tall + .010, 9)
    thing = blocks.build(dark)
    metal = materials.brushed("mast", "#C9CBD0" if dark else "#8E9096", .3, (60, 60, 60), .04, .2)
    shapes.tubes("spires", [[(x, y, z - .01), (x, y, z + .055)] for x, y, z, _ in tops], .0016, metal, 6)
    return thing


def streets(dark):
    """Pavement between the blocks, following the ground."""
    runs, lamps = [], []
    fine = np.linspace(0, 1, 60)
    for i in range(-9, 5):
        s = (i + .5) * BLOCK
        runs.append([place(s, w) for w in -2.0 + 3.1 * fine])
    for j in range(-17, 9):
        w = (j + .5) * BLOCK
        runs.append([place(s, w) for s in -1.15 + 1.6 * fine])
    keep = []
    for run in runs:
        now = []
        for x, y in run:
            s, w = x * SEAWARD[0] + y * SEAWARD[1], x * ALONG[0] + y * ALONG[1]
            near = math.hypot((s - CENTRE[0]) / .30, (w - CENTRE[1]) / .46)
            if inland(x, y) > .05 and math.hypot(x, y) < R * .955 and solid(x, y) > .08 and height(x, y) < .13 and near < 2.45 and math.dist((x, y), PLAZA) > .235 and math.dist((x, y), DOME) > .19 and math.dist((x, y), LAPTOP) > .10:
                now.append((x, y, float(height(x, y)) + .0012))
            elif now:
                keep.append(now)
                now = []
        keep.append(now)
    keep = [k for k in keep if len(k) > 3]
    ribbon("street", keep, .011, materials.matte("street", "#25272C" if dark else "#C3C5CA", .55))
    return keep


def ribbon(name, paths, half, material):
    points, faces = [], []
    for path in paths:
        p = np.asarray(path, float)
        way = np.gradient(p, axis=0)
        side = np.stack([-way[:, 1], way[:, 0], 0 * way[:, 0]], 1)
        side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9
        m = len(points)
        for a, b in zip(p, side):
            points += [a - b * half, a + b * half]
        faces += [(m + 2 * i, m + 2 * i + 1, m + 2 * i + 3, m + 2 * i + 2) for i in range(len(p) - 1)]
    return shapes.mesh(name, points, faces, material)


def road(points, up=.004, steps=140):
    """A smooth way through a few places, lying on the ground (or on the sea bridge where there is none)."""
    p = np.array([points[0], *points, points[-1]], float)
    out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, steps // (len(p) - 3), endpoint=i == len(p) - 3):
            out.append(.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    return [(x, y, max(float(height(x, y)), .004) + up) for x, y in out]


COAST_ROAD = [place(-.06, w) for w in (-1.16, -.86, -.60, -.30)] + [place(-.05, -.02), place(.06, .20), place(.31, .30)]
PASS_ROAD = [place(-.05, -.02), place(-.02, .22), place(.0, .48), place(-.02, .74), place(-.02, .98)]
INLAND_ROAD = [place(-.20, -.94), place(-.42, -1.02), place(-.72, -.98), place(-.98, -1.02)]
UP_ROAD = [HUB, place(-.36, -.42), place(-.52, -.14), place(-.62, .12)]


def cars(dark, ways, gap=.074):
    """Points of light on the roads. Each one moves up to where the next one was, so the loop has no seam. Returns what to call for a moment t."""
    white, red = shapes.ball("headlight", .0042, materials.lamp("headlight", "#FFE3BC", 5 if dark else 2.2), (0, 0, -90), 1), shapes.ball("tail light", .0038, materials.lamp("tail light", "#FF7A4D", 3 if dark else 1.8), (0, 0, -90), 1)
    lanes = []
    for way in ways:
        p = np.asarray(way, float)
        far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        count = int(far[-1] / gap)
        for side, kind, turn in ((.0062, white, 1), (-.0062, red, -1)):
            lanes.append((p, far, count, side, turn, shapes.copies("car", kind, [(0, 0, 0)] * count)))

    def at(t):
        for p, far, count, side, turn, group in lanes:
            for i, thing in enumerate(group):
                d = ((i + .5 * (turn < 0) + turn * t * 2) % count) / count * far[-1]
                spot = np.array([np.interp(d, far, p[:, k]) for k in range(3)])
                ahead = np.array([np.interp(min(d + .01, far[-1]), far, p[:, k]) for k in range(3)]) - spot
                ahead = ahead if ahead.any() else p[-1] - p[-2]
                n = math.hypot(ahead[0], ahead[1]) + 1e-9
                thing.location = (spot[0] - ahead[1] / n * side, spot[1] + ahead[0] / n * side, spot[2] + .004)
    return at


def harbour(dark):
    stone = materials.matte("quay", "#5A5C62" if dark else "#D3D4D8", .7)
    for w, long in ((-1.05, .17), (-.98, .22), (-.91, .16)):
        s = .06
        x, y = place(s + long / 2 - .02, w)
        pier = shapes.box("pier", (long, .017, .030), stone, (x, y, .004), .002, 1)
        pier.rotation_euler = (0, 0, math.atan2(SEAWARD[1], SEAWARD[0]))
    for w in (-.76, -.70, -.64):  # cranes
        x, y = place(.085, w)
        metal = materials.brushed("crane", "#B9BBC1" if dark else "#85878D", .35, (80, 80, 80), .04, .2)
        a, b = place(.085 - .05, w), place(.085 + .085, w)
        shapes.tubes("crane", [[(x, y - .012, .01), (x, y, .085)], [(x, y + .012, .01), (x, y, .085)], [(*a, .082), (*b, .092)], [(x, y, .085), (x, y, .112), (*b, .092)]], .0022, metal, 6)


def lighthouse(dark):
    """On its rock at the end of the headland. Returns where its lamp is."""
    white, trim = materials.principled("lighthouse", Base_Color=rgb("#E4E6EA" if dark else "#FFFFFF"), Roughness=.42), materials.brushed("trim", "#75787F", .3, (90, 90, 90), .04, .2)
    x, y, z = on_ground(*LIGHTHOUSE)
    rock = materials.matte("islet", "#4B4C50" if dark else "#A9AAAF", .9, .4)
    for i in range(16):
        a = 2.4 * i
        q = .028 + .010 * (i % 5)
        shapes.ball("rock", .016 + .006 * (i % 3), rock, (x + q * math.cos(a) * 1.3, y + q * math.sin(a), .002 + .004 * (i % 2)), 1)
    shapes.turned("lighthouse", [(-.01, .030), (.015, .028), (.10, .020), (.185, .0155), (.187, .024), (.194, .024)], white, (x, y, z), sides=40)
    shapes.turned("band", [(.066, .0232), (.066, .0240), (.092, .0215), (.092, .0207)], trim, (x, y, z), sides=40)
    shapes.turned("gallery", [(.194, .0125), (.196, .0130), (.222, .0130), (.222, .0165), (.236, .010), (.246, .002)], trim, (x, y, z), sides=32)
    shapes.turned("lamp", [(.1965, .0136), (.2205, .0136)], materials.lamp("lamp", "#FFDFAE", 9 if dark else 4), (x, y, z), sides=24)
    house = shapes.box("keeper", (.046, .026, .022), white, (x - .046, y + .012, z + .012), .001, 1)
    house.rotation_euler = (0, 0, .3)
    return x, y, z + .209


def station(dark, x, y, afloat=False):
    """Three legs, a dish, and cups that turn in the wind."""
    metal, tip = materials.brushed("station", "#C6C8CE" if dark else "#7F8188", .3, (90, 90, 90), .04, .2), materials.lamp("station light", "#FFB86B", 3 if dark else 1.4)
    z = 0 if afloat else on_ground(x, y)[2]
    if afloat:
        shapes.turned("buoy", [(-.02, .02), (.010, .034), (.018, .034), (.026, .010)], metal, (x, y, 0), sides=28)
    legs = [[(x + .024 * math.cos(a), y + .024 * math.sin(a), z), (x, y, z + .085)] for a in (0, 2.09, 4.19)]
    shapes.tubes("station", legs + [[(x, y, z + .08), (x, y, z + .135)]], .0022, metal, 6)
    shapes.turned("dish", [(0, .003), (.004, .013), (.011, .021), (.0095, .021), (.003, .012), (.002, .002)], metal, (x, y, z + .095), (.55, -.6, .5), 28)
    cups = bpy.data.objects.new("cups", None)
    bpy.context.scene.collection.objects.link(cups)
    cups.location = (x, y, z + .135)
    for a in (0, 2.09, 4.19):
        shapes.tubes("arm", [[(0, 0, 0), (.020 * math.cos(a), .020 * math.sin(a), 0)]], .0012, metal, 5).parent = cups
        shapes.ball("cup", .0045, metal, (.021 * math.cos(a), .021 * math.sin(a), 0), 2).parent = cups
    shapes.ball("tip", .0042, tip, (x, y, z + .143), 2)
    return cups


def mast(dark):
    """The tall antenna behind the city. The signal leaves for orbit from its tip."""
    metal = materials.brushed("antenna", "#C9CBD0" if dark else "#84868C", .28, (90, 90, 90), .04, .2)
    x, y, z = on_ground(*MAST)
    tall, runs = .62, []
    for a in (.5, 2.6, 4.7):
        runs.append([(x + .034 * math.cos(a), y + .034 * math.sin(a), z), (x + .006 * math.cos(a), y + .006 * math.sin(a), z + tall * .86), (x, y, z + tall)])
    for k in range(9):
        q, r = k / 9, .034 - .028 * k / 9
        ring = [(x + r * math.cos(a), y + r * math.sin(a), z + tall * .86 * q) for a in (.5, 2.6, 4.7, .5 + math.tau)]
        runs.append(ring)
    shapes.tubes("antenna", runs, .0026, metal, 6)
    for k, r in ((.60, .022), (.72, .017)):
        shapes.turned("deck", [(0, r * .6), (.006, r), (.016, r), (.020, r * .7)], metal, (x, y, z + tall * k), sides=32)
    return x, y, z + tall


def plaza(dark, people=230):
    """Kavrix: a crowd in the square, watched by a drone. Where it is too tight the figures glow. Returns the drone."""
    import kavrix
    x, y, z = on_ground(*PLAZA, .004)
    metal, graphite, lit = materials.brushed("figures", "#C4C6CB" if dark else "#7C7E85", .3, (60, 60, 60)), materials.brushed("drone", "#C9CBD0" if dark else "#6C6E75", .3, (60, 60, 60)), materials.ember("danger", 1.5)
    shapes.turned("square", [(-.03, .225), (.004, .225), (.006, .222), (.006, .001)], materials.matte("square", "#33363C" if dark else "#DFE0E4", .5), (x, y, z), sides=72)
    shapes.turned("kerb", [(.0, .226), (.0, .233), (.009, .233), (.009, .226), (.0, .226)], metal, (x, y, z), sides=72)
    crowd = kavrix.crowd(people, spread=.55)
    limit = sorted((near for _, near in crowd), reverse=True)[people // 6]
    figure = [(0, .0040), (.012, .0030), (.018, .0014), (.019, .0026), (.022, .0033), (.026, .0022), (.027, .0003)]
    calm, tight = shapes.turned("figure", figure, metal, (0, 0, -90), sides=8), shapes.turned("tight", figure, lit, (0, 0, -90), sides=8)
    for source, wanted in ((calm, False), (tight, True)):
        shapes.copies("figure", source, [(x + a * .108, y + b * .108, z + .006) for (a, b), near in crowd if (near > limit) == wanted])
    drone = kavrix.drone(metal, graphite, lit, (x + .02, y - .03, z + .30))
    drone.scale = (.23,) * 3
    return drone


def observatory(dark):
    """Dusk: what was measured stays under smoked glass."""
    x, y, z = on_ground(*DOME)
    stone, metal, pale = materials.matte("terrace", "#2A2D32" if dark else "#DCDDE1", .5), materials.brushed("dome ring", "#C2C1BF" if dark else "#97999F", .26, (60, 60, 60)), materials.brushed("inside", "#E2E3E6", .3, (60, 60, 60), .03, .1)
    shapes.turned("terrace", [(-.06, .185), (.010, .185), (.014, .180), (.014, .01)], stone, (x, y, z), sides=72)
    shapes.turned("ring", [(.014, .150), (.030, .150), (.030, .135), (.014, .135), (.014, .150)], metal, (x, y, z), sides=72)
    dome = [(.028 + .136 * math.sin(math.radians(b)), max(.138 * math.cos(math.radians(b)), .0005)) for b in range(0, 91, 5)]
    shapes.turned("smoke", dome, materials.pane("smoke", .60 if dark else .62, .9, .05), (x, y, z), sides=72)
    for i in range(9):
        shapes.box("record", (.020, .020, .016 + .013 * ((i * 7) % 5)), pale, (x + (i % 3 - 1) * .042, y + (i // 3 - 1) * .042, z + .034), .002, 2)
    shapes.turned("glow", [(.0305, .1505), (.0305, .1535), (.0345, .1535), (.0345, .1505), (.0305, .1505)], materials.ember("dome light", 1.3), (x, y, z - .004), sides=72)


def pavilion(dark):
    """Finotch: a hall by the water that folds open like a laptop, with its notch lit."""
    x, y, z = on_ground(*LAPTOP)
    metal, screen = materials.brushed("pavilion", "#C6C7CB" if dark else "#B4B5BA", .3, (90, 90, 90), .04, .2), materials.principled("screen", Base_Color=rgb("#08090B"), Roughness=.18, Coat_Weight=.5)
    holder = bpy.data.objects.new("pavilion", None)
    bpy.context.scene.collection.objects.link(holder)
    holder.location, holder.rotation_euler, holder.scale = (x, y, z), (0, 0, math.radians(14)), (.56,) * 3

    def put(thing, tip=0.0):
        thing.parent = holder
        thing.rotation_euler = (tip, 0, 0)
    put(shapes.slab("deck", .29, .185, .012, .016, metal, (0, -.05, .012), .002, 6))
    for row in range(4):
        for k in range(11):
            put(shapes.box("key", (.0185, .0135, .004), materials.matte("key", "#17191D", .5), (-.109 + k * .0218, .012 - row * .0175, .0195), .001, 1))
    put(shapes.slab("pad", .10, .050, .002, .006, materials.matte("pad", "#8E9096", .45), (0, -.103, .0185), .0005, 4))
    lean = math.radians(78)
    up = lambda a, b, c: (a, .045 + b * math.cos(lean) - c * math.sin(lean), .018 + b * math.sin(lean) + c * math.cos(lean))
    put(shapes.slab("lid", .29, .188, .008, .014, metal, up(0, .094, 0), .0015, 6), lean)
    put(shapes.slab("screen", .276, .172, .003, .009, screen, up(0, .094, .0055), .0005, 6), lean)
    put(shapes.slab("notch", .14, .050, .005, .010, materials.principled("panel", Base_Color=rgb("#15171B"), Roughness=.4), up(0, .154, .009), .001, 6), lean)
    ring = [up(.040 + .0155 * math.sin(a), .152 + .0155 * math.cos(a), .0135) for a in np.linspace(0, 4.4, 40)]
    put(shapes.tubes("timer", [ring], .0026, materials.ember("timer", 1.6), 8))
    for i, h in enumerate((.010, .021, .030, .017, .026, .013, .022)):
        put(shapes.box("bar", (.0040, h, .003), materials.lamp("bars", "#E8EAEE", .8), up(-.050 + i * .0083, .152, .0125), 0), lean)


def grove(dark, spots, size=9.0):
    """The trees of the big world, near enough to see one by one."""
    import terrain
    tree = shapes.turned("tree", terrain.TREE, materials.matte("tree", "#2B3326" if dark else "#7F8878", .9), (0, 0, -90), sides=14)
    dice = random.Random(3)
    shapes.copies("tree", tree, [(x, y, 0) for x, y in spots], [size * dice.uniform(.75, 1.25) for _ in spots])


def houses(dark, spots, windows=16.0):
    """Buildings for a close-up: (x, y, wide, deep, tall)."""
    blocks = Blocks(windows)
    for x, y, w, d, h in spots:
        for share, up in (((1, .6), (.74, 1)) if h > .9 else ((1, 1),)):
            blocks.add([(x + p * w * share / 2, y + q * d * share / 2) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0, h * up, .7)
    blocks.build(dark)
    for value in (n.outputs[0] for n in bpy.data.materials["city"].node_tree.nodes if n.name == "now"):
        value.default_value = .8

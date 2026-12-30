"""Earth, worked out from coordinates: coastlines typed in from the map, ground colour from latitude and rain, clouds from
layered noise, and city lights where the cities are. Nothing is downloaded.

Pictures of the surface are made once and kept in renders/maps, because they take a minute.
"""
import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

import materials
import shapes
from materials import rgb

MAPS = Path(__file__).parent.parent / "renders/maps"
R = 1.0

# Longitude, latitude. Coarse on purpose: the noise adds the small bays, and nobody sees them from orbit.
LAND = {
    "asia": [(26, 40), (29, 41), (35, 42), (41, 41), (39, 44), (37, 46), (40, 47), (50, 46), (49, 42), (50, 38), (54, 37), (53, 41), (52, 45), (60, 55), (60, 68), (69, 69), (68, 72), (74, 73), (81, 72), (95, 76), (104, 78), (113, 74), (128, 72), (140, 73), (160, 70), (178, 69), (180, 65), (175, 62), (163, 60), (156, 51), (156, 57), (163, 62), (155, 59), (143, 59), (136, 54), (141, 52), (140, 48), (135, 43), (130, 42.5), (127.5, 39.5), (129.4, 37), (129, 35.2), (126.4, 34.5), (126.7, 37.5), (125, 39.5), (121.5, 39), (122, 40.6), (118, 39), (119, 37.2), (122.5, 37), (119.3, 35), (121.8, 31.8), (121.8, 29.5), (119.5, 25.6), (116.5, 23), (113.5, 22), (110, 20.4), (108, 21.6), (105.7, 19), (108.8, 15.5), (109.3, 12), (106.8, 10.4), (104.8, 8.6), (105, 10.3), (102.5, 12.1), (100.9, 13.4), (100, 13.2), (99.2, 10), (100.6, 7.2), (103.4, 4.2), (104.2, 1.4), (103.4, 1.4), (101.3, 2.9), (100.3, 5.8), (98.4, 8), (98.7, 11.5), (97.7, 15.5), (97.2, 17), (95.3, 15.8), (94.3, 16.2), (94.4, 18.8), (92.3, 20.9), (91.8, 22.4), (90.4, 22.2), (89, 21.7), (87, 21.4), (86.8, 20.3), (85.1, 19.5), (83.2, 17.8), (82.2, 16.6), (80.4, 15.7), (80.1, 14.2), (80.3, 13.1), (79.85, 11.8), (79.85, 10.35), (79.1, 9.3), (78.2, 8.8), (77.55, 8.08), (76.9, 8.6), (76.2, 10), (75.7, 11.5), (74.8, 12.9), (74.1, 14.8), (73.3, 17), (72.8, 19), (72.7, 21), (72.4, 22.2), (71.2, 20.9), (70.2, 20.95), (69, 22.2), (70.2, 22.9), (68.4, 23.5), (67.2, 24.8), (66.5, 25.4), (61.6, 25.1), (57.3, 25.7), (56.4, 27.1), (54.5, 26.6), (51, 28), (50, 30.2), (48, 30), (48.4, 28.3), (50.1, 26.6), (51.3, 26), (51.5, 24.6), (54, 24.2), (56.3, 26.3), (56.7, 24.4), (59.8, 22.4), (57.8, 19), (55.2, 17.4), (52, 15.6), (45, 12.8), (43.3, 12.7), (42.7, 16.5), (39.1, 21.5), (35, 28), (34.3, 31.3), (35.9, 35.5), (36, 36.8), (32.5, 36.1), (30.6, 36.8), (27.5, 37)],
    "europe": [(26, 40), (23, 40.5), (24, 38), (22.5, 36.6), (19.5, 41), (19, 42.5), (13.7, 45.5), (12.4, 44.5), (18.3, 40.2), (16.2, 38), (15.6, 40), (10.4, 43.5), (7.5, 43.8), (3.2, 43.2), (0.3, 40), (-1.6, 37.4), (-5.4, 36.1), (-9, 37), (-9.3, 39), (-8.9, 43.2), (-1.6, 43.4), (-1.2, 46), (-4.7, 48.4), (-1.3, 49.5), (1.7, 50.9), (4.5, 52.6), (8.5, 53.8), (8.3, 57), (10.6, 57.6), (10.8, 54.2), (14.2, 54), (19.5, 54.5), (21.5, 57.4), (24.2, 57.3), (23.5, 59.3), (29.8, 60), (22.8, 60), (21.4, 61.2), (25.2, 65), (22, 65.8), (17.3, 61), (18.8, 60), (16.5, 57), (14.2, 55.5), (11, 59), (7, 58.1), (5, 61), (11, 64.8), (15, 68.5), (25, 71), (31, 70.3), (41, 67), (34, 66.6), (38, 64.2), (44, 66), (46, 68), (60, 68), (60, 55), (52, 45), (47, 45), (40, 47), (37, 46), (33, 46), (30.7, 46.2), (28.6, 43.8), (29, 41)],
    "africa": [(-6, 35.8), (10, 37.3), (11, 33.5), (20, 30.8), (22, 32.8), (32, 31.2), (32.5, 30), (37.2, 21), (39.5, 15.4), (43.2, 11.6), (51.2, 11.8), (47, 4), (41, -2), (39, -7), (40.7, -14.8), (35, -19.8), (35.5, -24), (32.8, -26.5), (31, -30), (27, -33.7), (19, -34.5), (18, -32), (15, -27), (11.8, -17), (13.8, -11), (12, -5), (9, -1), (9.6, 4), (6, 4.3), (4, 6.4), (-4, 5.2), (-7.6, 4.4), (-13, 8.6), (-16.7, 12.5), (-17.4, 14.8), (-16.3, 19), (-17, 21), (-13, 27.7), (-9.7, 30), (-9, 32.8)],
    "north america": [(-168, 66), (-156, 71), (-130, 70), (-115, 68.5), (-95, 68), (-94, 72), (-82, 68), (-94, 61), (-93, 58), (-82, 55), (-80, 51.4), (-78.5, 55), (-77, 62), (-65, 59), (-56, 52), (-66, 50), (-64, 46.4), (-61, 46), (-66, 43.5), (-70, 43.5), (-70, 41.6), (-74, 40.5), (-76, 37), (-75.6, 35.2), (-81, 31.8), (-80, 26), (-81.7, 25.6), (-83, 29.5), (-89.5, 30), (-94, 29.5), (-97.3, 27.5), (-97.7, 22.3), (-94.5, 18.2), (-90.5, 21), (-87, 21.3), (-88.5, 16), (-83.4, 15), (-83, 10), (-79.5, 9.3), (-80, 7.6), (-85.7, 10), (-92, 14.5), (-105.5, 20.2), (-109.5, 25.8), (-112.5, 31), (-114.8, 31.5), (-110, 23.2), (-115, 29), (-117, 32.6), (-120.6, 34.6), (-124.2, 40.3), (-124, 47), (-128, 51), (-134, 58), (-146, 60.5), (-152, 59.4), (-162, 55), (-158, 58.7), (-165, 61.5)],
    "greenland": [(-45, 60), (-52, 65), (-54, 70), (-66, 76), (-60, 81.5), (-32, 83.4), (-18, 80), (-20, 73), (-32, 68)],
    "south america": [(-77.3, 8.4), (-72, 12), (-62, 10.6), (-52, 5), (-50, 0), (-44.3, -2.5), (-35.3, -5.5), (-37, -11), (-39, -17.5), (-41, -22), (-48.5, -26), (-53.5, -34), (-58.3, -34.2), (-57.5, -38), (-62.2, -39), (-65, -45), (-68.5, -51), (-68, -55), (-74, -52), (-73.5, -41), (-70.4, -19), (-76.3, -14), (-81.3, -5), (-80, 1), (-77.5, 4)],
    "australia": [(114, -22), (114, -34), (118, -35), (123.5, -34), (131, -31.6), (137.6, -35), (140.5, -38), (146.4, -39), (150, -37.3), (153.5, -28.5), (146, -19), (142.5, -10.8), (140.7, -17.5), (135.5, -15), (136.7, -12), (130.8, -11.5), (126, -14), (122, -18)],
    "antarctica": [(-180, -78), (-150, -76), (-100, -73), (-70, -68), (-57, -63.5), (-61, -74), (-30, -77), (0, -70), (40, -69), (75, -69), (110, -66), (145, -67), (170, -72), (180, -78), (180, -90), (-180, -90)],
    "sri lanka": [(79.8, 9.6), (80.2, 9.75), (81.2, 8.6), (81.85, 7.2), (81.2, 6.2), (80.4, 5.95), (79.85, 6.9), (79.75, 8.2)],
    "sumatra": [(95.3, 5.6), (98.7, 3.7), (103.8, -1), (106, -3), (105.7, -5.8), (102.3, -4), (98.7, 1.6)], "java": [(105.3, -6.6), (108.7, -6.7), (114.4, -7.7), (114.4, -8.7), (106.5, -7.4)],
    "borneo": [(109, 1.6), (111.4, 2.5), (116.8, 7), (119, 5.2), (117.6, 1), (116.3, -3.6), (110.2, -2.8)], "sulawesi": [(119, -5.4), (119.9, .8), (124.8, 1.5), (121, .4), (122.6, -4.5), (120.6, -2.7), (120.4, -5.5)],
    "new guinea": [(131, -.8), (141, -2.6), (150.7, -10.5), (143, -8.5), (138, -8.3), (133, -4)], "luzon": [(120.3, 16), (120.8, 18.5), (122.2, 18.4), (121.6, 14.3), (124, 12.7), (120.6, 14)], "mindanao": [(122, 7), (125.4, 9.7), (126.4, 7), (125.4, 5.7)],
    "honshu": [(131, 34.2), (136, 35.7), (139.5, 38.5), (140.5, 41.2), (142, 39.5), (140.8, 35.7), (135.8, 33.6)], "hokkaido": [(140.2, 42), (141.7, 45.4), (145.4, 43.3), (143.2, 42)], "kyushu": [(130, 33.5), (131.8, 33.6), (131.3, 31.4), (130.2, 31.3)], "taiwan": [(120.2, 23), (121.5, 25.2), (121, 22)], "hainan": [(108.7, 19.2), (110.6, 20), (110, 18.4)],
    "madagascar": [(49.2, -12), (50.3, -15.7), (47, -25), (44, -23), (44.4, -16.4)], "britain": [(-5.5, 50.2), (1.3, 51.2), (1.6, 52.8), (-1.8, 55.6), (-3, 58.6), (-5.8, 57.5), (-3, 54), (-5, 51.8)], "ireland": [(-10, 52), (-6.2, 52.2), (-6, 54.6), (-8.5, 55)], "iceland": [(-22.5, 64), (-14, 64.7), (-15.5, 66.4), (-23.5, 66)],
    "new zealand": [(172.8, -34.6), (178.4, -37.8), (175, -41.6), (174, -39.4)], "south island": [(172.7, -40.6), (174.2, -41.8), (170.7, -46), (166.7, -46)], "cuba": [(-84.8, 22), (-80, 23.1), (-74.3, 20.2), (-77.5, 20)], "hispaniola": [(-74.3, 18.4), (-72.8, 19.9), (-68.5, 18.6)],
    "tasmania": [(144.8, -40.8), (148.2, -41), (147, -43.6)], "baffin": [(-80, 73.5), (-62, 66), (-66, 62.5), (-78, 65)], "novaya zemlya": [(52, 71), (56, 71), (68, 76.6), (60, 76)],
}
CITIES = [(80.27, 13.08, 9), (77.59, 12.97, 9), (78.49, 17.39, 9), (72.88, 19.08, 10), (77.21, 28.61, 11), (88.36, 22.57, 9), (72.57, 23.02, 8), (73.86, 18.52, 7), (76.96, 11.02, 5), (78.12, 9.93, 5), (76.27, 9.93, 6), (76.95, 8.52, 4), (78.7, 10.8, 4), (83.3, 17.7, 5), (80.65, 16.5, 5), (79.09, 21.15, 5), (75.86, 22.72, 5), (72.83, 21.17, 7), (75.79, 26.92, 6), (80.95, 26.85, 6), (80.35, 26.45, 5), (85.14, 25.6, 5), (85.82, 20.3, 4), (79.86, 6.93, 6), (74.35, 31.55, 8), (67.0, 24.86, 9), (73.05, 33.6, 6), (90.41, 23.81, 10), (91.8, 22.35, 5), (74.87, 12.9, 3), (74.8, 15.4, 3), (75.1, 15.35, 4), (76.64, 12.3, 4), (79.5, 13.63, 3), (78.15, 11.66, 4), (77.7, 8.73, 3), (79.13, 12.92, 3), (80.0, 14.44, 3), (55.3, 25.2, 9), (51.5, 25.3, 6), (46.7, 24.7, 8), (39.2, 21.5, 6), (51.4, 35.7, 9), (44.4, 33.3, 7), (31.2, 30.1, 10), (29, 41, 10), (100.5, 13.75, 10), (101.7, 3.1, 8), (103.8, 1.35, 9), (106.8, -6.2, 11), (106.7, 10.8, 8), (105.8, 21, 7), (114.1, 22.4, 11), (113.3, 23.1, 10), (121.5, 31.2, 12), (116.4, 39.9, 11), (117.2, 39.1, 8), (104.1, 30.7, 8), (114.3, 30.6, 8), (127, 37.5, 11), (139.7, 35.7, 13), (135.5, 34.7, 11), (121, 14.6, 9), (121.5, 25, 8), (-.1, 51.5, 11), (2.35, 48.85, 11), (4.9, 52.4, 8), (7, 51.4, 9), (13.4, 52.5, 8), (-3.7, 40.4, 9), (2.2, 41.4, 7), (9.2, 45.5, 9), (12.5, 41.9, 7), (37.6, 55.75, 12), (30.3, 59.9, 8), (3.4, 6.5, 8), (28, -26.2, 9), (18.4, -33.9, 6), (36.8, -1.3, 5), (-74, 40.7, 13), (-71, 42.4, 9), (-77, 38.9, 10), (-87.6, 41.9, 11), (-84.4, 33.7, 9), (-80.2, 25.8, 10), (-95.4, 29.8, 10), (-96.8, 32.8, 10), (-118.2, 34, 12), (-122.3, 37.7, 10), (-122.3, 47.6, 7), (-79.4, 43.7, 8), (-99.1, 19.4, 11), (-46.6, -23.5, 12), (-43.2, -22.9, 9), (-58.4, -34.6, 10), (-77, -12, 7), (-74, 4.7, 7), (151.2, -33.9, 8), (145, -37.8, 8), (153, -27.5, 5), (115.9, -32, 5), (174.8, -36.8, 4)]


# ---- noise, in numpy, so a whole map takes seconds ------------------------------------

def grid_noise(x, y, z, seed):
    """Smooth noise at any points. The lattice is random numbers looked up by a hash."""
    table = np.random.default_rng(seed).random(4096).astype(np.float32)
    ix, iy, iz = (np.floor(v).astype(np.int64) for v in (x, y, z))
    fx, fy, fz = (v - i for v, i in ((x, ix), (y, iy), (z, iz)))
    fx, fy, fz = (f * f * f * (f * (f * 6 - 15) + 10) for f in (fx, fy, fz))
    pick = lambda a, b, c: table[((a * 73856093) ^ (b * 19349663) ^ (c * 83492791)) & 4095]
    out = 0
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                out = out + pick(ix + i, iy + j, iz + k) * (fx if i else 1 - fx) * (fy if j else 1 - fy) * (fz if k else 1 - fz)
    return (out * 2 - 1).astype(np.float32)


def layers(p, scale, octaves, seed, rough=.5, ridge=False):
    out, size, whole = 0, 1.0, 0
    for o in range(octaves):
        v = grid_noise(p[0] * scale + 11.3 * o, p[1] * scale + 5.7 * o, p[2] * scale + 3.1 * o, seed + o)
        out = out + (1 - 2 * np.abs(v) if ridge else v) * size
        whole, size, scale = whole + size, size * rough, scale * 2.03
    return out / whole


def inside(lon, lat):
    """1 on land. A plain scan-line fill, one polygon at a time."""
    mask = np.zeros(lon.shape, bool)
    for ring in LAND.values():
        xs, ys = np.array(ring, float).T
        box = (lon > xs.min() - .1) & (lon < xs.max() + .1) & (lat > ys.min() - .1) & (lat < ys.max() + .1)
        x, y, hit = lon[box], lat[box], np.zeros(box.sum(), bool)
        for i in range(len(ring)):
            x0, y0, x1, y1 = xs[i - 1], ys[i - 1], xs[i], ys[i]
            cross = (y0 > y) != (y1 > y)
            hit[cross] ^= x[cross] < (x1 - x0) * (y[cross] - y0) / (y1 - y0) + x0
        mask[box] ^= hit
    return mask


def blurred(a, sigma):
    f = np.fft.rfft2(a)
    fy, fx = np.fft.fftfreq(a.shape[0])[:, None], np.fft.rfftfreq(a.shape[1])[None]
    return np.fft.irfft2(f * np.exp(-2 * (np.pi * sigma) ** 2 * (fx ** 2 + fy ** 2)), a.shape).astype(np.float32)


def draw(box, wide):
    """box: west, south, east, north. Returns ground colour and height, clouds, and lights."""
    west, south, east, north = box
    tall = round(wide * (north - south) / (east - west))
    out = [np.zeros((tall, wide, 4), np.float32), np.zeros((tall, wide), np.float32), np.zeros((tall, wide), np.float32)]
    step = 512
    for top in range(0, tall, step):  # in strips, so a big map fits in memory
        rows = np.arange(top, min(top + step, tall))
        lat = np.repeat((north - (rows + .5) / tall * (north - south))[:, None], wide, 1).astype(np.float32)
        lon = np.repeat((west + (np.arange(wide) + .5) / wide * (east - west))[None], len(rows), 0).astype(np.float32)
        a, b = np.radians(lon), np.radians(lat)
        p = (np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b))
        wx, wy = layers(p, 26, 6, 40, .62) * 1.0, layers(p, 26, 6, 60, .62) * 1.0
        land = inside(lon + wx, lat + wy)
        coarse = layers(p, 7, 7, 80, .58)
        ridge = np.clip(layers(p, 16, 8, 100, .55, True), 0, 1)
        himalaya = np.exp(-(((lat - 31 - (85 - lon) * .16) / 4.2) ** 2 + ((lon - 85) / 15) ** 2))
        tibet = np.exp(-(((lat - 34) / 5) ** 2 + ((lon - 88) / 12) ** 2))
        ghats = np.exp(-((lon - 75.0 + (lat - 14) * .28) / .7) ** 2) * ((lat > 8.5) & (lat < 21))
        chains = np.exp(-((lon + 72 - 3 * np.sin(np.radians(lat * 6))) / 3.4) ** 2) * (lat < 8) + np.exp(-((lon + 113 + (lat - 40) * .5) / 8) ** 2) * (lat > 18) * (lon < -90) + np.exp(-(((lat - 46.5) / 1.6) ** 2 + ((lon - 10) / 5) ** 2))
        high = np.clip(.10 + .22 * coarse + ridge * (.16 + .95 * himalaya + .55 * chains + .38 * ghats) + .34 * tibet, 0, 1.3)
        # how green: wet near the equator and on monsoon coasts, dry in the horse latitudes and behind the mountains
        dry = np.exp(-((np.abs(lat) - 24) / 9.5) ** 2)
        wet = np.exp(-(((lat - 22) / 13) ** 2 + ((lon - 98) / 17) ** 2)) + .75 * np.exp(-((lat / 9) ** 2)) + .7 * np.exp(-(((lon + 82) / 12) ** 2 + ((lat - 34) / 12) ** 2)) + .55 * np.exp(-(((lon - 75.6) / 1.5) ** 2)) * (lat < 20) + .5 * np.exp(-(((lon - 135) / 10) ** 2 + ((lat - 36) / 8) ** 2)) + .55 * np.exp(-(((lat - 50) / 11) ** 2))
        green = np.clip(.55 - .75 * dry + .85 * wet + .30 * coarse, 0, 1)
        color = np.empty((*lat.shape, 3), np.float32)
        sand, scrub, wood, rock, snow = (np.array(rgb(c)[:3], np.float32) for c in ("#C6A477", "#8B8358", "#3E5A33", "#857663", "#F1F4F8"))
        lo, hi = np.clip(green * 2, 0, 1)[..., None], np.clip(green * 2 - 1, 0, 1)[..., None]
        color[:] = (sand * (1 - lo) + scrub * lo) * (1 - hi) + wood * hi
        color *= (1 + .34 * coarse + .22 * layers(p, 60, 4, 140))[..., None]
        k = np.clip((high - .42) * 2.4, 0, 1)[..., None]
        color = color * (1 - k) + rock * k
        cold = np.clip((np.abs(lat) - 62 + 7 * coarse) / 6, 0, 1) + np.clip((high - .80 + .010 * (np.abs(lat) - 30)) * 6, 0, 1) + np.clip((-lat - 60) / 3, 0, 1) + ((lon > -60) & (lon < -18) & (lat > 60.5))
        k = np.clip(cold, 0, 1)[..., None]
        color = color * (1 - k) + snow * k
        deep, shelf = np.array(rgb("#0A1F3D")[:3], np.float32), np.array(rgb("#1D5A78")[:3], np.float32)
        out[0][rows, :, :3] = np.where(land[..., None], color, deep * (1 + .15 * coarse[..., None]))
        out[0][rows, :, 3] = land
        out[1][rows] = np.where(land, high, 0)
        # weather: long bands bent by the wind, broken up into cells
        flow = layers(p, 2.6, 4, 200, .55)
        q = tuple(v + .30 * flow + .10 * w for v, w in zip(p, (wx * .3, wy * .3, wx * .3)))
        band = .5 + .5 * np.cos(np.radians(lat) * 7.2 + flow * 3.4)
        puff = layers((q[0], q[1], q[2] * 1.7), 6.5, 9, 220, .60)
        cell = layers(q, 46, 5, 260, .62)
        out[2][rows] = np.clip((puff + .24 * band + .20 * cell - .21) * 2.25, 0, 1)
    shelf_glow = blurred(out[0][..., 3], wide / (east - west) * .55)  # shallow water is paler
    k = np.clip(shelf_glow * 1.5, 0, 1)[..., None] * (1 - out[0][..., 3:]) * .75
    out[0][..., :3] = out[0][..., :3] * (1 - k) + shelf * k
    return out, lights(box, out[0][..., 3], wide, tall)


def lights(box, land, wide, tall):
    """Cities as clusters of points, joined by thin roads."""
    west, south, east, north = box
    dice, out, scale = np.random.default_rng(8), np.zeros((tall, wide), np.float32), wide / (east - west)

    def dots(lon, lat, power):
        x, y = ((lon - west) * scale).astype(int), ((north - lat) * scale).astype(int)
        ok = (x >= 0) & (x < wide) & (y >= 0) & (y < tall)
        np.add.at(out, (y[ok], x[ok]), (power * np.ones(len(lon)))[ok])
    unit = max(scale / 68, .10)
    for lon, lat, size in CITIES:
        k = int(size ** 2.1 * 20 * unit)
        far = np.abs(dice.normal(0, 1, k)) ** 1.5 * size * .040
        turn = dice.uniform(0, math.tau, k)
        dots(lon + far * np.cos(turn) / math.cos(math.radians(lat)), lat + far * np.sin(turn), dice.random(k) ** 2 * 1.5)
        for _ in range(int(size * .8)):  # roads leave the city and fade
            way, long = dice.uniform(0, math.tau), size * dice.uniform(.12, .34)
            t = dice.random(int(26 * size * unit)) ** 1.5
            wave = .05 * np.sin(t * 9 + way * 7)
            dots(lon + long * t * np.cos(way) + wave, lat + long * t * np.sin(way) + wave, .55 * (1 - t) * dice.random(len(t)))
    crowded = [(68, 8, 97, 31, 5200, .8), (-10, 36, 30, 56, 3800, .7), (-98, 26, -70, 46, 4300, .8), (105, 21, 122, 41, 4600, .7), (30, 22, 60, 38, 1000, .6), (95, -8, 125, 18, 1700, .6), (-60, -35, -36, -5, 900, .6), (127, 31, 142, 43, 1300, .8), (3, 4, 14, 13, 500, .5), (-125, 30, -98, 49, 900, .6)]
    for w, s, e, n, count, power in crowded:  # towns and villages
        lon, lat = dice.uniform(w, e, count), dice.uniform(s, n, count)
        for _ in range(4):
            dots(lon + dice.normal(0, .03, count), lat + dice.normal(0, .03, count), power * dice.random(count) ** 2)
    out *= land > .5
    return np.clip(out * .85 + blurred(out, max(1.0 * unit, .6)) * 1.6 + blurred(out, 4 * unit) * 2.6, 0, 4)


WORLD = ((-180, -90, 180, 90), 6144)
SOUTH_ASIA = ((40, -22, 112, 44), 6144)


def maps(name, box, wide):
    """The pictures for one stretch of Earth, made if they aren't there yet."""
    files = {k: MAPS / f"{name}-{k}.png" for k in ("ground", "height", "cloud", "light")}
    if not all(f.exists() for f in files.values()):  # to change a map, delete its pictures
        MAPS.mkdir(parents=True, exist_ok=True)
        (ground, height, cloud), light = draw(box, wide)
        glow = np.clip(light / 4, 0, 1) ** .5
        encode = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055)
        ground[..., :3] = encode(np.clip(ground[..., :3], 0, 1))
        for key, a in (("ground", ground), ("height", height / 1.3), ("cloud", cloud), ("light", glow)):
            h, w = a.shape[:2]
            image = bpy.data.images.new(key, w, h, alpha=key == "ground", is_data=key != "ground")
            image.alpha_mode = "CHANNEL_PACKED"
            full = np.ones((h, w, 4), np.float32)
            full[..., :] = a if a.ndim == 3 else a[..., None]
            if a.ndim == 2:
                full[..., 3] = 1
            image.pixels.foreach_set(full[::-1].ravel())
            image.file_format = "PNG"
            image.save(filepath=str(files[key]))
            bpy.data.images.remove(image)
    return files


def patch(name, box, r, material, steps=(360, 330)):
    """The part of a sphere between two longitudes and two latitudes, with its own map stretched over it."""
    west, south, east, north = box
    a, b = np.radians(np.linspace(west, east, steps[0] + 1)), np.radians(np.linspace(south, north, steps[1] + 1))
    aa, bb = np.meshgrid(a, b)
    points = np.stack([np.cos(bb) * np.cos(aa), np.cos(bb) * np.sin(aa), np.sin(bb)], -1).reshape(-1, 3) * r
    u, v = np.meshgrid(np.linspace(0, 1, steps[0] + 1), np.linspace(0, 1, steps[1] + 1))
    w = steps[0] + 1
    i, j = np.meshgrid(np.arange(steps[0]), np.arange(steps[1]))
    c = (j * w + i).ravel()
    return shapes.mesh(name, points, np.stack([c, c + 1, c + w + 1, c + w], 1), material, np.stack([u, v], -1).reshape(-1, 2))


def aim_sun(n, sun):
    node = n("ShaderNodeCombineXYZ", *sun)
    node.node.name = "sun"
    return node


def shine(sun):
    """Moves the sun in every material that has a day and a night."""
    way = Vector(sun).normalized()
    for m in bpy.data.materials:
        if m.use_nodes and "sun" in m.node_tree.nodes:
            for node in m.node_tree.nodes:
                if node.name.split(".")[0] == "sun":
                    for socket, v in zip(node.inputs, way):
                        socket.default_value = v


def surface(files, sun, night=5.0):
    """Ground by day, city lights by night. The sea is the shiny part."""
    m, n, end = materials.blank("earth")
    uv = n("ShaderNodeTexCoord", out=2)
    load = lambda key: bpy.data.images.load(str(files[key]))
    def tex(key, data=True, **more):
        image = load(key)
        image.alpha_mode = "CHANNEL_PACKED"
        image.colorspace_settings.name = "Non-Color" if data else "sRGB"
        return n("ShaderNodeTexImage", uv, image=image, interpolation="Cubic", **more)
    ground = tex("ground", False)
    land = ground.node.outputs[1]
    place = n("ShaderNodeTexCoord", out=3)
    grain = n("ShaderNodeTexNoise", named={"Vector": place, "Scale": 420.0, "Detail": 6.0, "Roughness": .7})
    color = n("ShaderNodeMix", named={0: n.math("MULTIPLY", land, .5), 6: ground, 7: n("ShaderNodeMix", named={0: 1.0, 6: ground, 7: n("ShaderNodeCombineColor", *[n.math("MULTIPLY_ADD", grain, 1.4, .3)] * 3)}, out=2, data_type="RGBA", blend_type="MULTIPLY")}, out=2, data_type="RGBA")
    height = n.math("ADD", tex("height"), n.math("MULTIPLY", grain, .08))
    bump = n("ShaderNodeBump", named={"Height": height, "Strength": .85, "Distance": .012 * R})
    ripple = n.math("MULTIPLY_ADD", n("ShaderNodeTexNoise", named={"Vector": place, "Scale": 26.0, "Detail": 5.0}), .14, .36)
    facing = n("ShaderNodeVectorMath", n("ShaderNodeNewGeometry", out=1), aim_sun(n, sun), operation="DOT_PRODUCT", out=1)
    dark = n("ShaderNodeMapRange", named={"Value": facing, "From Min": -.06, "From Max": .10, "To Min": 1.0, "To Max": 0.0}, interpolation_type="SMOOTHSTEP")
    glow = n.math("MULTIPLY", n.math("POWER", tex("light"), 2.0), n.math("MULTIPLY", dark, night))
    warm = n("ShaderNodeMix", named={0: n.math("POWER", tex("light"), 1.2), 6: rgb("#FF9A4A"), 7: rgb("#FFE3B0")}, out=2, data_type="RGBA")
    n.plug(end.inputs[0], n("ShaderNodeBsdfPrincipled", named={"Base Color": color, "Roughness": n.math("ADD", n.math("MULTIPLY", land, .62), n.math("MULTIPLY", n.math("SUBTRACT", 1.0, land), ripple)),
                                                              "Specular IOR Level": n.math("MULTIPLY_ADD", land, -.04, .12), "Normal": bump, "Emission Color": warm, "Emission Strength": glow}))
    return m


def clouds(files, cut=None):
    """`cut` leaves a hole where a more detailed map lies on top."""
    m, n, end = materials.blank("clouds")
    image = bpy.data.images.load(str(files["cloud"]))
    image.colorspace_settings.name = "Non-Color"
    thick = n("ShaderNodeTexImage", n("ShaderNodeTexCoord", out=2), image=image, interpolation="Cubic")
    fine = n("ShaderNodeTexNoise", named={"Vector": n("ShaderNodeTexCoord", out=3), "Scale": 190.0, "Detail": 7.0, "Roughness": .68})
    cover = n.math("MULTIPLY", thick, n.math("MULTIPLY_ADD", fine, 1.5, .28), use_clamp=True)
    bump = n("ShaderNodeBump", named={"Height": cover, "Strength": .9, "Distance": .010 * R})
    if cut:
        split = n("ShaderNodeSeparateXYZ", n("ShaderNodeTexCoord", out=2))
        u, v = split, split.node.outputs[1]
        hole = n.math("MULTIPLY", n.math("MULTIPLY", n.math("GREATER_THAN", u, (cut[0] + 180) / 360), n.math("LESS_THAN", u, (cut[2] + 180) / 360)), n.math("MULTIPLY", n.math("GREATER_THAN", v, (cut[1] + 90) / 180), n.math("LESS_THAN", v, (cut[3] + 90) / 180)))
        cover = n.math("MULTIPLY", cover, n.math("SUBTRACT", 1.0, hole))
    body = n("ShaderNodeBsdfDiffuse", rgb("#F4F7FB"), 1.0, bump)
    n.plug(end.inputs[0], n("ShaderNodeMixShader", n.math("POWER", cover, 1.15), n("ShaderNodeBsdfTransparent"), body))
    return m


def air(sun, thick, strength=1.0, dawn=1.0):
    """The line of the atmosphere. By day it is blue. Where the sun is rising it is stacked: orange at the ground, white, then blue, and brightest towards the sun."""
    m, n, end = materials.blank("air")
    normal, seen = n("ShaderNodeNewGeometry", out=1), n("ShaderNodeNewGeometry", out=4)
    facing = n.math("ABSOLUTE", n("ShaderNodeVectorMath", normal, seen, operation="DOT_PRODUCT", out=1))
    edge = math.sqrt(1 - 1 / (1 + thick) ** 2)  # what `facing` is where the ground begins
    deep = n("ShaderNodeMapRange", named={"Value": facing, "From Min": 0.0, "From Max": edge, "To Min": 0.0, "To Max": 1.0})
    above = n.math("POWER", deep, 3.0)
    day = n("ShaderNodeMapRange", named={"Value": n("ShaderNodeVectorMath", normal, aim_sun(n, sun), operation="DOT_PRODUCT", out=1), "From Min": .0, "From Max": .36, "To Min": 0.0, "To Max": 1.0}, interpolation_type="SMOOTHSTEP")
    over = n.math("POWER", n("ShaderNodeMapRange", named={"Value": facing, "From Min": edge, "From Max": 1.0, "To Min": 1.0, "To Max": 0.0}), n.math("MULTIPLY_ADD", day, -26.0, 38.0))
    lit = n("ShaderNodeVectorMath", normal, aim_sun(n, sun), operation="DOT_PRODUCT", out=1)
    dusk = n("ShaderNodeMapRange", named={"Value": lit, "From Min": -.30, "From Max": .02, "To Min": 0.0, "To Max": 1.0}, interpolation_type="SMOOTHSTEP")
    toward = n.math("MAXIMUM", n.math("MULTIPLY", n("ShaderNodeVectorMath", seen, aim_sun(n, sun), operation="DOT_PRODUCT", out=1), -1.0), 0.0)
    glare = n.math("ADD", n.math("MULTIPLY", n.math("POWER", toward, 14.0), .8), n.math("MULTIPLY", n.math("POWER", toward, 160.0), 3.4))
    stack = n.ramp(deep, (0, rgb("#12327E")), (.42, rgb("#2F6FE0")), (.66, rgb("#9CC8FF")), (.80, rgb("#FFE2BE")), (.91, rgb("#FF9A4E")), (1, rgb("#E8511C")))
    color = n("ShaderNodeMix", named={0: day, 6: stack, 7: n.ramp(deep, (0, rgb("#1E5FD8")), (.7, rgb("#4F9BFF")), (1, rgb("#A9D2FF")))}, out=2, data_type="RGBA")
    rim = n.math("ADD", n.math("MULTIPLY", day, .95), n.math("MULTIPLY", n.math("MULTIPLY", dusk, dawn), n.math("ADD", glare, .16)))
    veil = n.math("MULTIPLY_ADD", n.math("POWER", day, 2.0), .040, .0008)  # the thin haze in front of the ground, almost nothing by night
    glow = n("ShaderNodeEmission", color, n.math("MULTIPLY", n.math("MULTIPLY", above, n.math("ADD", n.math("MULTIPLY", over, rim), veil)), 3.4 * strength))
    n.plug(end.inputs[0], n("ShaderNodeAddShader", n("ShaderNodeBsdfTransparent"), glow))
    m.use_backface_culling = True
    return m


def globe(size, sun, region=None, thick=.020, night=5.0, haze=1.0, dawn=1.0):
    """Returns (holder, cloud holder). Turn the holder to bring a place round: at rest, longitude 0 faces +x and north is up."""
    name, (box, wide) = ("south-asia", SOUTH_ASIA) if region else ("world", WORLD)
    files = maps(name, box, wide)
    holder = bpy.data.objects.new("earth", None)
    bpy.context.scene.collection.objects.link(holder)
    way = tuple(Vector(sun).normalized())
    steps = (720, 640) if region else (512, 256)
    ground = patch("ground", box, 1.0, surface(files, way, night), steps)
    if region:  # the rest of the planet, coarser, just under the detailed part
        coarse = maps("world", *WORLD)
        for thing in (patch("rest of the ground", WORLD[0], .9988, surface(coarse, way, night), (512, 256)), patch("rest of the clouds", WORLD[0], 1.0028, clouds(coarse, box), (512, 256))):
            thing.parent = holder
    sky = patch("clouds", box, 1.004, clouds(files), steps)
    sky.visible_shadow = True
    shroud = shapes.ball("air", 1.0 + thick, air(way, thick, haze, dawn), detail=7)
    shroud.visible_shadow = shroud.visible_diffuse = False
    for part in (ground, sky, shroud):
        part.parent = holder
    holder.scale = (size,) * 3
    return holder, sky


def facing(holder, lon, lat, to, up=(0, 0, 1)):
    """Turns the globe so that a place points along `to`, with north as near to `up` as it gets."""
    from mathutils import Matrix
    a, b = math.radians(lon), math.radians(lat)
    here = Vector((math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)))
    north = Vector((-math.sin(b) * math.cos(a), -math.sin(b) * math.sin(a), math.cos(b)))
    frame = lambda z, y: Matrix((y.cross(z), y, z)).transposed()
    to, up = Vector(to).normalized(), Vector(up)
    up = (up - to * up.dot(to)).normalized()
    holder.rotation_mode = "QUATERNION"
    holder.rotation_quaternion = (frame(to, up) @ frame(here, north).inverted()).to_quaternion()


def sunlight(sun, power=5.0, angle=.6):
    light = bpy.data.lights.new("sun", "SUN")
    light.energy, light.angle, light.color = power, math.radians(angle), (1, .965, .915)
    lamp = bpy.data.objects.new("sun", light)
    lamp.rotation_euler = Vector(sun).to_track_quat("Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(lamp)
    return lamp

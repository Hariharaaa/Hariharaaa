"""Dusk: three test results stay under smoked glass. Only a verdict and a fingerprint come out, as a plate anyone can read."""
import hashlib
import math

import lighting
import materials
import shapes


def scene(theme, cut="square"):
    dark = theme == "dark"
    s = lighting.studio(theme)
    middle = (0, 0, .7)
    lighting.three_lights(theme, middle, 2.8, .42 if dark else .42)
    lighting.floor(theme, (0, 0), 0, 2.0, 3.5, (1, 1.05), .18 if dark else .32)
    metal = materials.brushed("titanium", "#BDBCBA" if dark else "#9C9DA2", .25, (4, 220, 220))
    pale = materials.brushed("pin", "#DADADD" if dark else "#7E8087", .22, (90, 90, 90), .04, .2)
    graphite = materials.matte("deck", "#17191D" if dark else "#D2D3D8", .36, .1)
    lighting.softbox("inside", (0, -.9, 1.0), (0, .55, .45), (.5, .2), 9 if dark else 4, seen=False)
    lit = materials.ember("line", 1.2 if dark else .95)

    back = .55  # where the dome stands
    shapes.slab("deck", 3.3, 3.5, .16, .20, graphite, (0, -.12, .08), .035)
    shapes.turned("seat", [(.16, 1.32), (.22, 1.32), (.235, 1.30), (.235, 1.17), (.16, 1.17), (.16, 1.32)], metal, (0, back, 0), sides=160)
    shapes.turned("line", [(.170, 1.325), (.170, 1.345), (.200, 1.345), (.200, 1.325), (.170, 1.325)], lit, (0, back, 0), sides=160)
    dome = [(.225 + 1.20 * math.sin(math.radians(b)), max(1.20 * math.cos(math.radians(b)), .002)) for b in range(0, 91, 2)]
    shapes.turned("dome", dome[::-1], materials.pane("smoke", .62 if dark else .60, .9, .04), (0, back, 0), sides=160)

    # memory and reaction, steady hands, speech: there, but not to be read
    y = back
    for i in range(9):
        shapes.box("memory", (.13, .13, .13), pale, (-.62 + (i % 3) * .17, y - .10, .33 + (i // 3) * .17), .018, 3)
    shapes.tubes("hands", [[(.0 + .19 * math.cos(a) * (1 - .06 * k), y - .18 + .05 * k, .52 + .19 * math.sin(a) * (1 - .06 * k)) for a in (math.tau * i / 60 for i in range(61))] for k in range(3)], .013, pale, 10)
    for i, h in enumerate((.12, .28, .44, .30, .52, .22, .36, .14)):
        shapes.slab("voice", .038, .05, h, .018, pale, (.36 + i * .068, y - .10, .52), .006, 6)

    # what everyone may see: a verdict, and a fingerprint made from a hash
    bits = "".join(f"{b:08b}" for b in hashlib.sha256(b"Dusk").digest())
    for i in range(14 * 5):
        if bits[i] == "1" or i % 14 in (0, 13):
            shapes.box("bit", (.115, .115, .05), pale, (-.02 + (i % 14) * .112, -1.02 - (i // 14) * .112, .18), .012, 3)
    shapes.slab("verdict", .92, .40, .05, .20, metal, (-.86, -1.24, .185), .014)
    shapes.tubes("tick", [[(-1.02, -1.25, .225), (-.90, -1.36, .225), (-.68, -1.12, .225)]], .030, lit, 14)
    s.render.resolution_x = s.render.resolution_y = 720
    lighting.camera(-20, 24, 14, (0, -.12, .58), 98, (0, 0), 7, (0, -.8, .4))

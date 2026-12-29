"""The last picture: the same world from far away, and the lander on its way home."""
from mathutils import Vector

import atmosphere
import build_world
import lighting
import materials
import shapes
import spacecraft


def scene(theme, cut="wide"):
    dark, wide = theme == "dark", cut == "wide"
    s = lighting.studio(theme, .1 if dark else 0)
    if dark:
        s.world.node_tree.nodes["Background"].inputs[1].default_value = 1.6
    build_world.world(theme)(.80)
    build_world.hide("craft", "uplink")
    lighting.world_lights(theme).data.energy = 0
    if wide:
        s.render.resolution_x, s.render.resolution_y = 1600, 560
        lighting.camera(6, 10, 34, (0, 0, -.42), 70, (-.245, 0))
        here = Vector((-4.3, -9, -.72))
    else:
        s.render.resolution_x, s.render.resolution_y = 880, 900
        lighting.camera(6, 10, 34, (0, 0, -.42), 118, (0, .13))
        here = Vector((-1.75, -9, -1.45))
    lander = spacecraft.craft(dark, 1.25)
    lander.location, lander.rotation_euler = here, (.5, .55, .35)
    away = here + Vector((-6, -5, -1.2))
    shapes.tubes("trail", [shapes.curve(away, away + Vector((2, 2, -.2)), here + Vector((-1.6, -.4, -.45)), here, 120)[:-4]], .0085, materials.ember("trail", 1.6 if dark else 1.0), 8)
    goal = spacecraft.orbit(spacecraft.ORBIT, .66)
    way = shapes.curve(here, here + Vector((1.6, .6, .45)), goal + Vector((-.9, -2.6, -.5)), goal, 200)[8:]
    shapes.tubes("way", [way[i:i + 3] for i in range(0, len(way) - 3, 6)], .0050, materials.lamp("way", "#C7CEDA", .6) if dark else materials.matte("way", "#8B8E96", .5), 6)
    atmosphere.stars(dark, (lambda x, y: x < .42 and .22 < y < .75) if wide else (lambda x, y: y < .28), 700 if dark else 220, 60, (26, 11) if wide else (16, 16))

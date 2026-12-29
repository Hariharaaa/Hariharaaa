"""The last picture: the hero's crossbar from close up. The same sculpture, so there is nothing new to keep in step."""
import bpy

import hero
import lighting
import materials


def scene(theme, cut="wide"):
    dark = theme == "dark"
    s = lighting.studio(theme)
    lit = hero.sculpture(theme)
    lit.node_tree.nodes["level"].outputs[0].default_value = .95 if dark else .8
    bar = hero.world(-179, 0, 0)
    lighting.three_lights(theme, bar, 2.6, .34 if dark else .55)
    lighting.softbox("strip", (bar[0] + 1.6, -3.4, 2.6), bar, (.16, 3), 60 if dark else 40)
    lighting.floor(theme, (0, .1), 0, 1.6, 4.6, (.8, 1.25), .17 if dark else .3)
    glow = bpy.data.lights.new("glow", "POINT")
    glow.color, glow.shadow_soft_size, glow.energy = materials.rgb(materials.VERMILION)[:3], .2, 16 if dark else 6
    spill = bpy.data.objects.new("glow", glow)
    spill.location, spill.visible_glossy = hero.world(-179, 0, 44), False
    s.collection.objects.link(spill)
    if cut == "wide":
        s.render.resolution_x, s.render.resolution_y = 1600, 440
        lighting.camera(31, 11, 6.2, bar, 80, (-.235, 0), 1.4, hero.world(-150, 0, 20))
    else:
        s.render.resolution_x, s.render.resolution_y = 880, 760
        lighting.camera(31, 11, 6.2, bar, 66, (.03, .28), 1.4, hero.world(-150, 0, 20))

"""The first picture on the page: the whole world, over one loop of the signal."""
import math

import atmosphere
import build_world
import lighting

SECONDS, RATE = build_world.SECONDS, build_world.RATE
CUTS = {"wide": dict(size=(1440, 800), eye=dict(yaw=3, pitch=15.5, far=17, look=(0, 0, -.42)), lens=64, shift=(-.200, .0), clear=lambda x, y: x < .47 and .12 < y < .9),
        "tall": dict(size=(880, 1280), eye=dict(yaw=3, pitch=15.5, far=17, look=(0, 0, -.42)), lens=80, shift=(0, -.168), clear=lambda x, y: y > .64)}


def scene(theme, cut="wide"):
    """Returns a function that sets the scene for a moment `t` of the loop, from 0 to 1."""
    dark, shot = theme == "dark", CUTS[cut]
    s = lighting.studio(theme, .1 if dark else 0)
    if dark:
        s.world.node_tree.nodes["Background"].inputs[1].default_value = 1.6
    s.cycles.volume_bounces = 8
    world = build_world.world(theme)
    sweep = lighting.world_lights(theme)
    s.render.resolution_x, s.render.resolution_y = shot["size"]
    eye = shot["eye"]
    seat = lighting.camera(**eye, lens=shot["lens"], shift=shot["shift"], stop=2.0, focus=(-.1, -.9, 0))
    atmosphere.stars(dark, shot["clear"], 260 if dark else 90)

    def at(t):
        world(t)
        turn = math.tau * t
        lighting.orbit(seat, eye["yaw"] + 2.2 * math.sin(turn), eye["pitch"] + .5 * math.sin(turn), eye["far"], eye["look"])
        a = math.radians(-20 + 70 * math.sin(turn))  # the strip light crosses the glass and comes back
        lighting.aim(sweep, (6.6 * math.sin(a), -6.6 * math.cos(a), 1.6), (0, 0, -.5))
        sweep.data.energy = (210 if dark else 120) * (.75 + .25 * math.cos(turn))
    return at


def labels(cut):
    """Where each level's name is tied to the picture."""
    import intelligence_layer
    from financial_network import SHEETS
    from mathutils import Vector
    side = Vector((math.cos(math.radians(3)), math.sin(math.radians(3)), 0))
    a = math.radians(212)
    return {"land": lighting.on_paper((2.06 * math.cos(a), 2.06 * math.sin(a), -.24)), "orbit": lighting.on_paper((1.86, 1.15, 1.20)), "machine": lighting.on_paper(side * (intelligence_layer.RADIUS + .02) + Vector((0, 0, intelligence_layer.DECK))), "network": lighting.on_paper(side * (SHEETS[1][1] + .02) + Vector((0, 0, SHEETS[1][0])))}

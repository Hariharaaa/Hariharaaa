"""The first thing on the page: two robots finish the Intelligence Core and switch it on.

Sixteen seconds. The room lights up, one arm fetches the calibration key and turns it in its port while the other fastens the locks, a line
of light checks the parts, the gears start, the iris opens and the heart glows. Then the key goes back to its tray, and everything is ready to
begin again. Nothing plays backwards: the key is carried back because it is needed again.
"""
import math

import camera
import lighting
import materials as M
import shapes as S
from animation import ease, film, hold, mix, route, wave
from build_workshop import bench, hall, tool_stand, tray
from mathutils import Vector
from mechanical_core import PORT, Core, cradle, key
from robotic_arm import Arm

CUTS = {"wide": dict(size=(1200, 720), yaw=15, pitch=6.5, far=15.2, look=(0, 0, 1.98), lens=62, shift=(-.190, 0)),
        "tall": dict(size=(720, 1000), yaw=11, pitch=6, far=17.5, look=(-.1, 0, 1.98), lens=62, shift=(0, -.18))}
MIDDLE = 2.02  # how high the core sits
FRONT, DOWN = Vector((0, 1, 0)), Vector((0, 0, -1))
REST = Vector((-1.35, -1.75, .36))  # where the key lies in its tray


def spot(r, a, out=0.0):
    """A place on the face of the core: radius, angle, and how far in front of it."""
    return Vector((r * math.cos(a), -.15 - out, MIDDLE + r * math.sin(a)))


def machines(tools=("gripper", "driver")):
    """The core in its cradle, the two arms and the key. The closing scene uses them too."""
    base = S.empty("station")
    cradle(base)
    core = Core(base, (0, 0, MIDDLE))
    core.body.rotation_euler = (math.pi / 2, 0, 0)
    left, right = Arm((-2.12, -1.15, 0), 0, tools[0]), Arm((2.36, -1.25, 0), math.pi, tools[1])
    return base, core, left, right


def lamps(base, core, left, right, theme="dark"):
    """Studio lights, and the ones the machine makes itself."""
    out = lighting.product((0, -.2, 1.9), 3.7, 1.0, theme, only=(base, left.root, right.root))
    lighting.softbox("bench sheen", (-3.5, 3.0, 4.4), (-2.5, -.5, 0), (9, 1.6), 420 if theme == "dark" else 0, "#F2EEE8", seen=False)
    out["heart"] = lighting.softbox("heart light", (0, -.55, MIDDLE), (0, -4, MIDDLE), (.5, .5), 0, "#FF5A1E", seen=False)
    out["plate"] = lighting.softbox("plate light", (0, -3.0, 1.1), (0, -.6, .24), (1.6, .12), 0, "#FFE9D2")
    out["scan"] = lighting.softbox("scan", (0, -2.6, MIDDLE), (0, 0, MIDDLE), (.012, 3.8), 0, "#FF5A1E", 3, seen=False)
    for name in ("key", "fill", "low", "top", "plate"):  # they would show up in the glass as pale squares
        if name in out:
            lighting.spare(out[name], core.layers["glass"])
    return out


CUTS |= {f"{name}-light": shot for name, shot in CUTS.items()}


@film({cut: shot["size"] for cut, shot in CUTS.items()}, 16, 12, 48, tuple(CUTS))
def hero(cut="wide"):
    shot, theme = CUTS[cut], "light" if "light" in cut else "dark"
    dark = theme == "dark"
    lighting.studio(theme, .15 if dark else 0)
    bench(theme)
    rows = hall(theme)
    base, core, left, right = machines()
    left.grip(.10)
    light = lamps(base, core, left, right, theme)
    tray((-1.35, -1.75, 0), .0, 3, (1.0, .62))
    S.box("key nest", (.30, .26, .12), M.anodized(), None, (REST.x, REST.y, .13), .012, .03)
    tray((2.0, -2.15, 0), -.22, 8, (1.3, .8))
    tool_stand((3.6, -1.75, 0), -.35)
    stick = key()
    eye = camera.Camera(shot["yaw"], shot["pitch"], shot["far"], shot["look"], shot["lens"], shot["shift"], stop=.16, focus=(0, -.35, MIDDLE))
    port = spot(1.527, PORT)
    lock = [math.tau / 12 + math.tau * k / 6 for k in range(6)]
    aside = Vector((-1.30, -1.72, 1.52))  # where the gripper waits

    def carry(t):
        """The left arm: (where its fingers are, the way they point, how far it has turned the key, how wide they are open)."""
        over, there = REST + Vector((0, 0, .75)), port + Vector((0, -.60, 0))
        deep, held = port + Vector((0, -.17, 0)), .078
        stops = [(0, *aside), (.055, *over), (.095, *REST), (.115, *REST), (.155, *over), (.235, *there), (.290, *deep), (.350, *deep), (.385, *(there + Vector((-.10, -.05, .05)))), (.440, *aside),
                 (.720, *aside), (.760, *there), (.795, *deep), (.825, *deep), (.860, *there), (.930, *over), (.960, *REST), (.972, *REST), (.990, *over), (1, *aside)]
        turned = ease(.145, .225, t) * (1 - ease(.385, .43, t)) + ease(.725, .755, t) * (1 - ease(.865, .925, t))
        way = (DOWN * (1 - turned) + FRONT * turned + Vector((.18, .35, 0)) * hold(.395, .45, .70, .735, t)).normalized()
        twist = math.radians(90) * hold(.292, .325, .345, .385, t) + math.radians(90) * hold(.735, .755, .80, .822, t)
        wide = .115 - (.115 - held) * (hold(.098, .110, .342, .352, t) + hold(.797, .805, .962, .970, t))
        return Vector(route(stops, t)), way, twist, wide

    strong = light["top"].data.energy, light["key"].data.energy

    def at(t):
        M.tell(t)
        # the room: rows of lamps come on one after another, and go back to where they were
        for k, row in enumerate(rows):
            M.glow(row, .35 + 1.0 * hold(.01 + .025 * k, .04 + .025 * k, .93, .995, t))
        on = .62 + .38 * hold(.0, .11, .93, 1.0, t)
        light["top"].data.energy, light["key"].data.energy = strong[0] * on, strong[1] * (.75 + .25 * on)
        sweep = route([(0, -2.6), (.13, 2.4), (.55, 2.4), (.70, .1), (.92, .1), (1, -2.6)], t)[0]
        light["top"].location.x = sweep
        # the machine
        heart = hold(.52, .64, .885, .965, t)
        locks = [hold(.345 + .022 * k, .372 + .022 * k, .925 + .006 * k, .955 + .006 * k, t) for k in range(6)]
        core.at(Core.TURNS * ease(.38, .97, t), hold(.53, .66, .87, .955, t), .05 + .95 * heart + .05 * wave(t, 10) * heart, math.radians(60) * ease(.36, .96, t), -math.radians(48) * hold(.37, .60, .72, .95, t), locks, hold(.31, .33, .80, .82, t))
        light["heart"].data.energy, light["plate"].data.energy = 300 * heart, 20 + 60 * hold(.50, .62, .90, .99, t)
        x = route([(0, -2.1), (.36, -2.1), (.50, 2.1), (.505, 2.1), (1, 2.1)], t)[0]
        light["scan"].location.x = x
        light["scan"].data.energy = 420 * hold(.355, .375, .485, .505, t)
        lighting.aim(light["scan"], (x, -2.6, MIDDLE), (x, 0, MIDDLE))
        # the left arm and the key
        where, way, twist, wide = carry(t)
        left.reach(where, way, (0, 0, 1) if abs(way.z) < .9 else (0, 1, 0), twist)
        left.grip(wide)
        if .104 <= t < .347 or .801 <= t < .966:  # in the gripper
            stick.matrix_world = left.tip.id_data.matrix_world  # replaced below, once the arm has moved
            hand = place(left)
            stick.location, stick.rotation_euler = hand
        elif .347 <= t < .801:
            stick.location, stick.rotation_euler = port + Vector((0, -.17, 0)), way_to(FRONT, math.radians(90))
        else:
            stick.location, stick.rotation_euler = REST, way_to(DOWN, 0)
        # the right arm: fastens two locks, then looks everything over
        a, b = lock[0], lock[5]
        free = Vector((1.45, -.80, 3.42))
        stops = [(0, *free), (.11, *spot(1.527, a, .30)), (.15, *spot(1.527, a, .055)), (.20, *spot(1.527, a, .055)), (.225, *spot(1.527, a, .34)), (.275, *spot(1.527, b, .34)), (.305, *spot(1.527, b, .055)), (.35, *spot(1.527, b, .055)),
                 (.385, *spot(1.50, b, .45)), (.47, *(free + Vector((.12, -.05, .10)))), (.68, *(free + Vector((.12, -.05, .10)))), (.76, *spot(1.40, math.radians(24), .62)), (.86, *spot(1.42, math.radians(-26), .62)), (1, *free)]
        lean = hold(.05, .105, .37, .46, t) + .5 * hold(.70, .76, .88, .98, t)
        look = (Vector((-.42, 1, -.28)) * (1 - lean) + FRONT * lean).normalized()
        right.reach(Vector(route(stops, t)), look)
        right.bit.rotation_euler.z = math.radians(1080) * (ease(.15, .20, t) + ease(.305, .35, t))
        # the camera drifts a little and comes back
        eye.move(1.6 * wave(t), .7 * wave(t, 1, .2), -.5 * hold(.05, .62, .68, 1.0, t))
    return at


def way_to(way, twist):
    """The turn of a key that points along `way`."""
    from mathutils import Matrix
    return ((-way).to_track_quat("Z", "Y").to_matrix() @ Matrix.Rotation(twist, 3, "Z")).to_euler()


def place(arm):
    """Where the gripper holds something, worked out from its joints."""
    import bpy
    bpy.context.view_layer.update()
    tip = arm.tip.matrix_world
    from mathutils import Matrix
    return tip @ Vector((0, 0, arm.tool)), (tip.to_3x3() @ Matrix.Rotation(math.pi, 3, "X")).to_euler()

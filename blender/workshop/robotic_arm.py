"""A six-axis industrial robot that is moved by its joints and nothing else.

reach() works out the six joint angles for a tool that has to be at a place, pointing a way. It refuses what a real arm of this size
can't do: too far, or past a joint's limit. The links are parented to one another, so whatever the angles are, the arm stays in one piece.
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import materials as M
import shapes as S

LIMITS = ((-185, 185), (-115, 115), (-20, 165), (-200, 200), (-125, 125), (-360, 360))  # degrees, like a machine of this kind
HIGH, OFF, UPPER, FORE, HAND = .92, .0, 1.62, 1.46, .34  # the shoulder's height, and the lengths of the links


class Arm:
    def __init__(self, at=(0, 0, 0), facing=0.0, tool="gripper", parent=None, scale=1.0, accent=None, elbow=1, fold=1):
        self.name, self.elbow, self.fold = tool, elbow, fold  # elbow up or down; which of the wrist's two ways to use
        self.root = S.empty("arm", at, parent)
        self.root.rotation_euler.z, self.root.scale = facing, (scale,) * 3
        self.size, self.lamps = scale, []
        self.angles, self.wide = [0.0] * 6, 1.0
        shell, black, metal = M.cast(), M.anodized(), M.titanium()
        orange = accent or M.signal_orange()
        J = self.joints = []

        def joint(name, at, parent):
            J.append(S.empty(name, at, parent))
            return J[-1]

        def side(thing):  # the turning axes of joints 2, 3 and 5 lie along y
            thing.rotation_euler = (math.pi / 2, 0, 0)
            return thing

        def motor(parent, r, w, at=(0, 0, 0)):
            """A joint seen from its side: a drum with cooling fins, a bolted cover, an orange ring and a small lamp."""
            side(S.rod("drum", r, -w / 2, w / 2, black, parent, at, c=.02, sides=72))
            for s in (-1, 1):
                y = at[1] + s * w / 2
                cover = S.empty("cover", (at[0], y, at[2]), parent)
                cover.rotation_euler = (math.pi / 2 if s < 0 else -math.pi / 2, 0, 0)
                S.turned("cap", [(r * .90, -.004), (r * .90, .022), (r * .84, .034), (r * .34, .034), (r * .30, .026), (r * .001, .026)], M.titanium("turned"), cover, sides=72)
                S.ringed("accent", r * .93, r * .985, -.002, .014, orange, cover, c=.003, sides=72)
                S.screws("cap screws", [(x, y_, .032) for _, x, y_ in S.around(8, r * .68)], r * .062, M.steel(), M.void(), cover)
                light = S.ringed("joint light", r * .20, r * .265, .022, .030, M.lamp("joint light", M.ORANGE, .5), cover, c=.002, sides=48)
                self.lamps.append(light)

        def band(parent, r, z, w=.022):
            S.ringed("band", r, r + .006, z - w / 2, z + w / 2, orange, parent, c=.002, sides=72)

        # the foot, bolted down
        S.box("foot plate", (.96, .96, .06), black, self.root, (0, 0, .03), .012, .10)
        S.screws("foot bolts", [(x, y, .06) for x in (-.38, .38) for y in (-.38, .38)], .040, M.steel(), M.void(), self.root)
        S.turned("pedestal", [(.36, .06), (.36, .10), (.31, .14), (.30, .32), (.33, .35), (.33, .40)], shell, self.root, sides=96)
        S.many("pedestal vents", [S.block((.02, .024, .10), (.303 * math.cos(a), .303 * math.sin(a), .22), a) for a, *_ in S.around(40, 1)], M.void(), self.root)

        # 1: turns the whole arm
        j1 = joint("j1", (0, 0, .40), self.root)
        S.ringed("turntable", .05, .325, .004, .05, metal, j1, c=.01)
        band(j1, .326, .028)
        S.turned("turret", [(.30, .05), (.30, .20), (.27, .26)], shell, j1, sides=96)
        for s in (-1, 1):
            cheek = side(S.plate("fork", S.capsule(.25, .22, HIGH - .40, 20), .07, shell, j1, (0, s * .235, 0), .02))
            cheek.rotation_euler = (math.pi / 2, -math.pi / 2, 0)
        # 2: the shoulder
        j2 = joint("j2", (OFF, 0, HIGH - .40), j1)
        motor(j2, .235, .62)
        link = S.plate("upper arm", S.capsule(.215, .165, UPPER, 28), .20, shell, j2, (0, 0, 0), .035, 4)
        link.rotation_euler = (math.pi / 2, -math.pi / 2, 0)
        for s in (-1, 1):  # a machined pocket with ribs, and a carbon panel in it
            q = S.plate("pocket", S.capsule(.115, .085, UPPER - .56, 20), .012, M.carbon(), j2, (0, s * .1005, .30), .004)
            q.rotation_euler = (math.pi / 2, -math.pi / 2, 0)
            rim = S.annulus("pocket rim", S.capsule(.130, .100, UPPER - .56, 20), S.capsule(.112, .082, UPPER - .56, 20), .016, metal, j2, (0, s * .102, .30), .004)
            rim.rotation_euler = (math.pi / 2, -math.pi / 2, 0)
        # 3: the elbow
        j3 = joint("j3", (0, 0, UPPER), j2)
        motor(j3, .180, .46)
        S.box("gearbox", (.26, .20, .26), shell, j3, (-.02, 0, .13), .03, .05)
        # 4: rolls the forearm. From here +z runs towards the hand
        j4 = joint("j4", (0, 0, .27), j3)
        S.turned("forearm", [(.150, 0), (.150, .05), (.140, .07), (.108, FORE - .52), (.108, FORE - .44)], shell, j4, sides=72)
        band(j4, .151, .025)
        S.ringed("forearm cuff", .10, .118, FORE - .60, FORE - .52, metal, j4)
        S.many("forearm vents", [S.block((.02, .012, .14), (.134 * math.cos(a), .134 * math.sin(a), .22), a) for a in np.linspace(-.6, .6, 7) + math.pi], M.void(), j4)
        for s in (-1, 1):
            cheek = S.plate("wrist fork", S.capsule(.10, .105, .19, 16), .035, shell, j4, (0, s * .105, FORE - .27 - .19), .012)
            cheek.rotation_euler = (math.pi / 2, -math.pi / 2, 0)
        # 5: bends the wrist
        j5 = joint("j5", (0, 0, FORE - .27), j4)
        motor(j5, .098, .27)
        S.rod("wrist neck", .072, .0, HAND - .18, metal, j5, sides=48)
        # 6: turns the tool
        j6 = joint("j6", (0, 0, HAND - .18), j5)
        S.ringed("flange", .02, .098, .0, .036, black, j6, c=.006)
        band(j6, .0985, .018, .014)
        S.ringed("flange face", .02, .082, .036, .052, metal, j6, c=.004)
        S.screws("flange screws", [(x, y, .05) for _, x, y in S.around(6, .064)], .010, M.steel(), M.void(), j6)
        self.tip = S.empty("tip", (0, 0, .052), j6)
        self.tool = 0.0
        getattr(self, tool)()

        # cables: from the turret to the elbow and on to the wrist. They are bent again for every pose
        self.hose = [self._hose(.026), self._hose(.017), self._hose(.013)]
        # a gas spring that carries some of the upper arm's weight
        self.barrel = S.rod("spring barrel", .040, 0, .62, black, self.root, sides=40)
        self.piston = S.rod("spring rod", .020, 0, .72, M.steel(), self.root, sides=32)
        self.ends = [S.rod("spring eye", .052, -.03, .03, metal, self.root, sides=32) for _ in range(2)]
        self.pose([0, -20, 80, 0, 60, 0])

    # ---- tools ------------------------------------------------------------------------------------------

    def gripper(self):
        """Two parallel fingers with rubber pads, on a guide rail."""
        black, metal = M.anodized(), M.titanium()
        S.box("gripper body", (.27, .13, .13), black, self.tip, (0, 0, .065), .014, .02)
        S.box("gripper plate", (.16, .006, .07), metal, self.tip, (0, -.067, .065), .003)
        S.box("gripper lamp", (.05, .006, .010), M.lamp("gripper lamp", M.ORANGE, 1.0), self.tip, (0, -.071, .085), .002)
        S.box("guide", (.30, .06, .028), M.steel(), self.tip, (0, 0, .142), .004)
        self.fingers = []
        for s in (-1, 1):
            finger = S.empty("finger", (0, 0, .15), self.tip)
            S.box("carriage", (.062, .086, .040), metal, finger, (s * .031, 0, .022), .005)
            S.plate("finger", [(0, 0), (s * .058, 0), (s * .058, .07), (s * .034, .17), (s * .030, .235), (0, .235)][::s], .052, metal, finger, (0, 0, .04), .004).rotation_euler = (math.pi / 2, 0, 0)
            S.box("pad", (.010, .046, .075), M.rubber(), finger, (s * -.003, 0, .235), .002)
            self.fingers.append((finger, s))
        self.tool = .15 + .235  # to the middle of the pads

    def driver(self):
        """An electric screwdriver with a torque collar and a lamp."""
        black, metal = M.anodized(), M.titanium("turned")
        S.turned("driver body", [(.070, 0), (.076, .02), (.076, .20), (.060, .25), (.044, .29), (.044, .33)], black, self.tip, sides=64)
        S.ringed("driver collar", .070, .080, .055, .115, metal, self.tip, c=.005, sides=64)
        S.ringed("driver line", .076, .079, .150, .158, M.lamp("driver line", M.ORANGE, 1.0), self.tip, c=.001, sides=64)
        self.bit = S.empty("bit", (0, 0, .33), self.tip)
        S.turned("chuck", [(.034, 0), (.034, .05), (.022, .07)], M.steel(), self.bit, sides=6)
        S.rod("bit", .012, .06, .235, M.steel(), self.bit, sides=6)
        self.tool = .33 + .235

    def scanner(self):
        """An inspection head: a lens, and a thin fan of light."""
        black, metal = M.anodized(), M.titanium()
        S.box("scanner body", (.30, .15, .15), black, self.tip, (0, 0, .085), .016, .03)
        S.box("scanner side", (.20, .006, .08), metal, self.tip, (0, -.077, .085), .003)
        S.rod("lens tube", .058, .15, .205, metal, self.tip, (-.055, 0, 0), sides=48)
        S.ball("scanner lens", .046, M.plain("#10161C", .04, 1.0), self.tip, (-.055, 0, .185))
        S.box("slit", (.10, .020, .012), M.lamp("slit", M.ORANGE, 1.2), self.tip, (.072, 0, .162), .002)
        self.tool = .75  # it works from a distance

    def pen(self):
        """A drafting pen in a sprung holder."""
        S.box("pen block", (.13, .11, .10), M.anodized(), self.tip, (0, 0, .05), .010, .02)
        S.turned("pen", [(.026, .08), (.032, .10), (.032, .30), (.022, .36), (.008, .42), (.004, .46)], M.titanium("turned"), self.tip, sides=48)
        S.ringed("pen line", .032, .035, .24, .255, M.signal_orange(), self.tip, c=.001, sides=48)
        self.tool = .46

    def grip(self, wide):
        """How far each finger is from the middle."""
        for finger, s in self.fingers:
            finger.location.x = s * wide

    # ---- movement -----------------------------------------------------------------------------------------

    def _hose(self, r):
        data = bpy.data.curves.new("hose", "CURVE")
        data.dimensions, data.bevel_depth, data.bevel_resolution, data.resolution_u = "3D", r, 4, 10
        data.materials.append(M.rubber())
        line = data.splines.new("BEZIER")
        line.bezier_points.add(6)
        return S.link(data, "hose", parent=self.root)

    def pose(self, degrees):
        for k, (v, (low, high)) in enumerate(zip(degrees, LIMITS)):
            if not low - 1e-6 <= v <= high + 1e-6:
                raise ValueError(f"joint {k + 1} would have to turn to {v:.0f} degrees, and its limit is {low} to {high}")
        self.angles = list(degrees)
        a = [math.radians(v) for v in degrees]
        j1, j2, j3, j4, j5, j6 = self.joints
        j1.rotation_euler.z, j2.rotation_euler.y, j3.rotation_euler.y = a[0], a[1], a[2]
        j4.rotation_euler.z, j5.rotation_euler.y, j6.rotation_euler.z = a[3], a[4], a[5]
        self._follow(a)

    def _frames(self, a):
        """Where each joint is, in the arm's own space."""
        T = Matrix.Translation
        f1 = T((0, 0, .40)) @ Matrix.Rotation(a[0], 4, "Z")
        f2 = f1 @ T((OFF, 0, HIGH - .40)) @ Matrix.Rotation(a[1], 4, "Y")
        f3 = f2 @ T((0, 0, UPPER)) @ Matrix.Rotation(a[2], 4, "Y")
        f4 = f3 @ T((0, 0, .27)) @ Matrix.Rotation(a[3], 4, "Z")
        f5 = f4 @ T((0, 0, FORE - .27)) @ Matrix.Rotation(a[4], 4, "Y")
        return f1, f2, f3, f4, f5

    def _follow(self, a):
        f1, f2, f3, f4, f5 = self._frames(a)
        for k, hose in enumerate(self.hose):  # clipped to the back of every link, with slack at the joints
            y, out = (k - 1) * .060, .02 * k
            stops = [f1 @ Vector((-.30, y, .10)), f2 @ Vector((-.27 - out, y, .10)), f2 @ Vector((-.22, y, UPPER * .55)), f3 @ Vector((-.27 - out, y, -.06)), f3 @ Vector((-.19, y, .30)), f3 @ Vector((-.150, y, FORE * .62)), f4 @ Vector((-.118, y * .5, FORE - .52))]
            points = hose.data.splines[0].bezier_points
            for i, (p, at) in enumerate(zip(points, stops)):
                way = (stops[min(i + 1, len(stops) - 1)] - stops[max(i - 1, 0)])
                reach_ = min((at - stops[max(i - 1, 0)]).length or 9, (stops[min(i + 1, len(stops) - 1)] - at).length or 9) * .38
                way = way.normalized() * reach_
                p.co, p.handle_left_type, p.handle_right_type = at, "FREE", "FREE"
                p.handle_left, p.handle_right = at - way, at + way
        low, high = f1 @ Vector((.27, 0, .06)), f2 @ Vector((.20, 0, .74))
        way = (high - low).normalized()
        turn = way.to_track_quat("Z", "Y").to_euler()
        self.barrel.location, self.barrel.rotation_euler = low, turn
        self.piston.location, self.piston.rotation_euler = high - way * .72, turn
        for eye, at in zip(self.ends, (low, high)):
            eye.location, eye.rotation_euler = at, (f1.to_3x3() @ Matrix.Rotation(math.pi / 2, 3, "X")).to_euler()

    def solve(self, at, way, up=(0, 0, 1), roll=0.0):
        """The six angles that put the tool's working point at `at`, pointing along `way`. Everything in world space."""
        home = self.root.matrix_basis if not self.root.parent else self.root.parent.matrix_world @ self.root.matrix_basis
        back = home.inverted()
        at, way = back @ Vector(at), (back.to_3x3() @ Vector(way)).normalized()
        up = (back.to_3x3() @ Vector(up)).normalized()
        x = up.cross(way)
        if x.length < 1e-4:
            x = Vector((1, 0, 0)).cross(way)
        x.normalize()
        aim = Matrix((x, way.cross(x), way)).transposed() @ Matrix.Rotation(roll, 3, "Z")
        wrist = at - way * (HAND - .18 + .052 + self.tool)
        yaw = math.atan2(wrist.y, wrist.x)
        flat, high = math.hypot(wrist.x, wrist.y) - OFF, wrist.z - HIGH
        far = math.hypot(flat, high)
        if not abs(UPPER - FORE) + .05 < far < UPPER + FORE - .01:
            raise ValueError(f"{self.name}: {tuple(round(v, 2) for v in at)} is {far:.2f} from the shoulder, and the arm reaches {UPPER + FORE:.2f}")
        bend = math.pi - math.acos((UPPER ** 2 + FORE ** 2 - far ** 2) / (2 * UPPER * FORE))
        lean = math.atan2(flat, high) - self.elbow * math.acos((UPPER ** 2 + far ** 2 - FORE ** 2) / (2 * UPPER * far))
        bend *= self.elbow
        forearm = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(lean + bend, 3, "Y")
        w = forearm.transposed() @ aim  # what is left for the wrist: turn about z, then y, then z
        five = math.acos(max(min(w[2][2], 1), -1)) * self.fold
        if abs(math.sin(five)) < 1e-4:
            four, six = 0.0, math.atan2(w[1][0], w[0][0])
        else:
            s = 1 if five > 0 else -1
            four, six = math.atan2(s * w[1][2], s * w[0][2]), math.atan2(s * w[2][1], -s * w[2][0])
        near = lambda v, last: v + 360 * round((last - v) / 360)  # keep turning the short way
        out = [math.degrees(v) for v in (yaw, lean, bend, four, five, six)]
        return [near(out[0], 0), out[1], out[2], near(out[3], self.angles[3]), out[4], near(out[5], self.angles[5])]

    def reach(self, at, way, up=(0, 0, 1), roll=0.0):
        self.pose(self.solve(at, way, up, roll))
        return self

    def lights(self, strength):
        for lamp in self.lamps:
            M.glow(lamp, strength)

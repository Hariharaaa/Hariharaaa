"""Cameras with a real lens: focal length, focus and a little depth of field."""
import math

import bpy
from mathutils import Vector

from lighting import aim


class Camera:
    def __init__(self, yaw, pitch, far, look, lens=60, shift=(0, 0), stop=None, focus=None):
        """yaw 0 looks at the front, positive steps to the right of it. stop: the aperture, and `focus` is what stays sharp."""
        data = bpy.data.cameras.new("camera")
        data.lens, data.shift_x, data.shift_y, data.clip_end = lens, *shift, 500
        self.eye = bpy.data.objects.new("camera", data)
        bpy.context.scene.collection.objects.link(self.eye)
        bpy.context.scene.camera = self.eye
        self.rest, self.focus = (yaw, pitch, far, Vector(look)), Vector(focus or look)
        if stop:
            data.dof.use_dof, data.dof.aperture_fstop = True, stop
        self.move()

    def move(self, yaw=0, pitch=0, far=0, look=(0, 0, 0)):
        """A small step from where it stands."""
        y, p, f, at = self.rest
        y, p, f, at = math.radians(y + yaw), math.radians(p + pitch), f + far, at + Vector(look)
        aim(self.eye, at + f * Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))), at)
        self.eye.data.dof.focus_distance = (self.focus - self.eye.location).length

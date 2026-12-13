import bpy

from ...catalog.rotor_text import RotorText
from .settings import RotorSettings
from .target import RotorTarget


class WGRD_OT_set_rotor_axis(bpy.types.Operator):
    bl_idname = "wgrd.set_rotor_axis"
    bl_label = RotorText.AXIS
    bl_description = RotorText.AXIS_DESCRIPTION
    bl_options = {"REGISTER", "UNDO"}

    axis: bpy.props.EnumProperty(items=(("X", "X", ""), ("Y", "Y", ""), ("Z", "Z", "")))

    @classmethod
    def poll(cls, context):
        return RotorTarget.Active(context) is not None

    def execute(self, context):
        target = RotorTarget.Active(context)
        if target is None:
            return {"CANCELLED"}
        RotorSettings(target).SetAxis(self.axis)
        return {"FINISHED"}

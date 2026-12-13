import bpy

from ...catalog.rotor_text import RotorText
from .settings import RotorSettings
from .target import RotorTarget


class WGRD_OT_clear_rotor(bpy.types.Operator):
    bl_idname = "wgrd.clear_rotor"
    bl_label = RotorText.CLEAR
    bl_description = RotorText.CLEAR_DESCRIPTION
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        target = RotorTarget.Active(context)
        return target is not None and RotorSettings(target).Stated()

    def execute(self, context):
        target = RotorTarget.Active(context)
        if target is None:
            return {"CANCELLED"}
        RotorSettings(target).Clear()
        return {"FINISHED"}

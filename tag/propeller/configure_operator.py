import bpy

from ...catalog.rotor_text import RotorText
from .settings import RotorSettings
from .target import RotorTarget


class WGRD_OT_configure_rotor(bpy.types.Operator):
    bl_idname = "wgrd.configure_rotor"
    bl_label = RotorText.CONFIGURE
    bl_description = RotorText.CONFIGURE_DESCRIPTION
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return RotorTarget.Active(context) is not None

    def execute(self, context):
        target = RotorTarget.Active(context)
        if target is None:
            return {"CANCELLED"}
        RotorSettings(target).Seed()
        return {"FINISHED"}

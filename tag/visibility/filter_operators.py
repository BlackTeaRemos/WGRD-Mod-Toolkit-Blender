import bpy

from .custom_lod_filter import FILTER_SETTINGS_ATTRIBUTE


class WGRD_OT_show_every_tag(bpy.types.Operator):
    bl_idname = "wgrd.show_every_tag"
    bl_label = "Show Every Tag"
    bl_description = "Reset all tag filters"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context) -> bool:
        return getattr(context.scene, FILTER_SETTINGS_ATTRIBUTE, None) is not None

    def execute(self, context):
        settings = getattr(context.scene, FILTER_SETTINGS_ATTRIBUTE)
        settings.ShowEveryValue()
        return {"FINISHED"}

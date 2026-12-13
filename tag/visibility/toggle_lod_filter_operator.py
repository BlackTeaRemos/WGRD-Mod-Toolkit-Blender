import bpy

from ...catalog.ui_text import UiText
from ..tag_family import FAMILY_LOD
from .custom_lod_filter import FILTER_SETTINGS_ATTRIBUTE


class WGRD_OT_toggle_lod_filter(bpy.types.Operator):
    bl_idname = "wgrd.toggle_lod_filter"
    bl_label = "Toggle Detail Level Visibility"
    bl_description = "Show or hide this detail level"
    bl_options = {"REGISTER", "UNDO"}

    value: bpy.props.StringProperty(default="")

    @classmethod
    def poll(cls, context) -> bool:
        return getattr(context.scene, FILTER_SETTINGS_ATTRIBUTE, None) is not None

    def execute(self, context):
        settings = getattr(context.scene, FILTER_SETTINGS_ATTRIBUTE)
        settings.RefreshCustomLods(context.scene)
        held = settings.FindCustomLod(self.value)
        if held is None:
            self.report({"ERROR"}, UiText.TAG_UNKNOWN_LOD)
            return {"CANCELLED"}
        settings.family = FAMILY_LOD
        held.shown = not held.shown
        return {"FINISHED"}

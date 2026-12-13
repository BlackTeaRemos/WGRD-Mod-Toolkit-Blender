import bpy

from ..tag_family import FAMILY_LOD
from .filter_actions import FilterActions
from .custom_lod_filter import FILTER_SETTINGS_ATTRIBUTE


class WGRD_OT_isolate_tag(bpy.types.Operator):
    bl_idname = "wgrd.isolate_tag"
    bl_label = "Show Only This"
    bl_description = "Hide other values of this tag"
    bl_options = {"REGISTER", "UNDO"}

    family: bpy.props.StringProperty(default=FAMILY_LOD)
    value: bpy.props.StringProperty(default="0")

    @classmethod
    def poll(cls, context) -> bool:
        return getattr(context.scene, FILTER_SETTINGS_ATTRIBUTE,
                       None) is not None

    def execute(self, context):
        settings = getattr(context.scene, FILTER_SETTINGS_ATTRIBUTE)
        if not FilterActions.ShowOnly(settings, self.family, self.value):
            self.report({"ERROR"}, f"Unknown {self.family} value '{self.value}'")
            return {"CANCELLED"}
        return {"FINISHED"}

import bpy

from .tag_state import TagState
from .TagTargets import TagTargets


class WGRD_OT_clear_tags(bpy.types.Operator):
    bl_idname = "wgrd.clear_tags"
    bl_label = "Clear Tags"
    bl_description = "Remove all tags from the selection"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context) -> bool:
        return bool(TagTargets.Selected(context))

    def execute(self, context):
        for target in TagTargets.Selected(context):
            TagState(target).Clear()
        return {"FINISHED"}

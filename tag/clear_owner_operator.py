import bpy

from .tag_state import TagState
from .TagTargets import TagTargets


class WGRD_OT_clear_owner(bpy.types.Operator):
    bl_idname = "wgrd.clear_owner"
    bl_label = "Release"
    bl_description = "Remove ownership"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context) -> bool:
        return bool(TagTargets.Selected(context))

    def execute(self, context):
        for target in TagTargets.Selected(context):
            state = TagState(target)
            if state.Owner():
                state.RemoveOwner()
        return {"FINISHED"}

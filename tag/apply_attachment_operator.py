import bpy

from .TagTargets import TagTargets
from .tag_state import TagState


class WGRD_OT_apply_attachment(bpy.types.Operator):
    bl_idname = "wgrd.apply_attachment"
    bl_label = "Tag Attachment Position"
    bl_description = "Use the exact name of the selected Empty or bone"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return bool(TagTargets.Selected(context))

    def execute(self, context):
        targets = TagTargets.Selected(context)
        if any(getattr(target, "type", "") in {"MESH", "ARMATURE"} for target in targets):
            self.report({"ERROR"}, "Select Empty objects or pose bones for attachment positions")
            return {"CANCELLED"}
        for target in targets:
            TagState(target).ApplyAttachment()
        return {"FINISHED"}

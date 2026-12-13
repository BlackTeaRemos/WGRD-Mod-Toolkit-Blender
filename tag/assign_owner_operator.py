import bpy

from .tag_state import TagState
from .TagTargets import TagTargets
from .owner_index import OwnerIndex


class WGRD_OT_assign_owner(bpy.types.Operator):
    bl_idname = "wgrd.assign_owner"
    bl_label = "Belongs To Active"
    bl_description = "Assign the active object or bone as owner"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context) -> bool:
        return TagTargets.Active(context) is not None and len(TagTargets.Selected(context)) > 1

    def execute(self, context):
        owner = TagTargets.Active(context)
        members = [target for target in TagTargets.Selected(context)
                   if target.as_pointer() != owner.as_pointer()]
        try:
            owners = OwnerIndex.ForScene(context.scene)
            ancestors = {target.as_pointer() for target in owners.Owners(owner)}
        except ValueError as error:
            self.report({"ERROR"}, str(error))
            return {"CANCELLED"}
        if any(member.as_pointer() in ancestors for member in members):
            self.report({"ERROR"}, "Ownership cannot form a cycle")
            return {"CANCELLED"}
        for member in members:
            TagState(member).ApplyOwner(owner.name)
        return {"FINISHED"}

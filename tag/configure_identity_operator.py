import bpy

from .TagTargets import TagTargets
from .tag_state import TagState


class WGRD_OT_configure_identity(bpy.types.Operator):
    bl_idname = "wgrd.configure_identity"
    bl_label = "Set Source and Submesh"
    bl_description = "Set mesh identity across detail levels"
    bl_options = {"REGISTER", "UNDO"}

    clear: bpy.props.BoolProperty(default=False, options={"HIDDEN"})

    @classmethod
    def poll(cls, context):
        return bool(TagTargets.SelectedMeshes(context))

    def execute(self, context):
        for target in TagTargets.SelectedMeshes(context):
            state = TagState(target)
            if self.clear:
                state.RemoveIdentity()
            else:
                state.SeedIdentity()
        return {"FINISHED"}

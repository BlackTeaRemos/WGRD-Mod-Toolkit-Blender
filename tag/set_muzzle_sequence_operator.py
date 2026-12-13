import bpy

from .TagTargets import TagTargets
from .owner_index import OwnerIndex
from .tag_state import TagState


class WGRD_OT_set_muzzle_sequence(bpy.types.Operator):
    bl_idname = "wgrd.set_muzzle_sequence"
    bl_label = "Muzzle Sequence"
    bl_description = "Set the sequence. Zero uses automatic numbering"
    bl_options = {"REGISTER", "UNDO"}

    sequence: bpy.props.IntProperty(name="Sequence", default=0, min=0, max=64)

    @classmethod
    def poll(cls, context):
        return any(TagState(target).Role() == "muzzle"
                   for target in TagTargets.Selected(context))

    def invoke(self, context, event):
        active = TagTargets.Active(context)
        if active is not None:
            self.sequence = TagState(active).MuzzleSequence()
        return context.window_manager.invoke_props_dialog(self)

    def execute(self, context):
        targets = [target for target in TagTargets.Selected(context)
                   if TagState(target).Role() == "muzzle"]
        try:
            for target in targets:
                TagState(target).ValidateMuzzleSequence(self.sequence)
            if self.sequence:
                owners = OwnerIndex.ForScene(context.scene)
                for target in targets:
                    owner = owners.OrdinalRoot(target)
                    if owner is not None and TagState(owner).Role() == "weapon":
                        raise ValueError("Carried weapons use their weapon number, without a muzzle sequence")
            for target in targets:
                TagState(target).ApplyMuzzleSequence(self.sequence)
        except ValueError as error:
            self.report({"ERROR"}, str(error))
            return {"CANCELLED"}
        return {"FINISHED"}

import bpy

from .position_rule import MAX_TRACK_SECTION
from ..tag_state import TagState
from ..TagTargets import TagTargets
from ..tag_catalog import TagCatalog


class WGRD_OT_set_ordinal(bpy.types.Operator):
    bl_idname = "wgrd.set_ordinal"
    bl_label = "Set Number"
    bl_description = "Set the number"
    bl_options = {"REGISTER", "UNDO"}

    ordinal: bpy.props.IntProperty(name="Number", default=1, min=0, max=MAX_TRACK_SECTION,
                                   description="Zero uses automatic numbering or inheritance")

    @classmethod
    def poll(cls, context) -> bool:
        return bool(TagTargets.Selected(context))

    def invoke(self, context, event):
        active = TagTargets.Active(context)
        if active is not None:
            self.ordinal = TagState(active).Ordinal()
        return context.window_manager.invoke_props_dialog(self)

    def execute(self, context):
        states = []
        for target in TagTargets.Selected(context):
            state = TagState(target)
            rule = TagCatalog.PositionFor(state.Role())
            if not rule.TakesOrdinal():
                continue
            if self.ordinal > rule.maximum:
                self.report({"ERROR"}, "Only Track Section can use number 256")
                return {"CANCELLED"}
            if rule.requiresNumber and not self.ordinal:
                self.report({"ERROR"}, "Spawn points require a number")
                return {"CANCELLED"}
            states.append(state)
        for state in states:
            state.ApplyOrdinal(self.ordinal)
        return {"FINISHED"}

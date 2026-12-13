import bpy

from ...catalog.ui_text import UiText
from .position_rule import SIDE_LEFT, SIDE_RIGHT
from ..tag_state import TagState
from ..TagTargets import TagTargets
from ..tag_catalog import TagCatalog

SIDE_CENTRE = ""
SIDE_CENTRE_CHOICE = "centre"


class WGRD_OT_set_side(bpy.types.Operator):
    bl_idname = "wgrd.set_side"
    bl_label = "Set Side"
    bl_description = "Assign the vehicle side"
    bl_options = {"REGISTER", "UNDO"}

    side: bpy.props.EnumProperty(
        items=(
            (SIDE_LEFT, UiText.TAG_SIDE_LEFT, ""),
            (SIDE_RIGHT, UiText.TAG_SIDE_RIGHT, ""),
            (SIDE_CENTRE_CHOICE, UiText.TAG_SIDE_CENTRE, ""),
        ),
        default=SIDE_LEFT,
    )

    @classmethod
    def poll(cls, context) -> bool:
        return bool(TagTargets.Selected(context))

    def execute(self, context):
        chosen = SIDE_CENTRE if self.side == SIDE_CENTRE_CHOICE else self.side
        for target in TagTargets.Selected(context):
            state = TagState(target)
            rule = TagCatalog.PositionFor(state.Role())
            if rule.TakesSide() and (chosen or rule.AllowsCentre()):
                state.ApplySide(chosen)
        return {"FINISHED"}

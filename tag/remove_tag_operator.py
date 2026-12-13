import bpy

from ..catalog.ui_text import UiText
from .tag_family import FAMILY_LOD, FAMILY_ROLE, FAMILY_SURFACE
from .tag_state import TagState
from .TagTargets import TagTargets


class WGRD_OT_remove_tag(bpy.types.Operator):
    bl_idname = "wgrd.remove_tag"
    bl_label = UiText.TAG_REMOVE
    bl_description = "Remove this tag from the selection"
    bl_options = {"REGISTER", "UNDO"}

    family: bpy.props.EnumProperty(
        items=(
            (FAMILY_ROLE, UiText.TAG_GROUP_PARTS, ""),
            (FAMILY_LOD, UiText.TAG_GROUP_LOD, ""),
            (FAMILY_SURFACE, UiText.TAG_GROUP_SURFACES, ""),
        ),
        default=FAMILY_ROLE,
    )

    @classmethod
    def poll(cls, context) -> bool:
        return bool(TagTargets.Selected(context))

    def execute(self, context):
        for target in TagTargets.Selected(context):
            TagState(target).RemoveFamily(self.family)
        return {"FINISHED"}

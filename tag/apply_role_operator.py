import bpy

from ..catalog.ui_text import UiText
from .position.position_census import PositionCensus
from .position.position_slot import PositionSlot
from .owner_index import OwnerIndex
from .tag_catalog import TagCatalog
from .tag_state import TagState
from .TagTargets import TagTargets


class WGRD_OT_apply_role(bpy.types.Operator):
    bl_idname = "wgrd.apply_role"
    bl_label = "Apply Role"
    bl_description = "Assign the selected role"
    bl_options = {"REGISTER", "UNDO"}

    role: bpy.props.StringProperty(default="hull")
    autoNumber: bpy.props.BoolProperty(default=True)

    @classmethod
    def poll(cls, context) -> bool:
        return bool(TagTargets.Selected(context))

    def execute(self, context):
        role = TagCatalog.Find(self.role)
        if role is None:
            self.report({"ERROR"}, UiText.TAG_UNKNOWN_ROLE)
            return {"CANCELLED"}
        try:
            chosen = TagTargets.Selected(context)
            positioned = [(target, TagTargets.Position(target, context.scene)) for target in chosen]
            positioned.sort(key=lambda entry: (entry[1].x, entry[0].name))
            census = PositionCensus(context.scene, excluded=chosen)
            needsOwner = TagCatalog.NeedsOrdinalOwner(role.identifier)
            owners = OwnerIndex.ForScene(context.scene) if needsOwner else None
            assignments = []
            for target, position in positioned:
                state = TagState(target)
                side = role.position.SideAt(position)
                ordinal = 0
                owner = owners.Owner(target) if owners is not None else None
                if owners is not None and role.identifier in {"gun_mount", "barrel"}:
                    root = owners.OrdinalRoot(target)
                    if root is not None and TagState(root).Role() == "weapon":
                        owner = None
                if role.position.TakesOrdinal() and self.autoNumber and owner is None:
                    tier = state.Lod()
                    ordinal = census.NextFree(role.identifier, side, tier)
                    census.Claim(PositionSlot(role.identifier, side, ordinal, tier), target.name)
                assignments.append((target, ordinal, side))
        except ValueError as error:
            self.report({"ERROR"}, str(error))
            return {"CANCELLED"}
        for target, ordinal, side in assignments:
            TagState(target).ApplyRole(role.identifier, ordinal, side)
        return {"FINISHED"}

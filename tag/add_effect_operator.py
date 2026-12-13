import bpy

from ..catalog.ui_text import UiText
from .position.position_census import PositionCensus
from .tag_catalog import TagCatalog
from .marker_placement import MarkerPlacement
from .TagTargets import TagTargets

GROUP_COLLECTION = "Effect Positions"
GROUP_PREFIX = "wgrd_"
MARKER_DISPLAY = "PLAIN_AXES"


class WGRD_OT_add_effect_position(bpy.types.Operator):
    bl_idname = "wgrd.add_effect_position"
    bl_label = "Add Effect Position"
    bl_description = "Create a marker at the 3D cursor"
    bl_options = {"REGISTER", "UNDO"}

    role: bpy.props.StringProperty(default="fx")

    @classmethod
    def poll(cls, context):
        return context.mode == "OBJECT"

    def execute(self, context):
        role = TagCatalog.Find(self.role)
        if role is None or not role.CanCreateMarker():
            self.report({"ERROR"}, UiText.TAG_UNKNOWN_ROLE)
            return {"CANCELLED"}
        owner = TagTargets.Active(context)
        activeBone = getattr(context, "active_bone", None)
        if owner is not None and owner.type == "ARMATURE" and activeBone is None:
            activeBone = owner.data.bones.active
        try:
            placement = MarkerPlacement(context, owner, activeBone)
            side = role.position.SideAt(placement.transform.translation)
            ordinal = 0
            inherits = TagCatalog.NeedsOrdinalOwner(role.identifier) and owner is not None
            if role.position.TakesOrdinal() and not inherits:
                ordinal = PositionCensus(context.scene).NextFree(role.identifier, side)
            name = self.__MarkerName(role, ordinal, side)
            parent = self.__CollectionUnder(context.scene.collection, GROUP_COLLECTION)
            group = self.__CollectionUnder(parent, GROUP_PREFIX + role.identifier)
            with placement.Create(name, group, MARKER_DISPLAY) as state:
                state.ApplyRole(role.identifier, ordinal, side)
        except (ValueError, RuntimeError) as error:
            self.report({"ERROR"}, str(error))
            return {"CANCELLED"}
        return {"FINISHED"}

    def __MarkerName(self, role, ordinal: int, side: str) -> str:
        spoken = [role.identifier]
        if side:
            spoken.append(side)
        if ordinal > 0:
            spoken.append(str(ordinal))
        return "_".join(spoken)

    def __CollectionUnder(self, holder, name: str):
        """Respect the selected collection hierarchy."""
        existing = holder.children.get(name)
        if existing is not None:
            return existing
        made = bpy.data.collections.new(name)
        holder.children.link(made)
        return made

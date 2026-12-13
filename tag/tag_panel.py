import bpy

from ..catalog.ui_text import UiText
from .export_tag_operator import WGRD_OT_export_tagged_model
from .tag_catalog import EFFECTS, LOD_TIERS, PARTS, SURFACES
from .add_effect_operator import WGRD_OT_add_effect_position
from .attachment.position_operator import WGRD_OT_add_attachment_position
from .tag_family import FAMILY_LOD, FAMILY_ROLE, FAMILY_SURFACE
from .apply_lod_operator import WGRD_OT_apply_lod
from .apply_role_operator import WGRD_OT_apply_role
from .apply_surface_operator import WGRD_OT_apply_surface
from .clear_tags_operator import WGRD_OT_clear_tags
from .remove_tag_operator import WGRD_OT_remove_tag
from .position.position_section import PositionSection
from .propeller.section import RotorSection
from .tag_state import KEY_SOURCE, KEY_SUB, TagState
from .TagTargets import TagTargets
from .configure_identity_operator import WGRD_OT_configure_identity
from .apply_attachment_operator import WGRD_OT_apply_attachment
from .spawn.section import SpawnSection
from .view.tag_view_overlay import SETTINGS_ATTRIBUTE
from .visibility.filter_section import FilterSection
from .ownership_section import OwnershipSection

ROLE_COLUMNS = 2


class WGRD_PT_tags(bpy.types.Panel):
    bl_label = "Tags"
    bl_idname = "WGRD_PT_tags"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "WGRD"

    def draw(self, context) -> None:
        layout = self.layout
        active = TagTargets.Active(context)
        state = TagState(active) if active is not None else None
        self.__DrawActive(layout, context, state)
        RotorSection.Draw(layout, context)
        self.__DrawLodSection(layout)
        self.__DrawIdentitySection(layout, active)
        self.__DrawRoleSection(layout)
        self.__DrawSurfaceSection(layout, state)
        OwnershipSection.Draw(layout, context, state)
        self.__DrawViewSection(layout, context)
        FilterSection.Draw(layout, context)
        layout.operator(WGRD_OT_clear_tags.bl_idname, icon="X")
        layout.operator(WGRD_OT_export_tagged_model.bl_idname,
                        icon="EXPORT")

    def __DrawActive(self, layout, context, state) -> None:
        box = layout.box()
        if state is None:
            box.label(text="Select an object or bone", icon="INFO")
            return
        active = state.object
        icon = "OBJECT_DATA" if hasattr(active, "type") else "BONE_DATA"
        box.label(text=active.name, icon=icon)
        description = state.Describe()
        if description:
            box.label(text=description, icon="DOT")
        elif not state.CarriesAnything():
            box.label(text="Untagged", icon="DOT")
        PositionSection.Draw(box, context, state)
        SpawnSection.Draw(box, state)
        tier = state.Lod()
        surface = state.Surface()
        if tier >= 0:
            box.label(text=UiText.TAG_LOD_BUTTON.format(tier=tier), icon="MOD_DECIM")
        if surface:
            box.label(text=SURFACES.get(surface, surface), icon="SHADING_RENDERED")

    def __DrawLodSection(self, layout) -> None:
        header, body = layout.panel("wgrd_tag_lod", default_closed=False)
        header.label(text=UiText.TAG_GROUP_LOD)
        if body is None:
            return
        row = body.row(align=True)
        for tier in LOD_TIERS:
            entry = row.operator(WGRD_OT_apply_lod.bl_idname,
                                 text=UiText.TAG_LOD_BUTTON.format(tier=tier))
            entry.tier = tier
        custom = body.row(align=True)
        custom.operator_context = "INVOKE_DEFAULT"
        custom.operator(WGRD_OT_apply_lod.bl_idname, text="Detail Level…")
        self.__DrawRemove(body, FAMILY_LOD)

    def __DrawRoleSection(self, layout) -> None:
        header, body = layout.panel("wgrd_tag_roles", default_closed=False)
        header.label(text=UiText.TAG_GROUP_PARTS)
        if body is None:
            return
        self.__DrawRoles(body, PARTS)
        attachment = body.row(align=True)
        attachment.operator(WGRD_OT_apply_attachment.bl_idname, text="Attachment Position")
        attachment.operator(WGRD_OT_add_attachment_position.bl_idname, text="", icon="ADD")
        body.label(text="Effect Positions", icon="PARTICLES")
        self.__DrawRoles(body, EFFECTS)
        self.__DrawRemove(body, FAMILY_ROLE)

    def __DrawRoles(self, body, roles) -> None:
        grid = body.grid_flow(row_major=True, columns=ROLE_COLUMNS,
                              even_columns=True, align=True)
        for role in roles:
            row = grid.row(align=True)
            entry = row.operator(WGRD_OT_apply_role.bl_idname, text=role.label)
            entry.role = role.identifier
            if role.CanCreateMarker():
                marker = row.operator(WGRD_OT_add_effect_position.bl_idname, text="", icon="ADD")
                marker.role = role.identifier

    def __DrawIdentitySection(self, layout, active) -> None:
        if active is None or getattr(active, "type", "") != "MESH":
            return
        header, body = layout.panel("wgrd_mesh_identity", default_closed=True)
        header.label(text="Mesh Identity")
        if body is None:
            return
        if KEY_SOURCE not in active or KEY_SUB not in active:
            body.operator(WGRD_OT_configure_identity.bl_idname)
        if KEY_SOURCE in active:
            body.prop(active, f'["{KEY_SOURCE}"]', text="Source Group")
        if KEY_SUB in active:
            body.prop(active, f'["{KEY_SUB}"]', text="Submesh")
        if KEY_SOURCE in active or KEY_SUB in active:
            remove = body.operator(WGRD_OT_configure_identity.bl_idname,
                                   text="Use Name Identity", icon="X")
            remove.clear = True

    def __DrawSurfaceSection(self, layout, state) -> None:
        header, body = layout.panel("wgrd_tag_surfaces", default_closed=True)
        header.label(text=UiText.TAG_GROUP_SURFACES)
        if body is None:
            return
        column = body.column(align=True)
        for value, label in SURFACES.items():
            entry = column.operator(WGRD_OT_apply_surface.bl_idname,
                                    text=label)
            entry.surface = value
        self.__DrawSurfaceProperties(body, state)
        self.__DrawRemove(body, FAMILY_SURFACE)

    def __DrawSurfaceProperties(self, body, state) -> None:
        if state is None:
            return
        carried = state.CarriedMaterialKeys()
        if not carried:
            return
        box = body.box()
        box.label(text="Material Properties", icon="MATERIAL")
        for surfaceProperty in carried:
            box.prop(state.object, f'["{surfaceProperty.key}"]',
                     text=surfaceProperty.label)

    def __DrawRemove(self, body, family: str) -> None:
        entry = body.operator(WGRD_OT_remove_tag.bl_idname,
                              text=UiText.TAG_REMOVE, icon="X")
        entry.family = family

    def __DrawViewSection(self, layout, context) -> None:
        header, body = layout.panel("wgrd_tag_view", default_closed=False)
        header.label(text="Highlight")
        if body is None:
            return
        settings = getattr(context.scene, SETTINGS_ATTRIBUTE, None)
        if settings is None:
            return
        body.row(align=True).prop(settings, "mode", expand=True)

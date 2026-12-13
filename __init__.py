import bpy

from .tag.surface_recovery import SurfaceRecovery

from .tag.add_effect_operator import WGRD_OT_add_effect_position
from .tag.spawn.category_operator import WGRD_OT_toggle_spawn_category
from .tag.attachment.position_operator import WGRD_OT_add_attachment_position
from .tag.export_tag_operator import WGRD_OT_export_tagged_model
from .tag.assign_owner_operator import WGRD_OT_assign_owner
from .tag.clear_owner_operator import WGRD_OT_clear_owner
from .tag.position.set_ordinal_operator import WGRD_OT_set_ordinal
from .tag.position.set_side_operator import WGRD_OT_set_side
from .tag.apply_lod_operator import WGRD_OT_apply_lod
from .tag.apply_role_operator import WGRD_OT_apply_role
from .tag.apply_surface_operator import WGRD_OT_apply_surface
from .tag.clear_tags_operator import WGRD_OT_clear_tags
from .tag.remove_tag_operator import WGRD_OT_remove_tag
from .tag.tag_panel import WGRD_PT_tags
from .tag.configure_identity_operator import WGRD_OT_configure_identity
from .tag.set_muzzle_sequence_operator import WGRD_OT_set_muzzle_sequence
from .tag.apply_attachment_operator import WGRD_OT_apply_attachment
from .tag.propeller.configure_operator import WGRD_OT_configure_rotor
from .tag.propeller.axis_operator import WGRD_OT_set_rotor_axis
from .tag.propeller.clear_operator import WGRD_OT_clear_rotor
from .tag.propeller.choices.bone_operator import WGRD_OT_choose_rotor_blades
from .tag.propeller.choices.blur_operator import WGRD_OT_choose_rotor_blur
from .tag.propeller.choices.blur_menu import WGRD_MT_rotor_blur
from .tag.view.tag_view_batch_cache import TagViewBatchCache
from .tag.view.tag_view_overlay import (SETTINGS_ATTRIBUTE, TagViewOverlay)
from .tag.view.tag_view_settings import WGRD_TagViewSettings
from .tag.visibility.button_context_menu import ButtonContextMenu
from .tag.visibility.context_menu_hook import ContextMenuHook
from .tag.visibility.filter_operators import WGRD_OT_show_every_tag
from .tag.visibility.custom_lod_filter import FILTER_SETTINGS_ATTRIBUTE, WGRD_CustomLodFilter
from .tag.visibility.tag_filter_settings import WGRD_TagFilterSettings
from .tag.visibility.visibility_menu import WGRD_MT_tag_visibility
from .tag.visibility.hide_tag_operator import WGRD_OT_hide_tag
from .tag.visibility.isolate_tag_operator import WGRD_OT_isolate_tag
from .tag.visibility.toggle_lod_filter_operator import WGRD_OT_toggle_lod_filter

REGISTERED_CLASSES = (
    WGRD_TagViewSettings,
    WGRD_CustomLodFilter,
    WGRD_TagFilterSettings,
    WGRD_OT_apply_role,
    WGRD_OT_apply_lod,
    WGRD_OT_apply_surface,
    WGRD_OT_set_ordinal,
    WGRD_OT_set_side,
    WGRD_OT_configure_identity,
    WGRD_OT_set_muzzle_sequence,
    WGRD_OT_apply_attachment,
    WGRD_OT_configure_rotor,
    WGRD_OT_set_rotor_axis,
    WGRD_OT_clear_rotor,
    WGRD_OT_choose_rotor_blades,
    WGRD_OT_choose_rotor_blur,
    WGRD_OT_add_effect_position,
    WGRD_OT_toggle_spawn_category,
    WGRD_OT_add_attachment_position,
    WGRD_OT_assign_owner,
    WGRD_OT_clear_owner,
    WGRD_OT_remove_tag,
    WGRD_OT_clear_tags,
    WGRD_OT_isolate_tag,
    WGRD_OT_hide_tag,
    WGRD_OT_toggle_lod_filter,
    WGRD_OT_show_every_tag,
    WGRD_OT_export_tagged_model,
    WGRD_MT_tag_visibility,
    WGRD_MT_rotor_blur,
    WGRD_PT_tags,
)


def register() -> None:
    for registered in REGISTERED_CLASSES:
        bpy.utils.register_class(registered)
    setattr(bpy.types.Scene, SETTINGS_ATTRIBUTE,
            bpy.props.PointerProperty(type=WGRD_TagViewSettings))
    setattr(bpy.types.Scene, FILTER_SETTINGS_ATTRIBUTE,
            bpy.props.PointerProperty(type=WGRD_TagFilterSettings))
    SurfaceRecovery.Enable()
    TagViewBatchCache.Enable()
    TagViewOverlay.Enable()
    ContextMenuHook.Enable()
    ButtonContextMenu.Enable()


def unregister() -> None:
    ButtonContextMenu.Disable()
    ContextMenuHook.Disable()
    TagViewOverlay.Disable()
    TagViewBatchCache.Disable()
    SurfaceRecovery.Disable()
    if hasattr(bpy.types.Scene, FILTER_SETTINGS_ATTRIBUTE):
        delattr(bpy.types.Scene, FILTER_SETTINGS_ATTRIBUTE)
    if hasattr(bpy.types.Scene, SETTINGS_ATTRIBUTE):
        delattr(bpy.types.Scene, SETTINGS_ATTRIBUTE)
    for registered in reversed(REGISTERED_CLASSES):
        bpy.utils.unregister_class(registered)

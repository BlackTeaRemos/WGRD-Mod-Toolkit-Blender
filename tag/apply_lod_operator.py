import bpy

from ..catalog.ui_text import UiText
from .tag_family import FAMILY_LOD
from .tag_state import TagState
from .TagTargets import TagTargets
from .visibility.custom_lod_filter import FILTER_SETTINGS_ATTRIBUTE
from .visibility.tag_filter import TagFilter


class WGRD_OT_apply_lod(bpy.types.Operator):
    bl_idname = "wgrd.apply_lod"
    bl_label = "Set Detail Level"
    bl_description = "Assign the detail level to selected meshes"
    bl_options = {"REGISTER", "UNDO"}

    tier: bpy.props.IntProperty(name="Detail Level", default=0, min=0, max=2147483647)

    @classmethod
    def poll(cls, context) -> bool:
        return bool(TagTargets.SelectedMeshes(context))

    def invoke(self, context, event):
        active = TagTargets.Active(context)
        if active is not None:
            self.tier = max(0, TagState(active).Lod())
        return context.window_manager.invoke_props_dialog(self)

    def execute(self, context):
        if not 0 <= self.tier <= 2147483647:
            self.report({"ERROR"}, UiText.TAG_UNKNOWN_LOD)
            return {"CANCELLED"}
        for mesh in TagTargets.SelectedMeshes(context):
            TagState(mesh).ApplyLod(self.tier)
        settings = getattr(context.scene, FILTER_SETTINGS_ATTRIBUTE, None)
        if settings is not None and settings.FilteredFamily() == FAMILY_LOD:
            settings.RefreshCustomLods(context.scene)
            TagFilter.Apply(context, settings)
        return {"FINISHED"}

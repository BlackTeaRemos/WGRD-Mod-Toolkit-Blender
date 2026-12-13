import bpy

from .surface_material_split import SurfaceMaterialSplit
from .tag_catalog import SURFACES
from .tag_state import TagState
from .TagTargets import TagTargets


class WGRD_OT_apply_surface(bpy.types.Operator):
    bl_idname = "wgrd.apply_surface"
    bl_label = "Mark Surface"
    bl_description = "Set surface shading on selected meshes"
    bl_options = {"REGISTER", "UNDO"}

    surface: bpy.props.StringProperty(default="glass")

    @classmethod
    def poll(cls, context) -> bool:
        return bool(TagTargets.SelectedMeshes(context))

    def execute(self, context):
        if self.surface not in SURFACES:
            self.report({"ERROR"}, "Unknown surface")
            return {"CANCELLED"}
        split = 0
        for mesh in TagTargets.SelectedMeshes(context):
            TagState(mesh).ApplySurface(self.surface)
            split += SurfaceMaterialSplit.EnsureOwnMaterials(mesh, self.surface)
        if split:
            noun = "material" if split == 1 else "materials"
            self.report({"INFO"}, f"Split {split} shared {noun}")
        return {"FINISHED"}

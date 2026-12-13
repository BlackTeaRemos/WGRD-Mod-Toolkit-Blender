import bpy
from bpy_extras.io_utils import ExportHelper

from .export_flatten import ExportFlattener
from .export_rig import OBJECT_TYPES, ExportRig
from .TagExportValidation import TagExportValidation
from .propeller.export_validation import RotorExportValidation
from .spawn.export_validation import SpawnExportValidation


class WGRD_OT_export_tagged_model(bpy.types.Operator, ExportHelper):
    bl_idname = "wgrd.export_tagged_model"
    bl_label = "Export Model"
    bl_description = "Export visible objects as tagged FBX"
    bl_options = {"REGISTER", "UNDO"}

    filename_ext = ".fbx"
    filter_glob: bpy.props.StringProperty(default="*.fbx", options={"HIDDEN"})

    @classmethod
    def poll(cls, context):
        return context.mode in {"OBJECT", "POSE"}

    def execute(self, context):
        exportable = ExportRig.Exportable(context.scene.objects)
        if not exportable:
            self.report({"WARNING"}, "No visible objects to export")
            return {"CANCELLED"}
        try:
            targets = ExportRig.Targets(exportable)
            TagExportValidation.Validate(targets)
            RotorExportValidation.Validate(targets)
            SpawnExportValidation.Validate(targets)
        except ValueError as error:
            self.report({"ERROR"}, str(error))
            return {"CANCELLED"}
        included = {obj.as_pointer() for obj in exportable}
        hidden = sum(obj.type in OBJECT_TYPES and obj.as_pointer() not in included
                     for obj in context.scene.objects)
        restorePose = context.mode == "POSE"
        heldSelection = list(context.selected_objects)
        heldActive = context.view_layer.objects.active
        flattener = ExportFlattener(exportable)
        # Always restore originals after staging.
        try:
            if restorePose:
                bpy.ops.object.mode_set(mode="OBJECT")
            staged = flattener.Build(context)
            for stagedObject in ExportRig.Targets(staged):
                if "wgrd_spawn_point_set" in stagedObject:
                    del stagedObject["wgrd_spawn_point_set"]
                if "wgrd_spawn_categories_inherited" in stagedObject:
                    del stagedObject["wgrd_spawn_categories_inherited"]
            if staged and SpawnExportValidation.IsComplete(context.scene.objects, targets):
                staged[0]["wgrd_spawn_point_set"] = 1
            context.view_layer.update()
            result = self.__WriteStaged(context, staged)
        finally:
            flattener.Discard()
            if restorePose:
                for target in context.view_layer.objects:
                    target.select_set(False)
                for target in heldSelection:
                    target.select_set(True)
                context.view_layer.objects.active = heldActive
                if context.mode != "POSE":
                    bpy.ops.object.mode_set(mode="POSE")
        if "FINISHED" not in result:
            return {"CANCELLED"}
        summary = f"Exported {len(staged)} objects"
        if hidden:
            self.report({"WARNING"}, f"{summary}. Skipped {hidden} hidden objects")
        else:
            self.report({"INFO"}, summary)
        return {"FINISHED"}

    def __WriteStaged(self, context, staged) -> set:
        held = list(context.selected_objects)
        active = context.view_layer.objects.active
        try:
            for obj in context.view_layer.objects:
                obj.select_set(False)
            for obj in staged:
                obj.select_set(True)
            return self.__Write(self.filepath)
        finally:
            for obj in context.view_layer.objects:
                obj.select_set(False)
            for obj in held:
                obj.select_set(True)
            context.view_layer.objects.active = active

    def __Write(self, filePath: str) -> set:
        return bpy.ops.export_scene.fbx(
            filepath=filePath,
            use_selection=True,
            use_custom_props=True,
            add_leaf_bones=False,
            use_armature_deform_only=False,
            bake_anim=False,
            bake_space_transform=False,
            object_types=OBJECT_TYPES,
            path_mode="COPY",
            embed_textures=True,
        )

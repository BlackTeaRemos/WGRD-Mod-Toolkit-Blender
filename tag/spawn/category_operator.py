from ..TagTargets import TagTargets
import bpy

from .settings import SpawnSettings


class WGRD_OT_toggle_spawn_category(bpy.types.Operator):
    bl_idname = "wgrd.toggle_spawn_category"
    bl_label = "Spawn Category"
    bl_description = "Choose which reinforcements can use this spawn point"
    bl_options = {"REGISTER", "UNDO"}

    category: bpy.props.IntProperty()

    def execute(self, context):
        target = TagTargets.Active(context)
        if target is None or target.get("wgrd_role") != "spawn":
            self.report({"ERROR"}, "Select a spawn point")
            return {"CANCELLED"}
        try:
            SpawnSettings(target).Toggle(self.category)
        except ValueError as error:
            self.report({"ERROR"}, str(error))
            return {"CANCELLED"}
        return {"FINISHED"}

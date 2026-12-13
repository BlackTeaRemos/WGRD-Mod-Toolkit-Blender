import bpy

from ....catalog.rotor_text import RotorText
from ..settings import RotorSettings
from ..target import RotorTarget
from .bone_choices import BONE_PREFIX, NONE_CHOICE, RotorBoneChoices


class WGRD_OT_choose_rotor_blades(bpy.types.Operator):
    bl_idname = "wgrd.choose_rotor_blades"
    bl_label = RotorText.BLADES_CHOOSE
    bl_description = RotorText.BLADES_DESCRIPTION
    bl_options = {"UNDO"}
    bl_property = "bone"

    bone: bpy.props.EnumProperty(name=RotorText.BLADES, items=RotorBoneChoices.Items)

    @classmethod
    def poll(cls, context):
        return RotorTarget.Active(context) is not None

    def invoke(self, context, event):
        context.window_manager.invoke_search_popup(self)
        return {"RUNNING_MODAL"}

    def execute(self, context):
        target = RotorTarget.Active(context)
        if target is None:
            return {"CANCELLED"}
        selected = self.bone
        if selected == NONE_CHOICE:
            RotorSettings(target).SetBladesBone("")
            return {"FINISHED"}
        name = selected.removeprefix(BONE_PREFIX)
        if not selected.startswith(BONE_PREFIX) or name not in RotorBoneChoices.Names(context):
            self.report({"ERROR"}, RotorText.BLADES_UNAVAILABLE.format(name=name))
            return {"CANCELLED"}
        RotorSettings(target).SetBladesBone(name)
        return {"FINISHED"}

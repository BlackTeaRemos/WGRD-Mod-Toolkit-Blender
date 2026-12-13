import bpy

from ....catalog.rotor_text import RotorText
from ..settings import RotorSettings
from ..target import RotorTarget
from .blur_choices import RotorBlurChoices


class WGRD_OT_choose_rotor_blur(bpy.types.Operator):
    bl_idname = "wgrd.choose_rotor_blur"
    bl_label = RotorText.BLUR
    bl_description = RotorText.BLUR_DESCRIPTION
    bl_options = {"UNDO", "INTERNAL"}

    action: bpy.props.StringProperty(options={"HIDDEN"})

    @classmethod
    def poll(cls, context):
        return RotorTarget.Active(context) is not None

    @classmethod
    def description(cls, context, properties):
        for action, label, description in RotorBlurChoices.Items(context):
            if properties.action == action:
                return description
        return RotorText.BLUR_UNAVAILABLE

    def execute(self, context):
        target = RotorTarget.Active(context)
        if target is None:
            return {"CANCELLED"}
        choices = {action for action, label, description in RotorBlurChoices.Items(context)}
        if self.action not in choices:
            self.report({"ERROR"}, RotorText.BLUR_UNAVAILABLE)
            return {"CANCELLED"}
        RotorSettings(target).SetBlurAction(self.action)
        return {"FINISHED"}

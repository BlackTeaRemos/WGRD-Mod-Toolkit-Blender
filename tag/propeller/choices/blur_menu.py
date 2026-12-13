import bpy

from ....catalog.rotor_text import RotorText
from ..settings import RotorSettings
from ..target import RotorTarget
from .blur_choices import RotorBlurChoices
from .blur_operator import WGRD_OT_choose_rotor_blur


class WGRD_MT_rotor_blur(bpy.types.Menu):
    bl_idname = "WGRD_MT_rotor_blur"
    bl_label = RotorText.BLUR

    def draw(self, context) -> None:
        target = RotorTarget.Active(context)
        if target is None:
            return
        current = RotorSettings(target).BlurAction()
        for action, label, description in RotorBlurChoices.Items(context):
            operator = self.layout.operator(
                WGRD_OT_choose_rotor_blur.bl_idname, text=label,
                icon="RADIOBUT_ON" if action == current else "RADIOBUT_OFF")
            operator.action = action

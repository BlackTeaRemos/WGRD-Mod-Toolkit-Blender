from ...catalog.rotor_text import RotorText
from .axis_operator import WGRD_OT_set_rotor_axis
from .configure_operator import WGRD_OT_configure_rotor
from .clear_operator import WGRD_OT_clear_rotor
from .choices.bone_choices import RotorBoneChoices
from .choices.bone_operator import WGRD_OT_choose_rotor_blades
from .choices.blur_choices import RotorBlurChoices
from .choices.blur_menu import WGRD_MT_rotor_blur
from .settings import (BLADE_COUNT_KEY, BLUR_COUNT_KEY, DIMENSIONS, GENERATED_BLUR,
                       RPM_KEY, RotorSettings)
from .target import RotorTarget


class RotorSection:
    @staticmethod
    def Draw(layout, context) -> None:
        target = RotorTarget.Active(context)
        if target is None:
            if context.mode == "EDIT_ARMATURE":
                layout.label(text=RotorText.EDIT_MODE, icon="INFO")
            return
        header, body = layout.panel("wgrd_propeller_settings", default_closed=False)
        header.label(text=RotorText.HEADING)
        if body is None:
            return
        settings = RotorSettings(target)
        if not settings.Stated():
            body.operator(WGRD_OT_configure_rotor.bl_idname, icon="PREFERENCES")
            return
        body.label(text=RotorText.AXIS)
        row = body.row(align=True)
        for axis in ("X", "Y", "Z"):
            operator = row.operator(WGRD_OT_set_rotor_axis.bl_idname, text=axis,
                                    depress=settings.Axis() == axis)
            operator.axis = axis
        if isinstance(target.get(RPM_KEY), (int, float)):
            body.prop(target, '["{key}"]'.format(key=RPM_KEY),
                      text=RotorText.RPM, slider=True)
        for key, (label, _, _) in DIMENSIONS.items():
            if isinstance(target.get(key), (int, float)):
                body.prop(target, '["{key}"]'.format(key=key), text=label, slider=True)
        if any(key not in target for key in DIMENSIONS):
            body.operator(WGRD_OT_configure_rotor.bl_idname, icon="PREFERENCES")
        body.label(text=RotorText.BLADES)
        bladeName = settings.BladesBone()
        bladeRow = body.row()
        bladeRow.operator_context = "INVOKE_DEFAULT"
        bladeRow.operator(WGRD_OT_choose_rotor_blades.bl_idname,
                          text=bladeName or RotorText.BLADES_CHOOSE,
                          icon="BONE_DATA")
        if bladeName and bladeName not in RotorBoneChoices.Names(context):
            body.label(text=RotorText.BLADES_UNAVAILABLE.format(name=bladeName),
                       icon="ERROR")
        body.label(text=RotorText.BLUR)
        body.menu(WGRD_MT_rotor_blur.bl_idname,
                  text=RotorBlurChoices.Label(settings.BlurAction()))
        if settings.BlurAction() == GENERATED_BLUR and not target.get(BLUR_COUNT_KEY, 0) \
                and not target.get(BLADE_COUNT_KEY, 0):
            body.label(text=RotorText.BLUR_COUNT_AUTOMATIC, icon="INFO")
        try:
            settings.Validate()
        except ValueError as error:
            body.label(text=str(error), icon="ERROR")
        body.operator(WGRD_OT_clear_rotor.bl_idname, icon="X")

from ....catalog.rotor_text import RotorText
from ..settings import GENERATED_BLUR, RotorSettings
from ...export_rig import ExportRig


class RotorBlurChoices:
    _native = (
        ("", RotorText.BLADES_NONE, RotorText.BLADES_NONE),
        (GENERATED_BLUR, RotorText.BLUR_GENERATED, RotorText.BLUR_GENERATED_DESCRIPTION),
    )

    @staticmethod
    def Items(context) -> list:
        choices = list(RotorBlurChoices._native)
        if context is None:
            return choices
        known = {action for action, label, description in choices}
        carried = set()
        for target in ExportRig.Targets(context.scene.objects):
            action = RotorSettings(target).BlurAction()
            if action and action not in known and all(token.strip() for token in action.split(";")):
                carried.add(action)
        for action in sorted(carried):
            choices.append((action, RotorText.BLUR_CARRIED.format(name=action),
                            RotorText.BLUR_NDF_REQUIRED))
        return choices

    @staticmethod
    def Label(action: str) -> str:
        for nativeAction, label, description in RotorBlurChoices._native:
            if action == nativeAction:
                return label
        return RotorText.BLUR_CARRIED.format(name=action)

from collections import Counter

from ....catalog.rotor_text import RotorText
from ..target import RotorTarget
from ...export_rig import ExportRig

NONE_CHOICE = "NONE"
BONE_PREFIX = "BONE:"


class RotorBoneChoices:
    _items = {}
    _none = (NONE_CHOICE, RotorText.BLADES_NONE, RotorText.BLADES_NONE, 0)

    @staticmethod
    def Names(context) -> list:
        if context is None:
            return []
        active = RotorTarget.Active(context)
        if active is None:
            return []
        targets = ExportRig.Targets(ExportRig.Exportable(context.scene.objects))
        counts = Counter(target.name.casefold() for target in targets)
        return sorted((target.name for target in targets
                       if getattr(target, "type", None) != "ARMATURE"
                       and target.name.casefold() != active.name.casefold()
                       and counts[target.name.casefold()] == 1), key=str.casefold)

    @staticmethod
    def Items(operator, context) -> list:
        items = [RotorBoneChoices._none]
        for name in RotorBoneChoices.Names(context):
            if name not in RotorBoneChoices._items:
                RotorBoneChoices._items[name] = (
                    BONE_PREFIX + name, name, RotorText.BLADES_DESCRIPTION,
                    len(RotorBoneChoices._items) + 1)
            items.append(RotorBoneChoices._items[name])
        return items

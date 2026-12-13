from ..tag_state import TagState
from ..export_rig import ExportRig
from ..tag_catalog import TagCatalog
from .position_rule import FIRST_ORDINAL
from .position_slot import PositionSlot


class PositionCensus:
    """Group occupied positions by detail level."""

    def __init__(self, scene, excluded=()) -> None:
        self._holders = {}
        skipped = {obj.as_pointer() for obj in excluded}
        for obj in ExportRig.Targets(scene.objects):
            if obj.as_pointer() in skipped:
                continue
            state = TagState(obj)
            if not state.Role():
                continue
            slot = PositionSlot.Of(state)
            self.Claim(slot, obj.name)

    def HoldersOf(self, slot: PositionSlot) -> list:
        return list(self._holders.get(slot, []))

    def IsTaken(self, slot: PositionSlot) -> bool:
        return slot in self._holders

    def NextFree(self, role: str, side: str, lod: int = -1) -> int:
        rule = TagCatalog.PositionFor(role)
        if not rule.TakesOrdinal():
            return 0
        ordinal = FIRST_ORDINAL
        while self.IsTaken(PositionSlot(role, side, ordinal, lod)):
            ordinal += 1
        maximum = rule.maximum
        if ordinal > maximum:
            raise ValueError(f"No free {role} number remains from 1 to {maximum}")
        return ordinal

    def Claim(self, slot: PositionSlot, name: str) -> None:
        self._holders.setdefault(slot, []).append(name)

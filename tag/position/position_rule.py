from dataclasses import dataclass

SIDE_NONE = "none"
SIDE_OPTIONAL = "optional"
SIDE_REQUIRED = "required"
SIDE_LEFT = "left"
SIDE_RIGHT = "right"
FIRST_ORDINAL = 1
MAX_ORDINAL = 255
MAX_TRACK_SECTION = MAX_ORDINAL + 1


@dataclass(frozen=True, slots=True)
class PositionRule:
    """Shortcuts do not limit exported numbers."""

    shortcutCount: int = 0
    sidePolicy: str = SIDE_NONE
    maximum: int = MAX_ORDINAL
    requiresNumber: bool = False

    def TakesOrdinal(self) -> bool:
        return self.shortcutCount > 0

    def TakesSide(self) -> bool:
        return self.sidePolicy != SIDE_NONE

    def AllowsCentre(self) -> bool:
        return self.sidePolicy != SIDE_REQUIRED

    def SideAt(self, position) -> str:
        if not self.TakesSide():
            return ""
        if position.y < 0:
            return SIDE_RIGHT
        if position.y > 0:
            return SIDE_LEFT
        return ""

    def EffectiveOrdinal(self, stored: int) -> int:
        if not self.TakesOrdinal():
            return 0
        return max(FIRST_ORDINAL, stored)

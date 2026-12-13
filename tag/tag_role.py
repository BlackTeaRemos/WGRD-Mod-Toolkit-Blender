from dataclasses import dataclass

from .position.position_rule import PositionRule


@dataclass(frozen=True, slots=True)
class TagRole:
    identifier: str
    label: str
    position: PositionRule = PositionRule()
    isEffect: bool = False
    isMarker: bool = False

    def CanCreateMarker(self) -> bool:
        return self.isEffect or self.isMarker

from dataclasses import dataclass, replace

from ..tag_catalog import TagCatalog


@dataclass(frozen=True, slots=True)
class PositionSlot:
    role: str
    side: str
    ordinal: int
    lod: int

    def __post_init__(self) -> None:
        rule = TagCatalog.PositionFor(self.role)
        if not rule.TakesSide():
            object.__setattr__(self, "side", "")
        object.__setattr__(self, "ordinal", rule.EffectiveOrdinal(self.ordinal))

    @classmethod
    def Of(cls, state) -> "PositionSlot":
        return cls(state.Role(), state.Side(), state.Ordinal(), state.Lod())

    def WithOrdinal(self, ordinal: int) -> "PositionSlot":
        return replace(self, ordinal=ordinal)

    def WithSide(self, side: str) -> "PositionSlot":
        return replace(self, side=side)

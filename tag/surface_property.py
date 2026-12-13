from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SurfaceProperty:
    key: str
    label: str
    description: str
    default: bool | float
    minimum: float = 0.0
    maximum: float = 1.0

    def IsBoolean(self) -> bool:
        return isinstance(self.default, bool)

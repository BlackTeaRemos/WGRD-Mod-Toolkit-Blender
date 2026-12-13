from collections import Counter

from ...catalog.rotor_text import RotorText
from .settings import RotorSettings


class RotorExportValidation:
    @staticmethod
    def Validate(targets: list) -> None:
        names = Counter(target.name.casefold() for target in targets)
        for target in targets:
            settings = RotorSettings(target)
            if not settings.Stated():
                continue
            try:
                settings.Validate()
            except ValueError as error:
                raise ValueError(f"{target.name}: {error}") from None
            blades = settings.BladesBone()
            if blades and blades.casefold() not in names:
                raise ValueError(RotorText.MISSING_BONE.format(name=blades))
            if blades and names[blades.casefold()] != 1:
                raise ValueError(RotorText.BLADES_UNAVAILABLE.format(name=blades))

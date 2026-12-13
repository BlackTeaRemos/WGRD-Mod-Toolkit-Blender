
from ..catalog_index import NOT_IN_CATALOGUE, CatalogIndex
from ..tag_family import FAMILY_LOD

SHOWN = True
HIDDEN = False


class FilterActions:
    """Update filter settings before applying visibility so the panel remains authoritative."""

    @staticmethod
    def ShowOnly(settings, family: str, value: str) -> bool:
        wanted = tuple(candidate == value
                       for candidate in CatalogIndex.Values(family))
        if family == FAMILY_LOD:
            settings.RefreshCustomLods()
        if not any(wanted) and not (
                family == FAMILY_LOD and settings.FindCustomLod(value) is not None):
            return False
        settings.family = family
        settings.SetSwitchesFor(family, wanted)
        if family == FAMILY_LOD:
            settings.customLodDefault = HIDDEN
            for held in settings.customLods:
                held.shown = held.name == value
        return True

    @staticmethod
    def Hide(settings, family: str, value: str) -> bool:
        position = CatalogIndex.Of(family, value)
        if family == FAMILY_LOD:
            settings.RefreshCustomLods()
        if position == NOT_IN_CATALOGUE:
            if family != FAMILY_LOD or settings.FindCustomLod(value) is None:
                return False
            settings.family = family
            settings.FindCustomLod(value).shown = HIDDEN
            return True
        settings.family = family
        held = list(settings.SwitchesFor(family))
        held[position] = HIDDEN
        settings.SetSwitchesFor(family, tuple(held))
        return True

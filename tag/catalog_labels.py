from ..catalog.ui_text import UiText
from .tag_catalog import SURFACES, TagCatalog
from .tag_family import FAMILY_LOD, FAMILY_SURFACE


class CatalogLabels:

    @staticmethod
    def Spell(family: str, value: str) -> str:
        if family == FAMILY_LOD:
            return UiText.TAG_LOD_BUTTON.format(tier=value)
        if family == FAMILY_SURFACE:
            return SURFACES.get(value, "")
        role = TagCatalog.Find(value)
        return role.label if role is not None else value

    @staticmethod
    def FamilyHeading(family: str) -> str:
        if family == FAMILY_LOD:
            return UiText.TAG_GROUP_LOD
        if family == FAMILY_SURFACE:
            return UiText.TAG_GROUP_SURFACES
        return UiText.TAG_GROUP_PARTS

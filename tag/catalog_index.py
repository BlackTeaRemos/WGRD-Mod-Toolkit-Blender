from .tag_catalog import LOD_TIERS, ROLES, SURFACES
from .tag_family import FAMILY_LOD, FAMILY_SURFACE

NOT_IN_CATALOGUE = -1


class CatalogIndex:

    @staticmethod
    def Of(family: str, value: str) -> int:
        for position, candidate in enumerate(CatalogIndex.Values(family)):
            if candidate == value:
                return position
        return NOT_IN_CATALOGUE

    @staticmethod
    def Values(family: str) -> list:
        if family == FAMILY_LOD:
            return [str(tier) for tier in LOD_TIERS]
        if family == FAMILY_SURFACE:
            return list(SURFACES)
        return [role.identifier for role in ROLES]

    @staticmethod
    def Count(family: str) -> int:
        return len(CatalogIndex.Values(family))

from ..catalog_index import CatalogIndex
from ..tag_family import FAMILY_LOD, FAMILY_SURFACE
from ..tag_state import TagState

NO_VALUE = ""


class SceneTagCensus:

    @staticmethod
    def Values(scene, family: str) -> list:
        carried = set()
        for subject in scene.objects:
            value = SceneTagCensus.ValueOf(TagState(subject), family)
            if value != NO_VALUE:
                carried.add(value)
        if family == FAMILY_LOD:
            return sorted(carried, key=int)
        return [value for value in CatalogIndex.Values(family)
                if value in carried]

    @staticmethod
    def ValueOf(state, family: str) -> str:
        if family == FAMILY_LOD:
            tier = state.Lod()
            return str(tier) if tier >= 0 else NO_VALUE
        if family == FAMILY_SURFACE:
            return state.Surface()
        return state.Role()

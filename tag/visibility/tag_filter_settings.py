import bpy

from ...catalog.ui_text import UiText
from ..catalog_index import NOT_IN_CATALOGUE, CatalogIndex
from ..tag_family import FAMILY_LOD, FAMILY_ROLE, FAMILY_SURFACE
from .custom_lod_filter import ALL_SHOWN, WGRD_CustomLodFilter
from .scene_tag_census import SceneTagCensus
from .tag_filter import TagFilter

FILTER_OFF = "off"

VECTOR_SIZE = 32
ROLE_COUNT = CatalogIndex.Count(FAMILY_ROLE)
ROLE_FIRST_COUNT = min(ROLE_COUNT, VECTOR_SIZE)
ROLE_EXTRA_COUNT = max(1, ROLE_COUNT - VECTOR_SIZE)


def ApplyOnSwitched(self, context) -> None:
    TagFilter.Apply(context, self)


def RestartOnFamilyChanged(self, context) -> None:
    TagFilter.ShowEverything(context)
    if self.FilteredFamily() == FAMILY_LOD:
        self.RefreshCustomLods(context.scene)
    TagFilter.Apply(context, self)


class WGRD_TagFilterSettings(bpy.types.PropertyGroup):

    family: bpy.props.EnumProperty(
        name="Filter By",
        description="Filter by tag. Untagged objects stay visible",
        items=(
            (FILTER_OFF, "Off", "Show all objects"),
            (FAMILY_LOD, UiText.TAG_GROUP_LOD, "Show checked detail levels"),
            (FAMILY_ROLE, UiText.TAG_GROUP_PARTS, "Show checked roles"),
            (FAMILY_SURFACE, UiText.TAG_GROUP_SURFACES, "Show checked surfaces"),
        ),
        default=FILTER_OFF,
        update=RestartOnFamilyChanged,
    )

    lodShown: bpy.props.BoolVectorProperty(
        size=CatalogIndex.Count(FAMILY_LOD),
        default=(ALL_SHOWN,) * CatalogIndex.Count(FAMILY_LOD),
        update=ApplyOnSwitched,
    )

    customLods: bpy.props.CollectionProperty(type=WGRD_CustomLodFilter)

    customLodDefault: bpy.props.BoolProperty(default=ALL_SHOWN, update=ApplyOnSwitched)

    roleShown: bpy.props.BoolVectorProperty(
        size=ROLE_FIRST_COUNT,
        default=(ALL_SHOWN,) * ROLE_FIRST_COUNT,
        update=ApplyOnSwitched,
    )

    extraRoleShown: bpy.props.BoolVectorProperty(
        size=ROLE_EXTRA_COUNT,
        default=(ALL_SHOWN,) * ROLE_EXTRA_COUNT,
        update=ApplyOnSwitched,
    )

    surfaceShown: bpy.props.BoolVectorProperty(
        size=CatalogIndex.Count(FAMILY_SURFACE),
        default=(ALL_SHOWN,) * CatalogIndex.Count(FAMILY_SURFACE),
        update=ApplyOnSwitched,
    )

    def FilteredFamily(self) -> str:
        return "" if self.family == FILTER_OFF else self.family

    def FindCustomLod(self, value: str):
        return self.customLods.get(value)

    def RefreshCustomLods(self, scene=None) -> None:
        """Store only tiers in use."""
        scene = self.id_data if scene is None else scene
        present = {value for value in SceneTagCensus.Values(scene, FAMILY_LOD)
                   if CatalogIndex.Of(FAMILY_LOD, value) == NOT_IN_CATALOGUE}
        for position in reversed(range(len(self.customLods))):
            if self.customLods[position].name not in present:
                self.customLods.remove(position)
        for value in sorted(present, key=int):
            if self.FindCustomLod(value) is None:
                held = self.customLods.add()
                held.name = value
                held.shown = self.customLodDefault

    def SwitchesFor(self, family: str):
        if family == FAMILY_LOD:
            return self.lodShown
        if family == FAMILY_SURFACE:
            return self.surfaceShown
        return (tuple(self.roleShown) + tuple(self.extraRoleShown))[:ROLE_COUNT]

    def PropertyNameFor(self, family: str, position: int = 0) -> str:
        if family == FAMILY_LOD:
            return "lodShown"
        if family == FAMILY_SURFACE:
            return "surfaceShown"
        return "extraRoleShown" if position >= VECTOR_SIZE else "roleShown"

    def PropertyIndexFor(self, family: str, position: int) -> int:
        return position % VECTOR_SIZE if family == FAMILY_ROLE else position

    def SetSwitchesFor(self, family: str, values) -> None:
        if len(values) != CatalogIndex.Count(family):
            raise ValueError("Filter switch count does not match the tag catalogue")
        if family == FAMILY_ROLE:
            self.roleShown = values[:VECTOR_SIZE]
            self.extraRoleShown = values[VECTOR_SIZE:] or (ALL_SHOWN,)
        else:
            setattr(self, self.PropertyNameFor(family), values)

    def ShowEveryValue(self) -> None:
        self.customLodDefault = ALL_SHOWN
        for held in self.customLods:
            held.shown = ALL_SHOWN
        for family in (FAMILY_LOD, FAMILY_ROLE, FAMILY_SURFACE):
            self.SetSwitchesFor(family, (ALL_SHOWN,) * CatalogIndex.Count(family))

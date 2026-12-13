
from ..catalog_index import NOT_IN_CATALOGUE, CatalogIndex
from ..tag_family import FAMILY_LOD
from ..tag_state import TagState
from .scene_tag_census import NO_VALUE, SceneTagCensus


class TagFilter:
    """Hide filtered values and leave untagged objects unchanged."""

    @staticmethod
    def Apply(context, settings) -> int:
        family = settings.FilteredFamily()
        if not family:
            return TagFilter.ShowEverything(context)
        hidden = 0
        for subject in context.view_layer.objects:
            carried = SceneTagCensus.ValueOf(TagState(subject), family)
            if carried == NO_VALUE:
                continue
            wanted = not TagFilter.IsShown(settings, family, carried)
            subject.hide_set(wanted)
            hidden += int(wanted)
        return hidden

    @staticmethod
    def IsShown(settings, family: str, value: str) -> bool:
        """Use scene-backed switches for tiers beyond the common LOD shortcuts."""
        position = CatalogIndex.Of(family, value)
        if position == NOT_IN_CATALOGUE:
            if family == FAMILY_LOD:
                held = settings.FindCustomLod(value)
                return held.shown if held is not None else settings.customLodDefault
            return True
        return settings.SwitchesFor(family)[position]

    @staticmethod
    def ShowEverything(context) -> int:
        for subject in context.view_layer.objects:
            if subject.hide_get():
                subject.hide_set(False)
        return 0

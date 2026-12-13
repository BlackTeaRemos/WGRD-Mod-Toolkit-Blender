from ..catalog_index import NOT_IN_CATALOGUE, CatalogIndex
from ..catalog_labels import CatalogLabels
from ..tag_family import FAMILY_LOD
from .custom_lod_filter import FILTER_SETTINGS_ATTRIBUTE
from .filter_operators import WGRD_OT_show_every_tag
from .scene_tag_census import SceneTagCensus
from .toggle_lod_filter_operator import WGRD_OT_toggle_lod_filter

FILTER_COLUMNS = 2


class FilterSection:
    @staticmethod
    def Draw(layout, context) -> None:
        header, body = layout.panel("wgrd_tag_filter", default_closed=False)
        header.label(text="Show Only")
        if body is None:
            return
        settings = getattr(context.scene, FILTER_SETTINGS_ATTRIBUTE, None)
        if settings is None:
            return
        body.row(align=True).prop(settings, "family", expand=True)
        family = settings.FilteredFamily()
        if not family:
            return
        present = SceneTagCensus.Values(context.scene, family)
        if present:
            FilterSection.__DrawSwitches(body, settings, family, present)
        else:
            body.label(text="No matching tags", icon="INFO")
        body.operator(WGRD_OT_show_every_tag.bl_idname, icon="RESTRICT_VIEW_OFF")

    @staticmethod
    def __DrawSwitches(body, settings, family, present) -> None:
        grid = body.grid_flow(row_major=True, columns=FILTER_COLUMNS,
                              even_columns=True, align=True)
        for value in present:
            position = CatalogIndex.Of(family, value)
            label = CatalogLabels.Spell(family, value)
            if family == FAMILY_LOD and position == NOT_IN_CATALOGUE:
                held = settings.FindCustomLod(value)
                if held is not None:
                    grid.prop(held, "shown", text=label)
                else:
                    icon = "CHECKBOX_HLT" if settings.customLodDefault else "CHECKBOX_DEHLT"
                    switch = grid.operator(WGRD_OT_toggle_lod_filter.bl_idname,
                                           text=label, icon=icon, emboss=False)
                    switch.value = value
                continue
            attribute = settings.PropertyNameFor(family, position)
            index = settings.PropertyIndexFor(family, position)
            grid.prop(settings, attribute, index=index, text=label, toggle=False)

import bpy

from ..catalog_labels import CatalogLabels
from ..tag_family import FAMILIES
from .scene_tag_census import SceneTagCensus
from .filter_operators import WGRD_OT_show_every_tag
from .hide_tag_operator import WGRD_OT_hide_tag
from .isolate_tag_operator import WGRD_OT_isolate_tag


class WGRD_MT_tag_visibility(bpy.types.Menu):

    bl_idname = "WGRD_MT_tag_visibility"
    bl_label = "Show Tagged"

    def draw(self, context) -> None:
        layout = self.layout
        layout.operator(WGRD_OT_show_every_tag.bl_idname, icon="HIDE_OFF")
        drawn = False
        for family in FAMILIES:
            drawn = self.__DrawFamily(layout, context, family) or drawn
        if not drawn:
            layout.separator()
            layout.label(text="No tags in scene", icon="INFO")

    def __DrawFamily(self, layout, context, family: str) -> bool:
        values = SceneTagCensus.Values(context.scene, family)
        if not values:
            return False
        layout.separator()
        layout.label(text=CatalogLabels.FamilyHeading(family))
        for value in values:
            self.__DrawValue(layout, family, value)
        return True

    def __DrawValue(self, layout, family: str, value: str) -> None:
        row = layout.row(align=True)
        isolate = row.operator(WGRD_OT_isolate_tag.bl_idname,
                               text=CatalogLabels.Spell(family, value))
        isolate.family = family
        isolate.value = value
        hide = row.operator(WGRD_OT_hide_tag.bl_idname, text="",
                            icon="HIDE_ON")
        hide.family = family
        hide.value = value

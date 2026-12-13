import bpy

from ..catalog_labels import CatalogLabels
from .filter_operators import WGRD_OT_show_every_tag
from .tagged_button import TaggedButton
from .hide_tag_operator import WGRD_OT_hide_tag
from .isolate_tag_operator import WGRD_OT_isolate_tag

BUTTON_MENU = "UI_MT_button_context_menu"


class ButtonContextMenu:

    _appended = False

    @classmethod
    def Enable(cls) -> None:
        menu = getattr(bpy.types, BUTTON_MENU, None)
        if cls._appended or menu is None:
            return
        menu.append(cls.__Draw)
        cls._appended = True

    @classmethod
    def Disable(cls) -> None:
        menu = getattr(bpy.types, BUTTON_MENU, None)
        if not cls._appended or menu is None:
            return
        menu.remove(cls.__Draw)
        cls._appended = False

    @staticmethod
    def __Draw(menu, context) -> None:
        found = TaggedButton.Under(context)
        if found is None:
            return
        family, value = found
        spoken = CatalogLabels.Spell(family, value)
        layout = menu.layout
        layout.separator()
        ButtonContextMenu.__AddEntry(layout, WGRD_OT_isolate_tag, family,
                                     value, f"Show Only {spoken}", "VIS_SEL_11")
        ButtonContextMenu.__AddEntry(layout, WGRD_OT_hide_tag, family, value,
                                     f"Hide {spoken}", "HIDE_ON")
        layout.operator(WGRD_OT_show_every_tag.bl_idname,
                        icon="RESTRICT_VIEW_OFF")

    @staticmethod
    def __AddEntry(layout, operator, family: str, value: str, text: str,
                   icon: str) -> None:
        entry = layout.operator(operator.bl_idname, text=text, icon=icon)
        entry.family = family
        entry.value = value


import bpy

from .visibility_menu import WGRD_MT_tag_visibility


class ContextMenuHook:
    """Append the visibility menu and retain its callback for removal on unregister."""

    _appended = False

    @classmethod
    def Enable(cls) -> None:
        if cls._appended:
            return
        bpy.types.VIEW3D_MT_object_context_menu.append(cls.__Draw)
        cls._appended = True

    @classmethod
    def Disable(cls) -> None:
        if not cls._appended:
            return
        bpy.types.VIEW3D_MT_object_context_menu.remove(cls.__Draw)
        cls._appended = False

    @staticmethod
    def __Draw(menu, context) -> None:
        menu.layout.separator()
        menu.layout.menu(WGRD_MT_tag_visibility.bl_idname, icon="HIDE_OFF")

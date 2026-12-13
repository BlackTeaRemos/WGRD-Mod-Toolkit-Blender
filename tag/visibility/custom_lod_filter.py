import bpy

from .tag_filter import TagFilter

FILTER_SETTINGS_ATTRIBUTE = "wgrd_tag_filter"
ALL_SHOWN = True


def ApplyCustomLodOnSwitched(self, context) -> None:
    settings = getattr(context.scene, FILTER_SETTINGS_ATTRIBUTE, None)
    if settings is not None:
        TagFilter.Apply(context, settings)


class WGRD_CustomLodFilter(bpy.types.PropertyGroup):
    shown: bpy.props.BoolProperty(default=ALL_SHOWN, update=ApplyCustomLodOnSwitched)

import bpy

VIEW_OFF = "off"
VIEW_LOD = "lod"
VIEW_ROLE = "role"
VIEW_SURFACE = "surface"
VIEW_GROUP = "group"


class WGRD_TagViewSettings(bpy.types.PropertyGroup):
    mode: bpy.props.EnumProperty(
        name="Tag View",
        description="Highlight objects by tag",
        items=(
            (VIEW_OFF, "Off", "Disable highlighting"),
            (VIEW_LOD, "Detail", "Color by detail level"),
            (VIEW_ROLE, "Roles", "Color by role"),
            (VIEW_SURFACE, "Surfaces", "Color by surface"),
            (VIEW_GROUP, "Groups", "Color by owner group"),
        ),
        default=VIEW_OFF,
    )

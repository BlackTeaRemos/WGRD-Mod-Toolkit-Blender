import colorsys

from ..tag_catalog import SURFACE_GLASS, SURFACE_TRACK, ROLES
from .tag_view_settings import VIEW_LOD, VIEW_ROLE, VIEW_SURFACE

FILL_ALPHA = 0.4

LOD_COLORS = {
    0: (0.18, 0.80, 0.25, FILL_ALPHA),
    1: (0.95, 0.85, 0.15, FILL_ALPHA),
    2: (0.95, 0.50, 0.10, FILL_ALPHA),
    3: (0.90, 0.15, 0.10, FILL_ALPHA),
}

SURFACE_COLORS = {
    SURFACE_GLASS: (0.15, 0.75, 0.95, FILL_ALPHA),
    SURFACE_TRACK: (0.80, 0.25, 0.85, FILL_ALPHA),
}

GOLDEN_ANGLE_TURNS = 0.61803398875
ROLE_SATURATION = 0.78
ROLE_VALUE = 0.95


class TagViewPalette:

    _roleColors = None

    @classmethod
    def ColorFor(cls, mode: str, state) -> tuple:
        """None means draw nothing."""
        if mode == VIEW_LOD:
            return LOD_COLORS.get(state.Lod())
        if mode == VIEW_SURFACE:
            return SURFACE_COLORS.get(state.Surface())
        if mode == VIEW_ROLE:
            return cls.__RoleColors().get(state.Role())
        return None

    @classmethod
    def GroupColor(cls, rootName: str) -> tuple:
        folded = 2166136261
        for character in rootName.encode("utf-8"):
            folded = ((folded ^ character) * 16777619) & 0xFFFFFFFF
        hue = (folded % 360) / 360.0
        red, green, blue = colorsys.hsv_to_rgb(
            hue, ROLE_SATURATION, ROLE_VALUE)
        return (red, green, blue, FILL_ALPHA)

    @classmethod
    def __RoleColors(cls) -> dict:
        if cls._roleColors is None:
            cls._roleColors = cls.__DealRoleColors()
        return cls._roleColors

    @classmethod
    def __DealRoleColors(cls) -> dict:
        dealt = {}
        for position, role in enumerate(ROLES):
            hue = (position * GOLDEN_ANGLE_TURNS) % 1.0
            red, green, blue = colorsys.hsv_to_rgb(
                hue, ROLE_SATURATION, ROLE_VALUE)
            dealt[role.identifier] = (red, green, blue, FILL_ALPHA)
        return dealt

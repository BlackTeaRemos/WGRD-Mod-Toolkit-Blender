from dataclasses import replace

from .surface_property import SurfaceProperty
from .tag_catalog import SURFACE_GLASS, SURFACE_TRACK

MATERIAL_PROPERTY_PREFIX = "wgrd_mat_"
TWO_SIDED = SurfaceProperty("wgrd_mat_two_sided", "Two Sided", "Draw both faces", True)

GLASS_PROPERTIES = (
    SurfaceProperty("wgrd_mat_mirror", "Mirror", "Use mirror glass", False),
    SurfaceProperty("wgrd_mat_transparent", "Transparent", "Blend with the background", True),
    TWO_SIDED,
    SurfaceProperty("wgrd_mat_opacity", "Opacity", "Opacity at grazing angles", 0.0),
    SurfaceProperty("wgrd_mat_opacity_max", "Opacity Max", "Maximum front-facing opacity", 0.0),
    SurfaceProperty("wgrd_mat_specular", "Specular", "Highlight sharpness", 80.0, maximum=200.0),
    SurfaceProperty("wgrd_mat_self_illum", "Self Illumination", "Brightness in shadow", 0.5),
)

TRACK_PROPERTIES = (
    replace(TWO_SIDED, default=False),
)


class SurfacePropertyCatalog:
    @staticmethod
    def ForSurface(value: str) -> tuple:
        if value == SURFACE_GLASS:
            return GLASS_PROPERTIES
        if value == SURFACE_TRACK:
            return TRACK_PROPERTIES
        return ()

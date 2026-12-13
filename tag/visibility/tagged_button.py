
from ..tag_family import FAMILY_LOD, FAMILY_ROLE, FAMILY_SURFACE

PALETTE_OPERATORS = {
    "WGRD_OT_apply_role": (FAMILY_ROLE, "role"),
    "WGRD_OT_add_effect_position": (FAMILY_ROLE, "role"),
    "WGRD_OT_apply_lod": (FAMILY_LOD, "tier"),
    "WGRD_OT_apply_surface": (FAMILY_SURFACE, "surface"),
}


class TaggedButton:
    """Read a palette button tag from its operator properties."""

    @staticmethod
    def Under(context):
        """Return the palette button family and value, or None outside a button context menu."""
        pressed = getattr(context, "button_operator", None)
        if pressed is None:
            return None
        known = PALETTE_OPERATORS.get(TaggedButton.__IdentifierOf(pressed))
        if known is None:
            return None
        family, attribute = known
        stated = getattr(pressed, attribute, None)
        if stated is None or str(stated) == "":
            return None
        return (family, str(stated))

    @staticmethod
    def __IdentifierOf(pressed) -> str:
        described = getattr(pressed, "bl_rna", None)
        return getattr(described, "identifier", "")

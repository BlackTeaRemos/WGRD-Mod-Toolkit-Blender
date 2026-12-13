import math
import re

from .attachment.attachment_name import AttachmentName
from .owner_index import OwnerIndex
from .position.position_rule import MAX_ORDINAL
from .tag_catalog import TagCatalog
from .tag_state import TagState

INTEGER_FIELDS = (
    ("wgrd_ordinal", 1, MAX_ORDINAL),
    ("wgrd_lod", 0, 2147483647),
    ("wgrd_sub", 0, 2147483647),
    ("wgrd_track_slot", 0, MAX_ORDINAL),
    ("wgrd_muzzle_sequence", 1, 64),
)
TEXT_FIELDS = ("wgrd_role", "wgrd_side", "wgrd_parent", "wgrd_source",
               "wgrd_track_run", "wgrd_transform_space")
BOOLEAN_FIELDS = ("wgrd_attachment", "wgrd_generated_track", "wgrd_spawn_point_set",
                  "wgrd_spawn_categories_inherited")


class TagExportValidation:
    @staticmethod
    def Validate(targets) -> None:
        index = OwnerIndex(targets)
        for target in targets:
            TagExportValidation.__Fields(target)
            if not TagState(target).CarriesAnything():
                continue
            owners = list(index.Owners(target))
            TagExportValidation.__Weapon(target, owners)
            if TagExportValidation.__Boolean(target.get("wgrd_attachment", 0)):
                TagExportValidation.__Attachment(target, targets)

    @staticmethod
    def __Fields(target) -> None:
        for key, minimum, maximum in INTEGER_FIELDS:
            if key not in target:
                continue
            value = target[key]
            try:
                parsed = TagExportValidation.__Integer(value)
                if not minimum <= parsed <= maximum:
                    raise ValueError()
            except ValueError:
                raise ValueError(f"{target.name}: {key} must be an integer from {minimum} to {maximum}") from None
        for key in TEXT_FIELDS:
            if key in target and not isinstance(target[key], str):
                raise ValueError(f"{target.name}: {key} must be text")
        for key in BOOLEAN_FIELDS:
            if key in target:
                try:
                    TagExportValidation.__Boolean(target[key])
                except ValueError:
                    raise ValueError(f"{target.name}: {key} must be true or false") from None
        role = target.get("wgrd_role", "").strip().lower()
        if role and TagCatalog.Find(role) is None:
            raise ValueError(f"{target.name}: unknown role '{role}'")
        for key, values in (
                ("wgrd_side", {"left", "right"}),
                ("wgrd_track_run", {"upper", "lower"}),
                ("wgrd_transform_space", {"world", "local"})):
            value = target.get(key, "").strip().lower()
            if value and value not in values:
                raise ValueError(f"{target.name}: unsupported {key} value '{value}'")
        if "wgrd_muzzle_sequence" in target and role != "muzzle":
            raise ValueError(f"{target.name}: muzzle sequence requires the Muzzle role")

    @staticmethod
    def __Integer(value) -> int:
        if isinstance(value, str):
            value = value.strip()
            if not re.fullmatch(r"[+-]?[0-9]+", value):
                raise ValueError("Expected an integer")
            return int(value)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError("Expected an integer")
        if int(value) != value:
            raise ValueError("Expected an integer")
        return int(value)

    @staticmethod
    def __Boolean(value) -> bool:
        if isinstance(value, str):
            normalized = value.strip().lower()
            if normalized in {"true", "1"}:
                return True
            if normalized in {"false", "0"}:
                return False
            raise ValueError("Expected true or false")
        if isinstance(value, (bool, int, float)) and value in (0, 1):
            return bool(value)
        raise ValueError("Expected true or false")

    @staticmethod
    def __Weapon(target, owners) -> None:
        state = TagState(target)
        if not TagCatalog.NeedsOrdinalOwner(state.Role()):
            return
        if "wgrd_muzzle_sequence" in target:
            state.ValidateMuzzleSequence(state.MuzzleSequence())
        owner = OwnerIndex.NumberingOwner(owners)
        if owner is None:
            if not state.Ordinal() and not owners:
                raise ValueError(f"{target.name}: assign a weapon owner or an explicit number")
            return
        ownerState = TagState(owner)
        if state.Role() != "muzzle" and ownerState.Role() == "weapon":
            if not state.Ordinal():
                raise ValueError(f"{target.name}: gun mounts and barrels inherit only from turrets")
            return
        if (state.Role() == "muzzle" and state.Ordinal() and ownerState.Ordinal()
                and state.Ordinal() != ownerState.Ordinal()):
            raise ValueError(f"{target.name}: number must match owner '{owner.name}'")
        if ownerState.Role() == "weapon" and state.MuzzleSequence():
            raise ValueError(f"{target.name}: carried weapons do not use vehicle muzzle sequences")

    @staticmethod
    def __Attachment(target, targets) -> None:
        name = target.name
        if getattr(target, "type", "") == "MESH" or TagState(target).Role():
            raise ValueError(f"{name}: attachment position must be an Empty or bone without a role")
        AttachmentName.Validate(name, targets, existing=True)

import re

from .position.position_rule import FIRST_ORDINAL, MAX_ORDINAL
from .tag_family import FAMILY_LOD, FAMILY_SURFACE
from .spawn.settings import SpawnSettings
from .surface_property_catalog import (MATERIAL_PROPERTY_PREFIX,
                                       SurfacePropertyCatalog)
from .tag_catalog import TagCatalog
from .track_run import TrackRun
from .propeller.settings import RotorSettings, ROTOR_ROLES

KEY_ROLE = "wgrd_role"
KEY_ATTACHMENT = "wgrd_attachment"
KEY_ORDINAL = "wgrd_ordinal"
KEY_SIDE = "wgrd_side"
KEY_LOD = "wgrd_lod"
KEY_SURFACE = "wgrd_surface"
RECOVERY_DISABLED = "_wgrd_surface_cleared"
KEY_SOURCE = "wgrd_source"
KEY_SUB = "wgrd_sub"
KEY_MUZZLE_SEQUENCE = "wgrd_muzzle_sequence"
KEY_PARENT = "wgrd_parent"
KEY_TRACK_SLOT = "wgrd_track_slot"
KEY_TRACK_RUN = "wgrd_track_run"
KEY_TRANSFORM_SPACE = "wgrd_transform_space"

TAG_KEYS = (KEY_ATTACHMENT, KEY_ROLE, KEY_ORDINAL, KEY_SIDE, KEY_LOD, KEY_SURFACE,
            KEY_PARENT, KEY_TRACK_SLOT, KEY_TRACK_RUN, KEY_TRANSFORM_SPACE,
            KEY_SOURCE, KEY_SUB, KEY_MUZZLE_SEQUENCE, "wgrd_generated_track",
            SpawnSettings.KEY, SpawnSettings.INHERITED_KEY, "wgrd_spawn_point_set")


class TagState:
    """Manage exported custom properties."""

    def __init__(self, obj) -> None:
        self._object = obj

    @property
    def object(self):
        return self._object

    def Role(self) -> str:
        return str(self._object.get(KEY_ROLE, "")).strip().lower()

    def Ordinal(self) -> int:
        if self.Role() == "track_slot" and KEY_TRACK_SLOT in self._object:
            return int(self._object[KEY_TRACK_SLOT]) + 1
        stored = self._object.get(KEY_ORDINAL)
        if stored is None:
            return 0
        return int(stored)

    def Side(self) -> str:
        return str(self._object.get(KEY_SIDE, "")).strip().lower()

    def Lod(self) -> int:
        stored = self._object.get(KEY_LOD)
        if stored is None:
            return -1
        return int(stored)

    def Surface(self) -> str:
        return str(self._object.get(KEY_SURFACE, "")).strip().lower()

    def MuzzleSequence(self) -> int:
        return int(self._object.get(KEY_MUZZLE_SEQUENCE, 0))

    def ValidateMuzzleSequence(self, sequence: int) -> None:
        if (self.Role() != "muzzle" or isinstance(sequence, bool)
                or not isinstance(sequence, int) or sequence < 0 or sequence > 64):
            raise ValueError("Muzzle sequence must be from 1 to 64, or 0 for automatic numbering")
        if sequence and not hasattr(self._object, "type"):
            native = re.fullmatch(r"fx_tourelle([0-9]+)_tir(?:_([0-9]+))?",
                                  self._object.name.casefold())
            if native is not None and (native.group(2) is None or int(native.group(2)) != sequence):
                raise ValueError("Rename the native bone to match its muzzle sequence before changing this tag")

    def ApplyMuzzleSequence(self, sequence: int) -> None:
        self.ValidateMuzzleSequence(sequence)
        self.__WriteOrClear(KEY_MUZZLE_SEQUENCE, sequence or None)
        if sequence:
            self._object.id_properties_ui(KEY_MUZZLE_SEQUENCE).update(
                min=1, max=64, description="Vehicle muzzle sequence within the owning turret")

    def SeedIdentity(self) -> None:
        if KEY_SOURCE not in self._object:
            self._object[KEY_SOURCE] = ""
        if KEY_SUB not in self._object:
            self._object[KEY_SUB] = 0
        self._object.id_properties_ui(KEY_SOURCE).update(
            description="Source across LODs. Blank uses the imported name")
        self._object.id_properties_ui(KEY_SUB).update(
            min=0, max=2147483647, description="Partition within this source and LOD")

    def RemoveIdentity(self) -> None:
        self.__Remove(KEY_SOURCE)
        self.__Remove(KEY_SUB)

    def TrackSlot(self) -> int:
        stored = self._object.get(KEY_TRACK_SLOT)
        return -1 if stored is None else int(stored)

    def ApplyTrackSlot(self, slotNumber: int) -> None:
        self._object[KEY_TRACK_SLOT] = int(slotNumber)

    def DeclareWorldPlacement(self) -> None:
        self._object[KEY_TRANSFORM_SPACE] = "world"

    def Owner(self) -> str:
        return str(self._object.get(KEY_PARENT, "")).strip()

    def CarriesAnything(self) -> bool:
        if any(key in self._object for key in TAG_KEYS) or RotorSettings(self._object).Stated():
            return True
        return len(self.__MaterialKeys()) > 0

    def ApplyRole(self, identifier: str, ordinal: int = 0,
                  side: str = "") -> None:
        """Omit automatic numbers and unspecified sides."""
        self.__Remove(KEY_ATTACHMENT)
        if identifier != "spawn":
            SpawnSettings(self._object).Clear()
        self._object[KEY_ROLE] = identifier
        self.ApplyOrdinal(ordinal)
        self.__WriteOrClear(KEY_TRACK_RUN, TrackRun.OfRole(identifier) or None)
        self.ApplySide(side)
        if identifier != "muzzle":
            self.__Remove(KEY_MUZZLE_SEQUENCE)
        if identifier not in ROTOR_ROLES:
            RotorSettings(self._object).Clear()

    def ApplyOrdinal(self, ordinal: int) -> None:
        role = self.Role()
        maximum = TagCatalog.PositionFor(role).maximum
        if isinstance(ordinal, bool) or not isinstance(ordinal, int) or not 0 <= ordinal <= maximum:
            raise ValueError(f"Number must be from 1 to {maximum}, or 0 for automatic numbering")
        slotNumber = ordinal - 1 if role == "track_slot" and ordinal else None
        self.__WriteOrClear(KEY_TRACK_SLOT, slotNumber)
        self.__WriteOrClear(KEY_ORDINAL, ordinal if 0 < ordinal <= MAX_ORDINAL else None)

    def ApplySide(self, side: str) -> None:
        if side not in {"", "left", "right"}:
            raise ValueError("Side must be Left, Right or Centre")
        self.__WriteOrClear(KEY_SIDE, side or None)

    def ApplyAttachment(self) -> None:
        self.RemoveRole()
        self._object[KEY_ATTACHMENT] = 1

    def ApplyLod(self, tier: int) -> None:
        self._object[KEY_LOD] = int(tier)

    def ApplySurface(self, value: str) -> None:
        """Discard properties from the previous surface."""
        self.__Remove(RECOVERY_DISABLED)
        self._object[KEY_SURFACE] = value
        self.__RemoveMaterialProperties()
        for surfaceProperty in SurfacePropertyCatalog.ForSurface(value):
            self.__SeedMaterialProperty(surfaceProperty)

    def RecoverSurface(self, surface: str, mirror: bool) -> None:
        if KEY_SURFACE in self._object or RECOVERY_DISABLED in self._object:
            return
        for field in SurfacePropertyCatalog.ForSurface(surface):
            if field.key not in self._object:
                self.__SeedMaterialProperty(field)
                if mirror and field.key == "wgrd_mat_mirror":
                    self._object[field.key] = True
        self._object[KEY_SURFACE] = surface

    def Clear(self) -> None:
        if KEY_SURFACE in self._object:
            self._object[RECOVERY_DISABLED] = True
        for key in TAG_KEYS:
            self.__Remove(key)
        self.__RemoveMaterialProperties()
        RotorSettings(self._object).Clear()

    def RemoveFamily(self, family: str) -> None:
        if family == FAMILY_LOD:
            if self.Lod() >= 0:
                self.RemoveLod()
        elif family == FAMILY_SURFACE:
            if self.Surface():
                self.RemoveSurface()
        elif self.Role() or self._object.get(KEY_ATTACHMENT, 0):
            self.RemoveRole()

    def RemoveRole(self) -> None:
        SpawnSettings(self._object).Clear()
        for key in (KEY_ROLE, KEY_ORDINAL, KEY_SIDE, KEY_TRACK_SLOT,
                    KEY_TRACK_RUN, KEY_ATTACHMENT, KEY_MUZZLE_SEQUENCE):
            self.__Remove(key)
        RotorSettings(self._object).Clear()

    def RemoveLod(self) -> None:
        self.__Remove(KEY_LOD)

    def ApplyOwner(self, ownerName: str) -> None:
        self._object[KEY_PARENT] = ownerName

    def RemoveOwner(self) -> None:
        self.__Remove(KEY_PARENT)

    def RemoveSurface(self) -> None:
        self._object[RECOVERY_DISABLED] = True
        self.__Remove(KEY_SURFACE)
        self.__RemoveMaterialProperties()

    def CarriedMaterialKeys(self) -> list:
        return [field for field in SurfacePropertyCatalog.ForSurface(self.Surface())
                if field.key in self._object]

    def Describe(self) -> str:
        attachment = self._object.get(KEY_ATTACHMENT, 0)
        if attachment == 1 or isinstance(attachment, str) and attachment.strip().lower() in {"1", "true"}:
            return "Attachment Position"
        role = TagCatalog.Find(self.Role())
        if role is None:
            return ""
        parts = [role.label]
        side = self.Side()
        ordinal = self.Ordinal()
        if side:
            parts.append(side)
        if ordinal >= FIRST_ORDINAL:
            parts.append(str(ordinal))
        return " ".join(parts)

    def __WriteOrClear(self, key: str, value) -> None:
        if value is None:
            self.__Remove(key)
            return
        self._object[key] = value

    def __Remove(self, key: str) -> None:
        if key in self._object:
            del self._object[key]

    def __MaterialKeys(self) -> list:
        return [key for key in self._object.keys()
                if key.startswith(MATERIAL_PROPERTY_PREFIX)]

    def __RemoveMaterialProperties(self) -> None:
        for key in self.__MaterialKeys():
            del self._object[key]

    def __SeedMaterialProperty(self, surfaceProperty) -> None:
        self._object[surfaceProperty.key] = surfaceProperty.default
        descriptor = self._object.id_properties_ui(surfaceProperty.key)
        if surfaceProperty.IsBoolean():
            descriptor.update(description=surfaceProperty.description)
            return
        descriptor.update(description=surfaceProperty.description,
                          min=surfaceProperty.minimum,
                          max=surfaceProperty.maximum)

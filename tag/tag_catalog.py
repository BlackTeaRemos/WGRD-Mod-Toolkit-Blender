from .position.position_rule import (MAX_ORDINAL, MAX_TRACK_SECTION, SIDE_OPTIONAL,
                                     SIDE_REQUIRED, PositionRule)
from .tag_role import TagRole

SURFACE_GLASS = "glass"
SURFACE_TRACK = "track"
SURFACES = {SURFACE_GLASS: "Glass", SURFACE_TRACK: "Track Surface"}
LOD_TIERS = (0, 1, 2, 3)

UNPOSITIONED = PositionRule()
NUMBERED_MOUNT = PositionRule(8)
WHEEL = PositionRule(20, SIDE_REQUIRED)
SIDED = PositionRule(sidePolicy=SIDE_REQUIRED)
OPTIONALLY_SIDED = PositionRule(sidePolicy=SIDE_OPTIONAL)
TRACK_SECTION = PositionRule(64, SIDE_REQUIRED, maximum=MAX_TRACK_SECTION)
HARDPOINT = PositionRule(12)
SPAWN = PositionRule(MAX_ORDINAL, requiresNumber=True)

# Order determines filter indices and colors
ROLES = (
    TagRole("hull", "Hull"),
    TagRole("turret", "Turret", NUMBERED_MOUNT),
    TagRole("gun_mount", "Gun Mount", NUMBERED_MOUNT),
    TagRole("barrel", "Gun Barrel", NUMBERED_MOUNT),
    TagRole("muzzle", "Muzzle", NUMBERED_MOUNT, isMarker=True),
    TagRole("wheel", "Road Wheel", WHEEL),
    TagRole("suspension", "Suspension Arm", WHEEL),
    TagRole("track", "Track", SIDED),
    TagRole("track_upper", "Upper Track Run", SIDED),
    TagRole("track_lower", "Lower Track Run", SIDED),
    TagRole("track_slot", "Track Section", TRACK_SECTION),
    TagRole("radar", "Radar"),
    TagRole("rotor", "Rotor", PositionRule(4)),
    TagRole("propeller", "Propeller", PositionRule(8)),
    TagRole("yaw", "Rudder"),
    TagRole("pitch", "Elevator", OPTIONALLY_SIDED),
    TagRole("roll", "Aileron", OPTIONALLY_SIDED),
    TagRole("landing_gear", "Landing Gear", PositionRule(6)),
    TagRole("wing", "Wing", SIDED),
    TagRole("hardpoint_aa", "Anti-Air Hardpoint", HARDPOINT, isMarker=True),
    TagRole("hardpoint_as", "Anti-Surface Hardpoint", HARDPOINT, isMarker=True),
    TagRole("missile_socket", "Missile Socket", PositionRule(30), isMarker=True),
    TagRole("weapon", "Carried Weapon", PositionRule(2)),
    TagRole("pilot", "Crew Position", PositionRule(6), isMarker=True),
    TagRole("static_root", "Static Root"),
    TagRole("exhaust", "Engine Exhaust", PositionRule(8), isEffect=True),
    TagRole("flare", "Countermeasures", isEffect=True),
    TagRole("vortex", "Wingtip Trail", SIDED, isEffect=True),
    TagRole("ground_dust", "Ground Dust", PositionRule(8, SIDE_REQUIRED), isEffect=True),
    TagRole("stress", "Damage Point", PositionRule(6), isEffect=True),
    TagRole("water", "Waterline", isEffect=True),
    TagRole("fx", "Effect Position", PositionRule(30), isEffect=True),
    TagRole("spawn", "Spawn Point", SPAWN, isEffect=True),
)

ROLES_BY_ID = {role.identifier: role for role in ROLES}
PARTS = tuple(role for role in ROLES if not role.isEffect)
EFFECTS = tuple(role for role in ROLES if role.isEffect)
GUN_CHAIN_ROLES = ("gun_mount", "barrel", "muzzle")
ASSEMBLY_ROLES = ("hull", "turret", "radar", "rotor", "propeller", "wing",
                  "yaw", "pitch", "roll", "landing_gear", "weapon", "static_root")


class TagCatalog:
    @staticmethod
    def Find(identifier: str) -> TagRole | None:
        return ROLES_BY_ID.get(identifier)

    @staticmethod
    def PositionFor(identifier: str) -> PositionRule:
        role = TagCatalog.Find(identifier)
        return role.position if role is not None else UNPOSITIONED

    @staticmethod
    def StartsAssembly(identifier: str) -> bool:
        return identifier in ASSEMBLY_ROLES

    @staticmethod
    def NeedsOrdinalOwner(identifier: str) -> bool:
        return identifier in GUN_CHAIN_ROLES

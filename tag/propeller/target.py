from .settings import RotorSettings, ROTOR_ROLES
from ..tag_state import KEY_ROLE


class RotorTarget:
    @staticmethod
    def Active(context):
        poseBone = getattr(context, "active_pose_bone", None)
        if poseBone is not None:
            return poseBone.bone
        if context.mode == "EDIT_ARMATURE":
            return None
        active = context.active_object
        if active is None or active.type not in {"MESH", "EMPTY"}:
            return None
        if active.get(KEY_ROLE) in ROTOR_ROLES or RotorSettings(active).Stated():
            return active
        name = active.name.casefold()
        if name.startswith(("helice", "rotor", "propeller")):
            return active
        return None

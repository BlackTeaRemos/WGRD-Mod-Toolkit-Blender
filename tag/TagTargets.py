from .export_rig import OBJECT_TYPES


class TagTargets:
    """FBX reads tags from data bones."""

    @staticmethod
    def Active(context):
        if context.mode == "POSE":
            poseBone = context.active_pose_bone
            return poseBone.bone if poseBone is not None else None
        if context.mode == "EDIT_ARMATURE":
            return None
        target = context.active_object
        return target if target is not None and target.type in OBJECT_TYPES else None

    @staticmethod
    def Selected(context) -> list:
        if context.mode == "POSE":
            return [poseBone.bone for poseBone in context.selected_pose_bones or ()]
        if context.mode == "EDIT_ARMATURE":
            return []
        return [target for target in context.selected_objects
                if target.type in OBJECT_TYPES]

    @staticmethod
    def SelectedMeshes(context) -> list:
        return [target for target in TagTargets.Selected(context)
                if getattr(target, "type", "") == "MESH"]

    @staticmethod
    def Position(target, scene):
        if hasattr(target, "matrix_world"):
            return target.matrix_world.translation
        for armature in scene.objects:
            if armature.type == "ARMATURE" and armature.data.as_pointer() == target.id_data.as_pointer():
                return (armature.matrix_world @ target.matrix_local).translation
        raise ValueError("The selected bone has no armature in this scene")

OBJECT_TYPES = {"EMPTY", "MESH", "ARMATURE"}


class ExportRig:
    @staticmethod
    def Exportable(objects) -> list:
        visible = [obj for obj in objects if obj.type in OBJECT_TYPES and obj.visible_get()]
        return ExportRig.__WithDependencies(visible)

    @staticmethod
    def Targets(objects) -> list:
        targets = []
        seen = set()
        for original in objects:
            candidates = [original]
            if getattr(original, "type", "") == "ARMATURE":
                candidates.extend(original.data.bones)
            for target in candidates:
                identity = target.as_pointer()
                if identity not in seen:
                    seen.add(identity)
                    targets.append(target)
        return targets

    @staticmethod
    def __WithDependencies(objects: list) -> list:
        exported = list(objects)
        known = {obj.as_pointer() for obj in exported}
        for obj in objects:
            dependencies = []
            if obj.parent is not None and obj.parent.type == "ARMATURE":
                dependencies.append(obj.parent)
            for modifier in obj.modifiers:
                if modifier.type == "ARMATURE" and modifier.object is not None:
                    dependencies.append(modifier.object)
            for armature in dependencies:
                if armature.as_pointer() in known:
                    continue
                known.add(armature.as_pointer())
                exported.append(armature)
        return exported

    @staticmethod
    def Reconnect(staged, copiesByOriginal: dict) -> None:
        for modifier in staged.modifiers:
            if modifier.type != "ARMATURE" or modifier.object is None:
                continue
            originalTarget = modifier.object
            copiedTarget = copiesByOriginal.get(originalTarget.as_pointer())
            if copiedTarget is None:
                raise ValueError("The exported mesh has no staged armature")
            modifier.object = copiedTarget

from .export_rig import ExportRig
from .tag_state import TagState

ORDINAL_ROOTS = {"turret", "weapon"}


class OwnerIndex:
    def __init__(self, targets) -> None:
        self._byName = {}
        for target in targets:
            self._byName.setdefault(target.name, []).append(target)

    @classmethod
    def ForScene(cls, scene):
        return cls(ExportRig.Targets(scene.objects))

    def Owner(self, target):
        ownerName = TagState(target).Owner()
        parent = target.parent
        if parent is not None and getattr(target, "parent_type", "") == "BONE":
            parent = parent.data.bones.get(target.parent_bone)
        if not ownerName:
            return parent
        owners = self._byName.get(ownerName, ())
        if parent is not None and any(candidate.as_pointer() == parent.as_pointer() for candidate in owners):
            return parent
        if len(owners) != 1:
            raise ValueError(f"{target.name}: owner '{ownerName}' is missing or ambiguous")
        return owners[0]

    def Owners(self, target):
        current = self.Owner(target)
        seen = {target.as_pointer()}
        while current is not None:
            identity = current.as_pointer()
            if identity in seen:
                raise ValueError(f"{target.name}: ownership forms a cycle")
            seen.add(identity)
            yield current
            current = self.Owner(current)

    @staticmethod
    def NumberingOwner(owners):
        for owner in owners:
            if TagState(owner).Role() in ORDINAL_ROOTS:
                return owner
        return None

    def OrdinalRoot(self, target):
        return self.NumberingOwner(self.Owners(target))

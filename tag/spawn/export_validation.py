from ..export_rig import ExportRig
from ..position.position_rule import MAX_ORDINAL
from .settings import SpawnSettings


class SpawnExportValidation:
    @staticmethod
    def Validate(targets) -> None:
        identities = set()
        for target in targets:
            if target.get("wgrd_role") != "spawn":
                if SpawnSettings.KEY in target:
                    raise ValueError(f"{target.name}: spawn categories require a spawn point")
                continue
            try:
                SpawnSettings(target).Validate()
            except ValueError as error:
                raise ValueError(f"{target.name}: {error}") from None
            ordinal = target.get("wgrd_ordinal", 0)
            if isinstance(ordinal, bool) or not isinstance(ordinal, int) or not 1 <= ordinal <= MAX_ORDINAL:
                raise ValueError(f"{target.name}: spawn point number must be 1 to {MAX_ORDINAL}")
            if ordinal in identities:
                raise ValueError(f"{target.name}: duplicate spawn point number {ordinal}")
            identities.add(ordinal)

    @staticmethod
    def IsComplete(sceneObjects, targets) -> bool:
        included = {target.as_pointer() for target in targets}
        return all(target.as_pointer() in included for target in ExportRig.Targets(sceneObjects)
                   if target.get("wgrd_role") == "spawn")

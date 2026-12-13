import re

import bpy
from bpy.app.handlers import persistent

from .tag_catalog import SURFACE_GLASS, SURFACE_TRACK
from .tag_state import KEY_SURFACE, RECOVERY_DISABLED, TagState

SURFACE_SUFFIX = re.compile(
    r"(?:_(vitre|vitres|vitremiroir|chenille)|__(glass|track))(?:[.]\d{3,})?$",
    re.IGNORECASE,
)


class SurfaceRecovery:
    _pending = set()
    _allObjects = False

    @classmethod
    def Enable(cls) -> None:
        if cls.__Updated not in bpy.app.handlers.depsgraph_update_post:
            bpy.app.handlers.depsgraph_update_post.append(cls.__Updated)
            bpy.app.handlers.load_post.append(cls.__Loaded)
        cls.__Loaded(None)

    @classmethod
    def Disable(cls) -> None:
        if cls.__Updated in bpy.app.handlers.depsgraph_update_post:
            bpy.app.handlers.depsgraph_update_post.remove(cls.__Updated)
        if cls.__Loaded in bpy.app.handlers.load_post:
            bpy.app.handlers.load_post.remove(cls.__Loaded)
        if bpy.app.timers.is_registered(cls.__Convert):
            bpy.app.timers.unregister(cls.__Convert)
        cls._pending.clear()
        cls._allObjects = False

    @staticmethod
    @persistent
    def __Loaded(unused) -> None:
        SurfaceRecovery._pending.clear()
        SurfaceRecovery._allObjects = True
        if not bpy.app.timers.is_registered(SurfaceRecovery.__Convert):
            bpy.app.timers.register(SurfaceRecovery.__Convert)

    @staticmethod
    @persistent
    def __Updated(scene, depsgraph) -> None:
        if SurfaceRecovery._allObjects:
            return
        for update in depsgraph.updates:
            target = update.id.original
            if isinstance(target, bpy.types.Object) and target.type == "MESH":
                if KEY_SURFACE not in target and RECOVERY_DISABLED not in target:
                    SurfaceRecovery._pending.add(target.name)
        if SurfaceRecovery._pending and not bpy.app.timers.is_registered(SurfaceRecovery.__Convert):
            bpy.app.timers.register(SurfaceRecovery.__Convert)

    @staticmethod
    def __Convert() -> None:
        pending = SurfaceRecovery._pending
        SurfaceRecovery._pending = set()
        if SurfaceRecovery._allObjects:
            targets = bpy.data.objects
        else:
            targets = (bpy.data.objects.get(name) for name in pending)
        SurfaceRecovery._allObjects = False
        for target in targets:
            if target is not None and target.type == "MESH" and target.is_editable:
                SurfaceRecovery.Recover(target)

    @staticmethod
    def Recover(target) -> None:
        if KEY_SURFACE in target or RECOVERY_DISABLED in target:
            return
        markers = set()
        for slot in target.material_slots:
            if slot.material is None:
                return
            match = SURFACE_SUFFIX.search(slot.material.name)
            if match is None:
                return
            markers.add((match.group(1) or match.group(2)).lower())
        if not markers:
            return
        tracks = {"chenille", "track"}
        if markers <= tracks:
            surface = SURFACE_TRACK
        elif markers.isdisjoint(tracks):
            surface = SURFACE_GLASS
        else:
            return
        if "vitremiroir" in markers and len(markers) > 1:
            return
        TagState(target).RecoverSurface(surface, "vitremiroir" in markers)

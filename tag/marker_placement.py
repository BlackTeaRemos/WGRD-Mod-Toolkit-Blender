from contextlib import contextmanager

import bpy

from .tag_state import TagState

MARKER_SIZE = 0.25


class MarkerPlacement:
    def __init__(self, context, owner, activeBone) -> None:
        self._context = context
        self._owner = owner
        self._ownerName = owner.name if owner is not None else ""
        self.transform = context.scene.cursor.matrix.copy()
        if owner is not None and owner.type == "ARMATURE":
            if activeBone is None:
                roots = [bone for bone in owner.data.bones if bone.parent is None]
                if len(roots) != 1:
                    raise ValueError("Select a parent bone")
                activeBone = roots[0]
            self._ownerName = activeBone.name

    @contextmanager
    def Create(self, name, collection, display):
        marker = bpy.data.objects.new(name, None)
        try:
            marker.empty_display_type = display
            marker.empty_display_size = MARKER_SIZE
            state = TagState(marker)
            if self._owner is not None:
                marker.parent = self._owner
                if self._owner.type == "ARMATURE":
                    marker.parent_type = "BONE"
                    marker.parent_bone = self._ownerName
                state.ApplyOwner(self._ownerName)
            marker.matrix_world = self.transform
            yield state
            collection.objects.link(marker)
            for selected in list(self._context.selected_objects):
                selected.select_set(False)
            self._context.view_layer.update()
            marker.select_set(True)
            self._context.view_layer.objects.active = marker
        except Exception:
            bpy.data.objects.remove(marker, do_unlink=True)
            raise

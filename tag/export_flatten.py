
import bpy

from .export_tag_mint import ExportTagMinter
from .export_rig import ExportRig

STASH_SUFFIX = "__wgrd_stash"


class ExportFlattener:
    """Stage world-space copies while preserving armatures and mesh weights.
    Reconnect modifiers to staged rigs and mark world-space tags to avoid double transforms.
    """

    def __init__(self, originals: list) -> None:
        self._originals = originals
        self._copies = []
        self._stashedNames = []
        self._armatureData = []

    def Build(self, context) -> list:
        minter = ExportTagMinter(self._originals)
        stagedPairs = [(original, self.__Stage(context, original))
                        for original in self._originals]
        copiesByOriginal = {original.as_pointer(): staged
                            for original, staged in stagedPairs}
        for original, staged in stagedPairs:
            ExportRig.Reconnect(staged, copiesByOriginal)
            minter.MintMissing(staged, original)
        for original, staged in stagedPairs:
            self.__LendName(original, staged)
        return self._copies

    def Discard(self) -> None:
        for copy in self._copies:
            bpy.data.objects.remove(copy, do_unlink=True)
        self._copies = []
        for armature in self._armatureData:
            bpy.data.armatures.remove(armature)
        self._armatureData = []
        for original, name in self._stashedNames:
            original.name = name
        self._stashedNames = []

    def __Stage(self, context, original):
        placement = original.matrix_world.copy()
        staged = original.copy()
        self._copies.append(staged)
        if original.type == "ARMATURE":
            armature = original.data.copy()
            self._armatureData.append(armature)
            staged.data = armature
        staged.parent = None
        staged.matrix_parent_inverse.identity()
        staged.matrix_world = placement
        context.scene.collection.objects.link(staged)
        staged.hide_viewport = False
        staged.hide_select = False
        staged.hide_set(False)
        return staged

    def __LendName(self, original, staged) -> None:
        name = original.name
        self._stashedNames.append((original, name))
        original.name = name + STASH_SUFFIX
        staged.name = name

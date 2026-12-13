import re

from .export_rig import ExportRig

from .tag_state import TagState

LOD_MARKER = re.compile(r"_lod(\d+)", re.IGNORECASE)
TRACK_SLOT_MARKER = re.compile(r"^trackslot_(\d+)(?:$|[_\.])", re.IGNORECASE)


class ExportTagMinter:
    """Infer missing tags before flattening."""

    def __init__(self, exportedOriginals: list) -> None:
        self._exportedNames = {target.name for target in ExportRig.Targets(exportedOriginals)}

    def MintMissing(self, staged, original) -> None:
        state = TagState(staged)
        state.DeclareWorldPlacement()
        self.__MintTrackSlot(state, original)
        self.__MintOwner(state, original)
        self.__MintLod(state, original)

    def __MintTrackSlot(self, state, original) -> None:
        if state.TrackSlot() >= 0:
            return
        candidates = [original.name]
        if original.parent_type == "BONE":
            candidates.append(original.parent_bone)
        for name in candidates:
            matched = TRACK_SLOT_MARKER.search(name)
            if matched is not None:
                state.ApplyTrackSlot(int(matched.group(1)))
                return

    def __MintOwner(self, state, original) -> None:
        if state.Owner():
            return
        if original.parent_type == "BONE" \
                and original.parent_bone in self._exportedNames:
            state.ApplyOwner(original.parent_bone)
            return
        ancestor = original.parent
        while ancestor is not None:
            if ancestor.name in self._exportedNames:
                state.ApplyOwner(ancestor.name)
                return
            ancestor = ancestor.parent

    def __MintLod(self, state, original) -> None:
        if state.Lod() >= 0:
            return
        marked = LOD_MARKER.search(original.name)
        if marked is None:
            return
        state.ApplyLod(int(marked.group(1)))

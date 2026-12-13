from .assign_owner_operator import WGRD_OT_assign_owner
from .clear_owner_operator import WGRD_OT_clear_owner
from .export_rig import ExportRig
from .tag_state import TagState


class OwnershipSection:
    @staticmethod
    def Draw(layout, context, state) -> None:
        header, body = layout.panel("wgrd_tag_structure", default_closed=True)
        header.label(text="Belongs To")
        if body is None:
            return
        if state is not None and state.Owner():
            body.label(text=f"Owner: {state.Owner()}", icon="LINKED")
        row = body.row(align=True)
        row.operator(WGRD_OT_assign_owner.bl_idname, icon="LINKED")
        row.operator(WGRD_OT_clear_owner.bl_idname, icon="UNLINKED")

        membersByOwner = {}
        for target in ExportRig.Targets(context.scene.objects):
            owner = TagState(target).Owner()
            if owner:
                membersByOwner.setdefault(owner, []).append(target.name)
        if not membersByOwner:
            return
        owned = {name for members in membersByOwner.values() for name in members}
        column = body.column(align=True)
        for root in sorted(membersByOwner.keys() - owned):
            OwnershipSection.__DrawBranch(column, membersByOwner, root, 0)

    @staticmethod
    def __DrawBranch(column, membersByOwner, name: str, depth: int) -> None:
        if depth > len(membersByOwner):
            return
        icon = "OUTLINER_OB_GROUP_INSTANCE" if depth == 0 else "DOT"
        column.label(text="    " * depth + name, icon=icon)
        for member in sorted(membersByOwner.get(name, [])):
            OwnershipSection.__DrawBranch(column, membersByOwner, member, depth + 1)

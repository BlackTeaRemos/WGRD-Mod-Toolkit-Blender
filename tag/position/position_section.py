from ...catalog.ui_text import UiText
from .position_rule import SIDE_LEFT, SIDE_RIGHT
from ..tag_state import KEY_MUZZLE_SEQUENCE, TagState
from ..set_muzzle_sequence_operator import WGRD_OT_set_muzzle_sequence
from ..owner_index import OwnerIndex
from ..tag_catalog import TagCatalog
from .position_census import PositionCensus
from .set_ordinal_operator import WGRD_OT_set_ordinal
from .set_side_operator import SIDE_CENTRE, SIDE_CENTRE_CHOICE, WGRD_OT_set_side
from .position_slot import PositionSlot

ORDINAL_COLUMNS = 6
SHORTCUT_COUNT = 18
HOLDER_SEPARATOR = ", "


class PositionSection:

    @staticmethod
    def Draw(layout, context, state) -> None:
        active = state.object
        rule = TagCatalog.PositionFor(state.Role())
        if not rule.TakesSide() and not rule.TakesOrdinal():
            return
        owner = None
        try:
            if state.Role() == "muzzle":
                owner = OwnerIndex.ForScene(context.scene).OrdinalRoot(active)
            if owner is None:
                census = PositionCensus(context.scene, excluded=(active,))
                held = PositionSlot.Of(state)
                if rule.TakesSide():
                    PositionSection.__DrawSides(layout, rule, census, held)
                if rule.TakesOrdinal():
                    PositionSection.__DrawOrdinals(layout, rule, census, held)
                PositionSection.__DrawClash(layout, census, held)
            else:
                number = TagState(owner).Ordinal()
                layout.label(text=f"Number from {owner.name}: {number or 'Automatic'}")
                if state.Ordinal():
                    entry = layout.operator(WGRD_OT_set_ordinal.bl_idname, text="Inherit Number")
                    entry.ordinal = 0
        except ValueError as error:
            layout.label(text=str(error), icon="ERROR")
            return
        if state.Role() == "muzzle":
            PositionSection.__DrawMuzzleSequence(layout, active, owner)

    @staticmethod
    def __DrawMuzzleSequence(layout, active, owner) -> None:
        if owner is not None and TagState(owner).Role() == "weapon":
            if KEY_MUZZLE_SEQUENCE in active:
                remove = layout.operator(WGRD_OT_set_muzzle_sequence.bl_idname,
                                         text="Remove Vehicle Muzzle Sequence", icon="X")
                remove.sequence = 0
            return
        row = layout.row(align=True)
        if KEY_MUZZLE_SEQUENCE in active:
            row.prop(active, f'["{KEY_MUZZLE_SEQUENCE}"]', text="Muzzle Sequence")
            remove = row.operator(WGRD_OT_set_muzzle_sequence.bl_idname, text="", icon="X")
            remove.sequence = 0
        else:
            row.operator_context = "INVOKE_DEFAULT"
            row.operator(WGRD_OT_set_muzzle_sequence.bl_idname, text="Muzzle Sequence: Automatic")

    @staticmethod
    def __DrawSides(layout, rule, census, held) -> None:
        row = layout.row(align=True)
        choices = [(SIDE_LEFT, UiText.TAG_SIDE_LEFT),
                   (SIDE_RIGHT, UiText.TAG_SIDE_RIGHT)]
        if rule.AllowsCentre():
            choices.append((SIDE_CENTRE_CHOICE, UiText.TAG_SIDE_CENTRE))
        for value, label in choices:
            stated = SIDE_CENTRE if value == SIDE_CENTRE_CHOICE else value
            candidate = held.WithSide(stated)
            cell = row.row(align=True)
            cell.alert = census.IsTaken(candidate) and candidate != held
            entry = cell.operator(WGRD_OT_set_side.bl_idname, text=label,
                                  depress=(candidate == held))
            entry.side = value

    @staticmethod
    def __DrawOrdinals(layout, rule, census, held) -> None:
        grid = layout.grid_flow(row_major=True, columns=ORDINAL_COLUMNS,
                                even_columns=True, align=True)
        offered = list(range(1, min(rule.shortcutCount, SHORTCUT_COUNT) + 1))
        if held.ordinal not in offered:
            offered.append(held.ordinal)
        edit = layout.row(align=True)
        edit.operator_context = "INVOKE_DEFAULT"
        edit.operator(WGRD_OT_set_ordinal.bl_idname, text="Number…")
        if not rule.requiresNumber:
            automatic = layout.operator(WGRD_OT_set_ordinal.bl_idname, text="Automatic")
            automatic.ordinal = 0
        for ordinal in offered:
            candidate = held.WithOrdinal(ordinal)
            cell = grid.row(align=True)
            cell.alert = census.IsTaken(candidate) and candidate != held
            entry = cell.operator(WGRD_OT_set_ordinal.bl_idname,
                                  text=str(ordinal),
                                  depress=(candidate == held))
            entry.ordinal = ordinal

    @staticmethod
    def __DrawClash(layout, census, held) -> None:
        holders = census.HoldersOf(held)
        if not holders:
            return
        row = layout.row()
        row.alert = True
        names = HOLDER_SEPARATOR.join(sorted(holders))
        row.label(text=f"Also used by {names}", icon="ERROR")

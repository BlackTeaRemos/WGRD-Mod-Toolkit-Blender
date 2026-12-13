from .settings import SpawnSettings
from .category_operator import WGRD_OT_toggle_spawn_category


class SpawnSection:
    @staticmethod
    def Draw(layout, state) -> None:
        if state.Role() != "spawn":
            return
        layout.label(text="Reinforcement Categories")
        try:
            mask = SpawnSettings(state.object).Mask()
        except ValueError:
            return
        categories = layout.row(align=True)
        for category, label in SpawnSettings.CATEGORIES:
            choice = categories.operator(WGRD_OT_toggle_spawn_category.bl_idname,
                                         text=label, depress=bool(mask & category))
            choice.category = category

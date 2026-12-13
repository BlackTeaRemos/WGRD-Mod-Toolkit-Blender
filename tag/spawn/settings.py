class SpawnSettings:
    KEY = "wgrd_spawn_categories"
    INHERITED_KEY = "wgrd_spawn_categories_inherited"
    CATEGORIES = ((1, "Ground"), (2, "Helicopter"), (4, "Aircraft"), (8, "Naval"))
    ALL_CATEGORIES = 15

    def __init__(self, target):
        self._target = target

    def Mask(self) -> int:
        value = self._target.get(self.KEY, 0)
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValueError("Spawn categories must be a category mask")
        return value

    def Toggle(self, category: int) -> None:
        if category not in {value for value, label in self.CATEGORIES}:
            raise ValueError("Unknown spawn category")
        self._target[self.KEY] = self.Mask() ^ category
        if self.INHERITED_KEY in self._target:
            del self._target[self.INHERITED_KEY]

    def Clear(self) -> None:
        if self.INHERITED_KEY in self._target:
            del self._target[self.INHERITED_KEY]
        if self.KEY in self._target:
            del self._target[self.KEY]

    def Validate(self) -> None:
        mask = self.Mask()
        if mask <= 0 or mask & ~self.ALL_CATEGORIES:
            raise ValueError("Choose at least one valid spawn category")

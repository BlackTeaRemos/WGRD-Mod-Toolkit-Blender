import math

from ...catalog.rotor_text import RotorText
from .choices.blade_inference import RotorBladeInference

ROTOR_PREFIX = "wgrd_rotor_"
AXIS_KEY = "wgrd_rotor_axis"
RPM_KEY = "wgrd_rotor_rpm"
BLADES_KEY = "wgrd_rotor_blades_bone"
BLUR_KEY = "wgrd_rotor_blur_action"
BLADE_COUNT_KEY = "wgrd_rotor_blade_count"
BLUR_LENGTH_KEY = "wgrd_rotor_blur_length"
BLUR_COUNT_KEY = "wgrd_rotor_blur_count"
ROTOR_ROLES = {"rotor", "propeller"}
MAX_RPM = 3.4028234663852886e38
SLIDER_RPM = 6000.0
GENERATED_BLUR = "GENERATED_ROTOR_BLUR"
DEFAULT_BLUR_LENGTH = 1419
MAX_DIMENSION = 2147483647
DIMENSIONS = {
    BLADE_COUNT_KEY: (RotorText.BLADE_COUNT, RotorText.BLADE_COUNT_DESCRIPTION, 8),
    BLUR_LENGTH_KEY: (RotorText.BLUR_LENGTH, RotorText.BLUR_LENGTH_DESCRIPTION, 5000),
    BLUR_COUNT_KEY: (RotorText.BLUR_COUNT, RotorText.BLUR_COUNT_DESCRIPTION, 8),
}


class RotorSettings:
    def __init__(self, target):
        self._target = target

    def Stated(self) -> bool:
        return any(key.startswith(ROTOR_PREFIX) for key in self._target.keys())

    def Seed(self) -> None:
        inferredBlades = ""
        if BLADES_KEY not in self._target and BLUR_KEY not in self._target:
            inferredBlades = RotorBladeInference.Infer(self._target)
        for key, value, description in (
                (AXIS_KEY, "X", RotorText.AXIS_DESCRIPTION),
                (RPM_KEY, 600.0, RotorText.RPM_DESCRIPTION),
                (BLADES_KEY, inferredBlades, RotorText.BLADES_DESCRIPTION),
                (BLUR_KEY, GENERATED_BLUR if inferredBlades else "", RotorText.BLUR_DESCRIPTION)):
            if key not in self._target:
                self._target[key] = value
            if key == RPM_KEY and isinstance(self._target[key], (int, float)):
                self._target[key] = float(self._target[key])
            descriptor = self._target.id_properties_ui(key)
            descriptor.update(description=description)
            if key == RPM_KEY and isinstance(self._target[key], float):
                descriptor.update(min=-MAX_RPM, max=MAX_RPM,
                                  soft_min=-SLIDER_RPM, soft_max=SLIDER_RPM)
        for key, (_, description, sliderMaximum) in DIMENSIONS.items():
            if key not in self._target:
                self._target[key] = DEFAULT_BLUR_LENGTH if key == BLUR_LENGTH_KEY and inferredBlades else 0
            descriptor = self._target.id_properties_ui(key)
            descriptor.update(description=description)
            if isinstance(self._target[key], int):
                descriptor.update(min=0, max=MAX_DIMENSION, soft_min=0, soft_max=sliderMaximum)

    def Axis(self) -> str:
        return str(self._target.get(AXIS_KEY, "X")).strip().upper()

    def SetAxis(self, axis: str) -> None:
        if axis not in {"X", "Y", "Z"}:
            raise ValueError(RotorText.INVALID_AXIS)
        self.Seed()
        self._target[AXIS_KEY] = axis

    def BladesBone(self) -> str:
        return str(self._target.get(BLADES_KEY, "")).strip()

    def SetBladesBone(self, name: str) -> None:
        if name and name.casefold() == self._target.name.casefold():
            raise ValueError(RotorText.SAME_BONE)
        self.Seed()
        self._target[BLADES_KEY] = name
        if name and not self.BlurAction():
            self.SetBlurAction(GENERATED_BLUR)
        if not name:
            self._target[BLUR_KEY] = ""
            self._target[BLUR_LENGTH_KEY] = 0
            self._target[BLUR_COUNT_KEY] = 0

    def BlurAction(self) -> str:
        return str(self._target.get(BLUR_KEY, "")).strip()

    def SetBlurAction(self, action: str) -> None:
        if action and any(not token.strip() for token in action.split(";")):
            raise ValueError(RotorText.EMPTY_TOKEN)
        self.Seed()
        self._target[BLUR_KEY] = action
        if action == GENERATED_BLUR:
            if not self._target[BLUR_LENGTH_KEY]:
                self._target[BLUR_LENGTH_KEY] = DEFAULT_BLUR_LENGTH
        if not action:
            self._target[BLADES_KEY] = ""
            self._target[BLUR_LENGTH_KEY] = 0
            self._target[BLUR_COUNT_KEY] = 0

    def Validate(self) -> None:
        for key in DIMENSIONS:
            value = self._target.get(key, 0)
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(RotorText.INVALID_DIMENSIONS)
            if not math.isfinite(value) or value < 0 or value > MAX_DIMENSION or int(value) != value:
                raise ValueError(RotorText.INVALID_DIMENSIONS)
        if (self._target.get(BLUR_LENGTH_KEY, 0) or self._target.get(BLUR_COUNT_KEY, 0)) and not self.BlurAction():
            raise ValueError(RotorText.DIMENSIONS_REQUIRE_BLUR)
        if self.BlurAction() == GENERATED_BLUR and not self._target.get(BLUR_LENGTH_KEY, 0):
            raise ValueError(RotorText.GENERATED_LENGTH_REQUIRED)
        if self.Axis() not in {"X", "Y", "Z"}:
            raise ValueError(RotorText.INVALID_AXIS)
        try:
            speed = float(self._target.get(RPM_KEY, 600.0))
        except (TypeError, ValueError):
            raise ValueError(RotorText.INVALID_RPM) from None
        if not math.isfinite(speed) or abs(speed) > MAX_RPM:
            raise ValueError(RotorText.INVALID_RPM)
        blades = self.BladesBone()
        action = self.BlurAction()
        if bool(blades) != bool(action):
            raise ValueError(RotorText.INVALID_BLUR)
        if action and any(not token.strip() for token in action.split(";")):
            raise ValueError(RotorText.EMPTY_TOKEN)
        if blades and blades.casefold() == self._target.name.casefold():
            raise ValueError(RotorText.SAME_BONE)

    def Clear(self) -> None:
        for key in list(self._target.keys()):
            if key.startswith(ROTOR_PREFIX):
                del self._target[key]


UPPER = "upper"
LOWER = "lower"


class TrackRun:
    """Maps track-run palette roles onto exported values."""

    @staticmethod
    def OfRole(identifier: str) -> str:
        if identifier == "track_upper":
            return UPPER
        if identifier == "track_lower":
            return LOWER
        return ""

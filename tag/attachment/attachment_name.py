class AttachmentName:
    @staticmethod
    def Validate(name: str, targets, *, existing: bool) -> None:
        if not name.strip() or len(name.encode("utf-8")) > 63 or any(
                ord(character) < 32 for character in name):
            raise ValueError(f"Attachment {name!r} needs 1 to 63 UTF-8 bytes without control characters")
        folded = name.casefold()
        if folded.startswith("trackslot_"):
            raise ValueError(f"Attachment '{name}' uses the reserved trackslot_ prefix")
        matches = sum(target.name.casefold() == folded for target in targets)
        expected = 1 if existing else 0
        if matches != expected:
            raise ValueError(f"Attachment name '{name}' must be unique")

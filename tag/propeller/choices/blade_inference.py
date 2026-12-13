class RotorBladeInference:
    @staticmethod
    def Infer(target) -> str:
        candidates = []
        for child in getattr(target, "children", ()):
            name = child.name.casefold()
            if name.startswith(("helice_ls_", "blade", "pale")):
                candidates.append(child.name)
        if len(candidates) == 1:
            return candidates[0]
        return ""

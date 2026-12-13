import bpy

VARIANT_SEPARATOR = "__"


class SurfaceMaterialSplit:

    @staticmethod
    def EnsureOwnMaterials(obj, surface: str) -> int:
        split = 0
        for slot in obj.material_slots:
            material = slot.material
            if material is None:
                continue
            variantName = material.name + VARIANT_SEPARATOR + surface
            if material.name.endswith(VARIANT_SEPARATOR + surface):
                continue
            variant = bpy.data.materials.get(variantName)
            if variant is None:
                if not SurfaceMaterialSplit.__IsShared(material):
                    material.name = variantName
                    continue
                variant = material.copy()
                variant.name = variantName
                split += 1
            slot.material = variant
        return split

    @staticmethod
    def __IsShared(material) -> bool:
        held = material.users
        if material.use_fake_user:
            held -= 1
        return held > 1

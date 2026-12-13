import bpy
import gpu
from gpu_extras.batch import batch_for_shader

from ..tag_catalog import TagCatalog
from ..tag_state import TagState
from .tag_view_batch_cache import TagViewBatchCache
from .tag_view_palette import TagViewPalette
from .tag_view_settings import VIEW_GROUP, VIEW_OFF

MESH_TYPE = "MESH"
SETTINGS_ATTRIBUTE = "wgrd_tag_view"
MARKER_SIZE = 9.0


class TagViewOverlay:

    _handle = None

    @classmethod
    def Enable(cls) -> None:
        if cls._handle is not None:
            return
        cls._handle = bpy.types.SpaceView3D.draw_handler_add(
            cls.__Draw, (), "WINDOW", "POST_VIEW")

    @classmethod
    def Disable(cls) -> None:
        if cls._handle is None:
            return
        bpy.types.SpaceView3D.draw_handler_remove(cls._handle, "WINDOW")
        cls._handle = None

    @staticmethod
    def __Draw() -> None:
        mode = TagViewOverlay.__ActiveMode()
        if mode == VIEW_OFF:
            return
        shader = gpu.shader.from_builtin("UNIFORM_COLOR")
        shader.bind()
        gpu.state.blend_set("ALPHA")
        gpu.state.depth_test_set("LESS_EQUAL")
        try:
            owner_names = TagViewOverlay.__OwnerNames() \
                if mode == VIEW_GROUP else frozenset()
            for subject in bpy.context.scene.objects:
                TagViewOverlay.__DrawObject(shader, subject, mode, owner_names)
        finally:
            # Restore shared GPU state
            gpu.state.blend_set("NONE")
            gpu.state.depth_test_set("NONE")
            gpu.state.point_size_set(1.0)

    @staticmethod
    def __ActiveMode() -> str:
        settings = getattr(bpy.context.scene, SETTINGS_ATTRIBUTE, None)
        if settings is None:
            return VIEW_OFF
        return settings.mode

    @staticmethod
    def __OwnerNames() -> frozenset:
        return frozenset(
            TagState(subject).Owner()
            for subject in bpy.context.scene.objects
            if TagState(subject).Owner())

    @staticmethod
    def __GroupColorOf(subject, owner_names: frozenset):
        """Stop at the nearest assembly."""
        if not TagState(subject).Owner() and subject.name not in owner_names:
            return None
        seen = set()
        current = subject
        while current.name not in seen:
            seen.add(current.name)
            if TagCatalog.StartsAssembly(TagState(current).Role()):
                break
            above = bpy.data.objects.get(TagState(current).Owner())
            if above is None:
                break
            current = above
        return TagViewPalette.GroupColor(current.name)

    @staticmethod
    def __DrawObject(shader, subject, mode: str, owner_names: frozenset) -> None:
        if not subject.visible_get():
            return
        color = TagViewOverlay.__GroupColorOf(subject, owner_names) \
            if mode == VIEW_GROUP \
            else TagViewPalette.ColorFor(mode, TagState(subject))
        if color is None:
            return
        if subject.type == MESH_TYPE:
            TagViewOverlay.__DrawFill(shader, subject, color)
            return
        TagViewOverlay.__DrawMarker(shader, subject, color)

    @staticmethod
    def __DrawFill(shader, subject, color) -> None:
        batch = TagViewBatchCache.BatchFor(subject.data, shader)
        if batch is None:
            return
        with gpu.matrix.push_pop():
            gpu.matrix.multiply_matrix(subject.matrix_world)
            shader.uniform_float("color", color)
            batch.draw(shader)

    @staticmethod
    def __DrawMarker(shader, subject, color) -> None:
        position = subject.matrix_world.translation
        gpu.state.point_size_set(MARKER_SIZE)
        shader.uniform_float("color", color)
        batch = batch_for_shader(shader, "POINTS", {"pos": [position]})
        batch.draw(shader)

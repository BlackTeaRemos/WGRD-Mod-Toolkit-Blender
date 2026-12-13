
import bpy
from bpy.app.handlers import persistent
from gpu_extras.batch import batch_for_shader


class TagViewBatchCache:
    """Share mesh-local batches between instances and colors
    """

    _batches = {}
    _watching = False

    @classmethod
    def Enable(cls) -> None:
        if cls._watching:
            return
        bpy.app.handlers.depsgraph_update_post.append(cls.__OnDepsgraphUpdate)
        bpy.app.handlers.load_post.append(cls.__OnFileLoad)
        cls._watching = True

    @classmethod
    def Disable(cls) -> None:
        if not cls._watching:
            return
        if cls.__OnDepsgraphUpdate in bpy.app.handlers.depsgraph_update_post:
            bpy.app.handlers.depsgraph_update_post.remove(
                cls.__OnDepsgraphUpdate)
        if cls.__OnFileLoad in bpy.app.handlers.load_post:
            bpy.app.handlers.load_post.remove(cls.__OnFileLoad)
        cls._batches = {}
        cls._watching = False

    @classmethod
    def BatchFor(cls, mesh, shader):
        held = cls._batches.get(mesh.name)
        if held is not None:
            return held if held is not cls._EMPTY else None
        built = cls.__Build(mesh, shader)
        # An empty mesh caches too, or it would rebuild on every redraw.
        cls._batches[mesh.name] = built if built is not None else cls._EMPTY
        return built

    _EMPTY = object()

    @classmethod
    def __Build(cls, mesh, shader):
        # Read triangle data without writing ID datablocks from the draw callback.
        coordinates = [vertex.co for vertex in mesh.vertices]
        indices = [tuple(triangle.vertices)
                   for triangle in mesh.loop_triangles]
        if not coordinates or not indices:
            return None
        return batch_for_shader(shader, "TRIS", {"pos": coordinates},
                                indices=indices)

    @staticmethod
    @persistent
    def __OnDepsgraphUpdate(scene, depsgraph) -> None:
        for update in depsgraph.updates:
            if isinstance(update.id, bpy.types.Mesh):
                TagViewBatchCache._batches.pop(update.id.name, None)

    @staticmethod
    @persistent
    def __OnFileLoad(filePath) -> None:
        TagViewBatchCache._batches = {}

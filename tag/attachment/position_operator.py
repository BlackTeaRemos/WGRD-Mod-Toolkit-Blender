import bpy

from ..export_rig import ExportRig
from ..marker_placement import MarkerPlacement
from .attachment_name import AttachmentName


class WGRD_OT_add_attachment_position(bpy.types.Operator):
    bl_idname = "wgrd.add_attachment_position"
    bl_label = "Attachment Position"
    bl_description = "Create a named attachment at the 3D cursor"
    bl_options = {"REGISTER", "UNDO"}

    attachmentName: bpy.props.StringProperty(name="Name", default="Attachment")

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)

    @classmethod
    def poll(cls, context):
        return context.mode == "OBJECT"

    def execute(self, context):
        attachmentName = self.attachmentName.strip()
        owner = context.active_object
        try:
            AttachmentName.Validate(attachmentName, ExportRig.Targets(bpy.data.objects), existing=False)
            if owner is None or owner.type not in {"EMPTY", "ARMATURE"}:
                raise ValueError("Select a parent Empty or armature")
            placement = MarkerPlacement(context, owner, getattr(context, "active_bone", None))
            with placement.Create(attachmentName, context.collection, "ARROWS") as state:
                state.ApplyAttachment()
        except (ValueError, RuntimeError) as error:
            self.report({"ERROR"}, str(error))
            return {"CANCELLED"}
        return {"FINISHED"}

# WGRD Mod Toolkit - Blender Extension

[![Support WGRD Mod Toolkit on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/J3Z02A8IZ4)

Requires Blender 4.2 or newer.

## Installing

Download the extension ZIP from [Releases](https://github.com/BlackTeaRemos/WGRD-Mod-Toolkit-Blender/releases).
Drag the ZIP onto a Blender window, or use
`Edit > Preferences > Add-ons > Install from Disk` and pick the zip.

## Using it

Select objects in Object Mode or bones in Pose Mode.

The workflow is select-then-say:

1. **Detail Level** - select the meshes of one LOD and click a tier, or use
   **Detail Level...** for a custom tier
2. **Moving Parts** - select the objects of one kind and click what they are.
   Ordinals and sides can be assigned automatically: sixteen road wheels selected together are numbered from front to back and split left or right based on their position from the centre line
3. **Effect Positions** - role buttons tag selected objects or pose bones
   The adjacent + creates a marker at the 3D cursor
4. **Special Surfaces** - glass and track shade differently in the engine
   Configure related material properties for the selected mesh with surface
5. **Belongs To** - select the members, then the owner last, then click

**Highlight** tints the viewport by one tag family at a time, so what you said
is visible on the model rather than only in the panel.

## Connector missile sockets

Create or select an Empty or pose bone at each launch position. Apply **Missile Socket** in
the **Moving Parts** panel and select its number in the ordinal controls.

## Exporting

**Export Model** writes an FBX. Bear in mind:

- Only visible objects are exported
- Mesh skin weights and referenced armatures are exported
- Existing weights take precedence over track names and tags
- Tracks with no weights are recognized by track names, track-slot ownership, the Track role, or Track Surface
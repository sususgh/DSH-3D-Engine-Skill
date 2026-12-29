# BlenderDA adapter

BlenderDA remains an independent application/repository. This Skill detects a Blender-compatible executable and can run Python scripts with `--background --python`.

## Current support
- Executable discovery via `DSH3D_BLENDER`, PATH, and common install locations.
- Script runner in `tools/dsh3d.py blender-script`.
- Example scene generation at `workflows/blender/create_primitive_scene.py`.

## Not yet verified
The exact BlenderDA branch, exposed Python API, IPC/MCP endpoint, and any custom UI automation hooks must be inspected on the target installation before claiming full BlenderDA control. If BlenderDA diverges from upstream Blender APIs, add a dedicated adapter here rather than assuming compatibility.

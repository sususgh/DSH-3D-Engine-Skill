# BlenderDA adapter

## Repository inspection (2026-12-30)

The connected `sususgh/blenderDA` repository is a full Blender source tree, not merely an add-on package. Its root README describes Blender as the full 3D creation suite and states that Blender as a whole is GPL-3.0; individual files may carry different compatible licenses.

The current `main` branch's `source/blender/blenkernel/BKE_blender_version.h` declares:
- `BLENDER_VERSION 504`
- `BLENDER_VERSION_PATCH 0`
- `BLENDER_VERSION_CYCLE alpha`

This corresponds to **Blender 5.4.0 alpha source metadata**. It does not prove that a matching executable has been built or installed on the user's PC.

## Current integration

This Skill detects a Blender-compatible executable and can run Python scripts with `--background --python`.

- Executable discovery via `DSH3D_BLENDER`, PATH, and common install locations.
- Script runner in `tools/dsh3d.py blender-script`.
- Example scene generation at `workflows/blender/create_primitive_scene.py`.

## Important distinction

A full source repository is not itself a running desktop application. The user must build/install a compatible executable before this Skill can launch it. Detection of a Blender executable also does not prove custom BlenderDA UI automation or MCP/IPC control.

The starter workflow uses Blender's Python API. It must be tested against the actual BlenderDA build. If the user's fork adds custom APIs, inspect and implement those explicitly; do not assume undocumented interfaces.

## Next implementation work

1. Confirm how the user's Windows build is installed and locate its executable.
2. Run the starter scene in a disposable process.
3. Add a dedicated bridge only after identifying a real supported interface (Python API, command server, IPC, or MCP).
4. Keep Blender source and binaries out of this Skill repository; comply with GPL-3.0 and per-file notices when distributing any Blender-derived component.

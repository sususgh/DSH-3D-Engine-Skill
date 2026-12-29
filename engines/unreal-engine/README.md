# Unreal Engine adapter

The user's `UnrealEngineBW` repository was previously inspected. Its `Engine/Build/Build.version` reports Major 5, Minor 9, Patch 0 (UE 5.9.0).

This Skill does not vendor or modify engine source. It detects `UnrealEditor` and provides an Unreal Python example intended to run from an editor session with the Python Editor Script Plugin enabled.

## Requirements
- A compatible Unreal Engine 5.9 installation.
- An existing project supplied by the user.
- Python Editor Script Plugin enabled for editor-side Python automation.
- Explicit project and destination paths.

The example importer is a starting point, not proof of end-to-end import on the user's machine. Validate it against the actual project and editor build.

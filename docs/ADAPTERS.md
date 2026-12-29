# Engine adapter contract

Each adapter should expose four operations:

1. `detect() -> DetectionResult`: executable, version, capabilities, and access status.
2. `validate(project_context) -> ValidationResult`: verify paths, project type/version, permissions, and required plugins.
3. `execute(task, project_context) -> ExecutionResult`: run a bounded operation with timeout and cancellation support.
4. `collect_artifacts() -> list[Artifact]`: return absolute output paths, formats, sizes, and validation status.

## Suggested result schema

```json
{
  "engine": "blenderda",
  "status": "success | partial | blocked | failed",
  "version": "detected version or null",
  "logs": ["..."],
  "artifacts": [
    {"path": "absolute/path/to/asset.glb", "format": "glb", "validated": false}
  ],
  "warnings": ["..."]
}
```

## Safety and reliability
- Never execute arbitrary user-provided shell fragments.
- Resolve and validate all filesystem paths.
- Do not overwrite assets by default.
- Use timeouts and preserve process logs.
- Distinguish executable discovery from actual control capability.
- Do not silently upload local assets to third-party services.
- AI generation adapters must declare model name/version, license, local/cloud execution, hardware requirements, and data handling.

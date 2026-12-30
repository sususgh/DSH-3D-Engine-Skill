# Roadmap

## Phase 1 — usable foundation
- [x] Skill instructions and engine selection policy
- [x] Python CLI for environment detection and task planning
- [x] Blender background script runner
- [x] Blender starter scene example
- [x] Unreal Editor asset import example
- [ ] Verify on the user's Windows 10 machine and actual BlenderDA build

## Phase 2 — reliable desktop control
- [ ] Inspect BlenderDA source/API and implement a dedicated adapter
- [ ] Add persistent job IDs, progress events, cancellation, and logs
- [ ] Add UE project discovery and safe editor automation
- [ ] Add asset manifest and repeatable import/export presets

## Phase 3 — high-quality asset creation
- [ ] Integrate licensed text-to-3D and image-to-3D models
- [ ] Add mesh cleanup, retopology, UV packing, PBR texture workflows
- [ ] Add character topology, hair/garment workflows, rigging and weight validation
- [ ] Add animation generation/retargeting and motion quality checks

## Phase 4 — production readiness
- [ ] Automated tests on Windows and Linux
- [ ] UE 5.9 sample project integration test
- [ ] Performance budgets, LODs, collision, packaging validation
- [ ] Release packaging and dependency/license audit

## Vision-to-model integration

- [x] Define a stable JSON reference packet in the Vision Skill.
- [x] Add a loopback-only HTTP receiver with optional bearer-token protection.
- [x] Validate and persist incoming reference packets as queued jobs.
- [x] Implement a BlenderDA worker that consumes queued jobs and creates a procedural first-pass blockout from structured visual observations.
- [ ] Add image/media retrieval through the DSH-owned attachment service (never copy arbitrary paths or URLs).
- [ ] Compare generated output against reference views and iterate topology/material/shape.
- [ ] Validate the complete workflow on the target Windows 10 machine.

The worker and queue lifecycle are implemented and covered by tests. A real BlenderDA execution on the target Windows 10 machine is still required; this first-pass generator is not photogrammetry or exact image-to-3D reconstruction.

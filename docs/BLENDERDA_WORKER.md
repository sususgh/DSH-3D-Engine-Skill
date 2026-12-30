# BlenderDA vision-reference worker

The worker consumes queued vision reference packets and generates a deterministic first-pass Blender scene.

## Run on Windows

Install BlenderDA/Blender and set its executable path:

    $env:DSH3D_BLENDER = "D:\BlenderDA\blender.exe"
    py -3 tools/blenderda_worker.py --once

Or pass the executable explicitly:

    py -3 tools/blenderda_worker.py --blender "D:\BlenderDA\blender.exe" --once

To continuously watch the queue:

    py -3 tools/blenderda_worker.py --poll-seconds 2

The worker consumes JSON jobs from .dsh3d/reference-jobs/, atomically claims each job, invokes Blender in background mode, and writes a result to <taskId>.result.json. Artifacts are saved under Generated/vision-blockouts/ by default. A worker only processes jobs it successfully claims.

## Current generation level

This is an executable procedural blockout, not a learned image-to-3D reconstruction engine. It reads the structured visual summary and geometry notes and creates generic primitives for broad categories (for example a character blockout with head, torso, arms and legs). It saves a .blend scene and attempts a .glb export when the Blender build includes the glTF exporter.

The model is deliberately a coarse first pass. It does not infer exact dimensions, recover unseen surfaces, perform retopology, generate production PBR textures, rig characters, or compare renderings against source pixels. Those are subsequent milestones and require richer visual geometry data and iterative image comparison.

## Queue states

- queued: waiting for worker.
- processing: claimed by a worker.
- completed: artifact manifest and result JSON saved.
- failed: error recorded in result JSON.

A failed job is not silently retried. Inspect the result, correct the cause, then explicitly requeue it to avoid duplicate or unsafe generation.

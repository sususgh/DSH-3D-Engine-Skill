# Vision reference ingestion

The Skill can receive structured image/video analysis packets from the DSH Vision Skill through a small local HTTP service.

## Start the receiver

    py -3 tools/reference_receiver.py --host 127.0.0.1 --port 8765

Optional bearer-token protection:

    $env:DSH3D_REFERENCE_TOKEN = "use-a-long-random-local-token"
    py -3 tools/reference_receiver.py

The service binds to loopback only. It accepts POST /references, validates the packet, and atomically stores a JSON job in .dsh3d/reference-jobs/. A successful response is an object containing accepted=true and taskId, which is the contract expected by the Vision Skill's HttpModelingSkillBridge.

## Current boundary

This receiver completes the reference-ingestion side of the bridge: it durably queues the visual summary, observed features, geometry/material notes, uncertainty and source attachment references. It does not claim that a 3D mesh has been generated. A modeling worker must consume queued jobs, inspect reference media available to the DSH host, create/adjust a BlenderDA scene, and report artifact paths and validation. The current CLI and sample Blender workflow remain separately usable.

The queue intentionally stores references and metadata, not copies of image/video bytes. Source attachment IDs remain references to the DSH-owned attachment store.

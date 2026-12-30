"""Build a deterministic Blender blockout from a queued DSH vision reference packet."""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path
import bpy
from mathutils import Vector

def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--job", required=True)
    parser.add_argument("--output-dir", required=True)
    return parser.parse_args(argv)

def safe_name(value: str) -> str:
    return (re.sub(r"[^A-Za-z0-9_-]+", "-", value).strip("-") or "reference")[:48]

def packet_text(packet: dict) -> str:
    fields = [packet.get("visualSummary", "")]
    for key in ("observedFeatures", "geometryNotes", "materialAndColorNotes"):
        fields.extend(str(item) for item in packet.get(key, []) if isinstance(item, str))
    return " ".join(fields).lower()

def make_material(name, color):
    material = bpy.data.materials.new(name=name)
    material.diffuse_color = color
    return material

def add_cube(name, location, scale, material):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bevel = obj.modifiers.new(name="Blockout_Bevel", type="BEVEL")
    bevel.width = min(scale) * 0.06
    bevel.segments = 3
    obj.modifiers.new(name="Weighted_Normals", type="WEIGHTED_NORMAL")
    obj.data.materials.append(material)
    return obj

def add_uv_sphere(name, location, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    obj.data.materials.append(material)
    return obj

def build_scene(packet: dict, output_dir: Path, task_id: str) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    text = packet_text(packet)
    primary = make_material("Reference_Base_Material", (0.24, 0.42, 0.72, 1.0))
    secondary = make_material("Reference_Secondary_Material", (0.82, 0.68, 0.42, 1.0))
    dark = make_material("Reference_Detail_Material", (0.08, 0.10, 0.14, 1.0))
    created = []
    if any(word in text for word in ("character", "person", "human", "人物", "角色", "身体", "头部")):
        created.extend([
            add_uv_sphere("Blockout_Head", (0, 0, 2.25), (0.62, 0.58, 0.68), secondary),
            add_cube("Blockout_Torso", (0, 0, 1.25), (0.9, 0.48, 1.15), primary),
            add_cube("Blockout_Left_Arm", (-0.68, 0, 1.35), (0.28, 0.34, 1.0), primary),
            add_cube("Blockout_Right_Arm", (0.68, 0, 1.35), (0.28, 0.34, 1.0), primary),
            add_cube("Blockout_Left_Leg", (-0.25, 0, 0.35), (0.34, 0.42, 0.9), primary),
            add_cube("Blockout_Right_Leg", (0.25, 0, 0.35), (0.34, 0.42, 0.9), primary),
        ])
        if any(word in text for word in ("eye", "eyes", "眼睛", "面部")):
            created.extend([
                add_uv_sphere("Blockout_Eye_L", (-0.22, -0.53, 2.3), (0.07, 0.04, 0.09), dark),
                add_uv_sphere("Blockout_Eye_R", (0.22, -0.53, 2.3), (0.07, 0.04, 0.09), dark),
            ])
    elif any(word in text for word in ("sphere", "round", "球形", "圆形", "圆球")):
        created.append(add_uv_sphere("Blockout_Main_Form", (0, 0, 1), (1, 1, 1), primary))
    else:
        created.append(add_cube("Blockout_Main_Form", (0, 0, 1), (1.6, 1.0, 1.0), primary))
        if any(word in text for word in ("handle", "杆", "把手", "长条")):
            created.append(add_cube("Blockout_Secondary_Form", (0, 0, 1.9), (0.25, 0.25, 1.2), secondary))
    ground = add_cube("Blockout_Ground_Reference", (0, 0, -0.08), (4.5, 4.5, 0.12), dark)
    ground.hide_render = True
    bpy.ops.object.camera_add(location=(5, -8, 5))
    camera = bpy.context.object
    camera.name = "Blockout_Camera"
    camera.rotation_euler = (Vector((0, 0, 1.2)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = camera
    bpy.ops.object.light_add(type="AREA", location=(3, -4, 6))
    light = bpy.context.object
    light.name = "Blockout_Key_Light"
    light.data.energy = 1200
    light.data.shape = "DISK"
    light.data.size = 5
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    stem = "dsh3d-" + safe_name(task_id)
    blend_path = output_dir / (stem + ".blend")
    glb_path = output_dir / (stem + ".glb")
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    glb_exported, glb_error = False, None
    try:
        bpy.ops.export_scene.gltf(filepath=str(glb_path), export_format="GLB")
        glb_exported = glb_path.is_file() and glb_path.stat().st_size > 0
    except Exception as exc:
        glb_error = str(exc)[:500]
    return {
        "taskId": task_id, "status": "completed", "generator": "blenderda-reference-blockout",
        "blendPath": str(blend_path), "glbPath": str(glb_path) if glb_exported else None,
        "glbExportError": glb_error, "objectNames": [obj.name for obj in created],
        "objectCount": len(created), "sourceRequestId": packet.get("sourceRequestId"),
        "sourceAttachmentIds": packet.get("sourceAttachmentIds", []),
        "limitations": [
            "Procedural first-pass blockout from text observations, not image-to-3D reconstruction.",
            "Dimensions are normalized placeholders, not measured real-world dimensions.",
            "Occluded or unseen geometry needs additional views and review."
        ]
    }

def main() -> int:
    args = parse_args()
    job_path = Path(args.job).resolve()
    output_dir = Path(args.output_dir).resolve()
    job = json.loads(job_path.read_text(encoding="utf-8"))
    packet = job.get("reference")
    task_id = str(job.get("taskId", job_path.stem))
    if not isinstance(packet, dict):
        raise SystemExit("Invalid job: missing reference object")
    manifest = build_scene(packet, output_dir, task_id)
    manifest_path = output_dir / ("dsh3d-" + safe_name(task_id) + ".manifest.json")
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

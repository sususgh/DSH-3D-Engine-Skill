"""Create a tiny starter scene. Run with Blender/BlenderDA --background --python this_file.py."""
import bpy
from mathutils import Vector

# Non-destructive starter: clears only the current scene in the Blender process.
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 1))
cube = bpy.context.object
cube.name = "DSH3D_Starter_Cube"
bevel = cube.modifiers.new(name="Soft_Edges", type="BEVEL")
bevel.width = 0.08
bevel.segments = 3
cube.modifiers.new(name="Weighted_Normals", type="WEIGHTED_NORMAL")

mat = bpy.data.materials.new(name="DSH3D_Starter_Material")
mat.diffuse_color = (0.12, 0.32, 0.68, 1.0)
cube.data.materials.append(mat)

bpy.ops.object.camera_add(location=(5, -7, 5))
camera = bpy.context.object
direction = Vector((0, 0, 1)) - camera.location
camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
bpy.context.scene.camera = camera

bpy.ops.object.light_add(type="AREA", location=(3, -4, 6))
light = bpy.context.object
light.data.energy = 900
light.data.shape = "DISK"
light.data.size = 5

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100

print("DSH3D starter scene created:", [obj.name for obj in scene.objects])

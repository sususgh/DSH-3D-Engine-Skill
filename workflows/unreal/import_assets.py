"""Unreal Editor Python example: import files into a project Content folder.

Run inside Unreal Editor with the Python Editor Script Plugin enabled.
Set SOURCE_FILES and DESTINATION_PATH before execution.
"""
import os
import unreal

SOURCE_FILES = []  # Example: [r"D:\\Exports\\character.fbx"]
DESTINATION_PATH = "/Game/DSH3D/Imported"

if not SOURCE_FILES:
    unreal.log_warning("DSH3D: SOURCE_FILES is empty; no assets were imported.")
else:
    task = unreal.AssetImportTask()
    task.filename = SOURCE_FILES[0]
    task.destination_path = DESTINATION_PATH
    task.automated = True
    task.replace_existing = False
    task.save = True
    task.options = unreal.FbxImportUI()
    task.options.import_mesh = True
    task.options.import_materials = True
    task.options.import_textures = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    unreal.log("DSH3D: Import task completed. Inspect the Content Browser and Output Log.")

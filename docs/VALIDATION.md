# Validation checklist

## Local environment
- [ ] Python 3.10+ starts CLI
- [ ] `doctor` emits valid JSON
- [ ] Detected executable paths exist and are executable
- [ ] BlenderDA-specific API is confirmed (not inferred from filename)

## Blender workflow
- [ ] Starter scene runs in the target BlenderDA build
- [ ] Scene can be saved to a user-approved output path
- [ ] Mesh, material, UV, and export checks pass

## Unreal workflow
- [ ] Unreal Editor version is compatible with the target project
- [ ] Python Editor Script Plugin is enabled
- [ ] Test import succeeds in a disposable project
- [ ] Imported assets are visible and usable in editor

## Delivery
- [ ] All output paths are listed
- [ ] Logs and warnings are attached
- [ ] Untested features are explicitly marked
- [ ] No third-party engine source or unlicensed assets are bundled

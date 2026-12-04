"""Build the M0 fixture using Blender's bundled Python. Run in background mode."""

import sys
from pathlib import Path

import bpy


def main():
    root = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    scene_path = root / "blender/scenes/m0-cube.blend"
    glb_path = root / "assets/game-ready/m0-smoke/cube.glb"
    scene_path.parent.mkdir(parents=True, exist_ok=True)
    glb_path.parent.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_cube_add(size=1)
    cube = bpy.context.object
    cube.name = "M0_Cube"
    material = bpy.data.materials.new("Ivory-test")
    material.diffuse_color = (0.72, 0.56, 0.34, 1)
    cube.data.materials.append(material)
    print(f"Blender {bpy.app.version_string}, bpy Python {sys.version}")
    bpy.ops.wm.save_as_mainfile(filepath=str(scene_path))
    bpy.ops.wm.open_mainfile(filepath=str(scene_path))
    cube = bpy.data.objects["M0_Cube"]
    assert len(cube.data.vertices) == 8 and len(cube.data.polygons) == 6
    result = bpy.ops.export_scene.gltf(filepath=str(glb_path), export_format="GLB")
    if result != {"FINISHED"} or not glb_path.is_file():
        raise RuntimeError(f"GLB export failed: {result}")
    print(f"Reloaded {cube.name}: 8 vertices, 6 faces. Exported {glb_path.stat().st_size} bytes.")


main()

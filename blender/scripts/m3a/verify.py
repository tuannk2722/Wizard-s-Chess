"""Re-open saved baseline scenes and check mesh, pose and material data against the master."""

import argparse
import hashlib
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from survey import catalog, local_vertices, open_blend, read_json, triangles, write_json


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(obj):
    mesh = obj.data
    uv = {}
    for layer in mesh.uv_layers:
        coordinates = np.empty((len(mesh.loops), 2), dtype=np.float32)
        layer.uv.foreach_get("vector", coordinates.ravel())
        uv[layer.name] = digest(coordinates)
    return {"vertex_positions": digest(local_vertices(mesh)), "triangle_indices": digest(triangles(mesh)),
            "uv": uv, "world_matrix": [list(row) for row in obj.matrix_world],
            "materials": [slot.material.name if slot.material else None for slot in obj.material_slots],
            "modifiers": [m.type for m in obj.modifiers],
            "shape_keys": [] if mesh.shape_keys is None else list(mesh.shape_keys.key_blocks.keys())}


def packed_images():
    return {img.name: [digest(part.packed_file.data) for part in img.packed_files]
            for img in bpy.data.images if img.type == "IMAGE"}


def check_baselines(args):
    items = {}
    for name, row in catalog(args.assets).items():
        print("VERIFY BASELINE", name, flush=True)
        before = open_blend(Path(row["master_file"]))
        source_file_version = list(bpy.data.version)
        fingerprint_before = {obj.name: fingerprint(obj) for obj in before}
        images_before = packed_images()
        output_path = args.output / "baseline" / (name + "-before.blend")
        after = open_blend(output_path)
        fingerprint_after = {obj.name: fingerprint(obj) for obj in after}
        images_after = packed_images()
        cameras = sorted(obj.name for obj in bpy.context.scene.objects if obj.type == "CAMERA")
        rest = all(len(entry["shape_keys"]) < 2 and not entry["modifiers"] for entry in fingerprint_after.values())
        items[name] = {"source_version": source_file_version, "baseline_version": list(bpy.data.version),
                       "identical_meshes": fingerprint_before == fingerprint_after,
                       "identical_images": images_before == images_after, "mesh_objects": len(after),
                       "rest": rest, "cameras": cameras}
    write_json(args.output / "baseline-verification.json", items)
    if not all(row["identical_meshes"] and row["identical_images"] and row["rest"] and len(row["cameras"]) == 6
               for row in items.values()):
        raise RuntimeError("A baseline does not match its rest master.")


def review_legacy(args):
    entries = read_json(args.output / "sources-before.json")
    history = {}
    for rel, meta in entries.items():
        if not rel.startswith(("project/blender/scenes/", "project/validation/latest/m2")) or not rel.endswith(".blend"):
            continue
        if meta["sha256"] not in history:
            path = args.repo / rel.removeprefix("project/")
            print("READ LEGACY", path.parent.name, path.name, flush=True)
            objects = open_blend(path)
            history[meta["sha256"]] = {"paths": [], "scene": bpy.context.scene.name,
                                       "blender_file_version": list(bpy.data.version),
                                       "meshes": [obj.name for obj in objects],
                                       "armatures": [obj.name for obj in bpy.context.scene.objects if obj.type == "ARMATURE"],
                                       "actions": list(bpy.data.actions.keys())}
        history[meta["sha256"]]["paths"].append(rel)
    write_json(args.output / "survey" / "earlier-project-scenes.json", history)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repo", "assets", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--legacy", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    (review_legacy if args.legacy else check_baselines)(args)


if __name__ == "__main__":
    main()

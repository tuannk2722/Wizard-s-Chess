"""Read raw inputs, rest masters and legacy scenes in Blender background mode."""

import argparse
import gc
import hashlib
import json
import struct
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def catalog(assets):
    audit = assets / "reports" / "asset_audit"
    inventory = read_json(audit / "asset_inventory.json")["assets"]
    dimensions = read_json(audit / "dimensions.json")["assets"]
    return {Path(row["master"]["path"]).stem: {
        **row,
        "master_file": str(audit / row["master"]["path"]),
        "standardization": dimensions[row["id"]]["standardized_master"],
    } for row in inventory if row.get("master")}


def open_blend(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    return mesh_objects()


def mesh_objects():
    return [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]


def import_source(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if path.suffix.lower() == ".fbx":
        bpy.ops.import_scene.fbx(filepath=str(path))
    elif path.suffix.lower() == ".glb":
        bpy.ops.import_scene.gltf(filepath=str(path))
    else:
        raise ValueError(f"Unsupported input {path}")
    bpy.context.view_layer.update()
    return mesh_objects()


def local_vertices(mesh):
    v = np.empty((len(mesh.vertices), 3), dtype=np.float32)
    mesh.vertices.foreach_get("co", v.ravel())
    return v


def world_vertices(obj):
    transform = np.asarray(obj.matrix_world, dtype=np.float64)
    return (local_vertices(obj.data) @ transform[:3, :3].T + transform[:3, 3]).astype(np.float32)


def triangles(mesh):
    mesh.calc_loop_triangles()
    t = np.empty((len(mesh.loop_triangles), 3), dtype=np.int32)
    mesh.loop_triangles.foreach_get("vertices", t.ravel())
    return t


def bounds(vertices):
    low, high = vertices.min(axis=0), vertices.max(axis=0)
    return {"min": low.tolist(), "max": high.tolist(), "xyz": (high - low).tolist()}


def describe(objects):
    output = []
    for obj in objects:
        mesh = obj.data
        mesh.calc_loop_triangles()
        key = mesh.shape_keys
        states = []
        if key:
            basis = np.empty((len(mesh.vertices), 3), dtype=np.float32)
            key.key_blocks[0].data.foreach_get("co", basis.ravel())
            for block in list(key.key_blocks)[1:]:
                coords = np.empty_like(basis)
                block.data.foreach_get("co", coords.ravel())
                delta = np.linalg.norm(coords - basis, axis=1)
                states.append({"name": block.name, "value": block.value,
                               "count_moved": int((delta > 1e-7).sum()), "max_delta_local_BU": float(delta.max())})
        output.append({
            "object": obj.name, "vertices": len(mesh.vertices), "polygons": len(mesh.polygons),
            "triangles": len(mesh.loop_triangles), "uv_layers": list(mesh.uv_layers.keys()),
            "materials": [slot.material.name if slot.material else None for slot in obj.material_slots],
            "matrix_world": [list(line) for line in obj.matrix_world],
            "modifiers": [m.type for m in obj.modifiers], "non_basis_shape_keys": states,
            "bounds": bounds(world_vertices(obj)),
        })
    return output


def images():
    return [{"name": img.name, "size": list(img.size), "packed": bool(img.packed_files),
             "source": img.source, "color_space": img.colorspace_settings.name}
            for img in bpy.data.images if img.type == "IMAGE"]


def file_header(path):
    with Path(path).open("rb") as stream:
        return stream.read(17).hex()


def scan_sources(args):
    refs = read_json(args.assets / "reports" / "assembly_validation" / "museum_references.json")["references"]
    references = {}
    for name, data in refs.items():
        filename = "warder" if name == "rook" else name
        path = args.scans / f"a_{filename}_from_the_lewis_chessmen.glb"
        print("SCAN", name, flush=True)
        with path.open("rb") as stream:
            magic, version, _, length, chunk = struct.unpack("<4s4I", stream.read(20))
            if magic != b"glTF" or version != 2 or chunk != 0x4E4F534A:
                raise ValueError(f"Expected a glTF 2.0 JSON chunk in {path.name}")
            asset = json.loads(stream.read(length))["asset"]
            stream.seek(0)
            local_hash = hashlib.file_digest(stream, "sha256").hexdigest()
        source = asset["extras"]["source"]
        references[name] = {"file": path.name, "local_sha256": local_hash, "glb_asset_metadata": asset,
                            "uri_includes_m3_sketchfab_uid": data["sketchfab_uid"] in source,
                            "same_bytes_as_m3_reference": local_hash == data["sha256"],
                            "meshes": describe(import_source(path)), "images": images(),
                            "prior_reference_metadata": data}
    write_json(args.output / "survey" / "scans.json", references)


def run_survey(args):
    output = args.output
    inventory = read_json(args.assets / "reports" / "asset_audit" / "asset_inventory.json")["assets"]
    ids = catalog(args.assets)
    selected = [row for row in inventory if not args.item or row["id"] in args.item]
    records = {}
    for row in selected:
        asset_id = row["id"]
        path = args.assets / row["source"]
        raw = import_source(path)
        raw_info = describe(raw)
        raw_images = images()
        info = {"source": row["source"], "raw": raw_info, "raw_images": raw_images}
        if row.get("master"):
            name = Path(row["master"]["path"]).stem
            config = ids[name]
            params = config["standardization"]
            raw_v = np.concatenate([world_vertices(x) for x in raw])
            raw_t = [triangles(x.data) for x in raw]
            orient = np.array(params["canonical_orientation_matrix"])
            source_t = np.array(params["source_pivot_in_rotated_import_BU"])
            center_t = np.array(params["master_pivot_canonical_BU"])
            scale = params["scale_from_import_BU_to_m"]
            expected = (raw_v @ orient.T - source_t - center_t) * scale
            master_path = Path(config["master_file"])
            masters = open_blend(master_path)
            master_v = np.concatenate([world_vertices(x) for x in masters])
            delta = {
                "predicted_bounds_m": bounds(expected),
                "master_bounds_m": bounds(master_v),
                "count_matches": len(expected) == len(master_v),
                "triangle_indices_match_by_object": len(raw_t) == len(masters) and
                all(np.array_equal(t, triangles(x.data)) for t, x in zip(raw_t, masters)),
            }
            if delta["count_matches"]:
                errors = np.linalg.norm(expected - master_v, axis=1) * 1000
                delta["vertex_order_mm"] = dict(zip(("p50", "p95", "max"), np.quantile(errors, [0.5, 0.95, 1]).tolist()))
                if delta["vertex_order_mm"]["max"] > 0.001:
                    # Some importer builds reorder primitives or split vertices. Geometry verification stays spatial.
                    for label, target, points in (("raw_to_master", master_v, expected),
                                                   ("master_to_raw", expected, master_v)):
                        tree = KDTree(len(target))
                        for idx, co in enumerate(target):
                            tree.insert(co, idx)
                        tree.balance()
                        indices = np.linspace(0, len(points) - 1, min(1024, len(points)), dtype=int)
                        err = np.array([tree.find(points[i])[2] * 1000 for i in indices])
                        delta[label + "_sample_mm"] = dict(zip(("p50", "p95", "max"), np.quantile(err, [0.5, 0.95, 1]).tolist()))
                        del tree
            info.update({"asset_id": name, "master_file_version_hex": file_header(master_path),
                         "master": describe(masters), "master_images": images(), "rest_identity_comparison": delta,
                         "m3_scale_from_import_BU_to_m": scale})
            del raw_t, raw_v, expected, master_v
        else:
            info["selection"] = row["status"]
        records[asset_id] = info
        print("INVENTORY", asset_id, flush=True)
        write_json(output / "survey" / "sources.json", records)
        gc.collect()
    if args.item:
        return
    ledgers = {}
    for path in sorted((args.assets / "assemblies").glob("*.blend")):
        meshes = open_blend(path)
        ledgers[path.stem] = {"header": file_header(path), "non_mesh_scene_objects": len(bpy.context.scene.objects) - len(meshes),
                              "meshes": describe(meshes)}
        print("LEGACY", path.name, len(meshes), flush=True)
        write_json(output / "survey" / "m3-diagnostic-scenes.json", ledgers)
    scan_sources(args)


def probe_toolchain(args):
    def test_mesh(objects):
        obj = objects[0]
        bm = bmesh.new()
        for loc in ((0, 0, 0), (1, 0, 0), (0, 1, 0)):
            bm.verts.new(loc)
        bm.faces.new(list(bm.verts))
        cut = bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
                                    plane_co=(0.25, 0, 0), plane_no=(1, 0, 0))
        bmesh_count = len(cut["geom_cut"])
        bm.free()
        tree = KDTree(1)
        tree.insert(obj.data.vertices[0].co, 0)
        tree.balance()
        local_hit = tree.find(obj.data.vertices[0].co)[2]
        v = obj.data.vertices[0].co
        nearest = BVHTree.FromObject(obj, bpy.context.evaluated_depsgraph_get(), deform=False).find_nearest(v)[3]
        return {"bmesh_cut_elements": bmesh_count, "kd_distance": local_hit, "bvh_distance": nearest}

    checks = {}
    ids = catalog(args.assets)
    for name, rel in (
        ("raw_fbx", "assets/queen/throne/throne.fbx"),
        ("raw_glb", "assets/king/body/body-texture.glb"),
        ("master_blend", ids["king_body"]["master_file"]),
        ("m3_blend", "assemblies/queen_assembly.blend"),
    ):
        path = args.assets / rel
        print("TOOLCHAIN", name, path.name, flush=True)
        try:
            objects = open_blend(path) if path.suffix == ".blend" else import_source(path)
            checks[name] = {"objects": describe(objects), "images": images()}
            if name == "master_blend":
                checks[name]["api_smoke"] = test_mesh(objects)
        except RuntimeError as error:
            checks[name] = {"error": str(error)}
    toolchain = {
        "blender": bpy.app.version_string, "bpy_version": list(bpy.app.version),
        "build": bpy.app.build_hash.decode(), "binary": bpy.app.binary_path,
        "python": sys.version, "numpy": np.__version__, "background": bpy.app.background,
        "autoexec_fail": bpy.app.autoexec_fail, "checks": checks,
    }
    write_json(args.output / "toolchain" / f"{bpy.app.version[0]}-{bpy.app.version[1]}.json", toolchain)


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("assets", "scans", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--toolchain", action="store_true")
    parser.add_argument("--scans-only", action="store_true")
    parser.add_argument("--item", action="append")
    return parser.parse_args(sys.argv[sys.argv.index("--") + 1:])


if __name__ == "__main__":
    parsed = arguments()
    if parsed.toolchain:
        probe_toolchain(parsed)
    elif parsed.scans_only:
        scan_sources(parsed)
    else:
        run_survey(parsed)

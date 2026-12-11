"""Check evidence coverage, measured invariants, local links and artifact hashes."""

import argparse
import csv
import hashlib
import importlib.metadata
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from evaluate import read, save


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def rows_from_matrix(out):
    regex = re.compile(r"^\| (?:[KBQRNP]\d\d[a-z]?) \|")
    items = [ln.strip().strip("|").split("|") for ln in (out / "interfaces.md").read_text(encoding="utf-8").splitlines()
             if regex.match(ln)]
    return [[field.strip() for field in r] for r in items]


def compare_lts(out, names):
    def measurements(folder, asset):
        return read(folder / "measurements" / (asset + ".json"))

    objects = {}
    alt = out / "toolchain" / "lts-measurement-check"
    for name in names:
        a = measurements(out, name)
        b = measurements(alt, name)
        objects[name] = {
            "max_AABB_difference_mm": max(abs(np.array(a["bounds_mm"]["xyz"]) - b["bounds_mm"]["xyz"])),
            "identical_section_segment_counts": all(row["segments"] == b["sections"][key]["segments"]
                                                    for key, row in a["sections"].items()),
            "identical_ray_hit_counts": all(row["hit_count_histogram"] == b["rays"][key]["hit_count_histogram"]
                                           for key, row in a["rays"].items()),
            "identical_first_hit_quantiles": all(row["first_hit_axis_mm"] == b["rays"][key]["first_hit_axis_mm"]
                                                for key, row in a["rays"].items()),
        }
    return objects


def verify_docs(out, generated):
    links = 0
    broken = []
    for md in sorted(out.glob("*.md")):
        for target in re.findall(r"(?:\]|!)\(([^\n()]+)\)", md.read_text(encoding="utf-8")):
            if re.match(r"^(https?|mailto):", target):
                continue
            relative = target.removeprefix("<").removesuffix(">").split("#", 1)[0]
            if not relative or relative.startswith(("D:/", "C:/")):
                continue
            links += 1
            if not (md.parent / relative).exists() and relative not in generated:
                broken.append({"document": md.name, "target": target})
    return {"checked_local_links": links, "broken": broken}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("repo", type=Path)
    args = parser.parse_args()
    out, repo = args.output, args.repo
    s = read(out / "sources-before.json")
    inp = read(out / "source-integrity.json")
    master = read(out / "baseline-verification.json")
    survey = read(out / "survey" / "sources.json")
    prior = read(out / "survey" / "m3-diagnostic-scenes.json")
    earlier = read(out / "survey" / "earlier-project-scenes.json")
    scans = read(out / "survey" / "scans.json")
    stats = read(out / "measurements" / "interface-proxies.json")
    scales = read(out / "scale-manifest.json")["assets"]
    rest_delta = max(row["rest_identity_comparison"]["vertex_order_mm"]["max"] for row in survey.values() if "asset_id" in row)
    raw_identity = all(
        row["rest_identity_comparison"]["count_matches"] and row["rest_identity_comparison"]["triangle_indices_match_by_object"]
        for row in survey.values() if "asset_id" in row)
    pawn_same = s["asset_workspace/assets/pawn.glb"]["sha256"] == s["museum_scans/a_pawn_from_the_lewis_chessmen.glb"]["sha256"]
    plates = sorted((out / "plates").rglob("*.png"))
    for path in plates:
        with Image.open(path) as im:
            im.verify()
    n_sections = sum(len(read(out / "measurements" / f"{a}.json")["sections"]) for a in scales)
    n_rays = sum(sum(v["ray_count"] for v in read(out / "measurements" / f"{a}.json")["rays"].values()) for a in scales)
    n_legacy = sum(len(row["paths"]) for row in earlier.values())
    checked_names = ("pawn_body", "king_scabbard")
    parity = compare_lts(out, checked_names)
    geometry_parity = all(all(v is True for k, v in metrics.items() if k != "max_AABB_difference_mm")
                          and metrics["max_AABB_difference_mm"] <= .000001 for metrics in parity.values())
    baseline_ok = all(v["identical_meshes"] and v["identical_images"] and v["rest"] and len(v["cameras"]) == 6
                      for v in master.values())
    all_measure = all((out / "measurements" / (a + ".npz")).is_file() for a in scales)
    matrix = rows_from_matrix(out)
    with (out / "interface-matrix.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["ID", "Master → phụ thuộc", "Số đo và dải", "Hiện trạng và phân loại"])
        writer.writerows(matrix)
    generated = {"qa-results.json", "toolchain-manifest.json", "SHA256SUMS.txt"}
    docs = verify_docs(out, generated)
    results = {
        "sources_unchanged": inp["identical"] and s == read(out / "sources-after.json"),
        "protected_count": len(s), "protected_bytes": sum(row["bytes"] for row in s.values()),
        "all_raw_geometry": len(survey), "raw_to_master_triangle_index_match": raw_identity,
        "max_raw_to_master_point_delta_mm_after_recorded_transform": rest_delta,
        "m3_diagnostic_assemblies_read": len(prior), "earlier_project_scenes_read": n_legacy,
        "scans_read": len(scans), "all_scan_model_UIDs_match_M3": all(v["uri_includes_m3_sketchfab_uid"] for v in scans.values()),
        "scan_byte_count_matching_M3_packages": sum(v["same_bytes_as_m3_reference"] for v in scans.values()),
        "pawn_scan_is_identical_to_proxy_bytes": pawn_same,
        "all_neutral_baselines_mesh_uv_packed_texture_verified": baseline_ok,
        "baselines_read_back_count": len(master), "all_assets_have_section_samples": all_measure,
        "section_planes_count": n_sections, "functional_ray_grid_sample_count": n_rays,
        "orthographic_plate_count": len(list((out / "plates/orthographic").glob("*.png"))),
        "section_plate_count": len(list((out / "plates/sections").glob("*.png"))),
        "all_plates_readable_count": len(plates), "interface_rows": len(matrix),
        "docs": docs, "two_asset_geometric_parity_across_blender_versions": geometry_parity,
        "lts_samples": parity,
    }
    save(out / "qa-results.json", results)
    checks = (len(survey) == 30, len(prior) == 7, len(scans) == 6, len(master) == len(scales) == 20,
              raw_identity, rest_delta < .001, pawn_same, baseline_ok, all_measure, inp["identical"],
              results["all_scan_model_UIDs_match_M3"],
              not docs["broken"], geometry_parity, len(plates) == 48, len(matrix) >= 35,
              all(x["rays_through_window_to_local_stop_without_surface"] == 0
                  for x in stats["mount"]["stirrup_probes"].values()))
    kit = Path(__file__).resolve().parent
    current_head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    git_status = subprocess.check_output(["git", "-C", str(repo), "status", "--porcelain=v1"], text=True).splitlines()
    toolchains = {key: read(out / "toolchain" / f"{key}.json") for key in ("5-3", "4-5")}
    for config in toolchains.values():
        config["binary_sha256"] = digest(Path(config["binary"]))
    lts_archive = repo / ".local-tools" / "blender-4.5.9-windows-x64.zip"
    save(out / "toolchain-manifest.json", {
        "primary_blender": toolchains["5-3"], "crosscheck_blender": toolchains["4-5"],
        "lts_archive_sha256": digest(lts_archive) if lts_archive.exists() else None,
        "reason": "Master M2 files use Blender 503.31. Blender 4.5.9 reads reduced evidence with forward-version/UI/render warnings.",
        "run_flags": ["--background", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1"],
        "external_python": sys.version, "external_packages": {
            package: importlib.metadata.version(package) for package in ("pillow", "numpy")},
        "methods": ["bpy import and saved-scene readback", "triangle-plane intersections", "BMesh section contour stitching",
                    "mathutils BVHTree two-sided ray sampling", "mathutils KDTree local surface query",
                    "NumPy dimensional analysis and tolerance proxies", "Blender Workbench orthographic render"],
        "main_repo_head": current_head, "main_repo_preexisting_worktree_status_at_handoff": git_status,
        "toolkit_script_sha256": {file.name: digest(file) for file in sorted(kit.iterdir())
                                  if file.suffix in (".py", ".ps1")}, "provider_spend_credits": 0,
        "logs": sorted({p.relative_to(out).as_posix() for p in (out / "logs").glob("*.log")} | {"logs/qa.log"}),
        "validation": "qa-results.json",
    })
    log = json.dumps(results, ensure_ascii=False, indent=2) + "\n"
    (out / "logs" / "qa.log").write_text(log, encoding="utf-8")
    print(log)
    if not all(checks) or not results["sources_unchanged"]:
        raise SystemExit(1)
    sums = out / "SHA256SUMS.txt"
    hashes = [f"{digest(path)}  {path.relative_to(out).as_posix()}" for path in sorted(out.rglob("*"))
              if path.is_file() and path != sums]
    sums.write_text("\n".join(hashes) + "\n", encoding="utf-8")
    if verify_docs(out, set())["broken"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

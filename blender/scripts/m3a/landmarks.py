"""Measure reviewed anatomical landmarks and visible reference patches."""

import argparse
import sys
from pathlib import Path

import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from measure import BODY, Surface, largest_rectangle, stats, stitched_section
from previews import calibrate_scan
from survey import bounds, catalog, import_source, open_blend, read_json, write_json


# Seeds in the neutral front image as fractions of the X/Z bounds.
# L is +X. Depth for articulated joints is inferred from the outer surfaces.
SEEDS = {
    "king_body": {
        "face_lower": (.50, .774), "brow": (.50, .875), "band": .926, "face_width_z": .854,
        "L": ((.674, .774), (.792, .634), (.918, .519), (.953, .482), (.969, .453),
              (.622, .548), (.629, .308), (.642, .061)),
        "R": ((.326, .777), (.204, .622), (.083, .521), (.046, .484), (.032, .446),
              (.378, .548), (.371, .308), (.357, .061)),
    },
    "queen_body": {
        "face_lower": (.50, .720), "brow": (.50, .833), "band": .882, "face_width_z": .796,
        "L": ((.625, .698), (.752, .684), (.881, .708), (.922, .708), (.985, .704),
              (.562, .512), (.591, .260), (.584, .034)),
        "R": ((.372, .698), (.249, .683), (.121, .707), (.081, .704), (.018, .705),
              (.440, .512), (.409, .260), (.384, .042)),
    },
    "bishop_body": {
        "face_lower": (.50, .674), "brow": (.50, .797), "band": .823, "face_width_z": .759,
        "L": ((.737, .650), (.850, .506), (.925, .395), (.939, .348), (.932, .313),
              (.634, .417), (.646, .246), (.670, .046)),
        "R": ((.267, .652), (.151, .506), (.075, .397), (.058, .348), (.067, .313),
              (.366, .417), (.354, .246), (.332, .049)),
    },
    "rook_body": {
        "face_lower": (.50, .674), "brow": (.50, .811), "band": .856, "face_width_z": .779,
        "L": ((.688, .675), (.817, .545), (.917, .442), (.944, .398), (.969, .337),
              (.620, .485), (.643, .263), (.657, .063)),
        "R": ((.312, .675), (.181, .545), (.081, .444), (.054, .396), (.030, .334),
              (.380, .485), (.357, .263), (.344, .063)),
    },
    "knight_rider": {
        "face_lower": (.50, .698), "brow": (.50, .820), "band": .865, "face_width_z": .776,
        "L": ((.672, .649), (.765, .545), (.878, .463), (.928, .432), (.954, .394),
              (.615, .415), (.651, .161), (.660, .053)),
        "R": ((.327, .651), (.236, .548), (.124, .465), (.073, .435), (.046, .391),
              (.385, .415), (.350, .161), (.338, .053)),
    },
}
JOINTS = ("shoulder", "elbow", "wrist", "palm", "fingertip", "hip", "knee", "ankle")
SCAN_HEAD = {
    # Cues reviewed directly on the local GLBs, after fresh height calibration.
    "king": (.567, .882, .936),
    "queen": (.491, .891, .935),
    "bishop": (.510, .844, .907),
    "rook": (.516, .873, .936),
    "knight": (.474, .839, .909),
}


def front_point(surface, name, seed, center):
    x, z = surface.coordinate(0, seed[0]), surface.coordinate(2, seed[1])
    delta = [(0, 0), (.004, 0), (-.004, 0), (0, .004), (0, -.004), (.008, 0),
             (-.008, 0), (0, .008), (0, -.008), (.016, 0), (-.016, 0), (0, .016), (0, -.016)]
    for u, v in delta:
        points = surface.line(1, (x + u * surface.span[0], z + v * surface.span[2]))
        if not points:
            continue
        point = np.array(points[0][1])
        if center and len(points) % 2 == 0:
            p = np.array([item[1] for item in points]).reshape(-1, 2, 3)
            p = p[np.argmax(np.abs(p[:, 1, 1] - p[:, 0, 1]))]
            point = p.mean(axis=0)
        return {"name": name, "seed_xz_fraction": list(seed), "position_mm": point.tolist(),
                "front_surface_mm": points[0][1], "ray_hits": len(points),
                "basis": "INFERRED_MIDPOINT" if center else "OBSERVED_SURFACE",
                "snap_xz_mm": float(np.hypot(point[0] - x, point[2] - z))}
    raise RuntimeError(f"Landmark {name} missed mesh at {seed}")


def cut_at_hand(surface, point, direction, side, radius):
    # Local section basis keeps one direction across the palm and one across its thickness.
    u = np.cross([0, 1, 0], direction)
    u /= np.linalg.norm(u)
    v = np.cross(direction, u)
    transform = np.array([u, v, direction])
    outer = (surface.vertices[:, 0] > surface.coordinate(0, .77) if side == "L"
             else surface.vertices[:, 0] < surface.coordinate(0, .23))
    near = outer & (np.linalg.norm(surface.vertices - point, axis=1) <= radius)
    indices = surface.triangles[np.any(near[surface.triangles], axis=1)]
    verts = (surface.vertices - point) @ transform.T
    d = verts[:, 2]
    segments = []
    for face in indices[(d[indices].min(axis=1) < 0) & (d[indices].max(axis=1) >= 0)]:
        line = []
        for a, b in zip(face, np.roll(face, -1)):
            if (d[a] < 0) != (d[b] < 0):
                line.append(verts[a] + d[a] / (d[a] - d[b]) * (verts[b] - verts[a]))
        if len(line) == 2 and np.linalg.norm(np.mean(line, axis=0)) <= radius:
            segments.append(line)
    segments = np.asarray(segments, dtype=np.float32).reshape(-1, 2, 3)
    loops = [row for row in stitched_section(segments, 2) if row["length_mm"] > .35]
    return loops, segments


def section_span(surface, axis, fraction, other_axis=None, clip=None):
    level, lines = surface.section(axis, fraction)
    if clip is not None:
        middle = lines[:, :, other_axis].mean(axis=1)
        lines = lines[(middle >= clip[0]) & (middle <= clip[1])]
    return {"level_mm": level, "bounds_mm": bounds(lines.reshape(-1, 3)) if len(lines) else None}


def central_section_span(surface, fraction):
    level, lines = surface.section(2, fraction)
    midline = surface.coordinate(0, .5)
    contours = stitched_section(lines, 2)
    best = next(row for row in contours if row["bounds_mm"]["min"][0] <= midline <= row["bounds_mm"]["max"][0])
    return {"level_mm": level, "bounds_mm": best["bounds_mm"], "condition": "central garment exterior"}


def anatomical_features(surface, name, folder):
    spec = SEEDS[name]
    results = {}
    for key in ("brow", "face_lower"):
        results[key] = front_point(surface, key, spec[key], False)
    metrics = {}
    face_low = results["face_lower"]["position_mm"][2]
    metrics["surface_crown_or_helmet_to_face_lower_mm"] = float(surface.high[2] - face_low)
    metrics["head_with_gear_to_total_height"] = float((surface.high[2] - face_low) / surface.span[2])
    metrics["brow_to_lower_visible_face_projected_mm"] = results["brow"]["position_mm"][2] - face_low
    metrics["brow_to_lower_visible_face_chord_mm"] = float(np.linalg.norm(
        np.array(results["brow"]["position_mm"]) - results["face_lower"]["position_mm"]))
    metrics["face_level_envelope"] = section_span(surface, 2, spec["face_width_z"])
    metrics["headgear_band"] = section_span(surface, 2, spec["band"])
    cuts = {}
    profile = {}
    for side in ("L", "R"):
        for joint, seed in zip(JOINTS, spec[side]):
            key = side + "_" + joint
            results[key] = front_point(surface, key, seed, joint != "fingertip")
        joint = {j: np.array(results[side + "_" + j]["position_mm"]) for j in JOINTS}
        wrist = joint["wrist"]
        tip_center = np.array(front_point(surface, side + "_tip_depth", spec[side][4], True)["position_mm"])
        direction = tip_center - wrist
        length = np.linalg.norm(direction)
        direction /= length
        metrics[side + "_segment_mm"] = {
            label: float(np.linalg.norm(joint[a] - joint[b])) for label, (a, b) in {
                "upper_arm": ("shoulder", "elbow"), "forearm": ("elbow", "wrist"),
                "wrist_to_tip_chord": ("wrist", "fingertip"), "thigh": ("hip", "knee"),
                "shin": ("knee", "ankle")}.items()}
        metrics[side + "_segment_mm"]["hip_to_sole_vertical"] = float(joint["hip"][2] - surface.low[2])
        sections = []
        for fraction in (.28, .42, .56, .68, .80, .90):
            point = wrist + direction * length * fraction
            radius = max(3.6, min(surface.span[2] * .105, length * .80))
            curves, segments = cut_at_hand(surface, point, direction, side, radius)
            profiles = [x for x in curves if x["closed"] and x["length_mm"] > .45]
            total = bounds(segments.reshape(-1, 3)) if len(segments) else None
            sections.append({"fraction_of_wrist_tip_chord": fraction, "closed_contours": profiles,
                             "open_contours": len(curves) - len(profiles), "local_envelope": total,
                             "positive_u_gaps_between_closed_curves_mm": [
                                 float(b["bounds_mm"]["min"][0] - a["bounds_mm"]["max"][0])
                                 for a, b in zip(sorted(profiles, key=lambda x: x["bounds_mm"]["min"][0]),
                                                 sorted(profiles, key=lambda x: x["bounds_mm"]["min"][0])[1:])
                                 if b["bounds_mm"]["min"][0] - a["bounds_mm"]["max"][0] > .05],
                             "plane_point_mm": point.tolist()})
            cuts[f"{side}_{round(100 * fraction):02d}"] = segments
        profile[side] = sections
        forearm = wrist - joint["elbow"]
        forearm /= np.linalg.norm(forearm)
        forearm_data = []
        for t in (.60, .80, .90):
            p = joint["elbow"] * (1 - t) + wrist * t
            curves, segments = cut_at_hand(surface, p, forearm, side, surface.span[2] * .095)
            local = [row for row in curves if row["closed"] and
                     all(row["bounds_mm"]["min"][axis] <= 0 <= row["bounds_mm"]["max"][axis] for axis in (0, 1))]
            forearm_data.append({"fraction_from_elbow": t, "cross_section_mm": (
                local[0]["bounds_mm"]["xyz"][:2] if local else None)})
            cuts[f"{side}_forearm_{int(t*100)}"] = segments
        metrics[side + "_forearm_profile"] = forearm_data
    for label in ("shoulder", "hip"):
        a, b = [np.array(results[f"{side}_{label}"]["position_mm"]) for side in ("L", "R")]
        metrics[label + "_width_projected_mm"] = float(abs(a[0] - b[0]))
    hip_z = sum(results[f"{side}_hip"]["position_mm"][2] for side in ("L", "R")) / 2
    fraction = (hip_z - surface.low[2]) / surface.span[2]
    metrics["hip_robe_envelope"] = central_section_span(surface, fraction)
    # Use all points of each low boot up to the lower of the reviewed ankle or 9% H.
    boots = {}
    mid = surface.coordinate(0, .5)
    for side, high in (("L", True), ("R", False)):
        cap = surface.low[2] + min(surface.span[2] * .063, results[f"{side}_ankle"]["position_mm"][2] - surface.low[2])
        v = surface.vertices[(surface.vertices[:, 2] < cap) & ((surface.vertices[:, 0] > mid) == high)]
        boots[side] = bounds(v) if name != "queen_body" else {
            "condition": "joined hem and shoe, no independent shoe envelope",
            "half_of_lower_garment_bounds_mm": bounds(v)}
    metrics["observed_low_boot_envelopes"] = boots
    np.savez_compressed(folder / (name + "-hands.npz"), **cuts)
    return {"points": results, "metrics": metrics, "hand_sections": profile}


def head_profile(surface, band_fraction):
    samples = [section_span(surface, 2, band_fraction + t * (1 - band_fraction)) for t in (.06, .32, .56, .76)]
    return {"gear_rise_mm": float((1 - band_fraction) * surface.span[2]), "four_transverse_levels": samples}


def test_local_patch(source, scan, src_anchor, scan_anchor, scale):
    """Rigid translation from visible anchors, fixed proposed scale. Front visible surfaces only."""
    origin_a = np.array(src_anchor["position_mm"])
    origin_b = np.array(scan_anchor["position_mm"])
    grid = [(x, z) for x in np.linspace(-3.0, 3.0, 25) for z in np.linspace(-.60, .60, 9)]
    a, b = [], []
    for x, z in grid:
        pa = source.line(1, (origin_a[0] + x / scale, origin_a[2] + z / scale))
        pb = scan.line(1, (origin_b[0] + x, origin_b[2] + z))
        if pa and pb:
            a.append((np.array(pa[0][1]) - origin_a) * scale)
            b.append(np.array(pb[0][1]) - origin_b)
    kdt = KDTree(len(b))
    for i, pt in enumerate(b):
        kdt.insert(Vector(pt), i)
    kdt.balance()
    distances = [kdt.find(Vector(pt))[2] for pt in a]
    depth = [abs(pa[1] - pb[1]) for pa, pb in zip(a, b)]
    return {"paired_front_rays": len(a), "grid_size": len(grid), "half_window_xz_mm": [3, .6],
            "source_uniform_factor_over_M2_master": scale, "depth_delta_same_ray_mm": stats(depth),
            "source_to_scan_KD_sample_mm": stats(distances)}


def read_reference(scans, key, record):
    filename = "warder" if key == "rook" else key
    objects = import_source(scans / f"a_{filename}_from_the_lewis_chessmen.glb")
    transform = calibrate_scan(objects, record)
    return Surface(objects), transform


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("assets", "scans", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--scales", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    folder = args.output / "measurements"
    folder.mkdir(parents=True, exist_ok=True)
    refs = read_json(args.assets / "reports" / "assembly_validation" / "museum_references.json")["references"]
    keys = catalog(args.assets)
    if args.scales:
        factors = {name: row["factor_vs_m2_master"] for name, row in read_json(args.scales)["assets"].items()}
    records = {}
    for name in BODY:
        print("LANDMARKS", name, flush=True)
        source = Surface(open_blend(Path(keys[name]["master_file"])))
        data = anatomical_features(source, name, folder)
        ref_id = name.split("_")[0]
        scan, transform = read_reference(args.scans, ref_id, refs[ref_id])
        x, band, patch_z = SCAN_HEAD[ref_id]
        data["visible_gear_profile_source"] = head_profile(source, SEEDS[name]["band"])
        data["visible_gear_profile_scan"] = head_profile(scan, band)
        data["scan_calibration"] = transform
        if args.scales and ref_id in ("king", "queen", "rook"):
            r = front_point(scan, "scan_gear_front", (x, patch_z), False)
            a = front_point(source, "raw_gear_front", (.50, SEEDS[name]["band"] + .32 * (1 - SEEDS[name]["band"])), False)
            data["local_patch"] = test_local_patch(source, scan, a, r, factors[name])
            data["local_patch"]["anchors_mm"] = {"master": a, "scan": r}
        records[name] = data
        write_json(folder / ("reference-local.json" if args.scales else "anatomy.json"), records)
        del source, scan, data


if __name__ == "__main__":
    main()

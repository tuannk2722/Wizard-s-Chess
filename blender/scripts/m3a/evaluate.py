"""Derive reviewable millimetre-scale envelopes and interface proxies from Blender evidence."""

import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np


SCALES = {
    "king_body": (.80, .77, .86, "So vai, đoạn mày–râu và tỷ lệ người đứng với Tượng/Xe. Cỡ vương miện lịch sử mở riêng."),
    "king_cloak": (1.00, .94, 1.10, "Dải cổ, vai trên và chiều buông từ vai của thân Vua."),
    "king_throne": (1.14, 1.07, 1.26, "Chiều cao mặt ghế theo cẳng chân Vua và mặt đỡ ngang theo hông bọc áo."),
    "king_sword": (1.00, .92, 1.10, "Mặt cắt chuôi so với lòng tay Vua và chiều dài lưỡi đối chiếu bao."),
    "king_scabbard": (1.03, .98, 1.12, "Chiều sâu và nhiều mặt cắt vỏ ngoài dọc lưỡi, có dự trù thành và khe."),
    "king_sheathed": (1.00, .94, 1.08, "Cỡ chuôi và chiều dài cụm tra bao rời. Dùng làm mẫu hình dáng."),
    "queen_body": (.70, .67, .74, "Tỷ lệ vai và mày–cằm trong nhóm người đứng, cùng dải vành mão quan sát trên scan."),
    "queen_throne": (1.16, 1.10, 1.28, "Mặt đỡ so với hông bọc váy và chiều cao ghế theo cẳng chân Hậu."),
    "bishop_body": (1.00, .96, 1.04, "Thân đứng 97 mm theo hiện vật, kiểm thêm vai và profile mitre."),
    "bishop_cope": (1.04, .98, 1.14, "Độ buông so từ vai xuống gấu và kích thước trong tại vai/cổ."),
    "bishop_book": (.95, .87, 1.07, "Bề dày bìa/gáy và cạnh đỡ so với lòng tay Tượng."),
    "bishop_crozier": (.91, .87, 1.03, "Tiết diện cán so tay cùng chiều dài đạo cụ xấp xỉ chiều cao thân."),
    "rook_body": (1.00, .95, 1.05, "Thân đứng 94 mm theo hiện vật, kiểm thêm đoạn mặt và profile mũ nón."),
    "rook_sword": (1.10, .97, 1.16, "Kích thước ngoài ưu tiên giữ, đường kính chuôi có thể chỉnh cục bộ."),
    "rook_shield": (.84, .79, .94, "Cỡ mặt khiên theo vùng che thân, kiểm độc lập quai theo cẳng tay và lòng tay."),
    "knight_rider": (1.43, 1.38, 1.51, "Vành/nón nhìn thấy trên scan, vai/mặt theo họ thân và chiều dài hai đoạn chân khi dùng bàn đạp."),
    "knight_horse": (.98, .93, 1.05, "Chiều dài thân và rộng ngựa đo theo mẫu cưỡi, thêm biên hông trên yên và tầm chân."),
    "knight_shield": (.89, .84, .97, "Cỡ tấm khiên theo mảng hiện vật nhìn bên. Kiểm riêng kích thước thông lòng quai."),
    "knight_spear": (.97, .90, 1.08, "Nhiều tiết diện thân giáo theo tay Kỵ sĩ và chiều dài đạo cụ trình bày."),
    "pawn_body": (1.00, 1.00, 1.00, "Hiệu chuẩn trực tiếp theo Tốt MCM1488 cao 59 mm và đối chiếu đáy."),
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, contents):
    path.write_text(json.dumps(contents, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def measures(out):
    directory = out / "measurements"
    return {name: read(directory / f"{name}.json") for name in SCALES}


def f(name, value=1.0):
    return (np.asarray(value) * SCALES[name][0]).tolist()


def quantile(values, p):
    values = np.asarray(values)
    values = values[np.isfinite(values)]
    return float(np.quantile(values, p)) if values.size else None


def row_spans(mask):
    indices = np.flatnonzero(np.diff(np.r_[False, mask, False]))
    return list(zip(indices[::2], indices[1::2]))


def section_void(lines, varying, at):
    fixed = 1 - varying
    a, b = lines[:, 0], lines[:, 1]
    cross = (a[:, fixed] >= at) != (b[:, fixed] >= at)
    a, b = a[cross], b[cross]
    projected = (a[:, varying] + (at - a[:, fixed]) * (b[:, varying] - a[:, varying]) /
                 (b[:, fixed] - a[:, fixed]))
    values = np.sort(projected)
    return values[np.r_[True, np.diff(values) > .0004]] if values.size else values


def body_lower_and_arm(out, measurements, name):
    anatomy = {}
    with np.load(out / "measurements" / f"{name}.npz") as raw:
        x, z = raw["upper_air_u"], raw["upper_air_v"]
        foreground = raw["upper_air_count"] > 0
        mid_x = measurements[name]["bounds_mm"]["min"][0] + measurements[name]["bounds_mm"]["xyz"][0] * .5
        for side, right in (("L", True), ("R", False)):
            found = []
            for j, row in enumerate(foreground):
                spans = row_spans(row)
                for (_, previous), (following, _) in zip(spans, spans[1:]):
                    u_min, u_max = x[previous], x[following - 1]
                    if following <= previous or ((u_min + u_max) * .5 > mid_x) != right:
                        continue
                    found.append((float(u_max - u_min + np.diff(x)[0]), float(z[j])))
            anatomy[side + "_projected_open_gap"] = {"greatest_mm": f(name, max(found)[0]) if found else 0,
                                                   "z_sample_range_mm": f(name, [min(v[1] for v in found), max(v[1] for v in found)]) if found else None}
        y, z = raw["lower_body_cross_u"], raw["lower_body_cross_v"]
        counts = raw["lower_body_cross_count"]
        paired = raw["lower_body_cross_paired"].astype(bool)
        layers = raw["lower_body_cross_hits"]
        span = measurements[name]["bounds_mm"]["xyz"][2]
        z0 = measurements[name]["bounds_mm"]["min"][2]
        central_y = np.abs(y - y.mean()) <= .15 * np.ptp(y)
        for low, high in ((.025, .086), (.12, .24), (.26, .4)):
            roi = ((z > z0 + low * span) & (z < z0 + high * span))[:, None] & central_y[None, :]
            inside = np.zeros(roi.shape, dtype=bool)
            for i in range(0, layers.shape[2], 2):
                inside |= ((layers[..., i] <= mid_x) & (layers[..., i + 1] >= mid_x))
            valid = roi & paired & (counts > 0)
            anatomy[f"x_midline_solid_{low:.3f}_{high:.3f}H"] = {
                "material": int((valid & inside).sum()), "valid_through_body": int(valid.sum()),
                "tested": int(roi.sum())}
    return anatomy


def cape_inner(out, name):
    result = {}
    with np.load(out / "measurements" / f"{name}.npz") as raw:
        for cut in ("z300", "z650", "z750", "z850", "z900", "z940"):
            x_y = raw[cut][..., :2]
            ys = np.linspace(x_y[..., 1].min(), x_y[..., 1].max(), 81)[1:-1]
            values = []
            for y in ys:
                xs = section_void(x_y, 0, y)
                if xs.size != 4:
                    continue
                gap = xs[2] - xs[1]
                values.append((gap, y, xs[1], xs[2]))
            if values:
                gap, y, a, b = max(values)
                result[cut] = {"inner_x_gap_widest_sample_mm": f(name, gap), "y_mm": f(name, y),
                               "x_limits_mm": f(name, [a, b]), "count_4_intersection_rows": len(values)}
    return result


def grip(summary, name, cuts):
    result = []
    for cut in cuts:
        size = summary[name]["sections"][cut]["bounds_mm"]["xyz"][:2]
        result.append(f(name, size))
    return result


def seat_compatibility(summary, anatomy, body, chair):
    source = anatomy[body]["metrics"]
    stats = summary[chair]["rays"]["seat"]
    support = stats["largest_open_floor_rectangle_mm"]
    robe = f(body, source["hip_robe_envelope"]["bounds_mm"]["xyz"][:2])
    shin = f(body, np.median([source[s + "_segment_mm"]["shin"] for s in "LR"]))
    thigh = f(body, np.median([source[s + "_segment_mm"]["thigh"] for s in "LR"]))
    target = [robe[0] + 1.2, max(robe[1] * .95, thigh * .72) + .8]
    min_factor = max(target[0] / support["width_mm"], target[1] / support["depth_mm"], shin * .80 / stats["center_floor_mm"])
    max_factor = shin * 1.18 / stats["center_floor_mm"]
    return {"relaxed_hip_robe_outer_XY_mm": robe, "shin_inferred_mm": shin, "thigh_inferred_mm": thigh,
            "available_supported_XY_mm": f(chair, [support["width_mm"], support["depth_mm"]]),
            "seat_height_mm": f(chair, stats["center_floor_mm"]), "proxy_XY_required_mm": target,
            "factor_vs_M2_if_using_raw_seat": [min_factor, max_factor] if min_factor <= max_factor else None,
            "min_factor_geometry": min_factor, "max_factor_height": max_factor,
            "proxy_only": True}


def shield_window(out, anatomy, body, shield):
    output = {}
    with np.load(out / "measurements" / f"{shield}.npz") as rays:
        x, z, count, ly = [rays[f"strap_{key}"] for key in ("u", "v", "count", "hits")]
        gap_is_air = (count == 4) & rays["strap_paired"].astype(bool)
        scale = SCALES[shield][0]
        for side, right in (("grip_narrow", False), ("forearm_wide", True)):
            band = (x > x.mean()) == right
            all_columns = np.flatnonzero(band & (np.sum(gap_is_air, axis=0) > len(z) * .25))
            x_start, x_end = np.quantile(all_columns, [.15, .85]).round().astype(int)
            section = slice(x_start, x_end + 1)
            rows = np.flatnonzero(np.all(gap_is_air[:, section], axis=1))
            lows = np.max(ly[rows, section, 2], axis=1)
            highs = np.min(ly[rows, section, 1], axis=1)
            depth = (highs - lows) * scale
            if side == "forearm_wide":
                pairs = [row["cross_section_mm"] for row in anatomy[body]["metrics"]["L_forearm_profile"]
                         if row["cross_section_mm"] is not None]
                required = np.sort(np.asarray(f(body, np.median(pairs, axis=0)))) if pairs else np.array([np.nan] * 2)
            else:
                row = anatomy[body]["hand_sections"]["L"][1]["local_envelope"]["xyz"]
                # Hand thickness in a future wrapped grip is not the full open palm sweep.
                required = np.sort(np.asarray(f(body, row[:2])))
            candidates = []
            for j in range(len(rows)):
                for k in range(j, len(rows)):
                    if rows[k] - rows[j] != k - j:
                        break
                    y_min, y_max = max(lows[j:k + 1]), min(highs[j:k + 1])
                    depth_at_scale = (y_max - y_min) * scale
                    height_at_scale = (z[rows[k]] - z[rows[j]]) * scale
                    if depth_at_scale > 0:
                        candidates.append((depth_at_scale, height_at_scale))
            # Necessary test for a conservative rectangular insertion proxy across the strap.
            margin = np.array([.4, .5])
            fit = [min(np.array([d, h]) / (required + margin)) for d, h in candidates]
            ratio = float(max(fit)) if fit and np.isfinite(fit).all() else None
            output[side] = {"paired_cross_strap_depth_max_mm": quantile(depth[depth > 0], 1),
                            "candidate_max_height_mm": max((h for _, h in candidates), default=0),
                            "proxy_depth_height_mm": required.tolist() if np.isfinite(required).all() else None,
                            "margin_depth_height_mm": margin.tolist(),
                            "best_rectangular_fit_ratio": ratio,
                            "minimum_factor_vs_m2_for_proxy": scale / ratio if ratio and ratio > 0 else None,
                            "sampled_cross_strap_width_mm": float((x[x_end] - x[x_start]) * scale),
                            "allows_measured_rectangular_proxy": ratio >= 1 if ratio is not None else None}
    return output


def scabbard_profile(summary):
    sword, scab = "king_sword", "king_scabbard"
    blade_length = summary[sword]["bounds_mm"]["xyz"][2] * .84 * SCALES[sword][0]
    case_length = summary[scab]["bounds_mm"]["xyz"][2]
    wall, allowance = .60, .22
    section_rows = []
    source = summary[scab]["sections"]
    profile = sorted((v["fraction"], v["bounds_mm"]["xyz"][:2]) for key, v in source.items() if key.startswith("z"))
    t, dimensions = map(np.array, zip(*profile))
    for blade_cut in ("z180", "z230", "z300", "z450", "z650", "z850", "z940", "z975"):
        blade_fraction = summary[sword]["sections"][blade_cut]["fraction"]
        fraction_along = (blade_fraction - .16) / .84
        sheath_fraction = blade_length * fraction_along / f(scab, case_length)
        outer = [np.interp(sheath_fraction, t, dimensions[:, axis]) * SCALES[scab][0] for axis in (0, 1)]
        blade_size = grip(summary, sword, (blade_cut,))[0]
        required_outer = [d + 2 * (wall + allowance) for d in blade_size]
        section_rows.append({"blade_cut": blade_cut, "sheath_fraction_from_mouth": sheath_fraction,
                             "blade_mm": blade_size, "case_outer_mm": outer, "min_outer_mm": required_outer,
                             "outer_budget_margin_mm": (np.array(outer) - required_outer).tolist()})
    axial = summary[scab]["rays"]["mouth_axial_from_low"]["first_hit_axis_mm"]
    bottom = summary[scab]["bounds_mm"]["min"][2]
    return {"blade_depth_mm": blade_length, "case_total_mm": f(scab, case_length),
            "required_min_axial_end_wall_mm": .6, "min_wall_each_side_mm": wall, "side_clearance_mm": allowance,
            "mouth_first_obstruction_above_bottom_range_mm": f(scab, [axial["min"] - bottom, axial["max"] - bottom]),
            "long_section_closed_solid_rays": summary[scab]["rays"]["long_axis_core"]["hit_count_histogram"],
            "sections": section_rows}


def horse_and_rider(out, summary, anatomy):
    horse, rider = "knight_horse", "knight_rider"
    s = summary[horse]
    leg = anatomy[rider]["metrics"]["L_segment_mm"]
    boots = [f(rider, anatomy[rider]["metrics"]["observed_low_boot_envelopes"][side]["xyz"]) for side in "LR"]
    with np.load(out / "measurements" / (horse + ".npz")) as raw:
        u, v, h = [raw["saddle_" + key] for key in ("u", "v", "hits")]
        center_y = s["bounds_mm"]["min"][1] + .62 * s["bounds_mm"]["xyz"][1]
        seat = float(h[np.argmin(abs(v - center_y)), np.argmin(abs(u)), 0])
        # Tight bracketing of the visible side projection of the stamped window.
        side = {}
        for side_key in ("stirrup_high_x", "stirrup_low_x"):
            u, v, layers, count = [raw[side_key + "_" + key] for key in ("u", "v", "hits", "count")]
            lo, spread = s["bounds_mm"]["min"], s["bounds_mm"]["xyz"]
            y_low, y_high = [lo[1] + t * spread[1] for t in (.488, .551)]
            z_low, z_high = [lo[2] + t * spread[2] for t in (.238, .305)]
            yr = (u > y_low) & (u < y_high)
            zr = (v > z_low) & (v < z_high)
            roi = zr[:, None] & yr[None, :]
            u_f, v_f, c_f = [raw[side_key + "_face_" + key] for key in ("u", "v", "count")]
            shallow_roi = ((v_f > z_low) & (v_f < z_high))[:, None] & ((u_f > y_low) & (u_f < y_high))[None, :]
            side_outer_x = lo[0] + (spread[0] if side_key == "stirrup_high_x" else 0)
            face_depth = np.abs(layers[..., 0][roi] - side_outer_x)
            side[side_key] = {"rays_at_visible_window": int(roi.sum()),
                              "rays_through_window_to_local_stop_without_surface": int(((count == 0) & roi).sum()),
                              "shallow_rays_in_window": int(shallow_roi.sum()),
                              "shallow_rays_clear_to_outer_stop": int(((c_f == 0) & shallow_roi).sum()),
                              "max_clear_depth_from_outer_side_to_first_surface_mm": f(horse, quantile(face_depth, 1)),
                              "first_hit_x_mm_range": f(horse, [quantile(layers[..., 0][roi], 0),
                                                                quantile(layers[..., 0][roi], 1)]),
                              "y_range_mm": f(horse, [u[yr].min(), u[yr].max()]),
                              "z_range_mm": f(horse, [v[zr].min(), v[zr].max()])}
        # Width along a transverse horse section near the cushion. The lower section is
        # deliberately broad and supplies a conservative lateral requirement for the thighs.
        xz = raw["y620"][..., [0, 2]]
        widths = []
        for level in (seat - 8, seat - 5, seat - 2):
            xs = section_void(xz, 0, level)
            widths.append({"z_mm": f(horse, level), "outer_span_mm": f(horse, float(np.ptp(xs))) if xs.size else 0.0})
    rider_top_to_hip = summary[rider]["bounds_mm"]["xyz"][2] - leg["hip_to_sole_vertical"]
    hip_span = anatomy[rider]["metrics"]["hip_width_projected_mm"]
    prox = {"saddle_center_Z_mm": f(horse, seat), "saddle_transverse_profile": widths, "boot_xyz_mm": boots,
            "hip_projected_span_mm": f(rider, hip_span), "leg_chain_mm": f(rider, [leg["thigh"], leg["shin"]]),
            "neutral_pelvis_to_helmet_mm": f(rider, rider_top_to_hip),
            "vertical_height_proxy_mm": f(horse, seat) + f(rider, rider_top_to_hip), "stirrup_probes": side}
    return prox


def horse_anatomy(out, summary):
    name = "knight_horse"
    geom = summary[name]["bounds_mm"]
    low, span = np.array(geom["min"]), np.array(geom["xyz"])
    panel_seeds = {
        "front": {"shoulder": (.38, .65), "elbow": (.37, .37), "carpus": (.355, .18), "hoof": (.355, .045)},
        "hind": {"hip": (.775, .62), "stifle": (.739, .34), "hock": (.816, .17), "hoof": (.792, .045)},
    }
    offsets = {}
    for group, points in panel_seeds.items():
        coords = {key: (low + span * np.array([.50, yz[0], yz[1]]))[1:] for key, yz in points.items()}
        offsets[group] = {"reviewed_YZ_fraction": points,
                          "projected_segments_yz_mm": {
                              a + "_to_" + b: f(name, np.linalg.norm(v1 - v2))
                              for (a, v1), (b, v2) in zip(coords.items(), list(coords.items())[1:])}}
    with np.load(out / "measurements" / (name + ".npz")) as raw:
        profiles = {}
        for cut, z, key in (("y380", .62, "shoulder"), ("y770", .60, "hip")):
            actual_z = low[2] + z * span[2]
            x = section_void(raw[cut][..., [0, 2]], 0, actual_z)
            profiles[key] = {"section": cut, "z_mm": f(name, actual_z),
                             "outer_span_x_mm": f(name, np.ptp(x)) if len(x) >= 2 else None}
    hoof_cuts = summary[name]["sections"]["z025"]["curves"]
    hooves = [f(name, row["bounds_mm"]["xyz"][:2]) for row in hoof_cuts if row["closed"] and row["length_mm"] > 2][:4]
    poll_to_muzzle = np.linalg.norm(span[1:] * (np.array([.045, .59]) - [.17, .95]))
    shoulder_to_rump = span[1] * (.875 - .38)
    return {"leg_profiles": offsets, "transverse_outer_span_samples": profiles,
            "visible_muzzle_to_poll_projected_mm": f(name, poll_to_muzzle),
            "shoulder_to_rump_projected_mm": f(name, shoulder_to_rump),
            "visible_head_span_versus_shoulder_to_rump": poll_to_muzzle / shoulder_to_rump,
            "four_hoof_XY_sections_mm": hooves,
            "method": "Manual point seeds in calibrated orthographic side view; projected joint lengths are inferred. "
                      "Transverse outside spans and the four hoof contours are direct cut measurements."}


def pawn_support(out, summary):
    base = summary["pawn_body"]["rays"]["base"]
    with np.load(out / "measurements" / "pawn_body.npz") as raw:
        z = raw["base_hits"][..., 0]
        u, v = np.meshgrid(raw["base_u"], raw["base_v"])
        levels = z - np.nanmin(z)
        margin = {}
        mid_x, mid_y = (np.max(u) + np.min(u)) * .5, (np.max(v) + np.min(v)) * .5
        for dz in (.15, .3, .5, 1.0):
            contact = levels <= dz
            margin[str(dz)] = {"area_mm2_by_grid": float(contact.sum() * np.diff(u[0])[0] * np.diff(v[:, 0])[0]),
                               "contact_sample_percentage_of_footprint": float(contact.sum() / np.isfinite(z).sum() * 100),
                               "contact_sample_XY_span_mm": [float(np.ptp(u[contact])), float(np.ptp(v[contact]))],
                               "sample_mid_pos_to_AABB_center_mm": float(np.hypot(u[contact].mean() - mid_x, v[contact].mean() - mid_y))}
        a, b, c = base["base_plane_proxy"]["linear_coefficients_abc"]
        support = np.isfinite(z) & (levels <= 2.2) & (np.abs(u - mid_x) <= .37 * summary["pawn_body"]["bounds_mm"]["xyz"][0]) & (
            np.abs(v - mid_y) <= .37 * summary["pawn_body"]["bounds_mm"]["xyz"][1])
        return {"plane_tilt_deg": math.degrees(math.atan(math.hypot(a, b))),
                "fit_median_Z_mm": c, "abs_residual_p95_mm": quantile(abs(z[support] - (a * u[support] + b * v[support] + c)), .95),
                "contact": margin}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    out = args.output
    summary = measures(out)
    viewer = read(out / "survey" / "sources.json")
    anatomy = read(out / "measurements" / "anatomy.json")
    rows = {}
    for record in viewer.values():
        if "asset_id" not in record:
            continue
        name = record["asset_id"]
        factor, low, high, rationale = SCALES[name]
        m2 = record["m3_scale_from_import_BU_to_m"]
        rows[name] = {"source": record["source"], "neutral_master": f"{name}.blend",
                      "factor_vs_m2_master": factor, "planning_range_vs_m2_master": [low, high],
                      "metres_per_import_BU": factor * m2,
                      "planning_range_metres_per_import_BU": [low * m2, high * m2],
                      "existing_master_xyz_mm": summary[name]["bounds_mm"]["xyz"],
                      "proposed_xyz_mm": f(name, summary[name]["bounds_mm"]["xyz"]),
                      "landmark_basis": rationale}
    save(out / "scale-manifest.json", {
        "stage": "M3A_PROPOSED", "scene_metres_per_BU": 1, "reported_length_unit": "mm",
        "basis": "Z-up, forward -Y, positive X character-left. Global absolute anchor: pawn scan 59 mm.",
        "scale_type": "uniform only; factor_vs_m2_master is relative to preserved neutral master",
        "range_meaning": "Exploration range for design and proxy samples. Interface-level verification is recorded separately.",
        "assets": rows,
        "integral_subregions": {"knight_saddle": "knight_horse", "knight_stirrup_L": "knight_horse",
                               "knight_stirrup_R": "knight_horse"}})
    with (out / "dimensions.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["asset", "raw_import_x_BU", "raw_import_y_BU", "raw_import_z_BU",
                         "prior_master_x_mm", "prior_master_y_mm", "prior_master_z_mm",
                         "proposal_x_mm", "proposal_y_mm", "proposal_z_mm", "uniform_factor"])
        for record in (r for r in viewer.values() if "asset_id" in r):
            name = record["asset_id"]
            obj_min, obj_max = [np.asarray([obj["bounds"][key] for obj in record["raw"]]) for key in ("min", "max")]
            writer.writerow([name, *(obj_max.max(axis=0) - obj_min.min(axis=0)), *rows[name]["existing_master_xyz_mm"],
                             *rows[name]["proposed_xyz_mm"], rows[name]["factor_vs_m2_master"]])
    interfaces = {
        "body_internal": {name: body_lower_and_arm(out, summary, name) for name in anatomy},
        "cape_inner": {name: cape_inner(out, name) for name in ("king_cloak", "bishop_cope")},
        "seats": {chair: seat_compatibility(summary, anatomy, body, chair) for body, chair in (
            ("king_body", "king_throne"), ("queen_body", "queen_throne"))},
        "grip_sections_xy_mm": {name: grip(summary, name, cuts) for name, cuts in {
            "king_sword": ("z060", "z100"), "king_sheathed": ("z060", "z100"), "rook_sword": ("z100", "z140", "z180"),
            "bishop_book": ("z100", "z450", "z900"), "bishop_crozier": ("z450", "z550", "z650"),
            "knight_spear": ("z370", "z450", "z550")}.items()},
        "shield": {shield: shield_window(out, anatomy, body, shield) for body, shield in (
            ("rook_body", "rook_shield"), ("knight_rider", "knight_shield"))},
        "scabbard": scabbard_profile(summary),
        "mount": horse_and_rider(out, summary, anatomy),
        "horse_anatomy": horse_anatomy(out, summary),
        "pawn": pawn_support(out, summary),
    }
    save(out / "measurements" / "interface-proxies.json", interfaces)


if __name__ == "__main__":
    main()

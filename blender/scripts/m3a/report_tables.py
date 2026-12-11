"""Build the M3A dimension and anatomical reports from measured evidence."""

import argparse
from pathlib import Path

import numpy as np

from evaluate import read


def fmt(values, digits=2):
    return " × ".join(f"{float(n):.{digits}f}" for n in values)


def table(cols):
    return ["| " + " | ".join(cols) + " |", "| " + " | ".join("---" for _ in cols) + " |"]


def row(*values):
    return "| " + " | ".join(str(v) for v in values) + " |"


def dimension_report(out, manifest, anatomy, survey):
    rows = manifest["assets"]
    source_data = {v["asset_id"]: v for v in survey.values() if "asset_id" in v}
    lines = [
        "# M3A · Khớp kích thước",
        "",
        "Đơn vị làm việc là mét, 1 BU trong scene chuẩn bằng 1 m. Các bảng trình bày mm. Trục +Z hướng lên, −Y hướng trước và +X là bên trái của nhân vật. Tốt cao 59 mm theo hiện vật MCM1488 là mốc tuyệt đối. Dùng các thân đứng Tượng và Xe làm đối chiếu tỷ lệ nhóm. Vua, Hậu và Kỵ sĩ được cân theo các mốc lộ trên scan, các tỷ lệ thân ở pose gốc và giới hạn giao diện sơ bộ.",
        "",
        "Kích thước M2 là số đọc của bản rest đã chuẩn hoá. Cột đề xuất nhân cùng một hệ số lên cả ba trục. Trong file JSON, `metres_per_import_BU` đưa từ tọa độ vừa nhập FBX/GLB đến thang đo dự kiến, còn `factor_vs_m2_master` đưa từ thang đo master M2. Ngựa dùng yaw 180° của master và Tốt dùng xoay chỉnh mặt đáy đã kiểm. Xem [manifest](scale-manifest.json) và [CSV có số đo nguồn](dimensions.csv).",
        "",
        "Các khoảng dưới đây là dải khảo sát, có thể thu hẹp bằng điều kiện từng giao diện. Chiều rộng sải tay của thân A/T‑pose được giữ trong AABB để ghi lại hình học thực. Nó có ý nghĩa khác với độ rộng quân ở trạng thái chơi.",
        "",
        *table(("Asset", "RAW nhập X/Y/Z (BU)", "Master M2 X/Y/Z (mm)", "× đề xuất · dải", "Dự kiến X/Y/Z (mm)", "UV · ảnh nhúng")),
    ]
    for name, col in rows.items():
        src = source_data[name]
        lo, hi = [np.asarray([obj["bounds"][key] for obj in src["raw"]]) for key in ("min", "max")]
        uv = max(len(obj["uv_layers"]) for obj in src["master"])
        images = sum(img["packed"] for img in src["master_images"])
        low, high = col["planning_range_vs_m2_master"]
        lines.append(row(f"`{name}`", fmt(hi.max(axis=0) - lo.min(axis=0), 3), fmt(col["existing_master_xyz_mm"]),
                         f"{col['factor_vs_m2_master']:.2f} · {low:.2f}–{high:.2f}", fmt(col["proposed_xyz_mm"]), f"{uv} · {images}"))
    lines.extend((
        "",
        "Yên, dây treo và hai bàn đạp lấy cùng hệ số 0,98 từ `knight_horse`. Chúng là các vùng trong một lưới. Giữ thứ tự ưu tiên thân → đồ mặc/đồ cầm và ngựa → yên/bàn đạp. Các ô `UNVERIFIED` trong ma trận cần số đo lại khi hình học bổ sung có mặt.",
        "",
        "## Đối chiếu vùng lộ trên scan Lewis",
        "",
        "Sáu GLB địa phương có UID và metadata The British Museum trùng với hiện vật đã dùng ở M3. Các gói GLB có mã băm khác bản lưu trong báo cáo M3. M3A nhập lại các scan địa phương, áp hướng tham khảo M3 và tính lại tỷ lệ từ chiều cao công bố. Tái hiệu chuẩn cho ra các kích thước dưới đây. Riêng `pawn.glb` có SHA‑256 giống từng byte với file Tốt địa phương và được ghi là proxy bằng scan.",
        "",
        *table(("Scan", "Catalogue X/Y/Z (mm)", "AABB scan hiệu chuẩn X/Y/Z (mm)", "Nguồn chiều cao")),
    ))
    refs = read(out / "survey" / "scans.json")
    for key, label, link in (
        ("king", "Vua", "[British Museum qua Zenodo](https://zenodo.org/records/10367633)"),
        ("queen", "Hậu", "[British Museum qua Zenodo](https://zenodo.org/records/21568249)"),
        ("bishop", "Tượng", "[Hồ sơ scan của British Museum](https://sketchfab.com/3d-models/a-bishop-from-the-lewis-chessmen-6ae2fda4faab4929b92816edd5778e4f)"),
        ("rook", "Xe", "[British Museum qua Zenodo](https://zenodo.org/records/10378987)"),
        ("knight", "Mã", "[Hồ sơ scan địa phương và chiều cao lưu ở M3](survey/scans.json)"),
        ("pawn", "Tốt", "[British Museum qua Zenodo](https://zenodo.org/records/21492467)"),
    ):
        legacy = refs[key]["prior_reference_metadata"]
        dims = read(out / "views" / ("scan_" + key) / "calibration.json")["calibrated_bounds_m"]["xyz"]
        catalogue = " × ".join("—" if v is None else f"{v * 1000:.2f}" for v in legacy["catalogue_width_depth_height_m"])
        lines.append(row(f"{label} · {legacy['accession']}", catalogue, fmt(np.asarray(dims) * 1000), link))
    lines.extend((
        "",
        "Chiều cao lịch sử của Mã theo bản kê M3 và UID nguồn đã ghép. Nguồn công khai đã thấy trang bộ sưu tập, còn độ cao 84 mm dùng theo hồ sơ cục bộ. Bản quét Tượng có sai lệch giữa các mảng quét được ghi trong mô tả của nhà cung cấp. [Bộ scan Lewis của British Museum](https://sketchfab.com/britishmuseum/collections/lewis-chessmen-a144a1513e2c48f3860a7a1d24598f9f)",
        "",
        "Cửa sổ đo bề mặt 6,0 × 1,2 mm ở giữa mặt trước của vành/mũ. Mốc đặt bằng tay trên ảnh trực giao rồi lấy tọa độ 3D bằng tia. Hai mảng căn bằng tịnh tiến tại mốc tương ứng và giữ hệ số M3A. So độ chênh chiều sâu của 225 cặp tia và kiểm chéo KDTree. Chiều cao vành là từ lát chân vành được chọn đến đỉnh. Rộng đo tại 32% chiều cao này. Kích thước của scan bị ảnh hưởng bởi chạm khắc, mòn, phần tin cậy của landmark và góc của chính chi tiết.",
        "",
        *table(("Chi tiết", "Cao RAW đã scale / scan (mm)", "Rộng RAW đã scale / scan (mm)", "P50/P90 lệch chiều sâu (mm)", "P50 KD (mm)")),
    ))
    for name, v in anatomy.items():
        f = rows[name]["factor_vs_m2_master"]
        a, b = v["visible_gear_profile_source"], v["visible_gear_profile_scan"]
        w_a, w_b = [q["four_transverse_levels"][1]["bounds_mm"]["xyz"][0] for q in (a, b)]
        patch = v.get("local_patch")
        trace = ("—", "—") if not patch else (
            f"{patch['depth_delta_same_ray_mm']['p50']:.2f} / {patch['depth_delta_same_ray_mm']['p90']:.2f}",
            f"{patch['source_to_scan_KD_sample_mm']['p50']:.2f}")
        lines.append(row(f"`{name}`", f"{a['gear_rise_mm']*f:.2f} / {b['gear_rise_mm']:.2f}",
                         f"{w_a*f:.2f} / {w_b:.2f}", *trace))
    lines.extend((
        "",
        "Vành mão Hậu nằm sát kích thước vùng scan ở phép đo ngang. Vành Vua và mitre Tượng hẹp hơn rõ rệt. Tăng cả hệ số thân để trùng riêng kích thước ngang sẽ phá tỷ lệ chi khác hoặc giao diện ghế/áo. Giữ các chi tiết lộ ở baseline và đưa chênh lệch vào quyết định mỹ thuật. Tượng và Kỵ sĩ có bảng chiều ngang theo bốn mốc, còn đối chiếu bề mặt dày chờ xác nhận mảng tương ứng rõ hơn. Tốt dùng cùng tệp nên đối chiếu theo vòm và mặt đế có giá trị xác nhận nguồn, với bài mặt đất riêng.",
        "",
        "Duyệt silhouette và khoảng cách bề mặt toàn quân sau khi có hình học chức năng và tư thế đối chiếu thống nhất. Kích thước phần chân bị áo che và khoang trong trang bị lấy từ proxy thiết kế của dự án.",
        "",
        "[Scan chính diện](plates/references/front.png) · [Scan từ trái](plates/references/left.png) · [Số đo cục bộ](measurements/reference-local.json) · [Các mốc chi](anatomical-proportions.md)",
    ))
    (out / "dimension-matching.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def anatomical_report(out, manifest, anatomy):
    rows = manifest["assets"]
    lines = [
        "# M3A · Tỷ lệ giải phẫu ở pose gốc",
        "",
        "**Quan sát trực tiếp** gồm AABB, bề mặt mày và phần dưới mặt nhìn thấy, điểm đầu ngón nhìn từ trước, bề ngang vỏ ngoài tại lát, tiết diện bàn tay, và phần ngoài giày khi thấy hai đường chân riêng. Khoảng từ đỉnh đến mặt dưới có cả mũ hoặc vương miện và phần râu nếu có.",
        "",
        "**Suy ra** gồm vị trí tâm vai, khuỷu, cổ tay, hông, gối và cổ chân. Lấy trung điểm bề dày theo tia tại vị trí đọc trên ảnh. Kích thước đoạn chi là dây cung giữa hai mốc, sai số chủ yếu do mốc bị che. Hình học bên trong váy, tâm khớp và đốt từng ngón còn chờ đối chiếu ở M3B. Với Vua/Xe/Tượng, đầu thấp gần râu dựa vào bề mặt nhìn thấy. Hậu có vùng cằm quan sát được và hai chân bên trong váy chưa tách.",
        "",
        "Số đo tính theo mm M3A. Dải mở dưới tay là giá trị lớn nhất của khe chiếu ở pose gốc giữa mép tay và thân trong ROI, với một hàng tia xuyên hết trục Y. Thời điểm chạm ở vai và độ quét khi gập tay thuộc bước tiếp theo.",
        "",
        *table(("Thân", "Cao", "Đỉnh mũ–dưới mặt", "Tỷ lệ với chiều cao", "Mày–dưới mặt (chiếu Z)", "Vai ước lượng", "Hông ước lượng", "Vỏ ngoài tại hông X/Y")),
    ]
    for name, v in anatomy.items():
        f = rows[name]["factor_vs_m2_master"]
        m = v["metrics"]
        lines.append(row(f"[`{name}`](plates/orthographic/{name}.png)", f"{rows[name]['proposed_xyz_mm'][2]:.2f}",
                         f"{f*m['surface_crown_or_helmet_to_face_lower_mm']:.2f}", f"{100*m['head_with_gear_to_total_height']:.1f}%",
                         f"{f*m['brow_to_lower_visible_face_projected_mm']:.2f}", f"{f*m['shoulder_width_projected_mm']:.2f}",
                         f"{f*m['hip_width_projected_mm']:.2f}", fmt(np.asarray(m["hip_robe_envelope"]["bounds_mm"]["xyz"][:2]) * f)))
    lines.extend((
        "",
        *table(("Thân / bên", "Cánh tay", "Cẳng tay", "Cổ tay–đầu ngón", "Đùi", "Cẳng chân", "Hông–sàn theo Z", "Giày X/Y/Z dưới cữ mắt cá")),
    ))
    for name, v in anatomy.items():
        f = rows[name]["factor_vs_m2_master"]
        m = v["metrics"]
        for side in "LR":
            segments = m[side + "_segment_mm"]
            boot = m["observed_low_boot_envelopes"][side]
            lines.append(row(f"`{name}` / {side}", *(f"{f*segments[key]:.2f}" for key in (
                "upper_arm", "forearm", "wrist_to_tip_chord", "thigh", "shin", "hip_to_sole_vertical")),
                fmt(np.asarray(boot["xyz"]) * f) if "xyz" in boot else "Giày liền mặt đáy váy"))
    lines.extend((
        "",
        "## Lòng bàn tay và ngón",
        "",
        "U và V là hai hướng trong lát xiên cục bộ theo trục từ cổ tay tới đầu ngón. Lát 42% dùng làm proxy bề ngang và dày của lòng tay mở. Lát 80% dùng để đọc các đảo ngón nhìn thấy. Các ngón có thể chồng hình chiếu trong một trục hoặc kết thúc trước lát. Báo cáo giữ danh tính ngón là chưa xác nhận khi chưa lần theo được biên 3D. Dải tách hoặc khối ngón dính được đánh giá cùng ảnh cận và nhiều lát.",
        "",
        *table(("Thân / bên", "Lòng tay U/V tại 42% (mm)", "Số đảo kín tại 68%, 80%, 90%", "U/V các đảo tại 80% (mm)")),
    ))
    for name, v in anatomy.items():
        f = rows[name]["factor_vs_m2_master"]
        for side, sections in v["hand_sections"].items():
            palm = sections[1]["local_envelope"]
            loops = [len(q["closed_contours"]) for q in sections[3:]]
            dig = " · ".join(fmt(np.asarray(r["bounds_mm"]["xyz"][:2]) * f) for r in sections[4]["closed_contours"]) or "—"
            lines.append(row(f"[`{name}`](plates/hands/{name}.png) / {side}",
                             fmt(np.asarray(palm["xyz"][:2]) * f) if palm else "—",
                             " / ".join(map(str, loops)), dig))
    horse = read(out / "measurements" / "interface-proxies.json")["horse_anatomy"]
    line_names = {
        "front": ("Vai → khuỷu", "Khuỷu → cổ chân trước", "Cổ chân trước → móng"),
        "hind": ("Hông → gối", "Gối → cổ chân sau", "Cổ chân sau → móng"),
    }
    lines.extend((
        "", "## Ngựa",
        "",
        "Ước lượng khớp ngựa lấy từ dáng nghiêng, với đoạn đo chiếu lên mặt Y/Z. Vị trí khớp dưới yếm và yên là mốc suy từ hình ngoài.",
        "",
        *table(("Vùng", "Các đoạn chiếu Y/Z (mm)")),
    ))
    for group, side in (("front", "Chân trước"), ("hind", "Chân sau")):
        values = horse["leg_profiles"][group]["projected_segments_yz_mm"].values()
        lines.append(row(side, " · ".join(f"{label} {val:.2f}" for label, val in zip(line_names[group], values))))
    shoulder = horse["transverse_outer_span_samples"]["shoulder"]["outer_span_x_mm"]
    hip = horse["transverse_outer_span_samples"]["hip"]["outer_span_x_mm"]
    lines.extend((
        "",
        f"Bề ngang vỏ ngoài qua hai lát vai/hông là {shoulder:.2f}/{hip:.2f} mm. Từ mõm tới đỉnh đầu ngựa khoảng "
        f"{horse['visible_muzzle_to_poll_projected_mm']:.2f} mm so với dải vai–mông khoảng "
        f"{horse['shoulder_to_rump_projected_mm']:.2f} mm trên hình chiếu. Bốn lát móng X/Y lần lượt "
        + ", ".join(fmt(pair) for pair in horse["four_hoof_XY_sections_mm"]) + " mm.",
        "",
        "[Mặt cắt ngựa](plates/sections/knight_horse.png) quan sát bốn móng, gầm bụng và bề ngang thân dưới yên. Các số đo chỗ cưỡi và bàn đạp ở [ma trận](interfaces.md). Tốt là khối điêu khắc cứng được đánh giá ở mặt đế.",
        "",
        "[Dữ liệu tọa độ, đoạn chi, bề mặt và lát tay](measurements/anatomy.json) · [Khoang và khe chức năng](functional-cavities.md)",
    ))
    (out / "anatomical-proportions.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    out = args.output
    manifest = read(out / "scale-manifest.json")
    anatomy = read(out / "measurements" / "reference-local.json")
    survey = read(out / "survey" / "sources.json")
    dimension_report(out, manifest, anatomy, survey)
    anatomical_report(out, manifest, anatomy)


if __name__ == "__main__":
    main()

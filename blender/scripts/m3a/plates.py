"""Annotate Blender Workbench renders and exact triangle-section lines for review."""

import argparse
import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from evaluate import read


BG = "#142130"
PANEL = "#1a2a3a"
TEXT = "#edf3f7"
SECOND = "#a9bdca"
TEAL = "#6ce3d5"
AMBER = "#fabd78"
GRID = "#354b5d"
BOUNDS = "#63918e"
TITLES = {
    "king_body": "Vua · Thân", "king_cloak": "Vua · Áo choàng", "king_scabbard": "Vua · Bao kiếm",
    "king_sheathed": "Vua · Kiếm tra bao đúc liền", "king_sword": "Vua · Kiếm", "king_throne": "Vua · Ngai",
    "queen_body": "Hậu · Thân", "queen_throne": "Hậu · Ngai",
    "bishop_body": "Tượng · Thân", "bishop_book": "Tượng · Sách", "bishop_cope": "Tượng · Cope",
    "bishop_crozier": "Tượng · Quyền trượng",
    "rook_body": "Xe · Thân Warder", "rook_shield": "Xe · Khiên", "rook_sword": "Xe · Kiếm",
    "knight_rider": "Mã · Kỵ sĩ", "knight_horse": "Mã · Ngựa, yên và bàn đạp", "knight_shield": "Mã · Khiên",
    "knight_spear": "Mã · Giáo", "pawn_body": "Tốt · Scan dùng làm proxy",
}
VIEWS = {
    "front": "Trước · −Y", "left": "Trái · +X", "back": "Sau · +Y",
    "top": "Trên · +Z", "right": "Phải · −X", "bottom": "Đáy · −Z",
}
BODY_CUTS = (("z060", "Đế và mắt cá"), ("z180", "Khối dưới gấu"), ("z300", "Đường qua chân dưới lớp áo"),
             ("x500", "Dọc giữa thân"), ("y500", "Dọc trước / sau qua chân và tay"), ("upper_air", "Khe hở chiếu dưới tay"))
CUTS = {
    "king_cloak": (("z300", "Lòng bên dưới"), ("z750", "Lòng ngang vai"), ("z940", "Miệng cổ"), ("x500", "Mặt trong và ngoài"),
                   ("y620", "Mặt cắt dọc áo"), ("back_wall", "Thành theo tia qua lưng")),
    "bishop_cope": (("z300", "Lòng thân"), ("z750", "Vai và mép mở"), ("z940", "Miệng cổ"),
                    ("x500", "Mặt trong và ngoài"), ("y620", "Mép gấu và lòng áo"),
                    ("back_wall", "Thành theo tia qua lưng")),
    "king_throne": (("z300", "Mặt cắt dưới ghế"), ("z450", "Mép tay vịn"), ("z940", "Tựa lưng trên"), ("x500", "Mặt ngồi và tựa lưng"),
                    ("x770", "Mặt cắt qua thành bên"), ("seat", "Vùng sàn ghế (tia từ trên)")),
    "queen_throne": (("z300", "Mặt cắt dưới ghế"), ("z550", "Mép tay vịn"), ("z940", "Tựa lưng trên"), ("x500", "Mặt ngồi và tựa lưng"),
                     ("x770", "Mặt cắt qua thành bên"), ("seat", "Vùng sàn ghế (tia từ trên)")),
    "king_scabbard": (("z025", "Qua môi đáy"), ("z450", "Thân giữa"), ("z940", "Đầu kín"),
                      ("x500", "Dọc chiều tra"), ("y500", "Dọc theo mặt trang trí"), ("mouth_axial_from_low", "Tia vào từ miệng −Z")),
    "king_sheathed": (("z100", "Chuôi"), ("z180", "Giao giữa bao và chắn"), ("z650", "Khối thân bao"),
                      ("x500", "Dọc cụm liền khối"), ("y500", "Dọc mặt ngoài"), ("long_axis_core", "Độ dày khối qua thân bao")),
    "king_sword": (("z100", "Chuôi"), ("z140", "Chắn tay"), ("z450", "Bề rộng và dày lưỡi"),
                   ("x500", "Mặt cắt dọc"), ("y500", "Dọc mặt lưỡi"), ("grip_axis_normal", "Độ dày theo Y")),
    "bishop_book": (("z100", "Gần đáy sách"), ("z450", "Bìa, gáy và khối trang"), ("z900", "Gần đầu sách"),
                    ("x500", "Dọc bìa/trang"), ("y500", "Dọc chiều cao"), ("cover_and_spine", "Độ dày theo tia Y")),
    "bishop_crozier": (("z450", "Cán dưới"), ("z650", "Cán trên"), ("z940", "Đầu cuộn"),
                       ("x500", "Dọc qua cán"), ("y500", "Dọc chiều cao"), ("grip_axis_normal", "Độ dày theo tia Y")),
    "rook_sword": (("z100", "Đầu dải chuôi"), ("z140", "Tâm dải chuôi"), ("z450", "Giữa lưỡi"),
                   ("x500", "Mặt cắt dọc"), ("y500", "Dọc mặt lưỡi"), ("grip_axis_normal", "Độ dày theo tia Y")),
    "knight_spear": (("z370", "Cán gần vùng nắm"), ("z550", "Cán trên"), ("z850", "Tiết diện đầu"),
                     ("x500", "Dọc chiều dài"), ("y500", "Dọc cạnh"), ("grip_axis_normal", "Độ dày theo tia Y")),
    "knight_horse": (("z060", "Bốn móng và đuôi"), ("z230", "Bụng dưới và chân"), ("y620", "Ngang thân qua yên"),
                     ("x500", "Dọc giữa qua bụng"), ("stirrup_low_x", "Bàn đạp phải · tia cục bộ"),
                     ("stirrup_high_x", "Bàn đạp trái · tia cục bộ")),
    "pawn_body": (("z025", "Tiết diện thấp"), ("z450", "Thân giữa"), ("z900", "Phần vòm"),
                  ("x500", "Dọc giữa"), ("y500", "Dọc phần đế"), ("base", "Độ cao tương đối của đáy")),
}
SHIELD_CUTS = (("z550", "Hai quai và thân tấm"), ("z650", "Ngang vùng luồn tay"), ("x300", "Dọc quai hẹp"),
               ("x620", "Dọc quai rộng"), ("y700", "Dọc lớp ngoài quai"), ("strap", "Khoảng trống đo xuyên quai"))
STIRRUP_CUTS = (("x075", "Ngay mặt bàn đạp phải"), ("x925", "Ngay mặt bàn đạp trái"),
                 ("y520", "Ngang thân qua hai bàn đạp"), ("z275", "Cao độ cửa bàn đạp"),
                 ("stirrup_low_x", "Bàn đạp phải · tia cục bộ"), ("stirrup_high_x", "Bàn đạp trái · tia cục bộ"))
FONT_DIR = Path(os.environ.get("WINDIR", r"C:Windows")) / "Fonts"


def font(size, bold=False):
    return ImageFont.truetype(str(FONT_DIR / ("segoeuib.ttf" if bold else "segoeui.ttf")), size)


def load_image(path, size):
    return Image.open(path).convert("RGB").resize((size, size), Image.Resampling.LANCZOS)


def sheet(title, subtitle):
    size = (1180, 916)
    im = Image.new("RGB", size, BG)
    draw = ImageDraw.Draw(im)
    draw.text((27, 19), title, fill=TEXT, font=font(31, True))
    draw.text((28, 65), subtitle, fill=SECOND, font=font(16))
    draw.line((28, 93, size[0] - 28, 93), fill=GRID)
    return im, draw


def pos(index):
    j, i = divmod(index, 3)
    return 28 + i * 383, 109 + j * 385


def panel(draw, where, heading, sub):
    x, y = where
    draw.rounded_rectangle((x, y, x + 358, y + 362), radius=8, fill=PANEL)
    draw.text((x + 13, y + 8), heading, fill=TEXT, font=font(16, True))
    draw.text((x + 13, y + 338), sub, fill=SECOND, font=font(13))


def scale_bar(draw, x, y, pixels_per_mm, maximum, ink=TEAL):
    size = next((n for n in (50, 20, 10, 5, 2, 1, .5, .25) if n <= maximum), .1)
    length = size * pixels_per_mm
    draw.line((x, y, x + length, y), fill=ink, width=3)
    for u in (x, x + length):
        draw.line((u, y - 4, u, y + 4), fill=ink, width=2)
    draw.text((x + length + 6, y), f"{size:g} mm", fill=ink, font=font(12, True), anchor="lm")


def orthos(out, name, metadata, anatomy, cuts):
    mode = metadata["proposed_xyz_mm"]
    factor = metadata["factor_vs_m2_master"]
    source = out / "views" / name
    camera = read(source / "camera.json")
    mm_per_px = camera["span"] * 1000 * factor / 294
    text = " × ".join(f"{n:.2f}" for n in mode)
    im, draw = sheet(TITLES[name], f"Trực giao Blender · X × Y × Z dự kiến {text} mm · Hệ số đồng nhất ×{factor:.2f}")
    feature = anatomy.get(name, {}).get("points", {})
    for index, (view, label) in enumerate(VIEWS.items()):
        x, y = pos(index)
        panel(draw, (x, y), label, "Mặt ngoài nguồn trung tính")
        at = (x + 32, y + 37)
        im.paste(load_image(source / (view + ".png"), 294), at)
        origin = np.array(camera["center"]) * 1000
        basis = np.array(camera["views"][view])

        def image_point(p):
            u, v = (basis @ ((np.array(p) - origin) * factor / mm_per_px))[:2]
            return at[0] + 147 + u, at[1] + 147 - v

        if view in ("front", "left"):
            for key, _ in cuts[:3]:
                if not key.startswith("z"):
                    continue
                bounds = camera["bounds"]
                z = (bounds["min"][2] + bounds["xyz"][2] * int(key[1:]) / 1000) * 1000
                _, py = image_point((0, 0, z))
                draw.line((at[0] + 9, py, at[0] + 61, py), fill=TEAL, width=1)
                draw.line((at[0] + 230, py, at[0] + 285, py), fill=TEAL, width=1)
                draw.text((at[0] + 285, py - 9), key.upper(), fill=TEAL, font=font(10), anchor="rt")
        if feature and view == "front":
            labels = {"shoulder": "V", "elbow": "K", "wrist": "T", "fingertip": "N", "hip": "H", "knee": "G", "ankle": "C"}
            for side in "LR":
                for a, b in (("shoulder", "elbow"), ("elbow", "wrist"), ("hip", "knee"), ("knee", "ankle")):
                    draw.line(tuple(image_point(feature[f"{side}_{joint}"]["position_mm"]) for joint in (a, b)),
                              fill=AMBER, width=1)
            for key, landmark in feature.items():
                tag = labels.get(key.split("_")[-1])
                if not tag and key not in ("brow", "face_lower"):
                    continue
                px, py = image_point(landmark["position_mm"])
                ink = AMBER if landmark["basis"].startswith("INFERRED") else TEAL
                draw.ellipse((px - 3, py - 3, px + 3, py + 3), fill=ink)
                if tag:
                    draw.text((px + (7 if key.startswith("L") else -7), py), tag, fill=ink, font=font(11, True),
                              anchor="lm" if key.startswith("L") else "rm")
        scale_bar(draw, at[0] + 8, at[1] + 282, 1 / mm_per_px, 80 * mm_per_px)
    if feature:
        draw.text((28, 887), "Cam · vai (V), khuỷu (K), cổ tay (T), hông (H), gối (G), cổ chân (C) suy từ vỏ ngoài. Xanh · mặt, đầu ngón (N) và vị trí lát cắt.",
                  fill=SECOND, font=font(14))
    else:
        draw.text((28, 887), "Ký hiệu Z chỉ cao độ mặt cắt theo phần nghìn chiều cao nguồn. Thanh chuẩn theo tỉ lệ dự kiến.",
                  fill=SECOND, font=font(14))
    im.save(out / "plates" / "orthographic" / (name + ".png"))


def plot_trace(draw, where, lines, labels, sub):
    x, y = where
    window = (x + 20, y + 47, x + 339, y + 319)
    lo, hi = lines.min(axis=(0, 1)), lines.max(axis=(0, 1))
    center = (lo + hi) / 2
    span = np.maximum(hi - lo, .001)
    scl = min((window[2] - window[0] - 29) / span[0], (window[3] - window[1] - 29) / span[1])
    cx, cy = (window[0] + window[2]) / 2, (window[1] + window[3]) / 2
    p = (lines - center) * np.array([scl, -scl]) + (cx, cy)
    dist = max(span)
    tick = next((n for n in (25, 20, 10, 5, 2, 1, .5, .25) if n <= dist / 4), .1)
    draw.rectangle(window, fill=BG, outline=GRID)
    for axis in (0, 1):
        for tick_value in np.arange(math.floor(lo[axis] / tick) * tick, hi[axis] + .1 * tick, tick):
            if axis == 0:
                p0 = cx + (tick_value - center[0]) * scl
                if window[0] < p0 < window[2]:
                    draw.line((p0, window[1], p0, window[3]), fill=GRID)
            else:
                p1 = cy - (tick_value - center[1]) * scl
                if window[1] < p1 < window[3]:
                    draw.line((window[0], p1, window[2], p1), fill=GRID)
    for a, b in p:
        draw.line((tuple(a), tuple(b)), fill=TEAL, width=2)
    draw.text((window[2] - 5, window[3] - 5), labels, fill=SECOND, font=font(11), anchor="rs")
    scale_bar(draw, window[0] + 9, window[1] + 12, scl, 100 / scl)
    if sub:
        draw.text((x + 13, y + 319), sub, fill=SECOND, font=font(12))


def plot_ray_map(im, draw, where, raw, name, factor, metrics, proxy):
    x, y = where
    u, v, hits, count = [raw[f"{name}_{key}"] for key in ("u", "v", "hits", "count")]
    value = hits[..., 0].copy() * factor
    valid = np.isfinite(value)
    note = ""
    emphasize = None
    if name == "seat":
        emphasize = raw["seat_floor"]
        note = "Xanh · vùng sàn ghế trống"
    elif name == "strap":
        valid = (count >= 4) & raw[name + "_paired"].astype(bool)
        value = np.abs(hits[..., 2] - hits[..., 1]) * factor
        note = "Xanh · khe dưới quai, đậm theo độ sâu"
    elif name == "base":
        value -= np.nanmin(value)
        emphasize = value <= .5
        note = "Xanh · mẫu trong 0,50 mm từ thấp nhất"
    elif name == "mouth_axial_from_low":
        value -= metrics["bounds_mm"]["min"][2] * factor
        emphasize = value <= .2
        note = "Xanh · gặp mặt bít trong 0,20 mm"
    elif name.startswith("stirrup"):
        note = "Khung cam · vùng lòng đạp được dò"
    elif name == "upper_air":
        emphasize = ~valid
        valid = np.ones_like(valid)
        value = count.astype(float)
        note = "Xanh · trống suốt trục tia, kể cả ngoại biên"
    else:
        value = np.abs(hits[..., 1] - hits[..., 0]) * factor
        valid &= np.isfinite(value) & raw[name + "_paired"].astype(bool)
        note = "Xanh · chiều dài đoạn vật liệu đầu"
    if name in ("seat", "base", "upper_air") or name.startswith("stirrup"):
        ramp_a, ramp_b = np.array([64, 89, 107]), np.array([153, 173, 187])
    else:
        ramp_a, ramp_b = np.array([29, 84, 85]), np.array([116, 232, 216])
    val = value[valid]
    low, high = np.nanmin(val), np.nanmax(val)
    t = np.nan_to_num(np.clip((value - low) / max(high - low, 1e-9), 0, 1), nan=0)
    pixels = (ramp_a + t[..., None] * (ramp_b - ramp_a)).astype(np.uint8)
    pixels[~valid] = (21, 33, 48)
    if emphasize is not None:
        pixels[emphasize] = (91, 208, 191)
    box_w, box_h = 302, 247
    width, height = float(np.ptp(u)), float(np.ptp(v))
    plot_scl = min(box_w / width, box_h / height)
    w, h = max(10, round(width * plot_scl)), max(10, round(height * plot_scl))
    left, top = x + (358 - w) // 2, y + 54 + (box_h - h) // 2
    frame = Image.fromarray(np.flipud(pixels)).resize((w, h), Image.Resampling.NEAREST)
    im.paste(frame, (left, top))
    draw.rectangle((left, top, left + w, top + h), outline=BOUNDS)
    if name.startswith("stirrup"):
        roi = proxy["mount"]["stirrup_probes"][name]
        a, b = [(mm / factor - u[0]) * plot_scl for mm in roi["y_range_mm"]]
        d, c = [(v[-1] - mm / factor) * plot_scl for mm in roi["z_range_mm"]]
        draw.rectangle((left + a, top + c, left + b, top + d), outline=AMBER, width=2)
    scale_bar(draw, x + 24, y + 307, plot_scl / factor, 80 * factor / plot_scl)
    draw.text((x + 14, y + 319), note, fill=TEXT, font=font(12))


def sections(out, name, factor, cuts, proxy, variant=""):
    title = " · Mặt cắt bàn đạp" if variant else " · Mặt cắt"
    im, draw = sheet(TITLES[name] + title, "Giao tuyến tam giác gốc và bản đồ tia · Đơn vị mm theo scale dự kiến")
    measure = read(out / "measurements" / f"{name}.json")
    with np.load(out / "measurements" / f"{name}.npz") as raw:
        for index, (key, heading) in enumerate(cuts):
            where = pos(index)
            if key in measure["sections"]:
                info = measure["sections"][key]
                axes = [i for i in range(3) if "xyz"[i] != info["axis"]]
                caption = f"{key.upper()} · {info['axis'].upper()} = {info['level_mm'] * factor:.2f} mm"
                panel(draw, where, heading, caption)
                label = " / ".join("XYZ"[i] for i in axes)
                contours = sum(row["closed"] and row["length_mm"] >= .5 for row in info["curves"])
                plot_trace(draw, where, raw[key][..., axes] * factor, label, f"{contours} đường khép trong lát")
            else:
                stats = measure["rays"][key]
                caption = f"Tia trục {'+' if stats['sign'] > 0 else '−'}{stats['axis'].upper()} · {stats['ray_count']:,} mẫu"
                panel(draw, where, heading, caption)
                plot_ray_map(im, draw, where, raw, key, factor, measure, proxy)
    draw.text((28, 884), "Đường xanh là giao tuyến đo được. Đọc cùng hướng tia, mặt đáy và ghi chú chức năng trong báo cáo.",
              fill=SECOND, font=font(14))
    im.save(out / "plates" / "sections" / (name + variant + ".png"))


def hands(out, name, factor, anatomy):
    im, draw = sheet(TITLES[name] + " · Lát bàn tay", "Ba vị trí trên mỗi tay · Lát theo hướng cổ tay đến đầu ngón suy từ pose gốc")
    with np.load(out / "measurements" / (name + "-hands.npz")) as raw:
        for side_index, side in enumerate("LR"):
            for index, t in enumerate((42, 68, 80)):
                key = f"{side}_{t}"
                record = next(row for row in anatomy[name]["hand_sections"][side]
                              if round(row["fraction_of_wrist_tip_chord"] * 100) == t)
                where = pos(side_index * 3 + index)
                label = "Tay trái" if side == "L" else "Tay phải"
                panel(draw, where, label + f" · {t}% chiều dài", "U/V · hệ trục cục bộ của lát")
                if len(raw[key]):
                    plot_trace(draw, where, raw[key][..., :2] * factor, "U / V",
                               f"{len(record['closed_contours'])} đường khép trong vùng tay")
    draw.text((28, 884), "Các đường rời xác nhận phần tách ở lát chọn. Cần kiểm đường đi 3D và mặt tiếp xúc khi thiết kế tay nắm.",
              fill=SECOND, font=font(14))
    im.save(out / "plates" / "hands" / (name + ".png"))


def scans(out):
    name_vn = {"king": "Vua", "queen": "Hậu", "bishop": "Tượng", "rook": "Xe", "knight": "Mã", "pawn": "Tốt"}
    ref = read(out / "survey" / "scans.json")
    for which in ("front", "left"):
        im, draw = sheet("Lewis Chessmen · Bản quét gốc", "Cùng thang hiển thị · The British Museum · CC BY-NC-SA 4.0 · đối chiếu nội bộ")
        size = 294
        common_span = .114
        for index, (name, row) in enumerate(ref.items()):
            source = out / "views" / ("scan_" + name)
            view = read(source / "camera.json")
            x, y = pos(index)
            meta = row["prior_reference_metadata"]
            width = round(size * view["span"] / common_span)
            panel(draw, (x, y), f"{name_vn[name]} · {meta['accession']}", "Cao " + f"{view['bounds']['xyz'][2] * 1000:.2f} mm theo catalogue")
            draw.rectangle((x + 32, y + 37, x + 326, y + 331), fill=BG)
            im.paste(load_image(source / (which + ".png"), width), (x + 179 - width // 2, y + 184 - width // 2))
            scale_bar(draw, x + 39, y + 318, size / (common_span * 1000), 20)
        draw.text((28, 885), "Bản quét dùng để đối chiếu vùng lộ. Tư thế đứng, cấu trúc bị che và các giao diện cơ học được đánh giá trên master.",
                  fill=SECOND, font=font(14))
        im.save(out / "plates" / "references" / (which + ".png"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    out = args.output
    manifest = read(out / "scale-manifest.json")
    anatomy = read(out / "measurements" / "anatomy.json")
    proxy = read(out / "measurements" / "interface-proxies.json")
    for sub in ("orthographic", "sections", "hands", "references"):
        (out / "plates" / sub).mkdir(parents=True, exist_ok=True)
    for name, row in manifest["assets"].items():
        cuts = BODY_CUTS if name in anatomy else SHIELD_CUTS if name.endswith("shield") else CUTS[name]
        orthos(out, name, row, anatomy, cuts)
        sections(out, name, row["factor_vs_m2_master"], cuts, proxy)
        if name == "knight_horse":
            sections(out, name, row["factor_vs_m2_master"], STIRRUP_CUTS, proxy, "-stirrups")
        if name in anatomy:
            hands(out, name, row["factor_vs_m2_master"], anatomy)
    scans(out)


if __name__ == "__main__":
    main()

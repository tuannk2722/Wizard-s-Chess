"""Assemble the equal-camera PNGs rendered by review_lewis_seated.py (Pillow + NumPy)."""

from pathlib import Path
import json
import sys

from PIL import Image, ImageDraw, ImageFont
import numpy as np

out = Path(sys.argv[1])
background = "#1b242c"
panel = "#2c373e"
text_color = "#f4efe5"
muted = "#c5ced0"


def font(n, bold=False):
    for name in (("segoeuib.ttf", "DejaVuSans-Bold.ttf") if bold else ("segoeui.ttf", "DejaVuSans.ttf")):
        try:
            return ImageFont.truetype(name, n)
        except OSError:
            pass
    raise RuntimeError("Install a font with Vietnamese glyphs")


def title(draw, x, y, line, size, bold=False, color=text_color):
    draw.text((x, y), line, font=font(size, bold), fill=color, anchor="lt")


def tile(name, side):
    im = Image.open(out / (name + ".png")).convert("RGBA")
    im.thumbnail((side, side), Image.Resampling.LANCZOS)
    bg = Image.new("RGBA", im.size, panel)
    bg.alpha_composite(im)
    return bg.convert("RGB")


def sheet():
    board = Image.new("RGB", (1216, 1240), background)
    draw = ImageDraw.Draw(board)
    title(draw, 38, 22, "Hậu Lewis trên ngai", 39, True)
    title(
        draw,
        39,
        78,
        "Cùng hướng ngai, mặt bàn và tỷ lệ. Mỗi hàng dùng chung một máy trực giao.",
        21,
        color=muted,
    )
    columns = [175, 524, 873]
    for x, s in zip(columns, ["Scan nguồn", "Mesh có rig", "Chồng đường bao"]):
        title(draw, x, 127, s, 23, True)
    metrics = {}
    for row, (key, caption) in enumerate(
        [("front", "Chính diện"), ("side", "Mặt bên"), ("three", "Góc ¾")]
    ):
        y = 172 + row * 335
        title(draw, 30, y + 145, caption, 23, True)
        masks = [
            np.asarray(Image.open(out / (v + "-" + key + ".png")).convert("RGBA"))[:, :, 3] > 127
            for v in ("scan", "skin")
        ]
        a, b = masks
        pixels = np.zeros((*a.shape, 3), dtype=np.uint8)
        pixels[:] = [44, 55, 62]
        pixels[a & b] = [222, 217, 202]
        pixels[a & ~b] = [248, 166, 72]
        pixels[b & ~a] = [79, 196, 238]
        metrics[key] = {
            "intersection": int((a & b).sum()),
            "union": int((a | b).sum()),
            "IoU": float((a & b).sum() / (a | b).sum()),
        }
        for x, im in zip(
            columns,
            [
                tile("scan-" + key + "-ivory", 315),
                tile("skin-" + key + "-ivory", 315),
                Image.fromarray(pixels).resize((315, 315), Image.Resampling.LANCZOS),
            ],
        ):
            board.paste(im, (x, y))
    for x, c, label in [
        (175, "#ded9ca", "Trùng nhau"),
        (524, "#f8a648", "Chỉ ở scan"),
        (873, "#4fc4ee", "Chỉ ở mesh có rig"),
    ]:
        draw.rectangle((x, 1190, x + 20, 1210), fill=c)
        title(draw, x + 33, 1189, label, 20, color=muted)
    board.save(out / "01-tu-the-ngoi.jpg", quality=96, subsampling=0)
    (out / "silhouette.json").write_text(json.dumps(metrics, indent=2) + "\n")


def hands():
    board = Image.new("RGB", (1360, 910), background)
    draw = ImageDraw.Draw(board)
    title(draw, 30, 22, "Tay rời má và duỗi khuỷu", 37, True)
    title(
        draw,
        32,
        78,
        "Cùng mesh và armature ở hai tư thế. Các hình cận dùng vật liệu đất sét để đọc khối bàn tay.",
        20,
        color=muted,
    )
    data = json.loads((out / "arm-test.json").read_text())
    for n, (file, label) in enumerate(
        [
            ("skin-rest-hands", "Tư thế ngồi"),
            ("extended-top", "Hai tay duỗi · nhìn từ trên"),
            ("extended-three", "Hai tay duỗi · góc ¾"),
        ]
    ):
        x = 32 + n * 448
        image = tile(file, 320)
        board.paste(image, (x + 45, 122))
        title(draw, x + 40, 455, label, 22, True)
    for n, (file, label) in enumerate(
        [
            ("palm-R", "Lòng tay phải"),
            ("backhand-R", "Mu tay phải"),
            ("palm-L", "Lòng tay trái"),
            ("backhand-L", "Mu tay trái"),
        ]
    ):
        x = 32 + n * 330
        board.paste(tile(file, 299), (x, 515))
        title(draw, x, 827, label, 21, True)
    right = data["R"]["elbowDegrees"]
    left = data["L"]["elbowDegrees"]
    title(
        draw,
        32,
        875,
        f"Góc trong khuỷu khi duỗi thử  ·  Phải {right:.1f}°  ·  Trái {left:.1f}°".replace(".", ","),
        18,
        color=muted,
    )
    board.save(out / "02-ban-tay-va-khuyu.jpg", quality=95, subsampling=0)


sheet()
hands()

"""Guard the local sample gate. Run after Blender, browser and source-hash checks."""
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def changes(out):
    image = Image.new("RGB", (1320, 720), "#101d29")
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 21)
    for i, (name, title) in enumerate([("queen_body", "Hậu"), ("king_scabbard", "Vua")]):
        archive = np.load(out / (name+"-difference.npz"))
        original = np.load(out / (name+".npz"))
        p = original["v"]
        p = p[p[:,2]< (56 if not i else 9)]
        for j, dims in enumerate([[0,1],[0,2]]):
            left = i*660 + j*320 + 20
            top = 101
            draw.text((left,35),title+("   /   X Y" if not j else "   /   X Z"),"#eff3f7",font)
            low, high = p[:,dims].min(0), p[:,dims].max(0)
            scale = min(np.array([285,470])/(high-low))
            for group, color in [(p[::5],"#384d61"), (archive["inner"],"#54c9c2"),
                                 (archive["previous"],"#ffb767")]:
                coords = (group[:,dims]-(low+high)/2)*[scale,-scale]+[left+145,top+231]
                draw.point([tuple(x) for x in coords.astype(int)],color)
    draw.text((20,600),"Xám   /   Đỉnh gốc          Cam   /   Tâm tam giác gốc đã thay đổi          Xanh   /   Tâm tam giác lòng mới",
              "#eff3f7",font)
    draw.text((20,650),"Chiếu theo trục, tỉ lệ từng ô độc lập. Chân rời được kiểm tra riêng. Phần xám có thể bị che do phép chiếu.",
              "#adc1ce",font)
    image.save(out / "difference.png")


def main(a, out):
    def read(name):
        return json.loads((out/name).read_text(encoding="utf-8"))
    assert read("source-integrity.json")["identical"]
    original = read("baseline-hashes.json")
    assert all(sha(a/key)==digest for key,digest in original.items())
    rest = read("rest-check.json")
    assert len(rest)==20 and all(r["mesh_uv_material"] and r["images"] and
                                 r["matrix_max_error"]<1e-5 for r in rest.values())
    browser = read("browser.json")
    counts = read("mesh-counts.json")
    for name in ("queen_body","king_scabbard"):
        row = read(name+"-qa.json")
        assert row["protected_differences"]==0
        assert max(row["kd"][3],row["bvh"][3]) <= .25
        assert all(item["open_or_nonmanifold"]==item["inconsistent"]==0 and item["volume_mm3"]>0
                   for item in row["topology"].values())
        assert row["before"]["first_hit_z"][-1] < row["after"]["first_hit_z"][0]
        sections = read(name+"-sections.json")
        assert all(items and all(item["closed"] for item in items) for items in sections.values())
        if name=="queen_body":
            assert row["gap"]["intersections"]==0 and row["gap"]["distances"][0]>=.4
            for z in ("6.013","26.06","51.32"):
                assert len(sections[name+"_z"+z])==2 and len(sections["L.Shoe_to_hip_z"+z])==1
        else:
            gauge = read("gauge.json")
            assert gauge["clearance_min"]>=.22 and gauge["wall_min"]>=.6
            ref = read("prop-reference.json")
            assert abs(row["after"]["first_hit_z"][0]-ref["mouth_z_mm"]-ref["sample_depth_mm"])<.001
        result = browser[name]
        assert not result["errors"] and not result["actual"]["error"] and not result["validator"]["numErrors"]
        assert result["actual"]["triangles"]==sum(counts[name].values())
        print("PASS",name,row["protected"],row["edited_faces"],result["actual"]["triangles"])
    changes(out)
    for doc in out.glob("*.md"):
        for target in re.findall(r'\]\(([^)]+)\)',doc.read_text(encoding="utf-8-sig")):
            assert (out/target).exists(), target
    print("PASS",len(original),"M3A hashes", len(rest),"rest files")
    sums = {str(p.relative_to(out).as_posix()):sha(p) for p in sorted(out.rglob("*"))
            if p.is_file() and p.name not in ("SHA256SUMS.txt","qa.log")}
    (out/"SHA256SUMS.txt").write_text("".join(f"{v}  {k}\n" for k,v in sums.items()),encoding="utf-8")
    print("SHA256",len(sums))


if __name__ == "__main__":
    main(*map(Path, sys.argv[-2:]))

"""Review the same waist and knee reference levels on both Blender exports."""
from pathlib import Path
import hashlib
import json
import sys
import re

from PIL import Image,ImageDraw,ImageFont

from pelvis import FIT

NAMES = dict(zip(FIT,["Hậu","Vua","Tượng","Xe","Kỵ sĩ"]))
BG,FG,DIM,OLD,NEW = "#10202c","#f0f5f6","#b0c5d0","#ffbd80","#72e0ce"


def text(d,x,y,s,sz=20,color=FG,bold=False):
    face="segoeuib" if bold else "segoeui"
    d.text((x,y),s,font=ImageFont.truetype(f"C:/Windows/Fonts/{face}.ttf",sz),fill=color)


def number(x):
    return f"{x:.2f}".replace(".",",")


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def frame(out,name,key,width,data):
    im=Image.open(out/"views"/(name+"-"+key+".png")).resize((width,width),Image.Resampling.LANCZOS)
    if key in ("r2","r3"):
        d=ImageDraw.Draw(im)
        seam=data[key]["seam"]
        knee=read(out/(name+"-profile.json"))["knee"]
        top=(seam+knee)*.5+1.4
        px=width/((seam-knee)*1.34)
        y0=width/2+(top-seam)*px
        y1=y0+data[key]["rise"]*px
        color=NEW if key=="r3" else OLD
        x=width*.118
        for y in (y0,y1):
            d.line((x-6,y,x+6,y),color,3)
            for col in range(int(x+13),width//2-4,10):
                d.line((col,y,col+4,y),color,1)
        d.line((x,y0,x,y1),color,3)
    return im


def plates(out):
    image=Image.new("RGB",(1670,1324),BG)
    d=ImageDraw.Draw(image)
    text(d,29,19,"M3B   /   R3      •      Tỷ lệ từ eo đến điểm tách hai đùi",36,FG,True)
    text(d,29,77,"Mỗi cột giữ nguyên góc nhìn và tỉ lệ trước – sau. Đã ẩn vạt để thấy phần thân bên trong.",23,DIM)
    for i,(name,title) in enumerate(NAMES.items()):
        qa=read(out/(name+"-qa.json"))
        old,new=qa["r2"]["rise"],qa["r3"]["rise"]
        x=29+i*325
        text(d,x,131,title,26,FG,True)
        for j,(key,caption,color) in enumerate([
            ("r2","R2    /    "+number(old)+" mm",OLD),
            ("r3","R3    /    "+number(new)+" mm",NEW),
            ("r3-side","R3    /    Nhìn bên sườn",DIM)]):
            y=180+j*362
            image.paste(frame(out,name,key,311,qa),(x,y))
            text(d,x,y+316,caption,21,color,True)
        plate=Image.new("RGB",(1480,1210),BG)
        draw=ImageDraw.Draw(plate)
        text(draw,29,16,"M3B   /   R3      •      "+title+"     /     Eo, hông và đùi trên",35,FG,True)
        text(draw,29,76,"Khoảng từ mép eo đến điểm tách đùi giảm từ "+number(old)+" xuống "+number(new)
             +" mm. Vị trí gối và đường nối vạt giữ nguyên.",23,DIM)
        for j,(key,label) in enumerate([("outside","Mốc trên trang phục"),("r2","R2   /   Trước chỉnh"),
                                        ("r3","R3   /   Sau chỉnh"),("r3-side","R3   /   Nhìn bên sườn"),
                                        ("rear","R3   /   Nhìn từ sau"),("legs","R3   /   Toàn bộ hai chân")]):
            xx,yy=29+j%3*480,140+j//3*519
            plate.paste(frame(out,name,key,460,qa),(xx,yy))
            text(draw,xx,yy+465,label,23,OLD if key=="r2" else NEW if key=="r3" else FG,True)
        plate.save(out/(name+"-review.png"))
    text(d,29,1269,"Vạch trên là đường nối eo. Vạch dưới là cao độ nơi một vòng thân tách thành hai vòng đùi trên lát cắt ngang.",21,DIM)
    image.save(out/"review.png")


def sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file,"sha256").hexdigest()


def verify(out):
    previous=out.parent/"m3b-r2"
    prior=[row.split("  ",1) for row in (previous/"SHA256SUMS.txt").read_text().splitlines()]
    for expected,filename in prior:
        assert sha(previous/filename)==expected,filename
    assert read(out/"source-integrity.json")["identical"]
    browser=read(out/"browser.json")
    counts=read(out/"mesh-counts.json")
    for name in NAMES:
        row=read(out/(name+"-qa.json"))
        body,cloth=row["body"],row["cloth"]
        assert body["boundary"]==0 and row["intersections"]==0
        assert cloth["boundary"]==read(previous/(name+"-check.json"))["expected_boundary"]
        assert all(p["nonmanifold"]==p["winding"]==p["new_self_intersections"]==0 for p in (body,cloth))
        assert row["preserved_max_mm"]<.0001 and row["seam_max_mm"]<.0001
        assert row["min_gap"]>=.4
        assert row["r3"]["rise"]<row["r2"]["rise"]
        assert abs(row["r3"]["inseam"]-row["r3"]["ray_apex"])<.12
        glb=browser[name]
        assert sum(counts[name].values())==glb["actual"]["triangles"]
        assert glb["actual"]["visible"]==body["faces"]
        assert glb["validator"]["numErrors"]==glb["validator"]["numWarnings"]==0
        assert not glb["errors"] and not glb["actual"]["error"]
        print(name,"R2/R3/gap",row["r2"]["rise"],row["r3"]["rise"],row["min_gap"])
    sums={p.relative_to(out).as_posix():sha(p) for p in sorted(out.rglob("*"))
          if p.is_file() and p.name not in ("audit.log","SHA256SUMS.txt")}
    (out/"SHA256SUMS.txt").write_text("".join(f"{v}  {k}\n" for k,v in sums.items()))
    for doc in out.glob("*.md"):
        for link in re.findall(r'\]\(([^)]+)\)',doc.read_text(encoding="utf-8-sig")):
            assert (out/link).exists(),link
    print("PASS",len(prior),"R2 files,",len(sums),"output hashes")


if __name__=="__main__":
    folder=Path(sys.argv[1])
    plates(folder)
    if "--verify" in sys.argv:
        verify(folder)

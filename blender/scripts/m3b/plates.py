"""Assemble Vietnamese review plates from Workbench frames and actual cut segments."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(sys.argv[-1])
TEAL, GOLD, WHITE, MUTED = "#73dfcf", "#ffc37c", "#f2f5f3", "#b5c5d2"


def label(draw, xy, text, size, color=WHITE, bold=False):
    font = ImageFont.truetype("C:/Windows/Fonts/segoeui"+("b" if bold else "")+".ttf", size)
    draw.text(xy, text, font=font, fill=color)


def read(name):
    return json.loads((ROOT/name).read_text(encoding="utf-8"))


def number(value):
    return f"{value:.3f}".replace(".",",")


def plate(name, title, subtitle, frames, planes, footer):
    image = Image.new("RGB",(1480,1570),"#0e1c28")
    d = ImageDraw.Draw(image)
    label(d,(36,22),"WIZARD’S CHESS     /     M3B     •     MẪU 01     /     "+title,32,WHITE,True)
    label(d,(36,75),subtitle,22,MUTED)
    for i, (file, heading) in enumerate(frames):
        x,y = 34+474*(i%3), 132+493*(i//3)
        photo = Image.open(ROOT/"views"/(file+".png")).resize((454,454),Image.Resampling.LANCZOS)
        image.paste(photo,(x,y))
        d.rectangle((x,y+411,x+453,y+453),fill="#243545")
        label(d,(x+13,y+417),heading,20,WHITE,True)
    sections = np.load(ROOT/(name+"-sections.npz"))
    queen = name=="queen_body"
    for i,(z,heading) in enumerate(planes):
        x,y = 34+474*i, 1118
        d.rectangle((x,y,x+453,y+343),fill="#192b39")
        label(d,(x+16,y+11),heading,20,WHITE,True)
        body = sections[name+"_z"+str(z)]
        if queen:
            second = sections["L.Shoe_to_hip_z"+str(z)]
        else:
            ref = read("prop-reference.json")
            line = np.array(ref["projection"])-ref["origin_mm"][:2]+[0,ref["offset_y"]]
            second = np.stack((line,np.roll(line,1,axis=0)),axis=1)
        center = (body.max((0,1))+body.min((0,1)))/2
        scale = min(np.array([414,264])/np.ptp(body,axis=(0,1)))
        for group, color in ((body,TEAL),(second,GOLD)):
            lines = (group-center)*[scale,-scale]+[x+227,y+186]
            for edge in lines:
                d.line(edge.ravel().tolist(),color,3)
        units = 5 if queen else 1
        d.line((x+15,y+320,x+15+scale*units,y+320),WHITE,3)
        label(d,(x+24+scale*units,y+307),str(units)+" mm",16)
    label(d,(34,1478),footer,21,TEAL,True)
    label(d,(34,1517),"Ảnh cắt chỉ để kiểm tra. Màu hiển thị dùng để phân biệt bề mặt. Các lát ngang nhìn từ +Z, trục +X hướng sang phải.",20,MUTED)
    image.save(ROOT/(name+"-review.png"))


q = read("queen_body-qa.json")
g = read("gauge.json")
plate("queen_body", "HẬU   /   CHÂN TRÁI VÀ LÒNG VÁY",
      "Khe nhỏ nhất theo mẫu đo "+number(q["gap"]["distances"][0])+" mm     •     "
      +str(q["gap"]["intersections"])+" cặp tam giác giao nhau giữa chân và váy     •     Chân phải giữ nguyên",
      [("sole-before","01   Đáy gốc · giày liền đáy"),
       ("sole-after","02   Đáy thử · bên trái ảnh đã mở"),
       ("hollow","03   Lòng váy · ẩn chân thử"),
       ("hem-before","04   Vòm gấu ban đầu"),
       ("hem-after","05   Vòm gấu và giày mới"),
       ("side-cut","06   Cắt sườn · X = 8,80 mm")],
      [(6.013,"Cổ chân  /  Z = 6,01 mm"),(26.06,"Gối  /  Z = 26,06 mm"),(51.32,"Hông  /  Z = 51,32 mm")],
      "Mặt cắt    •    Xanh là các đường biên váy. Cam là đường biên chân mẫu, từ giày đến hông.")
plate("king_scabbard","VUA   /   ĐOẠN MIỆNG BAO",
      "Đoạn thử 8,60 mm     •     Hành trình cữ 8,00 mm     •     Khe nhỏ nhất "+number(g["clearance_min"])
      +" mm     •     Thành theo tia ngang nhỏ nhất "+number(g["wall_min"])+" mm",
      [("port-before","01   Mặt đáy gốc · bít kín"),
       ("port-after","02   Miệng sau khi mở"),
       ("lip-after","03   Mép nhìn nghiêng"),
       ("lip-before","04   Vỏ ngoài gốc để đối chiếu"),
       ("port-cut","05   Cắt dọc · Y = 0"),
       ("port-side","06   Cắt dọc · X = 0")],
      [(-1.04,"Miệng  /  Z = −1,04 mm"),(2.8,"Giữa  /  Z = 2,80 mm"),(6.8,"Cuối cữ  /  Z = 6,80 mm")],
      "Mặt cắt    •    Xanh là vỏ và lòng mẫu. Cam là cữ chiếu từ mesh đạo cụ. Đáy tạm giới hạn riêng đoạn thử.")

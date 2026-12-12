"""Review panels with actual orthographic images, overhead projections and sections."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image,ImageDraw,ImageFont

from patterns import SPECS

LABELS = ['Hậu','Vua','Tượng','Xe','Kỵ sĩ']
ROOT = Path(sys.argv[1])
BLUE,GOLD,FG,MUTE,BG = '#69daca','#ffbb75','#f1f4f6','#b1c3d1','#101e2b'


def label(d,x,y,txt,size=21,colour=FG,bold=True):
    font = ImageFont.truetype('C:/Windows/Fonts/segoeui'+('b' if bold else '')+'.ttf',size)
    d.text((x,y),txt,font=font,fill=colour)


def read(stem):
    return json.loads((ROOT/(stem+".json")).read_text())


def fmt(x):
    return f'{x:.3f}'.replace('.',',')


def photo(image,x,y,file,text,width=436):
    image.paste(Image.open(ROOT/'views'/(file+'.png')).resize((width,width),Image.Resampling.LANCZOS),(x,y))
    d=ImageDraw.Draw(image)
    d.rectangle((x,y+width,x+width-1,y+width+46),fill='#223646')
    label(d,x+14,y+width+8,text,20)


def section(image,name,kind,heading,x,y,width=436,height=350):
    canvas=Image.new('RGB',(width*2,height*2),'#182b3b')
    d=ImageDraw.Draw(canvas)
    if kind=='plan':
        fabric = np.load(ROOT/(name+'-fabric.npz'))
        p = fabric['v'][fabric['edge'],:2]
        cloth = np.stack((p,np.roll(p,1,axis=0)),axis=1)
        obj = np.load(ROOT/(name+'-figure.npz'))
        v,f = obj['v'],obj['f']
        z=read(name+'-stance')['1']['z_cut']
        leg = v[f[v[f,2].max(1)<=z+.0001],:2]
    else:
        data = np.load(ROOT/(name+'-cuts.npz'))
        cloth,leg = data[kind+'skirt'],data[kind+'body']
        leg = leg[abs(leg[:,:,0]).max(1)<11]
    center = (cloth.min((0,1))+cloth.max((0,1)))/2
    scale = min(np.array([width-32,height-85])/np.ptp(cloth,axis=(0,1)))
    for points,color in ((leg,GOLD),(cloth,BLUE)):
        p = ((points-center)*[scale,-scale]+[width/2,height/2+12])*2
        for seg in p:
            if len(seg)==3:
                d.polygon(seg.ravel().tolist(),fill=color)
            else:
                d.line(seg.ravel().tolist(),fill=color,width=5)
    image.paste(canvas.resize((width,height),Image.Resampling.LANCZOS),(x,y))
    d=ImageDraw.Draw(image)
    label(d,x+14,y+10,heading,20)
    d.line((x+15,y+height-19,x+15+5*scale,y+height-19),fill=FG,width=2)
    label(d,x+25+5*scale,y+height-32,'5 mm',16,MUTE,False)


def people():
    grid = Image.new("RGB",(1600,1468),BG)
    g = ImageDraw.Draw(grid)
    label(g,26,19,"M3B   /   R2      •      Khoảng trống dưới trang phục",35)
    label(g,26,76,"Từ trên xuống     Dáng đứng    /    Nhìn từ đáy    /    Ẩn vạt    /    Chiếu giày lên đường gấu",22,MUTE,False)
    for i,(name,title) in enumerate(zip(SPECS,LABELS)):
        q=read(name+'-check')
        foot=read(name+'-stance')
        margin=min(r['margin_mm'] for r in foot.values())
        image=Image.new('RGB',(1400,1590),BG)
        d=ImageDraw.Draw(image)
        label(d,30,21,'M3B   /   R2      •      '+title+'      /      Hai chân và vạt áo',34)
        label(d,30,79,'Giày cách đường gấu khoảng '+fmt(margin)+' mm ở điểm gần nhất theo hình chiếu. Hai lớp gặp nhau tại eo.',22,MUTE,False)
        labels=[('dressed','01    Tư thế đứng'),('base','02    Đáy mở'),('window','03    Cắt dọc qua thân'),
                ('front','04    Ẩn vạt · chính diện'),('side','05    Ẩn vạt · bên sườn'),('oblique','06    Góc chéo từ dưới')]
        for j,(view,caption) in enumerate(labels):
            photo(image,29+454*(j%3),136+501*(j//3),name+'-'+view,caption)
        for j,(key,caption) in enumerate([('plan','Hình chiếu từ trên'),('knee','Lát ngang gối'),('hip','Lát ngang hông')]):
            section(image,name,key,caption,29+454*j,1139)
        label(d,30,1512,'Xanh là viền vải. Cam là giày hoặc tiết diện cơ thể. Các ảnh ẩn vạt dùng màu kiểm tra hình học.',21,BLUE)
        image.save(ROOT/(name+'-review.png'))
        x=27+i*312
        label(g,x,134,title,24)
        for j,k in enumerate(['dressed','base','front']):
            grid.paste(Image.open(ROOT/'views'/(name+'-'+k+'.png')).resize((296,296),Image.Resampling.LANCZOS),(x,180+j*305))
        section(grid,name,'plan',fmt(margin)+' mm',x,1096,296,290)
    label(g,26,1407,"Xanh là đường gấu nhìn từ trên xuống. Cam là hình chiếu giày. Số đo là khoảng cách gần nhất giữa các đỉnh lấy mẫu.",21,BLUE)
    grid.save(ROOT/'review.png')


def accessory():
    stats=read('prop-check')
    im=Image.new('RGB',(1400,1230),BG)
    d=ImageDraw.Draw(im)
    label(d,29,22,'M3B   /   R2      •      Vua     /     Mặt miệng bao',34)
    label(d,29,78,'Mặt vành phẳng trên XY. Độ chênh cao tại các đỉnh của 1.520 tam giác mặt vành bằng 0 mm.',22,MUTE,False)
    for i,(v,caption) in enumerate([('before','01    Vành gốc · nhìn ngang'),('level','02    Vành mới · cùng góc'),
                                  ('angle','03    Góc chéo'),('base','04    Nhìn thẳng vào miệng'),('cut','05    Cắt dọc qua lòng')]):
        photo(im,29+454*(i%3),132+508*(i//3),'prop-'+v,caption)
    for i,(txt,k) in enumerate([('Chiều sâu mẫu','depth'),('Khoảng hở nhỏ nhất theo cữ','gap_min'),
                                ('Khoảng gần nhất tới mặt ngoài','side_nearest')]):
        label(d,964,688+i*130,txt,21,MUTE,False)
        label(d,964,724+i*130,fmt(stats[k])+' mm',32,BLUE)
    label(d,29,1153,'Cùng hệ tọa độ với bản rest. Màu xanh đánh dấu các mặt trong. Vân chéo ngoài vành là chi tiết có sẵn trên mẫu gốc.',20,MUTE,False)
    im.save(ROOT/'king_scabbard-review.png')


people()
accessory()

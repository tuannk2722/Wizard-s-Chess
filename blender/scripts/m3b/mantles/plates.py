"""Illustrated comparison of R4 controls, R5 rest, and the opened cope."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont

BG,FG,GRAY,AQUA,GOLD,BLUE='#101f2c','#f4f7fa','#aec3d6','#77e2c1','#ffca8a','#8db9ff'
K,B='king_cloak','bishop_cope'


def text(im,x,y,label,sz=23,color=FG,bold=False):
    f='segoeuib' if bold else 'segoeui'
    ImageDraw.Draw(im).text((x,y),label,font=ImageFont.truetype('C:/Windows/Fonts/'+f+'.ttf',sz),fill=color)


def place(out,im,name,key,x,y,size,label,color=FG):
    image=Image.open(out/'views'/(name+'-'+key+'.png'))
    im.paste(image.resize((size,size),Image.Resampling.LANCZOS),(x,y))
    text(im,x,y+size+7,label,22,color,True)


def plate(out):
    im=Image.new('RGB',(1640,1440),BG)
    text(im,29,18,'M3B    /    R5       •       Áo choàng Vua và áo lễ Tượng',39,FG,True)
    text(im,29,84,'Hai nhân vật giữ nguyên tư thế R4. Có thể vén từng vạt áo Tượng bằng Shape Keys trong Blender.',23,GRAY)
    panels=[(K,'front','Vua   /   Chính diện'),(K,'angle','Vua   /   Nhìn chếch'),(K,'rear','Vua   /   Sau lưng'),
            (K,'collar','Vua   /   Cổ và khóa áo'),(B,'front','Tượng   /   Tư thế nghỉ'),
            (B,'angle','Tượng   /   Nhìn chếch'),(B,'rear','Tượng   /   Sau lưng'),(B,'collar','Tượng   /   Cổ áo'),
            (B,'Lift.L','Lift.L    /    Vén bên trái'),(B,'Lift.R','Lift.R    /    Vén bên phải'),
            (B,'open','Vén cả hai vạt'),(B,'open-side','Vén cả hai   /   Nhìn chếch')]
    for j,(n,key,label) in enumerate(panels):
        place(out,im,n,key,28+j%4*400,147+j//4*430,382,label,AQUA if j>=8 else FG)
    im.save(out/'review.png')
    for n,title in ((K,'Vua'),(B,'Tượng')):
        im=Image.new('RGB',(1570,1230),BG)
        text(im,24,18,'M3B   /   R5     •     '+title+'     /     Cổ áo, vai và lòng áo',35,FG,True)
        text(im,24,80,'Ảnh màu ngà dùng cùng vật liệu xem thử. Ảnh cắt qua thân sử dụng vật liệu theo đối tượng.',22,GRAY)
        for j,(key,label) in enumerate([('cloth','Áo riêng'),('inside','Mặt trong'),('lining','Từ dưới gấu lên'),
                                       ('side','Nhìn bên'),('cut','Lát dọc qua vai'),('bottom','Từ dưới lên khi mặc')]):
            place(out,im,n,key,24+j%3*512,136+j//3*540,490,label)
        im.save(out/(n+'-details.png'))


def section(v,f,heights):
    z=v[:,2]
    lo=z[f].min(1)
    hi=z[f].max(1)
    for h in heights:
        t=f[(lo<h)&(hi>=h)]
        mask=z[t]<h
        i,j=np.where(mask!=mask[:,[1,2,0]])
        u,w=t[i,j],t[i,(j+1)%3]
        yield (v[u,:2]+(v[w,:2]-v[u,:2])*((h-z[u])/(z[w]-z[u]))[:,None]).reshape(-1,2,2)


def sections(out):
    im=Image.new('RGB',(1670,1480),BG)
    text(im,25,17,'Lát cắt ngang    /    Cổ, vai, ống tay và bàn tay',36,FG,True)
    text(im,25,77,'Áo ngoài',24,AQUA,True)
    text(im,181,77,'Thân và vạt trong',24,BLUE,True)
    text(im,443,77,'Ống tay',24,GOLD,True)
    text(im,650,77,'Mặt trước nằm ở phía dưới. Cùng tỷ lệ trong tất cả ô.',22,GRAY)
    for i,(n,body,key,title,hh) in enumerate([
            (K,'king_body','baseline','Vua    /    Trước chỉnh',[93,82,74,60]),
            (K,'king_body','v','Vua    /    R5',[93,82,74,60]),
            (B,'bishop_body','baseline','Tượng    /    Trước chỉnh',[70,61,46,32]),
            (B,'bishop_body','v','Tượng    /    R5 khi nghỉ',[70,61,46,32]),
            (B,'bishop_body','open','Tượng    /    Vén cả hai vạt',[70,61,46,32])]):
        y=142+265*i
        text(im,25,y,title,21,FG,True)
        def geometry():
            for part in ('figure','fabric','sleeveL','sleeveR'):
                d=np.load(out/(body+'.'+part+'.npz'))
                yield d['v'],d['f'],GOLD if part.startswith('sleeve') else BLUE
            yield np.load(out/(n+'-clean.npz'))[key],np.load(out/(n+'-rest.npz'))['f'],AQUA
        frames=[Image.new('RGB',(1200,657),'#1b3041') for _ in hh]
        for v,f,col in geometry():
            for j,segments in enumerate(section(v,f,hh)):
                pen=ImageDraw.Draw(frames[j])
                points=segments*np.array([16.1,-16.1])+[600,341]
                for line in points.reshape(-1,4):
                    pen.line(tuple(line),fill=col,width=5)
        for j,frame in enumerate(frames):
            x=25+j*409
            im.paste(frame.resize((399,219),Image.Resampling.LANCZOS),(x,y+35))
            text(im,x+7,y+40,'Z '+str(hh[j])+' mm',16,GRAY)
    im.save(out/'sections.png')


if __name__=='__main__':
    out=Path(sys.argv[1])
    plate(out)
    sections(out)

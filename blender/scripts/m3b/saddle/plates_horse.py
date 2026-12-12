"""Illustrate the seam, tack and temporary boot sections."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from plates import text,section,FG,BG,BLUE,GOLD,AQUA,GRAY
from tack import stirrup,recess,strap

out=Path(sys.argv[-1])
im=Image.new('RGB',(1680,1450),BG)
text(im,25,14,'M3B    /    R6       •       Ngựa, yên và bàn đạp',38,FG,True)
text(im,25,77,'Bản thử trên ngựa ở tư thế nghỉ. Màu phân biệt từng bộ phận. Hai giày chỉ xuất hiện trong phép đo.',23,GRAY)
for i,(name,title) in enumerate([('angle','Yên và dây bên trái'),('back','Nhìn từ phía sau'),('profile','Nhìn ngang'),
                                ('seat','Yên đã tách'),('lining','Mặt dưới yên'),('bare','Lưng sau khi nhấc yên'),
                                ('top','Từ trên xuống'),('bottom','Bụng và bốn chân'),('entry','Cửa vào theo hướng mũi giày')]):
    x=23+i%3*551
    y=126+i//3*438
    pic=Image.open(out/'views'/(name+'.png'))
    im.paste(pic.resize((405,405),Image.Resampling.LANCZOS),(x+65,y))
    text(im,x+65,y+404,title,23,AQUA,True)
im.save(out/'review.png')

im=Image.new('RGB',(1610,1230),BG)
text(im,24,18,'R6    /    Mặt tỳ và khoảng trống',36,FG,True)
for x,label,color in [(24,'Ngựa',BLUE),(180,'Yên và bàn đạp',GOLD),(464,'Giày R4',AQUA),(670,'Đơn vị mm. Mỗi hàng dùng cùng tỷ lệ.',GRAY)]:
    text(im,x,76,label,23,color,True)
horse=np.load(out/'horse-closed.npz')
seat=np.load(out/'seat-closed.npz')
body=(recess(horse['v']),horse['f'],BLUE)
saddle=(seat['v'],seat['f'],GOLD)
def tile(x,y,width,title,meshes,axes,level,center,scale):
    pic=Image.new('RGB',(width*2,600),'#1c3041')
    for v,f,col in meshes:
        seg=next(section(v[:,axes],f,[level]))
        for line in ((seg-center)*[scale,-scale]+[width,300]).reshape(-1,4):
            ImageDraw.Draw(pic).line(tuple(line),fill=col,width=4)
    im.paste(pic.resize((width,300),Image.Resampling.LANCZOS),(x,y))
    text(im,x,y+305,title,22,FG,True)

for i,(a,l) in enumerate([([1,2,0],0),([0,2,1],3)]):
    tile(24+i*790,135,766,['Dọc giữa yên   /   X = 0','Ngang tâm yên   /   Y = 3'][i],[body,saddle],a,l,
         [2 if i==0 else 0,39],39)
for i,(side,sign) in enumerate([('L',1),('R',-1)]):
    shoe=np.load(out/('boot'+side+'.npz'))
    tile(24+i*790,500,766,'Mũi giày '+('trái' if i==0 else 'phải')+'   /   Y = −3,51',
         [body,(*stirrup(sign),GOLD),(*strap(sign),GOLD),(shoe['v'],shoe['f'],AQUA)],
         [0,2,1],-3.51,[sign*19.35,16.5],49)
for i,y in enumerate([-9,0,9]):
    tile(24+i*525,865,500,'Bụng và chân   /   Y = '+str(y),[body],[0,2,1],y,[0,14],19)
im.save(out/'sections.png')

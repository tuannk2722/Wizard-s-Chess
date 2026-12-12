"""Visual evidence from the reopened seat meshes and separate contact gauges."""
from pathlib import Path
import sys,json
from PIL import Image,ImageDraw
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from plates import text,place,section,FG,BG,GRAY,BLUE,AQUA,GOLD

out=Path(sys.argv[-1])
im=Image.new('RGB',(1680,1090),BG)
text(im,26,18,'M3B   /   R8      •      Ngai Vua và Hậu',39,FG,True)
text(im,26,82,'Khối xanh ngọc biểu diễn hông và trang phục. Hai cẳng chân màu lam là mẫu R4 tách rời để kiểm khoảng hở.',23,GRAY)
cuts=Image.new('RGB',(1560,1060),BG)
text(cuts,26,18,'R8   /   Mặt đỡ và khoảng trống giữa hai tay vịn',36,FG,True)
for x,label,c in [(26,'Ngai',FG),(182,'Cữ hông',AQUA),(407,'Cẳng chân và giày',BLUE),(761,'Nét đứt chỉ ba mốc nâng cữ',GOLD)]:
    text(cuts,x,78,label,23,c,True)

def draw_mesh(tile,v,f,axes,level,center,scale,color,dash=False):
    segments=next(section(v[:,axes],f,[level]))
    draw=ImageDraw.Draw(tile)
    for a,b in (segments-center)*[scale,-scale]+np.array(tile.size)/2:
        if dash:
            length=np.linalg.norm(b-a)
            for d in np.arange(0,length,22):
                start=a+(b-a)*d/length
                end=a+(b-a)*min(1,(d+13)/length)
                draw.line((*start,*end),color,4)
        else:
            draw.line((*a,*b),color,5)

for i,(name,label) in enumerate([('king','Vua'),('queen','Hậu')]):
    for j,(key,desc) in enumerate([('angle','Nhìn chếch'),('back','Mặt sau'),('top','Từ trên'),('seat','Cữ trên mặt ghế')]):
        place(out,im,name,key,25+414*j,142+466*i,393,label+'    /    '+desc,AQUA if j==3 else FG)
    info=json.loads((out/(name+'-fit.json')).read_text())
    data=np.load(out/(name+'_throne.npz'))
    v=np.load(out/(name+'-saved.npy'))
    gauge=np.load(out/(name+'-gauge.npz'))
    g,f=gauge['v'],gauge['f']
    start=json.loads((out.parent/'m3b-r3'/(name+'_body-profile.json')).read_text())['after']
    for j in [0,1]:
        tile=Image.new('RGB',(1470,740),'#1d3042')
        x,y=28+760*j,142+451*i
        def plot(u,t,c,dash=False):
            if j:
                draw_mesh(tile,u,t,[1,2,0],6.,[-7,34 if not i else 30],10.3 if not i else 11.5,c,dash)
            else:
                draw_mesh(tile,u,t,[0,2,1],info['center'][1],[0,info['center'][2]+6],21 if not i else 24,c,dash)
        plot(v,data['f'],FG)
        plot(g,f,AQUA)
        if j:
            plot(gauge['L'],gauge['Lf'],BLUE)
            for k in [.35,.7,1.]:
                plot(g+[0,-15*k*k,(start-info['center'][2])*k],f,GOLD,True)
        cuts.paste(tile.resize((735,370),Image.Resampling.LANCZOS),(x,y))
        cap=(f"{label}    /    Ngang qua hông   •   cữ rộng {info['width']:.2f} mm" if not j else
             f"{label}    /    Lát dọc   •   mặt ghế cao {info['center'][2]:.2f} mm")
        text(cuts,x,y+378,cap.replace('.',','),23,FG,True)
im.save(out/'review.png')
cuts.save(out/'sections.png')
hands=Image.new('RGB',(1620,720),BG)
text(hands,28,16,'Hậu   /   Hai tay và mép trên của tựa lưng',37,FG,True)
text(hands,28,78,'Hai phép thử độc lập. Vàng là tay mở R4. Xanh ngọc là cữ ngón giữa ước lượng theo chiều dài từng đốt.',23,GRAY)
place(out,hands,'queen','hands',28,144,500,'Cổ tay và ống tay R4')
for i,side in enumerate('LR'):
    tile=Image.new('RGB',(1000,1000),'#1d3042')
    palm=np.load(out/('palm'+side+'.npz'))
    line=np.load(out/('finger'+side+'.npy'))
    x=line[0,0]
    center=[15.5,63.5]
    for u,t,c in [(v,data['f'],FG),(palm['v'],palm['f'],GOLD)]:
        draw_mesh(tile,u,t,[1,2,0],x,center,66,c)
    draw=ImageDraw.Draw(tile)
    for a,b in (line[:,1:]-center)*[66,-66]+500:
        draw.ellipse((a-51,b-51,a+51,b+51),fill=AQUA)
    m=555+i*530
    hands.paste(tile.resize((500,500),Image.Resampling.LANCZOS),(m,144))
    text(hands,m,650,('Tay trái' if not i else 'Tay phải')+f'    /    X = {x:.0f} mm',22,FG,True)
hands.save(out/'hands.png')

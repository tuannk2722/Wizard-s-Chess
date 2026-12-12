"""Compare R6 and R6b in matched projections, using the same world units."""
from pathlib import Path
import json,sys
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from plates import FG,BG,GRAY,AQUA,BLUE,GOLD,text,section
from proportions import assets
from tack import recess
out=Path(sys.argv[-1])
base=out.parent/'m3b-r6'
def plate(name,title,subtitle,views):
    im=Image.new('RGB',(1640,1310),BG)
    text(im,28,20,title,38,FG,True)
    text(im,28,82,subtitle,23,GRAY)
    for i,(folder,key,label) in enumerate(views):
        x=30+i%3*534
        y=144+i//3*578
        src=Image.open(folder/'views'/(key+'.png'))
        im.paste(src.resize((510,510),Image.Resampling.LANCZOS),(x,y))
        text(im,x,y+517,label,23,AQUA if folder==out else GRAY,True)
    im.save(out/(name+'.png'))
plate('review','M3B    /    R6b      •      Dáng ngựa và chiều cao bụng',
      'Hai cột đầu dùng cùng góc nhìn và tỷ lệ cho từng cặp. Cột cuối cho thấy thân ngựa khi nhấc cả cụm yên.',[
    (base,'profile','R6   /   Nhìn ngang'),(out,'profile','R6b   /   Nhìn ngang'),(out,'body','R6b   /   Bỏ yên'),
    (base,'angle','R6   /   Nhìn chếch'),(out,'angle','R6b   /   Nhìn chếch'),(out,'body3','R6b   /   Bỏ yên')])
plate('saddle','R6b    /    Yên liền hai vạt vải',
      'Chọn seat để di chuyển cả cụm. Ẩn Collection R6b | Saddle and cloth để xem riêng ngựa.',[
    (out,'cloth','Mặt bên và hoa văn'),(out,'seat','Mặt yên'),(out,'lining','Mặt dưới và hai vạt'),
    (out,'top','Từ trên xuống'),(out,'back','Mạn phải và đuôi'),(out,'bottom','Bụng, chân và bàn đạp')])

meshes=dict(assets(out))
before=np.vstack([recess(np.load(base/'horse-closed.npz')['v']),np.load(base/'seat-closed.npz')['v']])
after=np.vstack([meshes['horse'][0],meshes['seat'][0]])
def dimensions(v):
    x,y,z=v.T
    def width(mask):
        return float(np.ptp(x[mask]))
    return dict(belly=float(z[(abs(y)<3)&(abs(x)<3)].min()),
                neck=width((abs(y+15)<.6)&(abs(z-39)<.5)),
                girth=width((abs(y)<.6)&(abs(z-24)<.5)),
                tail=width((y>15.5)&(abs(z-9.5)<.5)),
                crown=float(z.max()))
report={'R6':dimensions(before),'R6b':dimensions(after)}
print(report)
(out/'dimensions.json').write_text(json.dumps(report,indent=2))
assert report['R6b']['belly']>report['R6']['belly']
for field in ['neck','girth','tail']:
    assert report['R6b'][field]<report['R6'][field]
im=Image.new('RGB',(1640,800),BG)
text(im,25,18,'Mặt cắt ngang qua hai vạt và thân ngựa',36,FG,True)
text(im,25,80,'Ngựa',24,BLUE,True)
text(im,176,80,'Yên và vải',24,GOLD,True)
text(im,415,80,'Ba lát dọc tại các mốc Y, cùng tỷ lệ. Đơn vị mm.',23,GRAY)
for i,y in enumerate([-4,2,8]):
    chart=Image.new('RGB',(1030,1170),'#1d3042')
    for k,c in [('horse',BLUE),('seat',GOLD)]:
        v,f=meshes[k]
        seg=next(section(v[:,[0,2,1]],f,[y]))
        for line in (seg*[23,-23]+[515,1120]).reshape(-1,4):
            ImageDraw.Draw(chart).line(tuple(line),fill=c,width=5)
    im.paste(chart.resize((515,585),Image.Resampling.LANCZOS),(25+i*540,144))
    text(im,25+i*540,740,'Y = '+str(y),24,FG,True)
im.save(out/'sections.png')

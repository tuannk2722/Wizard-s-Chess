"""Intersection of the saved triangles with transverse display planes."""
from pathlib import Path
import sys,json
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from plates import text,FG,BG,GRAY,AQUA,GOLD
out=Path(sys.argv[1])
rev='R9e' if (out/'refined.json').exists() else 'R9d'
prior=out.parent/('m3b-r9d' if rev=='R9e' else 'm3b-r9c')
im=Image.new('RGB',(1750,1080),BG)
text(im,25,16,rev+'   /   Lát cắt mặt trong hai khiên',38,FG,True)
text(im,27,76,'Vàng   ·   Quai và mặt khiên',24,GOLD,True)
text(im,435,76,'Xanh   ·   Tay áo hoặc bàn tay',24,AQUA,True)
text(im,843,76,'Cùng tỷ lệ trong mỗi hàng. Mỗi đường là giao tuyến với lưới.',23,GRAY)
def section(v,f,h):
    above=v[:,1]>h
    faces=f[above[f].any(1)&~above[f].all(1)]
    a=v[faces]
    b=a[:,[1,2,0]]
    crossing=(a[:,:,1]>h)!=(b[:,:,1]>h)
    a,b=a[crossing],b[crossing]
    return (a+(b-a)*((h-a[:,1])/(b-a)[:,1])[:,None])[:,::2].reshape(-1,2,2)
def draw(i,j,segs,col):
    tile=Image.new('RGB',(820,744),BG)
    canvas=ImageDraw.Draw(tile)
    for lines,color in zip(segs,col):
        for a,b in lines*((31 if i==0 else 44) if rev=='R9e' else (42 if i==0 else 65))*[1,-1]+[377,372]:
            canvas.line([tuple(a),tuple(b)],fill=color,width=5)
    im.paste(tile.resize((410,372),Image.Resampling.LANCZOS),(24+j*432,169+i*467))
for i,n in enumerate(['rook','knight']):
    k=n+'_shield'
    obj=np.load(out/(n+'_'+k+'.npz'))
    for t in range(2):
        h=[[5.04,-5.177],[4.1,-3.044]][i][t]
        body=np.load(out/(n+('_sleeveL' if t==0 else '_figure')+'.npz'))
        verts=(body['v']-obj['offset'])@obj['rotation']
        f=body['f']
        if t:
            mask=np.zeros(len(verts),bool)
            mask[body['Lhand']]=True
            f=f[mask[f].all(1)]
        q=section(verts,f,h)
        for j,root in enumerate([prior,out]):
            data=np.load(root/'masters'/(k+'.npz'))
            p=section(data['v'],data['f'],h)
            draw(i,t*2+j,[p,q],[GOLD,AQUA])
            title=('Xe' if i==0 else 'Mã')+'   /   '+('Quai lớn' if not t else 'Quai nhỏ')+'   /   '+('Trước' if not j else 'Sau')
            text(im,26+(t*2+j)*432,123+i*467,title,24,FG if not j else AQUA,True)
im.save(out/'sections.png')

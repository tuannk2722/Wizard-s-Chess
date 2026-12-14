"""Sagittal triangle sections and seated envelope measurements."""
import sys
import numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from plates import text,BG,AQUA,FG,GOLD,GRAY
o=Path(sys.argv[1]);r=o.parent
im=Image.new('RGB',(1600,1170),BG)
text(im,22,12,'R11b     /     Lát dọc qua ghế và hai chân',35,FG,True)
for i,(label,col) in enumerate(zip(['Ngai','Cơ thể','Vạt trong','Áo choàng'],[GOLD,FG,AQUA,'#ff7890'])):
    text(im,28+i*230,73,label,24,col,True)
for i,n in enumerate(['king','queen']):
    k=n=='king'
    for j,x in enumerate([.2,5.3]):
        text(im,30+i*800,110+540*j,('Vua' if k else 'Hậu')+f'    /    X = {x} mm',21,GRAY)
    for key,col in zip(['seat','figure','fabric']+(['king_cloak'] if k else []),[GOLD,FG,AQUA,'#ff7890']):
        for j,x in enumerate([.2,5.3]):
            p=np.load(o/'logs'/f'{n}-{key}-{j}.npy')
            p=p[:,1:]*[10,-10]+[355+800*i,590+540*j]
            d=ImageDraw.Draw(im)
            for a,b in p.reshape(-1,2,2):
                if min(a[1],b[1])>=133+j*540:d.line([tuple(a),tuple(b)],fill=col,width=2)
im.save(o/'sections.png')

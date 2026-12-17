"""Quantify both castle-side knight orientations. Draw the three diagnostic boards."""
import numpy as np,json,sys
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
out=Path(sys.argv[1])
src=out.parent/'m3b-r12'
fit=json.loads((out/'fit.json').read_text())
p=json.loads((src/'knight.json').read_text())['parts']
mid=(np.min([t['lo'] for t in p.values()],0)+np.max([t['hi'] for t in p.values()],0))/2
rows={}
for a in [-45,0,45]:
    c,s=np.cos(np.deg2rad(a)),np.sin(np.deg2rad(a))
    ext=[]
    for key in p:
        q=np.load(src/'logs'/('knight-'+key+'.npz'))['v'][:,:2]-mid[:2]
        ext.append(abs(q@np.array([[c,s],[-s,c]])).max(0))
    edge=30-np.max(ext,axis=0)
    rows[a]=edge.tolist()
    if a:assert min(edge)>3
print(rows)
(out/'yaw.json').write_text(json.dumps(rows,indent=2))
im=Image.new('RGB',(2190,1510),'#12202c')
draw=ImageDraw.Draw(im)
def text(x,y,t,size=29,color='#f6eddf',bold=False):
    font=ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if bold else 'arial.ttf'),size)
    draw.text((x,y),t,font=font,fill=color)
text(36,24,'R12    /    Sáu mẫu quân trên bàn 8 × 8',45,bold=True)
text(36,89,'Cùng kích thước quân. Mỗi bàn được căn vừa khung. Hàng dưới so hai Mã đối diện ở hai ô liền nhau theo cùng tỷ lệ.',27)
edge60 = min(rows[0])
edge45 = min(rows[45])
edge72 = fit['opening']['72']['all_yaw_edge']['n']
face60 = fit['horse']['60']['face']
cap60 = 'Hai Mã giao nhau khi đứng đối diện.' if face60 else f'Hai Mã tách nhau, còn cách mép ô {edge60:.2f} mm.'.replace('.', ',', 1)
cap45 = f'Mã còn cách mép ô ít nhất {edge45:.2f} mm.'.replace('.', ',', 1)
cap72 = f'Còn ít nhất {edge72:.2f} mm khi xoay tại tâm.'.replace('.', ',', 1)
for i,(k,title,caption) in enumerate([('60','60 mm   •   Mã thẳng',cap60),('60-45','60 mm   •   Mã chéo 45°',cap45),('72','72 mm   •   Mã thẳng',cap72)]):
    x=32+i*720
    col='#f6a37d' if (not i and face60) else '#8cdac8'
    text(x,161,title,35,col,True)
    im.paste(Image.open(out/('top-'+k+'.png')).resize((686,686),Image.Resampling.LANCZOS),(x,222))
    text(x,934,caption,27,col)
    im.paste(Image.open(out/('pair-'+k+'.png')).crop((0,270,1440,1330)).resize((686,505),Image.Resampling.LANCZOS),(x,990))
im.save(out/'compare.png')

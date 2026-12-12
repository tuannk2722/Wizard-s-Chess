"""Render boards and matched physical sections through both rear ornaments."""
import json,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from plates import FG,BG,GRAY,AQUA,BLUE,GOLD,text,place,section

out=Path(sys.argv[-1])
report=json.loads((out/'fit.json').read_text())
im=Image.new('RGB',(1680,1060),BG)
text(im,26,18,'M3B   /   R7      •      Mặt sau khiên của Xe và Kỵ sĩ',38,FG,True)
text(im,26,78,'Hai ảnh giữa dùng cùng góc nhìn và tỷ lệ. Bản R7 giữ lại hai quai, chốt và hoa văn của từng quân.',23,GRAY)
cuts=Image.new('RGB',(1660,1070),BG)
text(cuts,24,20,'R7    /    Lát cắt dọc qua từng quai',38,FG,True)
for x,label,color in [(24,'Trước',BLUE),(180,'Sau',AQUA),(310,'Tay và ống tay R4',GOLD),(720,'Kích thước đo tại tâm lát cắt, đơn vị mm',GRAY)]:
    text(cuts,x,83,label,24,color,True)
for i,(name,title) in enumerate([('rook_shield','Xe'),('knight_shield','Kỵ sĩ')]):
    for j,(key,label) in enumerate([('front','Mặt trước'),('before','Trước'),('after','Sau'),('angle','Toàn cảnh')]):
        place(out,im,name,key,22+414*j,140+i*456,394,title+'    /    '+label,AQUA if j==2 else FG)
    raw=np.load(out/(name+'.npz'))
    saved=np.load(out/(name+'-saved.npy'))
    gauge=np.load(out/(name+'-gauge.npz'))
    for j,line in enumerate(report[name]['after']):
        x=24+818*j
        y=142+450*i
        side='Quai hẹp' if not j else 'Quai rộng'
        text(cuts,x,y,title+'    /    '+side,24,FG,True)
        tile=Image.new('RGB',(1540,650),'#1b3042')
        draw=ImageDraw.Draw(tile)
        for v,f,color in [(raw['v'],raw['f'],BLUE),(saved,raw['f'],AQUA),(gauge['v'],gauge['f'],GOLD)]:
            seg=next(section(v[:,[1,2,0]],f,[line['x']]))
            for edge in ((seg-[0,line['z']])*[35,-35]+[770,325]).reshape(-1,4):
                draw.line(tuple(edge),color,6)
        cuts.paste(tile.resize((770,325),Image.Resampling.LANCZOS),(x,y+46))
        before=report[name]['before'][j]
        label=f"Sâu   {before['depth']:.2f} → {line['depth']:.2f}       Cao   {before['height']:.2f} → {line['height']:.2f}"
        text(cuts,x,y+380,label.replace('.',','),23,AQUA,True)
im.save(out/'review.png')
cuts.save(out/'sections.png')

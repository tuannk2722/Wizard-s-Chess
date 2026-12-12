"""Review the local change at the original R6b scale."""
from pathlib import Path
import json,sys
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from plates import FG,BG,GRAY,AQUA,BLUE,GOLD,text,section
from proportions import assets

out=Path(sys.argv[-1])
report=json.loads((out/'belly.json').read_text())
stage=report.get('stage','R6c')
prior='R6c' if stage=='R6d' else 'R6b'
base=out.parent/('m3b-'+prior.lower())
im=Image.new('RGB',(1650,1190),BG)
text(im,30,18,f'M3B   /   {stage}      •      Đường cong hai bên bụng ngựa',38,FG,True)
info=report['horse']
text(im,30,78,f"Bề ngang giữa bụng tăng từ {info['before']:.2f} lên {info['after']:.2f} mm. Độ cao bụng và vị trí chân giữ nguyên.".replace('.',',',2),24,GRAY)
for i,(folder,key,label) in enumerate([(base,'body3',prior+'    /    Trước'),(out,'body3',stage+'    /    Sau'),(out,'angle',stage+'    /    Có yên và hai vạt')]):
    x=30+i*538
    src=Image.open(folder/'views'/(key+'.png'))
    im.paste(src.resize((510,510),Image.Resampling.LANCZOS),(x,138))
    text(im,x,656,label,23,AQUA if folder==out else GRAY,True)
b,c=dict(assets(base)),dict(assets(out))
for x,label,color in [(30,'Thân '+prior,BLUE),(215,'Thân '+stage,AQUA),(406,'Vải '+stage,GOLD),(635,'Mặt cắt ngang qua bụng, cùng tỷ lệ',GRAY)]:
    text(im,x,720,label,23,color,True)
for i,y in enumerate([-4,.45,5]):
    tile=Image.new('RGB',(1020,680),'#1c3042')
    draw=ImageDraw.Draw(tile)
    for (v,f),color in [(b['horse'],BLUE),(c['horse'],AQUA),(c['seat'],GOLD)]:
        lines=next(section(v[:,[0,2,1]],f,[y]))
        for line in ((lines-[0,22.45])*[41,-41]+[510,340]).reshape(-1,4):
            draw.line(tuple(line),color,5)
    x=30+i*538
    im.paste(tile.resize((510,340),Image.Resampling.LANCZOS),(x,775))
    text(im,x,1126,f'Y = {y} mm'.replace('.',','),22,GRAY)
im.save(out/'review.png')
if stage=='R6d':
    board=Image.new('RGB',(1500,1190),BG)
    text(board,28,22,'R6d    /    Bề ngang nhìn từ dưới và từ trên',36,FG,True)
    for j,(key,label) in enumerate([('belly','Dưới bụng'),('bottom','Dưới vạt yên'),('top','Từ trên xuống')]):
        for i,(folder,tag) in enumerate([(base,prior),(out,stage)]):
            src=Image.open(folder/'views'/(key+'.png'))
            x,y=25+j*492,94+i*547
            board.paste(src.resize((468,468),Image.Resampling.LANCZOS),(x,y))
            text(board,x,y+477,tag+'   /   '+label,23,AQUA if i else GRAY,True)
    board.save(out/'width.png')

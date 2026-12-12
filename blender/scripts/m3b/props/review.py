"""Compare neutral rigid hand gauges and local triangle sections."""
from pathlib import Path
import sys,json
from PIL import Image,ImageDraw
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from plates import text,place,section,FG,BG,GRAY,BLUE,AQUA,GOLD

out=Path(sys.argv[-1])
fit=json.loads((out/'fit.json').read_text())
board=Image.new('RGB',(1630,1250),BG)
text(board,25,20,'R9   /   Tượng     •     Sách đóng và quyền trượng',38,FG,True)
text(board,25,82,'Hai cữ độc lập dùng tay và ống tay R4. Giữ nguyên các ngón ở dáng nghỉ. Màu chỉ để phân biệt các phần.',23,GRAY)
cuts=Image.new('RGB',(1550,840),BG)
text(cuts,26,20,'R9   /   Lát cắt tại điểm gần nhất',37,FG,True)
for x,label,col in [(26,'Bàn tay',AQUA),(220,'Ống tay',BLUE),(427,'Đạo cụ',GOLD),(650,'Vòng trắng đánh dấu điểm đo trên tay',GRAY)]:
    text(cuts,x,85,label,23,col,True)
for row,(name,side,title) in enumerate([('book','L','Sách  /  tay trái'),('crozier','R','Quyền trượng  /  tay phải')]):
    for j,(key,label) in enumerate([('all',title),('side','Nhìn ngang'),('detail','Góc đối diện')]):
        place(out,board,name,key,25+535*j,150+550*row,500,label,AQUA if not j else GRAY)
    info=fit[name]['figure']
    p=np.array(info['contact'])
    axes=[1,2,0] if not row else [0,1,2]
    center=p[axes][:2]
    tile=Image.new('RGB',(1450,1080),'#1d3042')
    draw=ImageDraw.Draw(tile)
    for key,col in [(name,GOLD),('sleeve'+side,BLUE),('figure',AQUA)]:
        data=np.load(out/(name+'-'+key+'.npz'))
        lines=next(section(data['v'][:,axes],data['f'],[p[axes[-1]]]))
        for seg in ((lines-center)*[72,-72]+[725,540]).reshape(-1,4):
            draw.line(tuple(seg),col,6)
    draw.ellipse((680,495,770,585),outline=FG,width=3)
    x=28+770*row
    cuts.paste(tile.resize((725,540),Image.Resampling.LANCZOS),(x,150))
    text(cuts,x,705,title,25,FG,True)
    text(cuts,x,752,('Khe đo theo đỉnh   %.3f mm'%info['gap']).replace('.',','),23,AQUA)
board.save(out/'review.png')
cuts.save(out/'sections.png')
im=Image.new('RGB',(1570,810),BG)
text(im,30,24,'R9   /   Kiểm tra khoảng trống ở từng vị trí mẫu',37,FG,True)
text(im,30,88,'Xanh là không phát hiện giao cắt. Cam là có giao cắt. Mỗi ô là một phép thử riêng.',24,GRAY)
def strip(y,label,ticks,values):
    text(im,32,y,label,23,FG,True)
    for i,(tick,ok) in enumerate(zip(ticks,values)):
        x=464+int(1070*i/len(values))
        w=int(1070/len(values))-6
        ImageDraw.Draw(im).rounded_rectangle((x,y,x+w,y+38),5,fill=AQUA if ok else GOLD)
        text(im,x+5,y+40,str(tick),19,GRAY)
text(im,32,160,'Tượng     /     Dịch cả cữ về phía áo lễ từ mốc thử, đơn vị mm',25,BLUE,True)
for i,(key,label) in enumerate([('v','Vạt nghỉ'),('open','Vén cả hai vạt')]):
    for j,(name,desc) in enumerate([('book','Sách'),('crozier','Quyền trượng')]):
        tests=[v for k,v in fit[key].items() if k.startswith(name)]
        strip(220+85*(2*i+j),label+'   •   '+desc,range(0,15,2),np.sum(tests,axis=0)==0)
text(im,32,570,'Cụm khiên R7     /     Độ lệch ngang so với mốc thử, đơn vị mm',25,BLUE,True)
data=json.loads((out/'clearance.json').read_text())
for i,(k,label) in enumerate([('rook','Xe   •   vạt áo'),('knight','Kỵ sĩ   •   ngựa và yên')]):
    d=data[k]
    strip(624+i*84,label,d['offset'],[t in d['clear'] for t in d['offset']])
im.save(out/'clearance.png')

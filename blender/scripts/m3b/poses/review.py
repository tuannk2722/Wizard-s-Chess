from pathlib import Path
import sys,json
from PIL import Image
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from plates import text,place,FG,BG,GRAY,AQUA
out=Path(sys.argv[1])
names=['king','bishop','magic','rook','knight']
counts={name:json.loads((out/(name+'-counts.json')).read_text()) for name in names}
(out/'mesh-counts.json').write_text(json.dumps(counts,indent=2))
rows=[
('king','front R R2','Vua','Tay phải','Mặt trong'),
('bishop','front L2 pages','Tượng','Bốn ngón đỡ bìa','Ngón cái ở mặt đối diện'),
('magic','front pages R','Tượng  /  Phép thuật','Bàn tay mở','Quyền trượng nâng cao'),
('rook','angle L loops','Xe','Bàn tay trái','Quai cẳng tay'),
('knight','front L loops','Mã','Bàn tay trái','Quai cẳng tay')]
def sheet(file,title,items,size):
    im=Image.new('RGB',(3*(size+20)+20,110+len(items)*(size+58)),BG)
    text(im,20,14,'M3B    /    R9b      •      '+title,34,FG,True)
    text(im,20,63,'Cảnh tĩnh Blender    /    Bản kiểm tra hình học trước khi duyệt',22,GRAY)
    for i,(n,keys,*labels) in enumerate(items):
        for j,(key,caption) in enumerate(zip(keys.split(),labels)):
            place(out,im,n,key,20+j*(size+20),108+i*(size+58),size,caption,AQUA if j==0 else FG)
    im.save(out/(file+'.png'))
sheet('review','Tư thế cầm vật',rows,426)
sheet('saddle','Người cưỡi và yên',[
    ('knight','side seat boot','Nhìn ngang','Hông và đùi','Ủng và bàn đạp'),
    ('knight','angle R L','Góc chéo','Tay phải','Tay trái')],510)
sheet('hands','Chi tiết bàn tay',[
    ('rook','R L2 loops','Xe  /  Phải','Trái','Cẳng tay'),
    ('knight','R L2 loops','Mã  /  Phải','Trái','Cẳng tay'),
    ('bishop','R L pages','Tượng  /  Phải','Trái','Góc cạnh sách')],510)

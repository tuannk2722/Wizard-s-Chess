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
    text(im,20,14,'M3B    /    R9c      •      '+title,34,FG,True)
    text(im,20,63,'Cảnh tĩnh Blender    /    Bản kiểm tra hình học trước khi duyệt',22,GRAY)
    for i,(n,keys,*labels) in enumerate(items):
        for j,(key,caption) in enumerate(zip(keys.split(),labels)):
            place(out,im,n,key,20+j*(size+20),108+i*(size+58),size,caption,AQUA if j==0 else FG)
    im.save(out/(file+'.png'))
sheet('review','Tư thế cầm vật',rows,426)
sheet('saddle','Người cưỡi và yên',[
    ('knight','side seat boot','Nhìn ngang','Hông và đùi','Ủng và bàn đạp'),
    ('knight','legs legs-front angle','Ẩn áo  /  Hông và gối','Ẩn áo  /  Nhìn từ trước','Tư thế đầy đủ'),
    ('knight','front R L','Chính diện','Tay phải','Tay trái')],510)
sheet('hands','Chi tiết bàn tay',[
    ('rook','R L2 loops','Xe  /  Phải','Trái','Cẳng tay'),
    ('knight','R L2 loops','Mã  /  Phải','Trái','Cẳng tay'),
    ('bishop','R L pages','Tượng  /  Phải','Trái','Góc cạnh sách')],510)

im=Image.new('RGB',(1620,1280),BG)
text(im,25,16,'R9c    /    Tỷ lệ người cưỡi và vật cầm',36,FG,True)
text(im,25,79,'Chiều cao khi cưỡi tính từ mặt đất đến đỉnh mũ. Hai góc nhìn ngang dùng cùng khung 114 mm.',23,GRAY)
place(out.parent/'m3b-r9b',im,'knight','side',22,138,510,'R9b    /    96,03 mm')
place(out,im,'knight','side',554,138,510,'R9c    /    87,02 mm',AQUA)
place(out,im,'knight','legs',1086,138,510,'R9c    /    Ẩn vạt áo để xem khớp gối',AQUA)
place(out,im,'rook','standing',22,706,510,'Xe    /    Khiên cao 51 mm')
place(out,im,'knight','standing',554,706,510,'Mã    /    Khiên cao 38,13 mm',AQUA)
place(out,im,'bishop','front',1086,706,510,'Tượng    /    Quyền trượng cao 89,09 mm')
im.save(out/'compare.png')

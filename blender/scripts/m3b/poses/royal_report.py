"""Produce the two contact sheets and hash the final outputs."""
import hashlib,json,sys
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from plates import BG,FG,GRAY,GOLD,AQUA,text,place
out=Path(sys.argv[1])
im=Image.new('RGB',(1910,1460),BG)
text(im,25,19,'R11     /     Vua và Hậu trên ngai',38,FG,True)
text(im,25,79,'Ba góc nhìn cho mỗi tư thế. Khung hình được căn riêng cho từng quân.',24,GRAY)
for i,(n,title) in enumerate([('king','Vua'),('queen','Hậu')]):
    for j,(key,c) in enumerate([('front','Chính diện'),('angle','Góc chéo'),('side','Nhìn ngang')]):
        place(out,im,n,key,22+628*j,132+662*i,608,title+'    /    '+c,GOLD if i==0 else AQUA)
im.save(out/'review.png')
im=Image.new('RGB',(1900,925),BG)
text(im,25,19,'R10     /     Men xanh và nút đan vàng',38,FG,True)
text(im,25,78,'Cùng một mẫu kiếm R9e trong ba góc trưng bày.',24,GRAY)
for i,(n,c) in enumerate([('separate','Đặt cạnh nhau'),('pair','Lồng trong bao'),('enamel','Chi tiết trên tượng Vua')]):
    tile=Image.open(out/'views'/(n+'.png')).crop((92,0,708,800)).resize((600,778))
    im.paste(tile,(25+625*i,126))
    text(im,25+625*i,865,c,24,GOLD,True)
im.save(out/'ornament.png')
def read(key):return json.loads((out/(key+'.json')).read_text())
for n in ('king','queen'):
    row=read(n+'-contacts')
    seam=row.pop('figure-fabric')
    assert not any(row.values()),row
    assert not read(n+'-layers')['below']
    browser=read('browser')[n]
    assert not browser['errors'] and not browser['validator']['numErrors']
    assert browser['actual']['triangles']==sum(read('mesh-counts')[n].values())
    print(n,'seam',seam,'triangles',browser['actual']['triangles'])
with (out/'SHA256SUMS.txt').open('w',encoding='utf-8') as fp:
    for p in sorted(out.rglob('*')):
        if not p.is_file() or p.name=='SHA256SUMS.txt':continue
        with p.open('rb') as stream:
            print(hashlib.file_digest(stream,'sha256').hexdigest(),p.relative_to(out).as_posix(),file=fp)

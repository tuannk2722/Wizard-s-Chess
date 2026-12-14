"""Produce the two contact sheets and hash the final outputs."""
import hashlib,json,sys
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from plates import BG,FG,GRAY,GOLD,AQUA,text,place
out=Path(sys.argv[1])
im=Image.new('RGB',(1910,1460),BG)
text(im,25,19,'R11c    /     Vua và Hậu trên ngai',38,FG,True)
text(im,25,79,'Ba góc nhìn cho mỗi tư thế. Khung hình được căn riêng cho từng quân.',24,GRAY)
for i,(n,title) in enumerate([('king','Vua'),('queen','Hậu')]):
    for j,(key,c) in enumerate([('front','Chính diện'),('angle','Góc chéo'),('side','Nhìn ngang')]):
        place(out,im,n,key,22+628*j,132+662*i,608,title+'    /    '+c,GOLD if i==0 else AQUA)
im.save(out/'review.png')
im=Image.new('RGB',(1900,925),BG)
text(im,25,19,'R11c    /     Phù điêu đơn sắc',38,FG,True)
text(im,25,78,'Cùng một mẫu kiếm R9e trong ba góc trưng bày.',24,GRAY)
for i,(n,c) in enumerate([('separate','Đặt cạnh nhau'),('pair','Lồng trong bao'),('enamel','Chi tiết trên tượng Vua')]):
    tile=Image.open(out/'views'/(n+'.png')).crop((92,0,708,800)).resize((600,778))
    im.paste(tile,(25+625*i,126))
    text(im,25+625*i,865,c,24,GOLD,True)
im.save(out/'ornament.png')
def read(key):return json.loads((out/(key+'.json')).read_text())
im=Image.new('RGB',(2080,1260),BG)
text(im,25,14,'R11c    /    Tỷ lệ ngai và tư thế ngồi',39,FG,True)
text(im,26,76,'Hai hình nhìn ngang cùng tỷ lệ trong từng hàng. Hình từ trên và dưới được căn riêng.',24,GRAY)
for i,(n,title) in enumerate([('king','Vua'),('queen','Hậu')]):
    def size(x):return ' × '.join(f'{a:.2f}' for a in x[:2]).replace('.',',')+' mm'
    wall=read('walls')[n]
    for j,(source,key,caption) in enumerate([
        (out.parent/'m3b-r11b','side','R11b    /    Ngai '+size(wall['old']['xyz'])),
        (out,'side','R11c    /    Ngai '+size(wall['new']['xyz'])),
        (out,'top',title+'    /    '+size(read(n+'-dimensions')['size'])),
        (out,'bottom','Đáy đặc')]):
        place(source,im,n,key,24+514*j,129+560*i,494,caption,AQUA if j in (1,2) else FG)
im.save(out/'compare.png')
im=Image.new('RGB',(1980,1170),BG)
text(im,24,15,'R11c    /    Khuỷu tay và ống tay Vua',36,FG,True)
for j,(version,layer,title) in enumerate([
    ('m3b-r11b','cloth','R11b    /    Ống tay'),('m3b-r11c','cloth','R11c    /    Ống tay'),
    ('m3b-r11b','arm','R11b    /    Cánh tay'),('m3b-r11c','arm','R11c    /    Cánh tay')]):
    for i,side in enumerate('LR'):
        place(out,im,version,layer+side,22+490*j,85+540*i,470,
              title+(' trái' if not i else ' phải'),AQUA if j%2 else FG)
im.save(out/'arms.png')
im=Image.new('RGB',(1900,1400),BG)
text(im,25,16,'R11c    /    Lưng ngai, mặt bên và đáy đặc',36,FG,True)
for i,n in enumerate(('king','queen')):
    for j,(key,caption) in enumerate([('relief','Mặt sau'),('profile','Mặt bên'),('bottom','Mặt đáy')]):
        place(out,im,n,key,24+j*625,85+658*i,605,('Vua' if not i else 'Hậu')+'    /    '+caption)
im.save(out/'thrones.png')
for n in ('king','queen'):
    dimensions=read(n+'-dimensions')
    widths=read('walls')[n]
    assert abs(widths['old']['xyz'][0]-widths['new']['xyz'][0])<.001
    assert all(.10 <= band['nearest'] <= .30 for band in dimensions['front_bands'])
    assert widths['new']['seat']>20
    row=read(n+'-contacts')
    seam=row.pop('figure-fabric')
    assert not any(row.values()),row
    assert not read(n+'-layers')['below']
    browser=read('browser')[n]
    assert read(n+'-dimensions')['right_hand_rigid_error']<.0001
    if n=='queen':assert read(n+'-dimensions')['left_hand_rigid_error']<.0001
    assert not browser['errors'] and not browser['validator']['numErrors']
    assert browser['actual']['triangles']==sum(read('mesh-counts')[n].values())
    print(n,'seam',seam,'triangles',browser['actual']['triangles'])
with (out/'SHA256SUMS.txt').open('w',encoding='utf-8') as fp:
    for p in sorted(out.rglob('*')):
        if not p.is_file() or p.name=='SHA256SUMS.txt':continue
        with p.open('rb') as stream:
            print(hashlib.file_digest(stream,'sha256').hexdigest(),p.relative_to(out).as_posix(),file=fp)

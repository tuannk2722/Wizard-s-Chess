"""Presentation and invariant checks for the three R9d revisions."""
from pathlib import Path
import sys,json
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from plates import text,place,FG,BG,GRAY,AQUA
out=Path(sys.argv[1])
prior=out.parent/'m3b-r9c'
names=('king','rook','knight')

def write(path,data):
    path.write_text(json.dumps(data,indent=2),encoding='utf-8')

def check():
    sizes={}
    for file in (out/'masters').glob('*.npz'):
        a,b=np.load(file),np.load(prior/'masters'/file.name)
        assert np.array_equal(a['f'],b['f'])
        moved=np.any(a['v']!=b['v'],axis=1)
        if file.stem in ('horse','seat','rook_sword','knight_spear'):assert not moved.any()
        if file.stem=='king_sword':assert (b['v'][moved,2]<-3.48).all()
        sizes[file.stem]=dict(before=np.ptp(b['v'],axis=0).tolist(),after=np.ptp(a['v'],axis=0).tolist(),
                              moved=int(moved.sum()),vertices=len(moved))
    for n in names:
        d=np.load(out/(n+'_figure.npz'))
        ref=np.load(prior/(n+'_figure.npz'))
        mask=np.max(abs(d['v']-ref['v']),axis=1)>1e-10
        if n=='knight':
            assert not mask[ref['Larm']].any() and not mask[ref['Rarm']].any()
            assert not mask[np.load(prior/'knight_rider-figure.npz')['v'][:,2]>=39.41].any()
        else:assert not mask.any()
        for file in out.glob(n+'_'+n+'_*.npz'):
            p=np.load(file)
            m=np.load(out/'masters'/file.name[len(n)+1:])
            r=p['rotation']
            assert np.allclose(r.T@r,np.eye(3)) and np.linalg.det(r)>.99999
            assert abs(m['v']@r.T+p['offset']-p['v']).max()<1e-6
    write(out/'masters'/'dimensions.json',sizes)

def sheet(file,heading,rows):
    im=Image.new('RGB',(1470,1134),BG)
    text(im,20,14,'R9d    /    '+heading,34,FG,True)
    text(im,20,68,'R9c    /    Trước',24,GRAY,True)
    text(im,504,68,'R9d    /    Sau',24,AQUA,True)
    text(im,988,68,'R9d    /    Góc bổ sung',24,FG,True)
    for i,(n,first,second,before,after,detail) in enumerate(rows):
        for j,(base,k,title) in enumerate([(prior,first,before),(out,first,after),(out,second,detail)]):
            place(base,im,n,k,20+j*484,115+i*507,462,title,AQUA if j==1 else FG)
    im.save(out/(file+'.png'))

check()
if '--check' not in sys.argv:
    sheet('shields','Mặt trong hai khiên',[
        ('rook','loops','end','Xe  /  Hai quai cũ','Xe  /  Theo tay áo và bàn tay','Góc nhìn dọc cẳng tay'),
        ('knight','loops','end','Mã  /  Hai quai cũ','Mã  /  Theo tay áo và bàn tay','Góc nhìn dọc cẳng tay')])
    sheet('review','Vua và tư thế cưỡi',[
        ('king','R','R2','Vua  /  Bản trước','Thu ngắn 1,48 mm','Nhìn từ mặt trong'),
        ('knight','legs-front','legs','Khoảng cách gối 27,70 mm','Khoảng cách gối 24,10 mm','Hông và đùi trên yên')])
    sheet('mounted','Mã khi mặc đủ trang phục',[
        ('knight','front','angle','Toàn thân  /  Trước','Toàn thân  /  Sau','Góc chéo'),
        ('knight','seat','boot','Bên hông  /  Trước','Bên hông  /  Sau','Vị trí bàn đạp')])
    write(out/'mesh-counts.json',{n:json.loads((out/(n+'-counts.json')).read_text()) for n in names})

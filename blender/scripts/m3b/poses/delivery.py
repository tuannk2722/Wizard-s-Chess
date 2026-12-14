"""Presentation and invariant checks for the three R9e revisions."""
from pathlib import Path
import sys,json
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from plates import text,place,FG,BG,GRAY,AQUA
out=Path(sys.argv[1])
prior=out.parent/'m3b-r9d'
names=('king','rook','knight')

def write(path,data):
    path.write_text(json.dumps(data,indent=2),encoding='utf-8')

def check():
    sizes={}
    for file in (out/'masters').glob('*.npz'):
        a,b=np.load(file),np.load(prior/'masters'/file.name)
        assert np.array_equal(a['f'],b['f'])
        moved=np.any(a['v']!=b['v'],axis=1)
        if file.stem in ('horse','seat','rook_sword','frameL','frameR'):
            assert not moved.any()
        sizes[file.stem]=dict(before=np.ptp(b['v'],axis=0).tolist(),after=np.ptp(a['v'],axis=0).tolist(),
                              moved=int(moved.sum()),vertices=len(moved))
    for n in names:
        d=np.load(out/(n+'_figure.npz'))
        ref=np.load(prior/(n+'_figure.npz'))
        mask=np.max(abs(d['v']-ref['v']),axis=1)>1e-10
        if n=='king':
            keep=np.ones(len(mask),bool)
            keep[ref['Rarm']]=False
            assert not mask[keep].any()
            assert np.allclose((d['v']-ref['v'])[ref['Rhand']],[0,0,1.22])
        else:
            assert not mask.any()
        for file in out.glob(n+'_'+n+'_*.npz'):
            p=np.load(file)
            m=np.load(out/'masters'/file.name[len(n)+1:])
            r=p['rotation']
            assert np.allclose(r.T@r,np.eye(3)) and np.linalg.det(r)>.99999
            assert abs(m['v']@r.T+p['offset']-p['v']).max()<1e-6
    for n in ('knight','rook'):
        key=n+'_shield'
        a,b=[np.load(p/'masters'/(key+'.npz'))['v'] for p in (prior,out)]
        ys,lo,hi=([-5.65,2.65],8.12,9.72) if n=='rook' else ([-3.7,2.6],5.98,6.85)
        for label,y in zip(('hand','arm'),ys):
            ids=[]
            for sign in (-1,1):
                idx=np.where((abs(a[:,1]-y)<.55)&(sign*a[:,2]>lo)&(sign*a[:,2]<hi))[0]
                ids.append(int(idx[a[idx,0].argmin()]))
            span=[float(np.ptp(v[ids,2])) for v in (a,b)]
            assert span[1]<span[0]
            sizes[key][label]=dict(indices=ids,span_mm=span)
    v=np.load(out/'masters/knight_spear.npz')['v']
    sections=np.array([np.ptp(v[abs(v[:,2]-z)<.24,:2],axis=0) for z in range(-21,16)])
    sizes['knight_spear']['width_range']=[sections.min(0).tolist(),sections.max(0).tolist()]
    write(out/'masters'/'dimensions.json',sizes)

check()
write(out/'mesh-counts.json',{n:json.loads((out/(n+'-counts.json')).read_text()) for n in names})
def board(file,title,rows):
    im=Image.new('RGB',(1470,111+507*len(rows)),BG)
    text(im,20,14,'R9e    /    '+title,34,FG,True)
    for j,label in enumerate(['R9d   /   Trước','R9e   /   Sau','R9e   /   Chi tiết']):
        text(im,20+484*j,66,label,24,AQUA if j==1 else FG,True)
    for i,row in enumerate(rows):
        for j,(base,key,label) in enumerate(row):
            n,k=key.split('-',1)
            place(base,im,n,k,20+j*484,108+i*507,462,label,AQUA if j==1 else FG)
    im.save(out/(file+'.png'))

board('shields','Hai chân đính của từng quai',[
    [(prior,n+'-loops',label+'  /  '+old),(out,n+'-loops',label+'  /  '+new),
     (out,n+'-rivets','Vị trí đính khi ẩn tay')]
    for n,label,old,new in [('rook','Xe','16,69 và 17,24 mm','12,69 và 12,63 mm'),
                            ('knight','Mã','12,07 và 12,29 mm','8,23 và 8,15 mm')]])
board('review','Vị trí tay Vua, thân giáo và dây treo',[
    [(prior,'king-R','Vua  /  Tay phải'),(out,'king-R','Tay cao hơn 1,22 mm'),(out,'king-R2','Góc đối diện')],
    [(out,'old-hand','Mã  /  Vùng bàn tay'),(out,'new-hand','Giữ nguyên kích thước tay'),(out,'new-staff','Góc nhìn chính diện')],
    [(out,'old-tack','Dây treo cũ'),(out,'new-tack','Dây treo mới'),(out,'knight-boot','Vị trí chân trên bàn đạp')]])

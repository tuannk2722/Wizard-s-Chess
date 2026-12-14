"""Publish R12 contact sheets and measurements from native coordinates."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json,sys,hashlib
from scipy.spatial import cKDTree
out=Path(sys.argv[1])
names='king queen bishop rook knight pawn'.split()
titles=['Vua','Hậu','Tượng','Xe','Mã','Tốt']
def read(p):return json.loads(p.read_text())
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(x,y,t,s,c='#eee5d0'):
    d.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',s),fill=c)
rows={}
for j,n in enumerate(names):
    a=read(out/(n+'.json'))
    assert a['before']==a['after']==sha(out.parent/a['file'])
    p=a['parts']
    feet=[]
    sizes=[]
    drift={}
    for k in p:
        v=np.load(out/'logs'/f'{n}-{k}.npz')['v']
        feet.append(v[v[:,2]<=.2,:2])
        sizes.append(v[:,:2])
        base=out.parent/Path(a['file']).parent
        if n=='king':base=out.parent/'m3b-r9e'
        lib=base/'masters'/(k+'.npz')
        if lib.exists():
            ref=np.load(lib)['v'].astype(float)
            x=v-v.mean(0,dtype=float)
            ref-=ref.mean(0)
            if len(ref)!=len(v):
                drift[k]='TOPOLOGY_CHANGED'
                continue
            u,_,vt=np.linalg.svd(ref.T@x)
            r=u@vt
            assert np.linalg.det(r)>0
            drift[k]=np.percentile(np.linalg.norm(ref@r-x,axis=1),[95,100]).tolist()
    lo=np.min([t['lo'] for t in p.values()],0)
    hi=np.max([t['hi'] for t in p.values()],0)
    center=(hi[:2]+lo[:2])/2
    diameter=2*max(np.linalg.norm(q-center,axis=1).max() for q in sizes)
    row=rows[n]=dict(source=a['file'],sha256=a['before'],xyz=(hi-lo).tolist(),ground02=np.ptp(np.vstack(feet),axis=0).tolist(),turn_diameter=float(diameter),triangles=sum(t['triangles'] for t in p.values()),rigid_p95_max=drift)
    if n!='pawn':
        key=n+('_rider' if n=='knight' else '_body')
        body=out.parent/('m3b-r4' if j<2 else 'm3b-r9c/masters')/(key+'.blend')
        row['rest']=body.relative_to(out.parent).as_posix()
        row['rest_sha']=sha(body)
        raw=np.load(out.parent/'m3b-r4'/(key+'-figure.npz'))['v']
        neu=np.load(out.parent/('m3b-r4' if j<2 else 'm3b-r9c')/(key+'-figure.npz'))['v']
        if (out/'logs'/(n+'-rest.npy')).exists():
            neu=np.load(out/'logs'/(n+'-rest.npy'))
            row['rest_height']=float(np.ptp(neu[:,2]))
            raw=raw*(.82 if n=='knight' else 1.)
        q=raw[raw[:,2]>.82*raw[:,2].max()][::5]
        row['head_R4_p95']=float(np.percentile(cKDTree(neu).query(q)[0],95))
    print(n,np.round(hi-lo,2),np.round(row['ground02'],2),round(diameter,2),row.get('head_R4_p95'),drift,flush=True)
(out/'manifest.json').write_text(json.dumps(rows,indent=2))
for tag,views,title in [('lineup',['front','angle'],'Cùng tỷ lệ  /  chính diện và góc chéo'),('footprint',['top','bottom'],'Đường bao  /  nhìn từ trên và từ đáy')]:
    im=Image.new('RGB',(2060,880),'#152331')
    d=ImageDraw.Draw(im)
    put(22,16,'R12     /     '+title,32)
    for i,n in enumerate(names):
        x=16+i*340
        put(x,78,titles[i],24,'#f4bd79')
        for j,view in enumerate(views):
            img=Image.open(out/'views'/(n+'-'+view+'.png'))
            im.paste(img.resize((334,334),Image.Resampling.LANCZOS),(x,119+j*338))
        dims=rows[n]['xyz' if tag=='lineup' else 'ground02']
        put(x,808,' × '.join(f'{a:.2f}' for a in dims)+' mm',21,'#8bdacd')
    put(16,845,'Ngang × sâu × cao, gồm đạo cụ' if tag=='lineup' else 'Ngang × sâu của các đỉnh cách nền tối đa 0,2 mm',18)
    im.save(out/(tag+'.png'))
im=Image.new('RGB',(2060,1010),'#111e29')
d=ImageDraw.Draw(im)
put(22,15,'R12    /    Lát dọc theo YZ, phía trước bên trái',32)
put(22,69,'Cơ thể • xanh ngọc        Vải • trắng        Ngai, yên và phụ kiện • vàng        Tốt • hai lớp scan',23)
for i,n in enumerate(names):
    x=170+i*340
    plane=[5.3,5.3,4,5,4.5,0][i]
    put(x-138,121,titles[i]+f'   /   X = {plane} mm',22)
    for k in read(out/(n+'.json'))['parts']:
        a=np.load(out/'logs'/f'{n}-{k}.npz')
        v,f=a['v'],a['f']
        mask=v[:,0]>plane
        t=mask[f]
        q=v[f[t.any(1)&~t.all(1)]]
        r=np.roll(q,1,axis=1)
        use=(q[:,:,0]>plane)!=(r[:,:,0]>plane)
        b,c=q[use],r[use]
        u=b+(c-b)*((plane-b[:,0])/(c[:,0]-b[:,0]))[:,None]
        color='#75daca' if k in ('figure','pawn_body_01') else '#edf4ff' if k in ('fabric','king_cloak','bishop_cope') else '#fabe69'
        for line in u[:,1:].reshape(-1,2,2):
            d.line(tuple((line*[4.8,-4.8]+[x+22,646]).ravel()),color,width=2)
        h=[17,14,20,22,26,3][i]
        put(x-138,680,f'XY   /   Z = {h} mm',22)
        t=(v[:,2]>h)[f]
        q=v[f[t.any(1)&~t.all(1)]]
        r=np.roll(q,1,axis=1)
        use=(q[:,:,2]>h)!=(r[:,:,2]>h)
        b,c=q[use],r[use]
        u=b+(c-b)*((h-b[:,2])/(c[:,2]-b[:,2]))[:,None]
        for line in u[:,:2].reshape(-1,2,2):
            d.line(tuple((line*[4.8,-4.8]+[x,840]).ravel()),color,width=2)
im.save(out/'sections.png')
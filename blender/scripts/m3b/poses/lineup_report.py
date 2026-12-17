"""Publish M3B contact sheets and measurements from native coordinates."""
from pathlib import Path
from itertools import combinations
from math import hypot
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json,sys,hashlib
source=Path(__file__).resolve().parents[4]/"assets/processed/m3b-final"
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
    assert a['before']==a['after']==sha(source/a['file'])
    p=a['parts']
    feet=[]
    sizes=[]
    for k in p:
        v=np.load(out/'logs'/f'{n}-{k}.npz')['v']
        feet.append(v[v[:,2]<=.2,:2])
        sizes.append(v[:,:2])
    lo=np.min([t['lo'] for t in p.values()],0)
    hi=np.max([t['hi'] for t in p.values()],0)
    center=(hi[:2]+lo[:2])/2
    diameter=2*max(np.linalg.norm(q-center,axis=1).max() for q in sizes)
    row=rows[n]=dict(source=a['file'],sha256=a['before'],xyz=(hi-lo).tolist(),ground02=np.ptp(np.vstack(feet),axis=0).tolist(),turn_diameter=float(diameter),triangles=sum(t['triangles'] for t in p.values()),shift_mm=a['shift_mm'],centered_sha256=a['centered_sha256'],error_mm=a['error_mm'])
    assert diameter < 60 and abs(lo[2]) < .0001
    body = ('knight_rider' if n == 'knight' else n+'_body')+'.blend'
    row['rest']='rest-masters/'+body
    row['rest_sha']=sha(source/row['rest'])
    print(n,row['xyz'],diameter,flush=True)
pieces = []
for rank in (0,1,6,7):
    order = ['rook','knight','bishop','queen','king','bishop','knight','rook']
    for file, name in enumerate(order if rank in (0,7) else ['pawn']*8):
        pieces.append((file,rank,rows[name]['xyz']))
gaps = [hypot(max(0,60*abs(i-u)-(a[0]+b[0])/2),max(0,60*abs(j-v)-(a[1]+b[1])/2))
        for (i,j,a),(u,v,b) in combinations(pieces,2)]
assert len(gaps)==496 and min(gaps)>0
(out/'fit.json').write_text(json.dumps(dict(square_mm=60,pairs=len(gaps),min_gap_mm=min(gaps)),indent=2))
(out/'manifest.json').write_text(json.dumps(rows,indent=2))
for tag,views,title in [('lineup',['front','angle'],'Cùng tỷ lệ  /  chính diện và góc chéo'),('footprint',['top','bottom'],'Đường bao  /  nhìn từ trên và từ đáy')]:
    im=Image.new('RGB',(2060,880),'#152331')
    d=ImageDraw.Draw(im)
    put(22,16,'M3B     /     '+title,32)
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
put(22,15,'M3B    /    Lát dọc theo YZ, phía trước bên trái',32)
put(22,69,'Cơ thể • xanh ngọc        Vải • trắng        Ngai, yên và phụ kiện • vàng        Tốt • một khối kín',23)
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
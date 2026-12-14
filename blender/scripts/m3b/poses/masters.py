"""Build the versioned M3B R9c sculpture library once, in millimetres."""
from pathlib import Path
import sys,json
import numpy as np
from scipy.interpolate import PchipInterpolator
from riding import SCALE,tack

out=Path(sys.argv[1])
lib=out/'masters'
metadata={}
def ease(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)

def publish(key,v,f,source,original):
    np.savez(lib/(key+'.npz'),v=v,f=f)
    metadata[key]=dict(source=source,prior_mm=np.ptp(original,axis=0).tolist(),
                       size_mm=np.ptp(v,axis=0).tolist(),triangles=len(f))

def shield(name,sy,sz):
    rook=name=='rook'
    k=name+'_shield'
    src=out.parent/'m3b-r7'
    f=np.load(src/(k+'.npz'))['f']
    raw=np.load(src/(k+'-saved.npy'))
    v=raw.astype(float)
    cx,cy,cz=(-11.82,3.96,1.45) if rook else (-9.95,3.15,.2)
    x,y,z=v.T
    u=x-cx
    dz=z-cz
    w=ease((y-(.35 if rook else -.35))/1.45)*ease((6.5-abs(dz))/2.25)*ease((3.55-abs(u))/1.25)
    x+=w*u*((.58 if rook else .51)-1)
    y+=w*(.22*(dz/4)**2 if rook else .79*(dz/4)**2-.02*dz-.26*(y-cy))
    y-=(.24 if rook else .64)*ease((x+7)/1.5)*ease((y+1)/4)*ease((7-abs(dz))/3)
    # The upper edge is registered to the underside of the chin in standing coordinates.
    high,low=(13.,-38.) if rook else (15.5,-31.)
    z[:]=cz+PchipInterpolator([dz.min(),-9,0,9,dz.max()],[low,-9,0,9,high])(dz)
    v=(v-[cx+4.95*sz,cy-2.85*sy,cz])@np.array([[0,1,0],[-1,0,0],[0,0,1.]])
    publish(k,v*(1 if rook else SCALE),f,'R7',raw)

def ornament(name,sy,sz):
    k={'king':'king_sword','rook':'rook_sword','knight':'knight_spear','bishop':'bishop_crozier'}[name]
    data=np.load((out.parent/'m3b-r9' if name=='bishop' else out)/(k+'.npz'))
    raw=data['v']
    v=raw.astype(float)
    origin={'bishop':13.75,'rook':3.,'king':.55,'knight':-5.}[name]
    z=v[:,2]
    sel=abs(z-origin)<.45
    v[:,:2]-=(v[sel,:2].min(0)+v[sel,:2].max(0))*.5
    z-=origin
    if name in ('king','rook'):
        span,gain=(2.65,4.48) if name=='king' else (3.4,1.665)
        # Rebalance the figurine silhouette without changing the tip-to-tip span.
        z[:]=np.interp(z,[z.min(),-span,span,z.max()],
                         [z.min()-gain,-span-gain,span+gain,z.max()-gain])
    r=np.hypot(v[:,0],v[:,1])
    width=1.29
    w=ease((7-abs(z))/2.7)
    if name=='bishop':
        # Tapered ornamental base, low relief beads and fluted transition to the scroll.
        h=z-z.min()
        z[:]+=ease((h-52)/17)*9
        width=PchipInterpolator([0,1,2,4,6,11,15,18,21,26,42,51,54,56,59,63,66,72,92],
            [1.61,1.78,1.58,1.51,1.64,1.39,1.32,1.51,1.24,1.265,1.235,1.28,1.42,1.71,1.49,1.8,2.1,2.3,2.6])(h)
        width+=.025*np.sin(h*1.8)+.048*np.cos(np.arctan2(v[:,1],v[:,0])*8)*ease((22-h)/4)
        width=width[:,None]
        w=ease((69-h)/9)
    v[:,:2]*=1+w[:,None]*(width*np.array([sy,sz])/np.maximum(r[:,None],.8)-1)
    v+=np.array([2.96*sy,-4.95*sz,0])
    publish(k,v*(SCALE if name=='knight' else 1),data['f'],'R9' if name=='bishop' else 'M3B rest',raw)

for name in ['king','bishop','knight','rook']:
    n=name+('_rider' if name=='knight' else '_body')
    _,sy,sz=json.loads((out/(n+'-joints.json')).read_text())['R']['scales']
    ornament(name,sy,sz)
    if name in ('knight','rook'):shield(name,sy,sz)
    if name=='bishop':
        data=np.load(out.parent/'m3b-r9/bishop_book.npz')
        publish('bishop_book',data['v'].astype(float),data['f'],'R9',data['v'])
tack(out,publish)
(lib/'dimensions.json').write_text(json.dumps(metadata,indent=2))

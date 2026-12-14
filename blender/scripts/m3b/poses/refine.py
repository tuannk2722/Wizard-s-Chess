"""R9e local edits to R9d chess miniatures. All dimensions in mm."""
import sys,shutil,json
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from riding import ease

out=Path(sys.argv[1])
prior=out.parent/'m3b-r9d'
lib=out/'masters'

def publish(name,key,v,f):
    p=np.load(prior/(name+'_'+key+'.npz'))
    r,t=p['rotation'],p['offset']
    np.savez(lib/(key+'.npz'),v=v,f=f)
    np.savez(out/(name+'_'+key+'.npz'),v=v@r.T+t,f=f,rotation=r,offset=t)

def prepare():
    for n in ('king','rook','knight'):
        for file in prior.glob(n+'_*.npz'):
            shutil.copyfile(file,out/file.name)
    for file in (prior/'masters').glob('*.npz'):
        shutil.copyfile(file,lib/file.name)
    shutil.copyfile(prior/'leg.json',out/'leg.json')
    (out/'refined.json').write_text(json.dumps({'baseline':'R9d'}))

def king():
    for part in ['figure','sleeveR']:
        file='king_'+part+'.npz'
        d=dict(np.load(prior/file))
        v=d['v']
        mask=d['Rarm'] if part=='figure' else np.arange(len(v))
        v[mask,2]+=1.22*ease((-v[mask,1]-2.8)/12.5)
        np.savez(out/file,**d)
    d=np.load(prior/'masters/king_sword.npz')
    v=d['v'].copy()
    z=v[:,2]
    z+=np.interp(z,[-7.34,-5.25,-3.25,4.25,5.55,6.85],[2.74,2.45,1.22,1.22,.67,0])
    publish('king','king_sword',v,d['f'])

def staff():
    d=np.load(prior/'masters/knight_spear.npz')
    v=d['v'].copy()
    z=v[:,2]
    # Restore a single straight silhouette all the way through the posed hand.
    center=np.array([2.96*.83,-4.95*.75])*.82
    h=np.arange(-21,17,.5)
    xy=[]
    for t in h:
        a=v[abs(z-t)<.27,:2]
        xy.append((a.min(0)+a.max(0))*.5)
    c=PchipInterpolator(h,xy)(np.clip(z,h[0],h[-1]))
    a=(v[:,:2]-c)/np.array([.83,.75])
    radius=np.linalg.norm(a,axis=1)
    target=center+(v[:,:2]-c)*(1.29*.82/np.maximum(radius,1.01))[:,None]
    w=ease((17.25-z)/1.85)*ease((z+21.61)/.42)
    # Keep the rounded end inside the same envelope, including the last fraction of a millimetre.
    cap=center+(v[:,:2]-c)*[.737,.745]
    v[:,:2]=cap+(target-cap)*w[:,None]+(v[:,:2]-cap)*ease((z-15.4)/1.85)[:,None]
    # Slim leaf silhouette with a pointed outline, leaving the shaft untouched.
    mask=z>15.4
    h=z[mask]
    t=np.clip((h-15.4)/(z.max()-15.4),0,1)
    centerline=np.column_stack([np.interp(h,[15.4,18,21,24,27,z.max()],c)
        for c in ([center[0],1.74,1.88,2,1.86,1.77],[center[1],-3.14,-3.18,-3.25,-3.45,-3.55])])
    width=1-.24*ease(t/.23)
    width*=np.sqrt(np.maximum(.001,1-np.clip((t-.59)/.41,0,1)))
    v[mask,:2]=center+(v[mask,:2]-centerline)*width[:,None]
    v[mask,2]-=1.35*t*t
    publish('knight','knight_spear',v,d['f'])

def straps():
    for side in 'LR':
        key='strap'+side
        d=np.load(prior/'masters'/(key+'.npz'))
        rows=d['v'].reshape(-1,8,3)
        c=rows.mean(1)
        t=np.linspace(0,1,len(c))[:,None]
        path=c[0]+t*(c[-1]-c[0])
        sign=np.sign(c[0,0])
        path[:,0]-=sign*np.array([0,.33,.65,.91,1.08,1.13,1.06,.82,.46])
        path[:,1]-=np.array([0,.23,.45,.63,.72,.71,.56,.31,-.03])
        # The cover is slightly asymmetric. Keep both interfaces within 0.002 mm.
        path[-1,0]-=sign*(.06 if side=='L' else .0885)
        path[0,2]+=.041
        rows+=(path-c)[:,None,:]
        np.savez(lib/(key+'.npz'),v=rows.reshape(-1,3),f=d['f'])

def panel(n):
    k=n+'_shield'
    d=np.load(prior/'masters'/(k+'.npz'))
    v=d['v'].copy()
    x,y,z=v.T.copy()
    rook=n=='rook'
    # The panel, attachment plates and rivets follow one continuous map.
    if rook:
        reach=np.interp(y,[-10,-7,-4,-2,1,2,4,6,8,9,10,11,12,13],
            [2,3.29,3.29,2.9,2.65,2.46,2.27,1.91,1.47,1.32,1.22,1.05,.23,0])
        zone=ease((y+10.2)/2)*ease((12.65-y)/2.6)
        ref=np.interp(y,[-8,-4,1,5,9,12],[6.42,6.42,6.73,6.37,5.96,5.1])
        top=np.interp(y,[-3,1,3,6,9],[1.98,2.64,2.94,3.46,3.53])
        bottom=np.interp(y,[-3,1,3,6,9],[2.02,1.85,1.69,1.19,.78])
        along=ease((x-1.27)/4.1)
        vertical=ease((abs(z)-.8)/5.5)*ease((12.35-abs(z))/2.6)
        front=ease((ref+1.96-x)/1.44)
        reach*=ease((y+11)/3)
    else:
        reach=np.interp(y,[-8,-5,-3,-1,1,2,3,4,5,6,7,8,9,11],
            [1.21,2.4,2.41,2.32,2.13,2.04,2.23,2.22,2.19,2.13,2.25,1.95,1.51,0])
        zone=ease((y+6.75)/2)*ease((9.7-y)/2.1)
        ref=np.interp(y,[-6,-3,1,3,5,7,9],[4.1,4.7,4.65,5,4.91,4.62,3.25])
        top=np.interp(y,[-1,1,3,5,7],[1.72,2.28,2.85,3.01,2.95])
        bottom=np.interp(y,[-1,1,3,5,7],[2.12,1.66,1.43,1.22,.96])
        along=ease((x-1.02)/2.92)
        vertical=ease((abs(z)-.1)/4.85)*ease((10.3-abs(z))/2.7)
        front=ease((ref+1.25-x)/.94)
    v[:,2]+=np.where(z>0,-top,bottom)*along*vertical*zone*front
    # Preserve the hand pose. Shorten the distance to the back over the entire sleeve.
    # Bound the first derivative across the bridge and blend towards the outer relief.
    start=1.56 if rook else 1.15
    def ramp(t,h):
        return np.maximum(t-h,0)+np.clip(t+h,0,2*h)**2/(4*h)
    u=(ramp(x-start,.49)-ramp(x-ref,.32))/(ref-start)
    reach+=.04 if rook else .098
    # Low-pass the profile to avoid grooves on the back of the plaque.
    from scipy.ndimage import gaussian_filter1d
    order=np.argsort(y)
    gy=np.linspace(y.min(),y.max(),801)
    def smoothed(data):
        return np.interp(y,gy,gaussian_filter1d(np.interp(gy,y[order],data[order]),10))
    reach=smoothed(reach)
    fixed=1.33-.095*y if rook else 1.25-.037*y
    extra=np.maximum(0,reach-fixed)*ease((y+11)/3)*ease((21-abs(z))/10)
    depth=ease((ref+1.84-x)/1.57) if rook else ease((ref+1.38-x)/1.24)
    v[:,0]-=u*(fixed+extra*depth)
    if rook:
        # Enlarge the perimeter outside the two attachment patches.
        side=y-1.02
        outer=ease((abs(side)-7.4)/6.2)
        end=ease((abs(z)-8.6)/6)
        v[:,1]+=.16*side*(outer+end*(1-outer))
        v[:,2]+=(3.65-2.7*(side/13.57)**2)*ease((z-8.35)/4.65)
        v[:,2]-=3.9*ease((-z-9)/29)
    publish(n,k,v,d['f'])

if __name__=='__main__':
    for task in sys.argv[2:]:
        if task in ('rook','knight'):
            panel(task)
            continue
        {'prepare':prepare,'king':king,'staff':staff,'straps':straps}[task]()

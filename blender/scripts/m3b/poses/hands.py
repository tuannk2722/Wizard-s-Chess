"""Replace only the implicit R4 hand profile on study copies."""
from pathlib import Path
import sys,shutil
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.parent/'arms'))
from make import save

class Gesture:
    def __init__(self,kind,n):
        self.kind=kind
        import json
        ref=json.loads((out.parent/'m3b-r4'/(n+'-joints.json')).read_text())['L']
        self.units=np.array(ref['scales'])
        self.lengths=np.linalg.norm(np.diff(ref['paths'],axis=1),axis=2)
        if self.lengths[1].sum()>self.lengths[3].sum():
            self.lengths[[1,3]]=self.lengths[[3,1]]

    def chain(self,j,p,directions):
        # Preserve each segment in the physical metric, after anisotropic R4 calibration.
        d=np.asarray(directions)*self.units
        steps=d/np.linalg.norm(d,axis=1)[:,None]*self.lengths[j,:,None]
        return np.vstack((p[0],p[0]+np.cumsum(steps,axis=0)/self.units))

    def digit(self,j,p):
        d=np.diff(p,axis=0)
        if self.kind=='rest':return self.chain(j,p,d)
        if self.kind=='open':
            angles=[-1,5,14]
        elif self.kind=='book':
            angles=[[23,70,106],[18,74,104],[24,76,109],[20,72,106]][j]
        else:
            angles=[[28,80,140],[43,95,147],[53,103,160],[43,94,150]][j]
        a=np.radians(angles)
        d[1:]=np.c_[np.full(3,(j-1.5)*.028),np.sin(a),np.cos(a)]
        return self.chain(j,p,d)

    def thumb(self,p):
        if self.kind in ('rest','open'):return p
        dirs=[[.92,.53,.31],[.85,1.16,.45],[-.13,1.63,.36],[-1.05,1.08,.7]]
        if self.kind=='book':dirs=[[.87,.53,.31],[.88,1.16,.32],[-.13,1.69,.28],[-.81,1.34,.16]]
        return self.chain(4,p,dirs)

    def clearance(self,x,y,z,field):
        if self.kind in ('rest','open'):return field
        if self.kind=='book':
            solid=np.maximum(1.91-y,abs(z-5.51)-2.31)
        elif self.kind=='loop':
            solid=np.maximum(abs(y-2.85)-.70,abs(z-4.95)-1.37)
        else:
            solid=np.hypot(y-2.96,z-4.95)-1.29
        return np.maximum(field,.09-solid)

if __name__=='__main__':
    out=Path(sys.argv[1])
    for label in sys.argv[2:]:
        rest=label.endswith('-rest')
        name='bishop' if label=='magic' else label.removesuffix('-rest')
        n='knight_rider' if name=='knight' else name+'_body'
        file=n+'-cut.npz'
        shutil.copyfile(out.parent/'m3b-r4'/file,out/file)
        gestures={'R':Gesture('round',n)}
        if name in ['rook','knight']:
            gestures['L']=Gesture('loop',n)
        if name=='bishop':
            gestures['L']=Gesture('book',n)
        if rest:
            gestures={k:Gesture('rest',n) for k in 'LR'}
        if label=='magic' or rest:
            gestures['L']=Gesture('open',n)
            import tempfile
            with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
                temp=Path(tmp)
                shutil.copyfile(out/file,temp/file)
                save(temp,n,gestures)
                shutil.copyfile(temp/(n+'-joints.json'),out/(label+'-joints.json'))
                shutil.copyfile(temp/(n+'-figure.npz'),out/(label+'-raw.npz'))
        else:
            save(out,n,gestures)

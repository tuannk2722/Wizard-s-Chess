"""Replace only the implicit R4 hand profile on study copies."""
from pathlib import Path
import sys,shutil
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.parent/'arms'))
from make import save

class Gesture:
    def __init__(self,kind):
        self.kind=kind
    def digit(self,j,p):
        x=p[1][0]
        k=[-.28,-.075,0,-.09][j]
        if self.kind=='open':
            return [[a,.03+(b*.12),c*1.055] for a,b,c in p]
        if self.kind=='book':
            path=[(1,7.95),(2.76,8.64),(4.42+2*k,8.52)]
        elif self.kind=='loop':
            path=[(1.3,6.99),(3.4,6.97),(4.83,4.65-k)]
        else:
            path=[(1.42,7.14),(4.15,7.12),(5.48,4.89-k)]
        return p[:2]+[[x+(j-1.5)*.055,y,z+k] for y,z in path]
    def thumb(self,p):
        if self.kind=='open':
            return p
        if self.kind=='book':
            return [[1.7,.15,1.41],[2.57,.68,1.72],[3.45,1.84,2.04],[3.32,3.53,2.32],[2.51,4.87,2.48]]
        return [[1.7,.15,1.41],[2.7,.75,1.91],[3.66,2.41,2.43],[3.38,4.05,2.59],[2.27,5.12,3.12]]
    def clearance(self,x,y,z,field):
        if self.kind=='open':
            return field
        if self.kind=='book':
            solid=np.maximum(1.91-y,abs(z-5.51)-2.31)
        elif self.kind=='loop':
            solid=np.maximum(abs(y-3.03)-.69,abs(z-4.98)-1.44)
        else:
            solid=np.hypot(y-3.43,z-4.95)-1.6
        return np.maximum(field,.095-solid)

if __name__=='__main__':
    out=Path(sys.argv[1])
    for label in sys.argv[2:]:
        name='bishop' if label=='magic' else label
        n='knight_rider' if name=='knight' else name+'_body'
        file=n+'-cut.npz'
        shutil.copyfile(out.parent/'m3b-r4'/file,out/file)
        gestures={'R':Gesture('round')}
        if name in ['rook','knight']:
            gestures['L']=Gesture('loop')
        if name=='bishop':
            gestures['L']=Gesture('book')
        if label=='magic':
            gestures['L']=Gesture('open')
            import tempfile
            with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
                temp=Path(tmp)
                shutil.copyfile(out/file,temp/file)
                save(temp,n,gestures)
                shutil.copyfile(temp/(n+'-figure.npz'),out/'magic-raw.npz')
        else:
            save(out,n,gestures)

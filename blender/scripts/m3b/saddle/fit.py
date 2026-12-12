"""Measure the actual paired cap surfaces and test the toe passages."""
from pathlib import Path
import sys
import numpy as np
sys.path[:0]=[str(Path(__file__).parent),str(Path(__file__).parent.parent/'mantles')]
from capture import write_json
from validate import tree
from surface import intersect
from tack import stirrup,strap,recess

def assets(out):
    for name in ('horse','seat'):
        d=np.load(out/(name+'-closed.npz'))
        v=d['v']
        yield name,(recess(v) if name=='horse' else v,d['f'])
    for side,sign in [('L',1),('R',-1)]:
        yield 'frame'+side,stirrup(sign)
        yield 'strap'+side,strap(sign)

CENTRE,RAISE=19.35,0.
if '--drape' in sys.argv:
    from proportions import assets,CENTRE,RAISE

def test(out):
    meshes=dict(assets(out))
    trees={}
    report={}
    for n,(v,f) in meshes.items():
        pts=(v*.001).astype('f')*1000
        hits=intersect(pts,f)
        print(n,'self',len(hits),hits[:4],flush=True)
        trees[n]=tree(pts,f)
        report[n]={'self':len(hits)}
    cut=np.load(out/'cut.npz')
    rim=set(cut['ring'].tolist())
    face_masks=[]
    for n in ('horse','seat'):
        d=np.load(out/(n+'-closed.npz'))
        face_masks.append(np.isin(d['source'],list(rim))[d['f']].any(1))
    pairs=trees['horse'].overlap(trees['seat'])
    off=sum(not (face_masks[0][i] and face_masks[1][j]) for i,j in pairs)
    report['away_from_rim']=off
    report['rim_pairs']=len(pairs)-off
    if '--drape' in sys.argv:
        # Identify contact along coincident rim vertices, separately from crossings.
        def coords(name):
            v,f=meshes[name]
            return ((v*.001).astype('f')*1000)[f]
        horse,seat=coords('horse'),coords('seat')
        unshared=[(i,j) for i,j in pairs if not (horse[i,:,None]==seat[j,None,:]).all(2).any()]
        report['no_shared_position']=len(unshared)
        print('no shared position',len(unshared),unshared[:3],flush=True)
        del horse,seat
    print('seam pairs and off rim',len(pairs),off,flush=True)
    for side,sign in [('L',1),('R',-1)]:
        frame,leather='frame'+side,'strap'+side
        for item in (frame,leather):
            for other in ('horse','seat'):
                report[item][other]=len(trees[item].overlap(trees[other]))
        a=meshes[leather][0]
        report[leather]['gaps']=[min(trees[name].find_nearest(p)[3] for p in pts)
                                 for name,pts in [('seat',a[-8:]),(frame,a[:8])]]
        print(frame,report[frame],leather,report[leather],flush=True)
        passed=0
        for x in np.linspace(-4.425,4.425,45):
            for z in np.linspace(12.86,18.41,30):
                p=(sign*(CENTRE+x),4.5,z+RAISE)
                passed+=int(all(obj.ray_cast(p,(0,-1,0),16)[0] is None for obj in trees.values()))
        report[frame]['toe']=passed
        print('passed',passed,flush=True)
    back=trees['horse']
    seat=trees['seat']
    gaps=[]
    for x in np.linspace(-5,5,17):
        for y in np.linspace(0,7,17):
            z=back.ray_cast((x,y,60),(0,0,-1))[0].z
            under=seat.ray_cast((x,y,29),(0,0,1))[0].z
            gaps.append(under-z)
    report['bedding']=list(map(float,np.percentile(gaps,[0,50,100])))
    print(report['bedding'])
    write_json(out/'fit.json',report)

if __name__=='__main__':
    test(Path(sys.argv[-1]))

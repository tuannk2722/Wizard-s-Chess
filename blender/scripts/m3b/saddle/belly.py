"""Apply a small transverse correction to the approved R6b shape only."""
from pathlib import Path
import sys,json,shutil
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from check_fit import previous
from proportions import assets
from blanket import ease

def round_sides(v,amount):
    x,y,z=v.T
    w=np.maximum(0,1-((y-.45)/9.0)**2)**2
    w*=np.maximum(0,1-((z-22.65)/8.3)**2)**2
    w*=ease((abs(x)-.7)/5.2)
    shaped=v.copy()
    shaped[:,0]+=amount*w*np.sign(x)
    return shaped

def prepare(out):
    base=out.parent/'m3b-r6b'
    files={'horse.npz','input.json','cut.npz','horse-closed.npz','seat-closed.npz','flanks.npy'}
    previous(base,files|{'knight_horse.blend'})
    for file in files:
        shutil.copyfile(base/file,out/file)
    reference=dict(assets(base))
    report={}
    for name,amount in [('horse',.52),('seat',.19)]:
        before=reference[name][0]
        after=round_sides(before,amount)
        assert np.array_equal(before[:,1:],after[:,1:])
        def width(v):
            x,y,z=v.T
            return float(np.ptp(x[(abs(y-.45)<.35)&(abs(z-22.65)<.35)]))
        report[name]=dict(before=width(before),after=width(after),
                          maximum=float(abs(after-before).max()))
        np.save(out/(name+'-round.npy'),after)
    print(report)
    (out/'belly.json').write_text(json.dumps(report,indent=2))

if __name__=='__main__':
    prepare(Path(sys.argv[-1]))

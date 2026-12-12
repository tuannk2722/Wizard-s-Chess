"""Round the sides in successive, separately verifiable studies."""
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

def fuller(v,amount):
    # Move both surfaces together. Fade before the limbs and saddle crown.
    x,y,z=v.T
    w=np.maximum(0,1-((y-.45)/11.2)**2)**2
    w*=np.maximum(0,1-((z-22.65)/9.2)**2)**2
    w*=ease((abs(x)-.6)/5.4)*ease((z-14)/3)
    # One tightly folded detail on the saddlecloth needs locally affine
    # displacement so its long triangles do not cut across the short ones.
    u,b=y-2.71,z-20.84
    patch=ease((1.2-np.hypot(u,b))/.8)*ease((abs(x)-8.5)/.7)
    i,j=2.26/11.2,-1.81/9.2
    linear=(1-i*i)**2*(1-j*j)**2*(1-4*i*u/(11.2*(1-i*i))-4*j*b/(9.2*(1-j*j)))
    result=v.copy()
    result[:,0]+=amount*(w+(linear-w)*patch)*np.sign(x)
    return result

def prepare(out,wide=False):
    base=out.parent/('m3b-r6c' if wide else 'm3b-r6b')
    files={'horse.npz','input.json','cut.npz','horse-closed.npz','seat-closed.npz','flanks.npy'}
    previous(base,files|{'knight_horse.blend'})
    if wide:
        previous(base,{'belly.json','horse-round.npy','seat-round.npy','views/body3.png'})
    for file in files:
        shutil.copyfile(base/file,out/file)
    reference=dict(assets(base))
    report={'stage':'R6d' if wide else 'R6c'}
    for name,amount in [('horse',.52),('seat',.19)]:
        before=reference[name][0]
        after=fuller(before,1.14) if wide else round_sides(before,amount)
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
    prepare(Path(sys.argv[-1]),'--fuller' in sys.argv)

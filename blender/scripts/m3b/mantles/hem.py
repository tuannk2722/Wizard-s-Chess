"""Extend only the two lower panels from the approved R5b, in mm."""
import sys,shutil
from pathlib import Path
import numpy as np
from check_fit import previous
import json

def extend(out):
    src=out.parent/'m3b-r5b'
    copied=['rest.json']
    report={}
    for b,n,anchor in [('king_body','king_cloak',53.),('bishop_body','bishop_cope',28.)]:
        copied.extend([b+'.'+p+'.npz' for p in ('figure','fabric','sleeveL','sleeveR')])
        copied.append(n+'-rest.npz')
        inner=float(np.load(src/(b+'.fabric.npz'))['v'][:,2].min())
        d=dict(np.load(src/(n+'-clean.npz')))
        low=d['v'][:,2].min()
        delta=low-inner+.60
        t=np.clip((anchor-d['v'][:,2])/(anchor-low),0,1)
        offset=delta*t*t*(3-2*t)
        for key in ('v','open'):
            if key in d:
                d[key][:,2]-=offset
        report[n]=dict(inner=inner,before=low,after=d['v'][:,2].min(),anchor=anchor)
        np.savez(out/(n+'-seat.npz'),**d)
    previous(src,set(copied+[n+'-clean.npz' for n in report]))
    for file in copied:
        shutil.copyfile(src/file,out/file)
    print(report)
    (out/'lengths.json').write_text(json.dumps(report,indent=2))

if __name__=='__main__':
    extend(Path(sys.argv[-1]))

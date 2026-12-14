"""Check the seated pose against the R4 waist seam without rendering."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from test import out,pair
from enthrone import pose
import numpy as np

for n in ('king','queen'):
    k=n=='king'
    ref=np.load(out.parent/'m3b-r9e/king_figure.npz' if k else out.parent/'m3b-r4/queen_body-figure.npz')
    cloth=np.load(out.parent/'m3b-r8'/(n+'-fabric.npz'))
    b=pose('figure',ref['v'].astype(float),k,ref)
    if k:
        from sitting_arms import arms
        b=arms(out.parent/'m3b-r4','figure',b,ref)
    fabric=(pose('fabric',cloth['v'].astype(float),k,ref),cloth['f'])
    mask=ref['v'][:,2]<(65 if k else 57)
    for side in 'LR':mask[ref[side+'arm']]=False
    f=ref['f']
    print(n,pair((b,f),fabric),pair((b,f[mask[f].all(1)]),fabric),flush=True)

import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from royal import base,r9,r8,np,legs,pair
for n in ('king','queen'):
    k=n=='king'
    ref=np.load(r9/'king_figure.npz' if k else base/'m3b-r4/queen_body-figure.npz')
    cloth=np.load(r8/(n+'-fabric.npz'))
    v=ref['v'].astype(float)
    mask=v[:,2]<(65 if k else 59)
    for side in 'LR':mask[ref[side+'arm']]=False
    b=v+([0,-7,-20] if k else [0,-5,-21])
    b[mask]=legs(v[mask],k,False)
    fabric=(legs(cloth['v'].astype(float),k,True),cloth['f'])
    f=ref['f']
    print(n,pair((b,f),fabric),pair((b,f[mask[f].all(1)]),fabric),flush=True)

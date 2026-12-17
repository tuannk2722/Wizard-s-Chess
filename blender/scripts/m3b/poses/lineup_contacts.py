"""R12 narrow-phase checks. Rigid offsets are probes, never saved poses."""
import json,sys,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from test import out,pair,bvh
results={}
for n in 'pawn rook knight bishop king queen'.split():
    def load(key):
        p=np.load(out/'logs'/f'{n}-{key}.npz')
        return p['v'],p['f']
    row=results[n]={}
    def probe(a,b,deltas):
        v,f=load(a)
        B=load(b)
        hits=[]
        for delta in [[0,0,0]]+deltas:
            hits.append(dict(mm=delta,hit=pair((v+delta,f),B)))
        row[a+' / '+b]=hits
        print(n,a,b,[bool(h['hit']) for h in hits],flush=True)
    if n=='pawn':
        for key in json.loads((out/'pawn.json').read_text())['parts']:
            v,f=load(key)
            tree=bvh(v,f)
            points=[]
            for x in range(-17,18):
                for y in range(-13,14):
                    p=tree.ray_cast((x,y,-1),(0,0,1))[0]
                    if p is not None:points.append(p.z)
            row[key]=dict(rays=len(points),base_02=sum(z<=.2 for z in points),min=min(points))
        if 'pawn_body_02' in row:
            probe('pawn_body_01','pawn_body_02',[])
    else:
        probe('figure','fabric',[])
        for side in 'LR':
            probe('sleeve'+side,'fabric',[[0,0,-1]])
        if n in ('king','queen'):
            for a in ['figure','fabric','sleeveR','sleeveL']+(['king_cloak'] if n=='king' else []):
                probe(a,n+'_throne',[[0,0,1],[0,0,3]])
        if n in ('rook','knight','bishop','king'):
            for prop in dict(rook=['shield','sword'],knight=['shield','spear'],bishop=['book','crozier'],king=['sword'])[n]:
                a=n+'_'+prop
                probe(a,'figure',[[0,-1,0],[0,-3,0]])
                probe(a,'sleeveL' if prop in ['shield','book'] else 'sleeveR',[])
        if n=='king':probe('king_scabbard','king_sword',[[0,0,i] for i in (1,5,15,25,35)])
        if n=='knight':
            for k in ['seat','horse','frameL','frameR']:
                probe('figure',k,[[0,0,1],[0,0,3]])
        if n=='bishop':
            for k in ['sleeveL','sleeveR','bishop_book','bishop_crozier']:probe(k,'bishop_cope',[])
    (out/'contacts.json').write_text(json.dumps(results,indent=2))

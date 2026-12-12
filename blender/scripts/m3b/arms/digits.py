"""Independent end-branch and clearance checks on the saved hand buffers."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
from sections import names


def test(data,j,side):
    mask=np.zeros(len(data['v']),bool)
    mask[data[side+'hand']]=True
    ids,idx=np.unique(data['f'][mask[data['f']].all(1)],return_inverse=True)
    f=idx.reshape(-1,3)
    m=np.asarray(j['basis'])
    points=(data['v'][ids]-j['center'])@m
    # Trace connected components above a common plane, independent of spatial ordering.
    a,b=f.ravel(),f[:,[1,2,0]].ravel()
    active=points[:,2]>6.75*j['scales'][2]
    keep=active[a]&active[b]
    graph=coo_matrix((np.ones(keep.sum()),(a[keep],b[keep])),shape=(len(points),len(points)))
    _,labels=connected_components(graph,directed=False)
    groups=[points[labels==k] for k in np.unique(labels[active])]
    groups.sort(key=lambda g:g[:,0].mean())
    assert len(groups)==5 and min(map(len,groups))>45
    anchors=(np.asarray(j['paths'])[:,1]-j['center'])@m
    # Rotate each distal sample set independently while neighbours remain still.
    result=[]
    for i,group in enumerate(groups):
        fixed=cKDTree(np.vstack(groups[:i]+groups[i+1:]))
        values=[]
        for angle in [0,-10,10,20]:
            rot=Rotation.from_euler('x',-angle,degrees=True)
            q=rot.apply(group-anchors[i])+anchors[i]
            values.append(float(fixed.query(q)[0].min()))
        result.append(dict(vertices=len(group),min_distance=values))
    return result


if __name__=='__main__':
    out=Path(sys.argv[1])
    report={}
    for name in names:
        data=dict(np.load(out/(name+'-figure.npz')))
        joints=json.loads((out/(name+'-joints.json')).read_text())
        report[name]={side:test(data,joints[side],side) for side in 'LR'}
        print(name,min(min(t['min_distance']) for row in report[name].values() for t in row))
    (out/'fingers.json').write_text(json.dumps(report,indent=2))

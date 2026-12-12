"""Verify M3B R5 provenance, coverage, geometry and the browser QA exports."""
from pathlib import Path
import hashlib,json,re,sys
import numpy as np
from pattern import profiles


def read(file):
    return json.loads(file.read_text(encoding='utf-8-sig'))


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def previous(folder,names=None):
    count=0
    for line in (folder/'SHA256SUMS.txt').read_text().splitlines():
        digest,file=line.split('  ',1)
        if names is None or file in names:
            assert sha(folder/file)==digest,file
            count+=1
    if names is not None:
        assert count==len(names)
    return count


def verify_sources(out):
    print('Rest',previous(out.parent/'m3b',{'rest/'+n+'.blend' for n in profiles}))
    print('R4',previous(out.parent/'m3b-r4'))


def anatomy(out,n):
    raw=dict(np.load(out/(n+'-rest.npz')))
    fit=dict(np.load(out/(n+'-clean.npz')))
    v=raw['v']
    unique,idx,inv=np.unique(v,axis=0,return_index=True,return_inverse=True)
    f=inv.ravel()[raw['f']]
    a=f.ravel()
    b=f[:,[1,2,0]].ravel()
    key=np.minimum(a,b)*len(idx)+np.maximum(a,b)
    _,counts=np.unique(key,return_counts=True)
    assert np.all(counts==2)
    # Opening edges are finished returns. UV seams share spatial positions.
    for mode in ('v','open'):
        if mode in fit:
            assert np.array_equal(fit[mode],fit[mode][idx][inv.ravel()])
    result=dict(spatial_vertices=len(idx),unpaired_edges=int(np.sum(counts!=2)))
    if n=='king_cloak':
        x,y,z=v.T
        protected=(abs(x)>5)&(abs(x)<10.3)&(z<-4.7)&(z>-13.5)&(y<-8.)
        target=v[protected].astype(float)+[0.,2.85,94.8]
        target[:,0]+=np.sign(x[protected])*2.45
        delta=np.linalg.norm(fit['v'][protected]-target,axis=1)
        result.update(clasp_vertices=len(target),clasp_p95=float(np.percentile(delta,95)))
        # R5b moves the clasps with the shoulder. Record displacement from R5.
        assert np.all(np.isfinite(delta))
    return result


def audit(out):
    verify_sources(out)
    assert read(out/'source-integrity.json')['identical']
    counts=read(out/'mesh-counts.json')
    browser=read(out/'browser.json')
    report={}
    for n in profiles:
        report[n]=anatomy(out,n)
        obj=read(out/(n+'-scene.json'))
        stages=obj['states']
        corr=read(out/(n+'-corrections.json'))
        assert not corr[str(max(int(k) for k in corr if k.isdigit()))]
        assert sum(stages['before']['crossings'].values())>0
        for mode,row in stages.items():
            if mode=='before':
                continue
            assert sum(row['crossings'].values())==0,(n,mode)
            assert row['back']['y_p10_p50'][0]>(.65 if n=='king_cloak' else .4)
            if mode!='half':
                for side in 'LR':
                    covered=n=='bishop_cope' and mode in ('rest','left' if side=='R' else 'right')
                    assert row[side]['blocked']==(row[side]['total'] if covered else 0),(n,mode,side)
        metrics=read(out/(n+'-clearances.json'))
        for state,data in metrics.items():
            gap=min(r['minimum'] for r in data['clearance'].values())
            print(n,state,'gap',gap,'back',stages['rest' if state=='v' else state]['back'])
            assert gap>=.05
            for zone,values in read(out/'contact.json')[n].items():
                assert values[0]>0,(n,zone,values)
                if zone in ('L','R','upper','nape'):
                    assert .05<=values[2]<=.20,(n,zone,values)
            free='LR' if n=='king_cloak' else {'v':'','left':'L','right':'R','open':'LR'}[state]
            for part,sweep in data['flexion'].items():
                if part[-1] in free:
                    assert sweep['cumulative'][-1][1]==0,(state,part)
        web=browser[n]
        assert not web['actual']['error'] and not web['errors']
        assert web['actual']['triangles']==web['actual']['visible']==sum(counts[n].values())
        assert web['actual']['morphs']==(['Lift.L','Lift.R'] if n=='bishop_cope' else [])
        assert not web['validator']['numErrors'] and not web['validator']['numWarnings']
    (out/'preservation.json').write_text(json.dumps(report,indent=2))
    print(report)
    sums={p.relative_to(out).as_posix():sha(p) for p in sorted(out.rglob('*'))
          if p.is_file() and p.name not in ('audit.log','SHA256SUMS.txt')}
    (out/'SHA256SUMS.txt').write_text(''.join(f'{value}  {file}\n' for file,value in sums.items()))
    for doc in out.glob('*.md'):
        for link in re.findall(r'\]\(([^)]+)\)',doc.read_text(encoding='utf-8-sig')):
            assert (out/link).exists(),link
    print('PASS',len(sums),'hashes')


if __name__=='__main__':
    (verify_sources if '--inputs' in sys.argv else audit)(Path(sys.argv[1]))

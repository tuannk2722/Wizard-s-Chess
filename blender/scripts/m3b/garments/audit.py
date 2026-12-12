"""Validate protected faces, garment openings, contact checks and handoff files."""
import sys
import json
import hashlib
import re
from pathlib import Path

import numpy as np

from patterns import SPECS


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def protected(out,name):
    raw = np.load(out/f"{name}-raw.npz")
    v,f,uv = raw["v"],raw["f"],raw["uv"].reshape(-1,3,2)
    if name in SPECS:
        low,_,waist,*_ = SPECS[name]
        z = v[f,2]
        mask = (z.min(1)>=low)&((z.min(1)>waist)|(z.max(1)<waist))
        parts = ["figure","fabric"]
    else:
        mask = (v[f,2].min(1)>-.947)
        parts = ["prop"]
    seen = np.zeros(len(f),bool)
    error = 0.
    for part in parts:
        data = np.load(out/f"{name}-{part}.npz")
        ids = data["src"]
        keep = (ids>=0)&mask[ids]
        idx = ids[keep]
        points = data['v'][data['f'][keep]]
        error = max(error,float(np.max(abs(points-v[f[idx]]))))
        if len(uv):
            assert np.array_equal(uv[idx],data['uv'][keep])
        seen[idx] = True
    assert error<.0001 and (seen==mask).all(),(name,error,np.sum(seen!=mask))
    return dict(protected=int(seen.sum()),max_mm=error,uv=bool(len(uv)))


def audit(out):
    assert read(out/'source-integrity.json')['identical']
    prior = read(out/'prior.json')
    for k,v in prior.items():
        assert digest(out.parent/'m3b'/k)==v,k
    browser = read(out/"browser.json")
    counts = read(out/"mesh-counts.json")
    summary = {}
    for name in list(SPECS)+['king_scabbard']:
        row = protected(out,name)
        summary[name]=row
        result=browser[name]
        assert result["actual"]["triangles"]==sum(counts[name].values())
        assert not result["errors"] and not result["actual"]["error"]
        assert not result["validator"]["numErrors"] and not result["validator"]["numWarnings"]
        if name in SPECS:
            q=read(out/(name+"-check.json"))
            assert q["crossings"]==0 and q["seam"]==0 and q["body_clearance"][0]>=.4
            assert q["figure"]["boundary"]==0 and q["fabric"]["boundary"]==q["expected_boundary"]
            pieces=[q["fabric"],q["figure"]]
            assert all(len(q["sections"][level+"skirt"])==1 for level in ("low","knee","thigh","hip"))
            assert all(len(q["sections"][level+"body"])==2 for level in ("low","knee"))
            assert all(c["closed"] for contours in q["sections"].values() for c in contours)
            feet=read(out/(name+"-stance.json"))
            assert len(feet)==2 and not any(x["outside"] for x in feet.values())
            row.update(margin=min(x["margin_mm"] for x in feet.values()),gap=q["body_clearance"][0])
        else:
            prop=read(out/"prop-check.json")
            assert prop["after_range"]==0 and prop["gap_min"]>=.22
            assert min(prop["wall_min"][2],prop["side_nearest"])>=.6 and prop["boundary"]==0
            pieces=[prop]
        assert all(p["new_self_intersections"]==p["nonmanifold"]==p["winding"]==0 for p in pieces)
        print(name,row,flush=True)
    (out/"audit.json").write_text(json.dumps(summary,indent=2))
    for file in out.glob("*.md"):
        for link in re.findall(r'\]\(([^)]+)\)',file.read_text(encoding="utf-8-sig")):
            assert (out/link).exists(),link
    sums={p.relative_to(out).as_posix():digest(p) for p in sorted(out.rglob("*"))
          if p.is_file() and p.name not in ("audit.log","SHA256SUMS.txt")}
    (out/"SHA256SUMS.txt").write_text("".join(f"{v}  {k}\n" for k,v in sums.items()))
    print("PASS",len(summary),len(prior),len(sums))


if __name__=="__main__":
    audit(Path(sys.argv[-1]))

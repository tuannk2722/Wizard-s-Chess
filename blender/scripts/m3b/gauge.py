"""Verify the accessory sample on saved geometry, without extending its test pocket."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from inspect_samples import K, Surface, open_blend, read_json, stats, tree, write_json


def gauge(out):
    ref = read_json(out / "prop-reference.json")
    z = ref["mouth_z_mm"]
    xy = np.array(ref["projection"]) - ref["origin_mm"][:2] + [0,ref["offset_y"]]
    edge = np.concatenate([(1-t)*xy + t*np.roll(xy,-1,axis=0) for t in np.arange(12)/12])
    mesh = Surface(open_blend(out / (K+"-sample.blend")))
    shell = tree(mesh.vertices, mesh.triangles)
    clearance = []
    land = []
    for dz in np.linspace(0, 8, 41):
        depth = z + dz
        gap = [shell.find_nearest((x,y,depth))[3] for x,y in edge]
        clearance.append(dict(depth=float(dz), perimeter=stats(gap)))
    # Measure side-wall thickness in the section. 3D nearest distances near the
    # mouth can terminate on the rim instead of crossing the side-wall.
    for dz in np.linspace(.16, 8, 50):
        depth = z + dz
        walls = []
        for t in np.arange(192)*np.pi/96:
            hits = mesh.ray((0,0,depth),(np.cos(t),np.sin(t),0),7,all_hits=True)
            assert len(hits)>=2, (depth,t,hits)
            walls.append(hits[1][0]-hits[0][0])
        land.append(dict(depth=float(dz), radial=stats(walls)))
    result = dict(axial_samples=len(edge)*len(clearance), radial_samples=192*len(land),
                  clearance_min=min(r["perimeter"][0] for r in clearance),
                  wall_min=min(r["radial"][0] for r in land), clearance=clearance, walls=land)
    print("clearance",result["clearance_min"],"wall",result["wall_min"])
    write_json(out / "gauge.json",result)
    assert result["clearance_min"] >= .22 and result["wall_min"] >= .6


if __name__ == "__main__":
    gauge(Path(sys.argv[-1]))

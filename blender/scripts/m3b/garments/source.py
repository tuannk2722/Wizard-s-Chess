"""Read M3B neutral copies in world mm; isolate immutable reference buffers."""
import sys
import hashlib
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "m3a"))
from survey import open_blend, read_json, triangles, world_vertices, write_json

NAMES = ["queen_body", "king_body", "bishop_body", "rook_body", "knight_rider"]
PROP = "king_scabbard"


def gather(out):
    prev = out.parent / "m3b"
    hashes = {k:v for v,k in (row.split("  ",1) for row in (prev/"SHA256SUMS.txt").read_text().splitlines())}
    for name in NAMES+[PROP]:
        key = "rest/"+name+".blend"
        with (prev/key).open("rb") as file:
            assert hashes[key] == hashlib.file_digest(file,"sha256").hexdigest()
        obj, = open_blend(prev/key)
        mesh = obj.data
        v = world_vertices(obj)*1000
        f = triangles(mesh)
        assert len(mesh.polygons)==len(f)
        uv = np.empty((len(mesh.loops),2), np.float32) if mesh.uv_layers else np.empty(0)
        if mesh.uv_layers:
            mesh.uv_layers.active.uv.foreach_get("vector",uv.ravel())
        print(name,len(v),len(f),[m.name for m in mesh.materials],len(uv),flush=True)
        np.savez(out/(name+"-raw.npz"),v=v,f=f,uv=uv)
    write_json(out/"prior.json",hashes)


if __name__ == "__main__":
    gather(Path(sys.argv[-1]))

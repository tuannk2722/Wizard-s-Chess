"""Check all saved neutral meshes, including packed maps and authored UV loops."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from prepare import open_blend, read_json, write_json
from verify import fingerprint, packed_images


def check(a, out):
    result = {}
    for name, spec in read_json(out / "scale.json")["assets"].items():
        orig = {o.name:fingerprint(o) for o in open_blend(a / "baseline" / (name+"-before.blend"))}
        images = packed_images()
        after = {o.name:fingerprint(o) for o in open_blend(out / "rest" / (name+".blend"))}
        factor = spec["factor_vs_m2_master"]
        error = []
        for key in orig:
            target = np.array(orig[key].pop("world_matrix"))
            target[:3] *= factor
            error.append(float(np.max(abs(target-after[key].pop("world_matrix")))))
        result[name] = dict(mesh_uv_material=orig==after, images=images==packed_images(),
                            matrix_max_error=max(error))
        print(name, result[name], flush=True)
    write_json(out / "rest-check.json", result)
    assert all(r["mesh_uv_material"] and r["images"] and r["matrix_max_error"]<.00001
               for r in result.values())


if __name__ == "__main__":
    check(*map(Path, sys.argv[-2:]))

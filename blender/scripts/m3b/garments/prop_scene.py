"""Review the saved accessory via flatness, section and mesh-distance tests."""
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0,str(Path(__file__).parent))
from scene import load_buffers, material, configure, save, shot
from check import tree, checkpart
from source import PROP, open_blend, write_json
from measure import Surface


def study(out):
    raw, = open_blend(out.parent/"m3b"/"rest"/(PROP+".blend"))
    original = Surface([raw])
    before = []
    for x in np.linspace(-3.5,3.5,56):
        for y in (-1.35,1.35):
            before.append(original.ray((x,y,-2),(0,0,1),4)[0][1][2])
    shot(out,"prop-before",(0,0,.1),(0,-1,0),10.8,neutral=True)
    bpy.data.objects.remove(raw,do_unlink=True)
    base = material("Outer",(.66,.53,.37))
    obj = load_buffers(out,PROP,"prop",[base,material("Recess",(.12,.38,.38)),base,base],"")
    data = np.load(out/(PROP+"-prop.npz"))
    obj.data.polygons.foreach_set("use_smooth",data["group"]!=3)
    configure(PROP,(0,0,1),14)
    save(out,PROP)
    obj, = open_blend(out/(PROP+".blend"))
    stats = checkpart(obj,data)
    surf = Surface([obj])
    f,v = surf.triangles,surf.vertices
    flat = v[f[data["group"]==3],2]
    stats.update(before_range=float(np.ptp(before)),after_range=float(np.ptp(flat)),
                 face_count=len(flat),depth=float(data["limit"]))
    body = tree(v,f)
    proxy = data["proxy"]
    gaps = [body.find_nearest(p)[3] for p in proxy]
    stats.update(proxy_count=len(proxy),gap_min=float(min(gaps)))
    exterior = tree(v,f[data["group"]==0])
    walls = []
    near = []
    for z in np.linspace(.16,45.41,300):
        for t in np.arange(128)*np.pi/64:
            hits = surf.ray((0,.13+.00765*z,z+float(data['mouth'])),(np.cos(t),np.sin(t),0),8,all_hits=True)
            assert len(hits)>=2,(z,t,hits)
            if z>1.0:
                near.append(exterior.find_nearest(hits[0][1])[3])
            walls.append([float(z),float(t),hits[1][0]-hits[0][0]])
    stats["side_nearest"] = min(near)
    stats.update(wall_min=min(walls,key=lambda p:p[2]),wall_count=len(walls))
    stats["axial_hit"] = surf.ray((0,.13,-2),(0,.00765,1),54)[0][1]
    write_json(out/"prop-check.json",stats)
    print(stats,flush=True)
    shot(out,"prop-level",(0,0,.1),(0,-1,0),10.8,neutral=True)
    shot(out,"prop-base",(0,0,0),(0,0,-1),11)
    shot(out,"prop-angle",(0,0,.6),(.32,-.76,-1),13)
    bpy.ops.export_scene.gltf(filepath=str(out/(PROP+".glb")),export_format="GLB",use_visible=True,
                              export_cameras=False,export_animations=False,export_image_format="NONE")
    shot(out,"prop-cut",(0,0,23.5),(0,-1,0),52,clip=True)


if __name__=="__main__":
    study(Path(sys.argv[-1]))

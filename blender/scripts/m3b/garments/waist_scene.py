"""Change only the figure in an R2 copy. Collect matching orthographic evidence."""
from pathlib import Path
import sys

import bpy
import numpy as np

sys.path.insert(0,str(Path(__file__).parent))
from source import NAMES,read_json,open_blend
from scene import load_buffers,save,shot,marker


def pictures(out,name,stage):
    figure = bpy.data.objects[name+".figure"]
    fabric = bpy.data.objects[name+".fabric"]
    details = read_json(out/(name+"-profile.json"))
    waist,knee = details["seam"],details["knee"]
    span = (waist-knee)*1.34
    center = (0,1,(knee+waist)*.5+1.4)
    if stage=="r2":
        shot(out,name+"-outside",center,(0,-1,0),span,neutral=True)
    fabric.hide_render = True
    shot(out,name+"-"+stage,center,(0,-1,0),span)
    # Clip the near-side arm without cutting into the hip.
    bound = np.load(out/(name+"-figure.npz"))
    width = bound["v"][bound["edit"],0].max()+.3
    shot(out,name+"-"+stage+"-side",(width,center[1],center[2]),(1,0,0),span,clip=True)
    if stage=="r3":
        shot(out,name+"-angle",center,(-.43,-1,.05),span)
        shot(out,name+"-rear",center,(0,1,0),span)
        shot(out,name+"-legs",(0,2,waist*.51),(0,-1,0),waist*1.18)
    fabric.hide_render = False
    if stage=="r3":
        shot(out,name+"-cut",center,(0,-1,0),span,clip=True)
        shot(out,name+"-sole",(0,1,0),(0,0,-1),45 if waist>54 else 38)


def sculpt(out,name):
    old = out.parent/"m3b-r2"
    open_blend(old/(name+".blend"))
    scene = bpy.context.scene
    pictures(out,name,"r2")
    old_obj = bpy.data.objects[name+".figure"]
    mesh = old_obj.data
    assert np.array_equal(np.asarray(old_obj.matrix_world),np.eye(4))
    materials = list(mesh.materials)
    uvname = mesh.uv_layers.active.name if mesh.uv_layers else ""
    bpy.data.objects.remove(old_obj,do_unlink=True)
    new = load_buffers(out,name,"figure",materials,uvname)
    info = np.load(out/(name+"-figure.npz"))
    new.vertex_groups.new(name="R3.Pelvis_and_thighs").add(info["edit"].tolist(),1,"REPLACE")
    data = read_json(out/(name+"-profile.json"))
    scene.name="M3B R3 - "+name
    scene["stage"]="M3B R3 / waist to upper thighs, neutral"
    scene["rise_mm"]=float(data["rise_after"])
    marker("R3.Waist",(0,0,data["seam"]))
    marker("R3.Inseam",(0,0,data["after"]))
    scene.render.filepath="//review.png"
    save(out,name)
    open_blend(out/(name+".blend"))
    pictures(out,name,"r3")


if __name__=="__main__":
    out=Path(sys.argv[-1])
    (out/"views").mkdir(exist_ok=True)
    for name in NAMES:
        sculpt(out,name)

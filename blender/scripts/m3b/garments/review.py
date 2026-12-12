"""Test local movement proxies against static garments, render and export disposable previews."""
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0,str(Path(__file__).parent))
from source import NAMES, PROP, open_blend, triangles, write_json, world_vertices
from scene import shot
from check import tree


def movement(out,name):
    body = bpy.data.objects[name+".figure"]
    cloth = bpy.data.objects[name+".fabric"]
    v,f = world_vertices(cloth)*1000,triangles(cloth.data)
    shell = tree(v,f)
    h = v[:,2].max()
    hip = dict(queen_body=51.32,king_body=59.3,bishop_body=39.5,rook_body=44.15,knight_rider=34.3)[name]
    cy = dict(queen_body=.3,king_body=1.45,bishop_body=2.4,rook_body=1.55,knight_rider=3.93)[name]
    pts = world_vertices(body)*1000
    pts = pts[(pts[:,2]<hip*.79)&(abs(pts[:,0])<13)]
    result = {}
    for side,sign in (("L",1),("R",-1)):
        p = pts[pts[:,0]*sign>0]
        p = p[np.linspace(0,len(p)-1,min(2000,len(p)),dtype=int)]
        for direction,s in (("forward",-1),("back",1)):
            previous = p
            first = None
            for degree in range(1,16):
                t = np.radians(degree*s)
                c,sn = np.cos(t),np.sin(t)
                q = p.copy()
                q[:,1:] = (p[:,1:]-[cy,hip])@np.array([[c,sn],[-sn,c]])+[cy,hip]
                delta = q-previous
                lengths = np.linalg.norm(delta,axis=1)
                if any(shell.ray_cast(a,b,float(r))[0] is not None for a,b,r in zip(previous,delta,lengths)):
                    first = degree
                    break
                previous = q
            result[side+"_"+direction]=dict(samples=len(p),first_degree=first)
    print(name,result,flush=True)
    write_json(out/(name+"-movement.json"),result)
    shot(out,name+"-oblique",(0,2,h*.34),(.24,-.46,-1),h*.91)
    shot(out,name+"-full",(0,2,h*.78),(.34,-1,.045),h*2.32,neutral=True)
    shot(out,name+"-window",(0,1,h*.47),(0,-1,0),h*1.15,clip=True)
    cloth.hide_render=True
    shot(out,name+"-inner",(0,1,h*.47),(.48,-1,.01),h*1.15)
    cloth.hide_render=False


def export(out):
    counts = {}
    for name in NAMES+[PROP]:
        objects = open_blend(out/(name+".blend"))
        if name!=PROP:
            movement(out,name)
        counts[name] = {o.name:len(triangles(o.data)) for o in objects}
        # Display colors only, no maps are promoted or rebaked.
        for obj in objects:
            for mat in obj.data.materials:
                if mat.use_nodes:
                    mat.use_nodes=False
        bpy.ops.export_scene.gltf(filepath=str(out/(name+".glb")), export_format="GLB",use_visible=True,
                                  export_cameras=False,export_animations=False,
                                  export_image_format="NONE",export_texcoords=False)
        write_json(out/"mesh-counts.json",counts)


if __name__=="__main__":
    export(Path(sys.argv[-1]))

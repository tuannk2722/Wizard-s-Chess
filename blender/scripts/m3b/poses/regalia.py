"""Decorative shell for the R9e King miniature, in posed model coordinates."""
import bpy,numpy as np
from scene import material

def enamel(shift):
    # A continuous embossed surface. The motifs are material regions on the
    # sculpture, so there are no floating decals or loose wire objects.
    steps=288
    t=np.arange(steps)*2*np.pi/steps
    x,y=np.cos(t),np.sin(t)
    levels=[80.86,85,95,105,110,113,115,116.5,117.42]
    def shape(z):
        return (np.interp(z,levels,[2.73,2.73,2.57,2.31,2.03,1.63,1.26,.84,.42]),
                np.interp(z,levels,[.93,.93,.89,.78,.71,.61,.54,.46,.35]))
    rows=[]
    bands=[]
    def ring(z,a,b,relief,color):
        rows.append(np.c_[x*(a+relief),y*(b+relief),np.full(steps,z)])
        bands.extend(np.broadcast_to(color,(steps,)).tolist())
    zs=np.linspace(levels[0],levels[-1],960)
    for z in zs:
        a,b=shape(z)
        p=(z-levels[0])
        theta=(p-3.5)*np.pi/5.7
        gold=(p<.86 or 1.18<p<1.48 or 2.9<p<3.32 or p>32.25 or 31.46<p<31.83)
        ribbon=abs(abs(x)-.56*abs(np.sin(theta)))<.056
        braid=(ribbon | (abs(abs(x)-.81)<.035)) & (p>3.28) & (p<31.5)
        gem=((x/.22)**2+(np.cos(theta)/.38)**2<1) & (p>3.3) & (p<31.5)
        color=np.where(gold|braid,1,np.where(gem,2,0))
        ring(z,a+.29,b+.26,.085*(color==1)+.055*gem,color)
    ring(117.8,.43,.39,0,1)
    ring(117.94,.16,.14,0,1)
    top=len(rows)
    for z in zs[::-1]:
        a,b=shape(z)
        ring(z,a,b,0,3)
    v=np.vstack(rows)+np.array([-16.265,-21.86,0])+shift
    i=np.arange(len(v))
    j=i-i%steps+(i+1)%steps
    f=np.c_[i,j,(j+steps)%len(i),(i+steps)%len(i)]
    sel=(i//steps!=top-1)
    faces=f[sel].tolist()
    faces.extend([list(range((top-1)*steps,top*steps)),list(range(top*steps,(top+1)*steps))[::-1]])
    mesh=bpy.data.meshes.new('Royal knot')
    mesh.from_pydata((v*.001).tolist(),[],faces)
    for n,c in [('Peacock enamel',(.018,.135,.15)),('Antique gold',(.91,.53,.135)),
                ('Garnet',(.52,.043,.024)),('Lining',(.085,.047,.028))]:
        mesh.materials.append(material(n,c))
    color=np.r_[np.asarray(bands)[sel],1,3].astype('i')
    color[-steps-2:-2]=1
    mesh.polygons.foreach_set('material_index',color)
    mesh.polygons.foreach_set('use_smooth',np.ones(len(color),bool))
    mesh.update()
    obj=bpy.data.objects.new('king_scabbard',mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.update()
    return obj

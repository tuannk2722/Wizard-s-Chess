"""Local hand reconstruction in the palm frame. Positive Y faces the palm."""
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.interpolate import PchipInterpolator
from skimage.measure import marching_cubes

# Wrist offset in arm plane, angle around arm, spread, length, curl, thumb abduction.
styles={
    'king_body':    ((-.43,-.16), .03, .98,11.0,.79,1.0),
    'queen_body':   (( .03, .75), .02, .98,12.25,.18,1.12),
    'bishop_body':  (( .22, .14),-.04, .93,10.95,.73,.92),
    'rook_body':    (( .40, .35), .00,1.08,12.55,.81,1.0),
    'knight_rider': ((-.16, .49),-1.40,.83,9.0,.24,.93),
}


def palm(n,pose=None):
    (cx,cy),angle,scale,length,curl,reach=styles[n]
    ca,sa=np.cos(angle),np.sin(angle)
    basis=np.array([[ca,-sa,0],[sa,ca,0],[0,0,1]])
    origin=np.array([cx,cy,0.])
    # Construct normalized profiles, then scale individually to the observed hand span.
    step=.095
    x,y,z=np.ogrid[-6.8:8:step,-4:8:step,-1.8:14:step]
    x,y,z=[a.astype('f') for a in (x,y,z)]
    def curve(values):
        return PchipInterpolator([-1.8,-.55,.3,1.7,3.55,4.95,5.9,6.9],values)(np.minimum(z,6.9)).astype('f')
    width=curve([2.39,2.30,2.35,2.95,3.39,3.48,3.41,3.1])
    thick=curve([1.79,1.69,1.63,1.56,1.41,1.26,1.06,.8])
    mid=curve([0,0,-.02,-.05,-.08,-.04,.02,.12])
    end=5.29-.15*np.maximum(0,-x)-.055*x**2
    field=((abs(x/width)**2.52+abs((y-mid)/thick)**2.52+
            np.maximum(0,(z-end)/1.23)**2.52)**(1/2.52)-1)*1.33

    def soften(other,k):
        nonlocal field
        field=np.minimum(field,other)-np.maximum(k-abs(field-other),0)**2/(4*k)

    def pad(center,r,k):
        a,b,c=center
        u,v,w=r
        soften((np.sqrt(((x-a)/u)**2+((y-b)/v)**2+((z-c)/w)**2)-1)*min(r),k)

    # Thenar, hypothenar and the metacarpal pads.
    pad((1.57,.79,2.53),(1.59,1.02,2.26),.45)
    pad((-1.77,.62,2.66),(1.25,.83,2.28),.38)

    def sweep(points,radii,blend):
        # Smoothly varying sections along each phalanx. Local voxel windows keep
        # the expensive field evaluations confined to the digit.
        nonlocal field
        pts=np.asarray(points,'f')
        tmp=np.full_like(field,10.)
        for a,b,ra,rb in zip(pts,pts[1:],radii,radii[1:]):
            ab=b-a
            ranges=[]
            for j,arr in enumerate((x,y,z)):
                lo,hi=np.searchsorted(arr.ravel(),[min(a[j],b[j])-2.45,max(a[j],b[j])+2.45])
                ranges.append(slice(lo,hi))
            idx=tuple(ranges)
            dx,dy,dz=[t.ravel()[sl] for t,sl in zip((x,y,z),ranges)]
            dx,dy,dz=dx[:,None,None]-a[0],dy[None,:,None]-a[1],dz[None,None,:]-a[2]
            t=np.clip((dx*ab[0]+dy*ab[1]+dz*ab[2])/(ab@ab),0,1)
            dist=np.sqrt((dx-t*ab[0])**2+(dy-t*ab[1])**2+(dz-t*ab[2])**2)-ra-t*(rb-ra)
            tmp[idx]=np.minimum(tmp[idx],dist)
        soften(gaussian_filter(tmp,.96,mode='nearest'),blend)

    # Character-specific relative little/ring/middle/index lengths and relaxation.
    ratios={
        'king_body':(1.0,1.0,1.0,1.02),
        'queen_body':(.98,1.02,1.00,1.04),
        'bishop_body':(1.06,1.03,.99,.97),
        'rook_body':(1.02,1.,.99,1.04),
        'knight_rider':(.97,1.02,1.,.99),
    }
    paths=[]
    for j,(u,base,l,r,fan) in enumerate([
        (-2.57,4.65,4.22,.685,-.58),(-.92,5.15,5.22,.76,-.31),
        (.85,5.48,5.78,.796,.07),(2.56,5.17,5.27,.753,.56)]):
        l*=ratios[n][j]
        pad((u*.92,-.69,base-.31),(r*.89,.64,1.02),.29)
        pad((u*.94,.62,base-.06),(r*.95,.62,.83),.34)
        pts=[[u*.88,.0,base-1.14],[u,.02,base]]
        bend=curl*(1.12-.082*j)
        for index,(portion,angle) in enumerate(((.46,.21),(.31,.92),(.23,1.48))):
            t=sum([.46,.31,.23][:index+1])
            a=bend*angle
            pts.append([u+fan*t,pts[-1][1]+l*portion*np.sin(a),pts[-1][2]+l*portion*np.cos(a)])
        if pose:
            pts=pose.digit(j,pts)
        path=np.array(pts)
        paths.append(path)
        profile=PchipInterpolator(range(5),path)
        ts=np.array([0,1,1.6,2,2.14,2.62,3,3.12,3.66,4])
        radii=r*np.array([1.14,1.05,.966,.984,.958,.882,.892,.874,.847,.77])
        sweep(profile(ts),radii,.32)
        # Shallow nail plate on the dorsal side of each fingertip.
        axis=path[-1]-path[-2]
        axis/=np.linalg.norm(axis)
        dorsal=np.cross([1.,0.,0.],axis)
        dorsal/=np.linalg.norm(dorsal)
        c=path[-1]-.34*axis+.705*r*dorsal
        block=[slice(*np.searchsorted(t.ravel(),[a-1.15,a+1.15])) for t,a in zip((x,y,z),c)]
        dx,dy,dz=[t.ravel()[sl]-a for t,sl,a in zip((x,y,z),block,c)]
        dx,dy,dz=dx[:,None,None],dy[None,:,None],dz[None,None,:]
        tip=field[tuple(block)]
        # Emboss continuously on the existing surface, with no floating distal edge.
        gate=np.clip((dy*dorsal[1]+dz*dorsal[2]+.43*r)/(.34*r),0,1)
        d=(abs(dx/(r*.64))**2.5+
           abs((dx*axis[0]+dy*axis[1]+dz*axis[2])/(r*.9))**2.5)**.4
        tip+=gate*(.049*np.exp(-((d-1)/.16)**2)-.043*np.exp(-(d/.87)**4))
    thumb=[[1.7,.15,1.41],[2.63,.57,2.18],[3.7*reach,1.17,3.31],
           [4.39*reach,1.78,4.67],[4.5*reach,2.21+.35*curl,6.32]]
    if pose:
        thumb=pose.thumb(thumb)
    path=np.asarray(thumb)
    paths.append(path)
    sweep(PchipInterpolator(range(5),path)(np.arange(0,4.1,.5)),
          [1.45,1.39,1.3,1.18,1.08,.98,.97,.90,.835],.46)
    if pose:
        field=pose.clearance(x,y,z,field)
    verts,faces,_,_=marching_cubes(field,0,spacing=(step,)*3,allow_degenerate=False)
    assert np.all(field[:,:,-1]>0) and np.all(field[[0,-1]]>0) and np.all(field[:,[0,-1]]>0)
    local=verts+np.array([-6.8,-4,-1.8])
    scales=np.array([scale,scale,length/12])
    def world(q):
        return (q*scales)@basis.T+origin
    return world(local),faces.astype(np.int32),world(np.array(paths)),basis,origin,scales

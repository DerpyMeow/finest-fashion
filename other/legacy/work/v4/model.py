import math, json, os, pathlib
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.spatial.transform import Rotation
from math import sin,cos,pi
base=pathlib.Path('assets/ronova')
parts={}
rig={'veil':[],'dress':[]}
def group(key):
    mesh=parts.setdefault(key,{'v':[],'q':[]})
    if key in rig: mesh.setdefault('w',[])
    return mesh
def unit(a):
    return a/np.maximum(1e-10,np.linalg.norm(a,axis=-1,keepdims=True))
def path(points):
    p=np.array(points,float)
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:3],axis=0),axis=1))]
    t/=t[-1]
    return CubicSpline(t,p[:,:3],bc_type='natural'),PchipInterpolator(t,p[:,3])
def chain(key,points,side,count):
    curve,_=path(points)
    vec=curve(np.linspace(0,1,count+1))*[side,1,1]
    start=len(rig[key])
    for i in range(count):
        num=start+i
        rig[key].append(dict(name=f'b{num:02d}',parent=num-1 if i else -1,
                             head=vec[i].round(4).tolist(),tail=vec[i+1].round(4).tolist()))
    def weight(t):
        u=np.clip(t*count-.42,0,count-1)
        a=int(u)
        k=round(u-a,5)
        if k<.0001:return [start+a,1]
        if k>.9999:return [start+a+1,1]
        return [start+a,round(1-k,5),start+a+1,k]
    return weight
def uv(material,x,y):
    if material==15:return [.998,.998]
    if material==16:material=15
    return [(material%4+.025+.95*x)/4,(material//4+.025+.95*y)/4]
def put(key,points,normals,coords,faces,weights=None):
    g=group(key);start=len(g['v'])//8
    v=np.column_stack((np.array(points).reshape(-1,3)/16,np.array(coords).reshape(-1,2),np.array(normals).reshape(-1,3)))
    g['v'].extend(v.round(6).flatten().tolist())
    g['q'].extend((np.array(faces,dtype=int)+start).flatten().tolist())
    if key in rig: g['w'].extend(weights)
# Each profile is a curved, two-sided tapered blade. The two surfaces meet along each edge.
gold,ivory,pearl,azure,plume,lining,hair,amber,navy,ice,bronze,straw,braid,opal,white,enamel=range(16)
def blade(key,points,material,side=1,*,back=None,n=12,thick=.34,roll=0,weight=None,
          depth=(0,1),tex=(0,1),rounding=0,axis=None):
    curve,radius=path(points)
    times=np.linspace(0,1,n+1)
    centers=curve(times)
    tangents=unit(curve(times,1))
    right=unit(np.cross([0,0,1],tangents))
    if axis is not None:
        right=unit(np.cross(np.cross(tangents,axis),tangents))
    ang=np.interp(times,[0,1],roll) if isinstance(roll,tuple) else times*0+roll
    right=Rotation.from_rotvec(tangents*np.radians(ang[:,None])).apply(right)
    d=unit(np.cross(tangents,right))
    radii=np.maximum(radius(times),.002)
    bevel=material in (gold,pearl,ivory,bronze,straw,azure,ice,lining) and max(radii)>.45
    for face in [-1,1]:
        m=material if face==-1 or back is None else back
        xs=np.array([-1,-.64,0,.64,1]) if rounding else np.array([-1,0,1])
        profile=1-abs(xs)**(1.65 if rounding else 1)
        if bevel:
            xs=np.array([-1,-.79,.23,.78,1])
            profile=np.array([0,.64,1,.54,0])
        surface=centers[:,None]+radii[:,None,None]*(xs[None,:,None]*right[:,None]+face*thick*profile[None,:,None]*d[:,None])
        normal=unit(np.cross(np.gradient(surface,axis=0),np.gradient(surface,axis=1)))*face
        coords=[];weights=[];faces=[]
        for i,t in enumerate(times):
            for j,x in enumerate(xs):
                coords.append(uv(m,(x+1)*.5,tex[0]+t*(tex[1]-tex[0])))
                if weight: weights.append(weight(depth[0]+t*(depth[1]-depth[0])))
                if i<n and j+1<len(xs):
                    a=i*len(xs)+j
                    ids=[a,a+len(xs),a+len(xs)+1,a+1]
                    faces.append(ids if side*face>0 else ids[::-1])
        put(key,surface*[side,1,1],normal*[side,1,1],coords,faces,weights)
def facet(key,center,size,material,side=1,star=0,tilt=0,weight=None):
    x,y,z=center;rx,ry,rz=size
    count=8 if star else 4
    corners=[];coords=[]
    for i in range(count):
        a=i*2*pi/count
        f=star if star and i%2 else 1
        dx,dy=sin(a)*rx*f,-cos(a)*ry*f
        corners.append([x+dx*cos(tilt)-dy*sin(tilt),y+dx*sin(tilt)+dy*cos(tilt),z])
        coords.append(uv(material,.5+.5*sin(a)*f,.5-.5*cos(a)*f))
    for face in [-1,1]:
        apex=[x,y,z+face*rz]
        ps=[];ns=[];uvs=[];qs=[]
        for i in range(count):
            p=np.array([apex,corners[i-1],corners[i]])
            normal=unit(np.cross(p[1]-p[0],p[2]-p[0]))*face
            ps.extend(p);ns.extend([normal]*3)
            uvs.extend([uv(material,.5,.5),coords[i-1],coords[i]])
            a=i*3
            qs.append([a,a+1,a+2,a+2] if face*side>0 else [a,a+2,a+1,a+1])
        put(key,np.array(ps)*[side,1,1],np.array(ns)*[side,1,1],uvs,qs,[weight]*len(ps))
def orb(key,center,radii,material,side):
    rings=6;seg=12
    p=[];norm=[];tex=[];faces=[]
    for i in range(rings+1):
        lat=pi*(i/rings-.5)
        for j in range(seg):
            a=j*2*pi/seg
            v=np.array([cos(lat)*cos(a),sin(lat),cos(lat)*sin(a)])
            p.append((v*radii+center)*[side,1,1])
            norm.append(unit(v/radii)*[side,1,1])
            tex.append(uv(material,.5+.42*v[0],.5+.42*v[1]))
            if i<rings:
                k=i*seg+j;l=i*seg+(j+1)%seg
                q=[k,k+seg,l+seg,l]
                if i==0:q=[k,k+seg,l+seg,l+seg]
                if i==rings-1:q=[k,k+seg,l,l]
                if side==-1:q=([q[0],q[2],q[1],q[1]] if q[2]==q[3] else q[::-1])
                faces.append(q)
    put(key,p,norm,tex,faces)
def upper_detail(s):
    def metal(points,m=ivory,**kw):
        blade('wing',points,m,s,**kw)
    def beam(points):
        blade('wing_glow',points,white,s,n=10)
    # Fluted trailing barbs, below the smooth cutting edge.
    for i in range(3):
        metal([(26+i,-2.55,10.91+i*.45,.006),(30.5+i*.4,-1.98+i*.44,10.37+i*.73,.37),
               (34-.52*i,-.6+i*.81,10.76+i*.75,.63),
               (38-1.68*i,.15+i*1.27,11.89+i*.74,.49),(41.14-2.46*i,.67+1.52*i,13+i*.79,.004)],
               pearl if i==0 else ivory,thick=.26,n=15)
    metal([(16.85,2.54,8.46,.01),(20.21,3.08,8.68,.11),(23.26,3.67,8.56,.32),
           (26.38,3.36,8.81,.22),(29.48,1.42,9.64,.001)],ivory,n=18)
    metal([(22.3,-1.57,8.57,.01),(25,-1.12,8.56,.29),(27.12,.12,8.77,.41),(24.73,1.27,8.82,.01)],
           pearl,n=14,thick=.25)
    metal([(10.17,4.73,7.13,.003),(12.15,2.06,7.37,.24),(13.9,1.16,7.19,.31),
           (15.8,.86,7.29,.27),(19.36,-.74,7.61,.004)],ivory,n=18)
    metal([(11.15,4.39,7.31,.01),(12.16,3.09,7.13,.13),(13.47,2.31,7.04,.19),
           (15.22,2.16,7.17,.01)],navy,n=11)
    metal([(13.37,3.47,7.65,.004),(15.04,3,7.1,.26),(17.18,2.2,6.95,.11),
           (20.38,-1.61,6.94,.004)],gold,n=14)
    metal([(28.88,-2.65,8.57,.003),(31.52,-2.42,8.57,.71),(33.52,-3.28,8.97,.46),
           (36.02,-3.39,10.13,.009)],bronze,n=14)
    metal([(28.45,-2.91,8.32,.01),(30.44,-2.63,8.1,.19),(31.53,-2.21,8.24,.16),
           (33.14,-3.25,8.68,.025)],pearl,n=11)
    metal([(32.55,-4.39,10.21,.01),(36.74,-4.98,11.11,.34),(40.5,-6.35,12.15,.41),
           (44.63,-9.79,13.32,.003)],ivory,n=14,thick=.46)
    metal([(28.91,-3.57,9.32,.01),(33.43,-4.7,10.59,.22),(39.2,-6.78,11.97,.11),
           (44.75,-10.11,13.54,.004)],pearl,n=16)
    beam([(19.2,-.78,6.84,.005),(21.48,-2.15,7.31,.075),(24.88,-3.22,7.97,.006)])
    beam([(33.42,-4.67,10.55,.004),(37.18,-5.57,11.2,.05),(41.04,-7.08,12.13,.005)])
    beam([(18.71,2.94,8.53,.004),(21.67,3.54,8.04,.081),(24.45,3.53,8.19,.002)])
    for x,y,z,r in [(31.72,-2.3,7.75,.37),(20.14,-1.39,6.69,.32),(36.59,-5.69,11.13,.24)]:
        facet('eye_core',(x,y,z),(r,r*1.8,.068),opal,s,star=.21,tilt=.29)
def symbol_detail(s):
    # Separate chased gold ridges inside the cyan ribbon.
    for x,y,z,r,theta in [(11.29,5.42,8.08,.51,-1.27),(23.30,4.05,8.07,.49,.95),
                           (15.12,11.31,8.13,.58,.57)]:
        facet('wing',(x,y,z),(r*.48,r,.17),gold,s,tilt=theta)
    for j in range(2):
        ang=np.linspace(.22+j*pi,2.78+j*pi,11)
        blade('wing',[(17.16+.82*cos(a),7.19+.85*sin(a),8.11,.015+.095*sin(i*pi/10)) for i,a in enumerate(ang)],ivory,s,n=14)
    facet('eye_core',(17.16,7.19,7.68),(.63,.82,.085),opal,s,star=.24)
def halo():
    for s in [-1,1]:
        def arc(points,m=ivory,n=10):
            blade('wing',points,m,s,n=n,thick=.49)
        arc([(0,-12.47,1.07,.003),(.54,-15.28,1.19,.33),(1.66,-15.93,1.59,.51),
             (3.81,-15.12,2.15,.39),(4.29,-13.83,2.71,.24),
             (3.16,-12.82,2.97,.24),(2.25,-11.24,3.06,.006)],ivory,18)
        arc([(2.68,-12.02,3.01,.01),(4.32,-13.31,2.15,.34),(5.69,-13.66,1.68,.36),
             (6.37,-14.38,1.22,.48),(7.85,-15.31,.82,.006)],pearl,14)
        arc([(4.17,-13.77,1.79,.002),(5.03,-14.72,1.53,.31),(5.41,-14.48,1.32,.22),
             (6.59,-14.91,.96,.009)],gold)
        arc([(.07,-13.13,.47,.01),(.34,-15.65,.76,.18),(1.32,-16.35,.93,.29),
             (2.61,-15.74,1.15,.006)],gold)
        arc([(0,-18.36,.92,.001),(.67,-17.26,1.06,.27),(1.04,-16.8,1.22,.17),
             (1.87,-16.71,1.73,.006)],ivory)
        arc([(.28,-19.48,1.09,.003),(.39,-18.4,1.02,.18),(.71,-17.71,.9,.07),
             (.62,-17,.9,.01)],gold)
        arc([(.9,-17.13,.98,.006),(1.1,-16.61,1.1,.14),(1.73,-16.19,1.31,.25),
             (2.3,-16.06,1.43,.002)],gold)
        facet('wing',(3.82,-14.04,1.86),(.34,.89,.31),bronze,s,tilt=-.58)
        facet('wing',(5.12,-13.39,1.42),(.29,.85,.18),ivory,s,tilt=.9)
        facet('eye_core',(1.28,-16.66,.86),(.19,.51,.13),opal,s,.41)
    facet('wing',(0,-18.9,1),(.47,2.68,.39),gold)
    facet('wing',(0,-16.92,1.06),(1.12,2.46,.51),ivory,star=.27)
    facet('wing',(0,-16.9,.49),(.37,.57,.24),navy)
    facet('eye_core',(0,-16.89,.22),(.24,.46,.1),opal,star=.45)
    facet('eye_core',(0,-12.38,1.02),(.12,.53,.15),opal)
def skirt_detail(s,gate,inner,fringe):
    def petal(points,m,wt,span,**kw):
        blade('dress',points,m,s,weight=wt,depth=span,**kw)
    # Light curved upper leaves hover just in front of the simulated skirt.
    petal([(2.7,10.27,-1.24,.01),(4.23,11.69,-1.86,.41),(5.39,12.97,-1.69,.66),
           (6.32,14.88,-.69,.58),(7.12,16.51,1.17,.36),(8.86,17.56,4.22,.005)],
           plume,gate,(.0,.38),tex=(.12,.92),n=18,thick=.58,roll=(-11,16))
    petal([(3.77,10.81,-1.72,.008),(5.36,11.86,-1.83,.19),(6.75,12.99,-1.81,.26),
           (7.72,14.39,-.97,.21),(8.89,15.83,.34,.144),(10.74,16.17,2.88,.005)],
           ivory,gate,(0,.48),n=19,thick=.63)
    petal([(4.54,11.72,-1.45,.01),(6.81,12.38,-1.94,.09),(8.47,13.83,-1.02,.116),
           (9.75,14.36,.44,.09),(11.78,14.05,3,.006)],gold,gate,(.05,.49),n=14)
    facet('dress',(7.52,13.88,-1.92),(.44,.85,.22),gold,s,.33,-.51,gate(.29))
    # Indigo, cornflower and pale blade-shaped layers, all attached to the same hip frame.
    petal([(2.67,8.31,2.11,.23),(5.29,9.95,3.62,1.24),(8.36,12.16,5.57,1.57),
           (10.19,14.43,7.82,1.29),(12.75,16.21,10.84,.002)],plume,gate,(0,.55),
          back=lining,n=19,tex=(.04,.84),roll=(16,-22),thick=.31)
    petal([(4.23,8.72,2.84,.008),(7.89,10.15,4.33,1.49),(11.91,12.69,6.12,1.69),
           (14.47,14.35,8.33,.97),(16.46,16.21,10.44,.007)],plume,gate,(.04,.665),
          back=lining,n=17,tex=(.09,.85),roll=(11,-18),thick=.37)
    petal([(4,8.76,2.95,.01),(7.44,10.37,4.4,.41),(9.45,10.73,5.34,.14),
           (13.22,12.83,6.21,.004)],ivory,gate,(.04,.51),n=16)
    petal([(10.63,12.99,5.86,.02),(12.26,13.38,5.44,.18),(13.69,14.12,6.32,.125),
           (16.34,16.19,10.38,.01)],gold,gate,(.37,.66),n=12)
    petal([(7.59,10.66,4.41,.02),(10.02,13.26,5.14,.14),(10.71,14.72,7.31,.24),
           (12.2,15.93,10.33,.009)],ivory,gate,(.16,.53))
    # Split the lower tips and give the reverse side its own looping frame.
    petal([(13.47,13.33,8.61,.01),(16.44,15.1,10.19,.95),(19.75,18.95,14.69,1.35),
           (20.72,22.07,17.16,.66),(21.35,25,22.97,.002)],plume,gate,(.45,1),
          back=lining,tex=(.34,1),roll=(-8,10),n=20,thick=.37)
    petal([(13.27,13.48,9.44,.004),(17.92,14.57,12.47,.28),(20.67,16.29,14.74,.23),
           (22.14,18.98,17.45,.07),(21.33,24.9,22.98,.003)],ivory,gate,(.45,1),n=20)
    petal([(13.3,13.2,13.12,.01),(18.24,15.57,16.34,.34),(21.28,16.83,17.86,.46),
           (22.67,20.12,20.72,.42),(21.35,25,23.18,.01)],ivory,gate,(.49,1),n=17)
    petal([(12.59,13.26,13.28,.01),(16.71,16.61,16.47,.4),(19.17,18.46,18.59,.22),
           (21.81,19.81,21.05,.39),(21.35,25,23.17,.01)],ivory,gate,(.48,1),n=17)
    petal([(12.31,12.46,9.92,.01),(17.89,11.85,12.62,.4),(21.91,13.69,14.52,.46),
           (25.82,18.6,17.48,.01)],ivory,fringe,(.38,.87),n=18)
    petal([(3.69,8.96,3.6,.01),(5.57,11.86,5.46,1.46),(5.79,14.69,7.53,1.13),
           (5.04,16.95,9.41,.89),(6.13,19.65,13.62,.004)],plume,inner,(.01,.71),
          back=lining,n=17,tex=(.05,.94),thick=.39)
    petal([(4,8.36,2.99,.003),(5.01,10.26,3.85,.3),(5.39,11.73,4.44,.2),
           (4.44,15.41,6.48,.01)],gold,inner,(.01,.42))
    for x,y,z,r,t in [(6.87,11.58,4.09,.48,.22),(10.45,14.06,5.78,.62,.41),
                      (14.92,14.1,6.87,.48,.54),(19.49,17.77,14.74,.42,.75)]:
        facet('dress',(x,y,z),(r,r*1.47,.23),gold,s,.34,-.28,gate(t))
    facet('dress',(20.51,18.12,19.89),(1.22,2.16,.38),ivory,s,.49,-.58,gate(.77))
    facet('dress',(20.51,18.12,20.27),(.69,1.41,.22),pearl,s,.55,-.58,gate(.77))
def hair_detail(s,main,inner,twist,ribbon):
    # Four loose flanking curls and their fine flyaways sit between the skirt and the braid.
    def curl(p,weight,span,m=hair,**kw):
        blade('veil',p,m,s,weight=weight,depth=span,**kw)
    curl([(2.96,-4.74,4.22,.37),(4.7,.04,6.05,1.01),(9.6,3.86,9.33,1.43),
          (16.44,7.44,16.97,1.14),(20.95,11.09,21.83,.72),(23.53,11.74,24.93,.007)],
         main,(.06,.95),n=22,thick=.47,roll=(11,-24))
    curl([(3.46,-3.96,4.51,.02),(4.97,.48,6.81,.22),(11.33,4.4,12.12,.19),
          (18.21,7.68,19,.14),(23.89,10.11,25.87,.002)],main,(.07,.97),n=19)
    curl([(1.41,-3.42,4.56,.51),(3.68,2.11,8.9,1.42),(8.02,7.6,16.26,1.52),
          (12.84,10.88,22.13,1.49),(17.19,15.71,27.66,1.31),
          (16.39,18.29,29.72,.67),(14.46,19.11,30.85,.003)],main,(.1,1),
         n=25,roll=(-14,27),rounding=1,thick=.45)
    curl([(3.54,1.26,9.34,.02),(8.89,6.94,17.84,.41),(13.81,11.02,23.69,.38),
          (15.76,14.67,28,.27),(14.56,18.3,30.81,.007)],main,(.25,1),n=24)
    curl([(1.32,-5.03,4.13,.48),(2.79,-.29,8.51,1.43),(6.61,6.03,15.75,1.54),
          (11.47,10.97,23.46,1.76),(13.39,15.57,28.48,1.07),(10.41,19.47,33.38,.002)],
         inner,(.08,1),n=25,thick=.46,roll=(-16,12))
    curl([(.74,-5.77,4.42,.4),(.2,.37,8.72,1.09),(1.41,5.64,14.35,1.3),
          (3.72,11.37,18.04,1.03),(3.95,16.07,22.52,.71),(1.79,19.76,26.81,.004)],
         inner,(.01,.92),n=22,tex=(0,.95),thick=.42,roll=(0,-21))
    curl([(1.33,2.27,10.77,.01),(3.15,5.32,13.54,.48),(3.77,11.83,19.46,.7),
          (2.44,15.63,22.84,.41),(.64,18.93,26.83,.01)],inner,(.29,.96),n=18,tex=(.32,1))
    # Hairline filaments peel off the flowing back early, leaving open gaps.
    curl([(3.81,-3.9,3.63,.004),(5.17,-.17,6.9,.17),(9.25,1.93,10.56,.16),
          (14.62,2.67,14.91,.11),(17.34,1.97,17.91,.003)],
          main,(.03,.68),hair,n=18,tex=(.1,.79))
    curl([(3.64,-4.16,3.89,.007),(5.1,-.7,6.88,.34),(9.02,2.41,10.68,.27),
          (12.87,3.71,13.47,.21),(15.38,3.36,15.68,.002)],
          main,(0,.63),hair,n=18,tex=(.02,.64))
    # Floating calligraphic wisps. These follow the long strands with a smaller bend radius.
    curl([(.03,-2.98,6.34,.004),(1.65,1.54,12.66,.22),(3.99,5.62,18.32,.22),
          (6.07,9.33,23.43,.27),(5.36,15.17,30.07,.29),(6.38,19.13,35.22,.19),
          (10.91,21.48,39.78,.004)],ribbon,(.1,1),braid,n=33)
    curl([(2.7,4.62,18.2,.005),(3.63,9.85,24.53,.22),(7.37,14.35,30.6,.21),
          (13.91,18.51,36.87,.23),(17.04,22.34,39.79,.005)],twist,(.39,1),amber,n=25)
    curl([(1.86,.13,7.31,.01),(5.01,6.54,13.93,.19),(9.29,11.36,21.93,.36),
          (10.89,16.08,26.76,.26),(8.42,19.2,33.54,.007)],inner,(.2,.98),hair,n=21)
def regalia(s):
    def b(p,m,**kw):blade('clasp',p,m,s,**kw)
    def h(p,m,**kw):blade('clip',p,m,s,**kw)
    h([(.34,-7.65,-4.97,.01),(1.23,-7.27,-5.06,.17),(2.16,-7.55,-5.02,.21),
       (3.39,-6.7,-4.93,.005)],ivory)
    h([(1.64,-7.43,-4.98,.01),(2.69,-7.69,-4.73,.21),(3.73,-8.09,-4.61,.14),
       (4.04,-9.16,-3.91,.005)],gold)
    h([(4.51,-5.79,-3.21,.01),(5.73,-5.43,-2.82,.081),(6.22,-5.69,-2.51,.07),
       (6.48,-6.31,-2.24,.008)],gold)
    facet('clip',(6.22,-5.69,-2.54),(.37,.58,.17),navy,s,.36,.29)
    facet('clip',(2.17,-7.48,-5.14),(.35,.66,.18),ivory,s,.45,.11)
ranges={}
def mark(key,part):
    table=ranges.setdefault(key,[])
    end=len(group(key)['v'])//8
    if (not table and end) or (table and table[-1][0]!=end):
        table.append([end,part])

def wings(s):
    def w(p,m,**kw):blade('wing',p,m,s,**kw)
    def shine(p,**kw):blade('wing_glow',p,white,s,**kw)
    # Outer ivory flight feathers, staggered in depth behind the two interlocking spars.
    for a in range(3):
        w([(26,-2.25,11.4+a*.73,.08),(30,-1.4+a*.66,11.8+a*.73,.96),
           (35-a*1.8,.12+a*1.14,12.5+a*.74,1.13),(39.6-2.6*a,.53+1.35*a,13.4+a*.84,.91),
           (43.2-2.75*a,-.25+a*1.88,14.4+a*.8,.005)],straw,n=18,thick=.27,roll=(-10,9))
    w([(17.4,-1.1,10,.05),(24,-2.6,10.7,.54),(31,-3.7,11.2,.92),(37,-5.1,11.9,1.18),
       (41.9,-7.1,12.8,.83),(45.1,-10.35,13.85,.01)],pearl,n=22,thick=.48,roll=(-13,-4))
    w([(27,-3.13,10.94,.01),(33.5,-3.48,11.1,.37),(38,-4.59,11.6,.27),(42.6,-7.6,12.45,.01)],ivory)
    w([(10,5.1,8,.01),(13.7,3.15,8.5,.41),(19.3,-1.27,9.1,.94),(25.5,-2.4,9.5,.94),
       (30.6,-1.07,9.95,1.01),(34.6,1.51,10.42,.88),(39,2.85,11.7,.01)],gold,n=24,thick=.5)
    w([(12.9,3.32,8.87,.03),(17.96,2.7,8.92,.18),(23,3.44,9.27,.65),(27.6,2.13,9.56,.91),
       (31.5,-.74,10.45,.75),(35.9,-2.18,11.3,.01)],gold,n=22,thick=.53)
    w([(17.4,1.18,9.3,.01),(19.86,-.67,9.55,.3),(24.72,-.85,9.34,.53),
       (27,.01,9.2,.26),(25.18,1.15,9.04,.01)],azure,n=14,thick=.36)
    w([(9.35,5.42,7.9,.005),(11.2,4.0,7.8,.56),(14,1.1,7.86,.56),
       (17.23,.06,8.18,.64),(21.9,-2.14,8.64,.94),(27.5,-3.42,9.4,.92),
       (32.38,-3.28,10.1,.52),(36.9,-4.51,11.2,.01)],bronze,n=27,thick=.57)
    w([(10.5,4.87,7.85,.01),(12.94,2.69,7.55,.32),(15.36,2.19,7.84,.39),
       (17.18,1.53,7.98,.01)],azure)
    w([(10.1,5.08,7.48,.01),(13.09,3.22,7.48,.42),(16.18,2.5,7.38,.68),
       (19.45,-.25,7.4,.91),(22.27,-2.1,7.85,.88),(27.07,-3.18,8.6,.65),
       (31,-2.7,9.24,.01)],pearl,n=22,thick=.5)
    w([(16.2,3.1,7.62,.01),(18.04,1.61,7.36,.21),(21,-1.57,7.32,.19),
       (24.3,-2.76,7.84,.01)],ivory,n=14)
    w([(28,-2.7,9,.01),(30.63,-2.69,9.23,.51),(32.8,-2.13,9.6,.39),(35.6,-2.77,10,.01)],ivory)
    shine([(28.8,-1.49,9.4,.01),(31,-.41,9.6,.139),(33.4,1.19,9.92,.008)])
    shine([(39.8,-6.65,12.1,.01),(42.42,-8.04,12.7,.1),(44.88,-10.18,13.57,.003)])
    shine([(24.7,2.59,8.69,.01),(26.2,2.11,8.81,.13),(28.48,.96,9.12,.005)])
    upper_detail(s)
    for k in ['wing','wing_glow','eye_core']:mark(k,1)
    # Three interwoven arcs surrounding a separately lit solar bead.
    motif=[(9.7,5.63),(12.68,5.6),(15.32,6.48),(16.75,8.8),(16.34,10.32),(13.78,12.98),
           (13.98,10.28),(14.58,7.75),(16.87,5.74),(19.88,5.19),(22.19,4.12),
           (20.41,6.4),(18.05,8.37),(15.63,8.97),(13.12,7.56),(9.7,5.63)]
    for i in range(3):
        pts=motif[i*5:i*5+6]
        z=[8.33,8.12,7.95,8.6,8.69,8.33]
        r=[.005,.44,.35,.32,.425,.005]
        w([(17.16+(x-15.79)*.96,7.19+(y-7.84)*.80,zz,rr*.95) for (x,y),zz,rr in zip(pts,z,r)],ice,n=16,thick=.46)
    orb('eye_core',[17.16,7.19,8.21],[.48,.48,.44],opal,s)
    symbol_detail(s)
    for k in ['wing','eye_core']:mark(k,2)
    # Fine floating radial ornaments at the hips.
    w([(7.76,3.68,1.2,.01),(7.32,6.37,1,.17),(7.41,8.07,1,.13),(8.1,10.15,.9,.01)],gold)
    w([(7.76,3.68,1.2,.01),(8.06,5.81,1.1,.11),(8.1,7.62,1.1,.21),(8.1,10.15,.9,.01)],gold)
    facet('eye_core',(7.7,6.88,.86),(.36,1.76,.18),opal,s,star=.39)
    for k in ['wing','eye_core']:mark(k,3)

def panels(s):
    # Wide flared overskirt, two distinct back surfaces and an enamel side blade.
    main=[(2.5,7.85,2.61,.22),(5.98,9.5,5.3,1.94),(11.5,12.25,9.33,2.16),
          (16.83,14.85,13.67,3.28),(20.36,19.12,18.03,2.82),(21.35,25.06,23,.004)]
    gate=chain('dress',main,s,6)
    def panel(p,m,**kw):
        blade('dress',p,m,s,weight=kw.pop('weight',gate),**kw)
    panel(main,plume,back=lining,n=24,roll=(8,-19),thick=.31,rounding=True)
    for i in range(3):
        panel([(2.64,8.3,2.48,.08),(4.3+i*1.3,9.68,3.31+i*1.02,1.45),
               (5.43+3*i,12.35,5.44+1.84*i,1.48+i*.42),(5.17+i*3.57,14.48+i*.55,8.4+i*2.59,.015)],
              plume,back=lining,n=12,thick=.28,roll=(24,-12),depth=(0,.35+i*.154),tex=(.04,.66+.06*i))
    panel([(3.48,9.66,3.48,.01),(6.38,12.08,4.68,.39),(9.81,12.79,7.32,.21),
           (12.14,13.46,8.14,.016)],ivory,depth=(.03,.44))
    # A deep, pointed underlayer behind the inner skirt.
    inside=[(2.85,8.5,3.24,.28),(5.24,10.77,6.7,1.74),(8.04,14.83,12.67,2.13),
            (10.41,18.2,17.8,1.84),(11.26,22.45,24.52,.01)]
    inner=chain('dress',inside,s,5)
    panel(inside,azure,back=lining,n=18,thick=.39,roll=(31,12),weight=inner,rounding=1)
    panel([(4.2,9.66,5.67,.01),(5.29,12.31,9.2,.42),(7.2,15.83,12.37,.58),
           (9.41,19.53,18.6,.37),(11.25,22.44,24.48,.02)],ivory,weight=inner,depth=(.11,1),n=16)
    # Gilded outer filigree extends off the tips of each blue petal.
    outer=[(3.71,7.78,3.27,.01),(8.16,10.51,6.53,1.05),(14.71,12.69,10.22,.94),
           (20.99,14.68,13.83,1.29),(25,17.88,16.48,.98),(28.66,23.06,19.92,.01)]
    fringe=chain('dress',outer,s,5)
    panel(outer,plume,back=lining,weight=fringe,n=21,thick=.41,roll=(10,-17))
    panel([(13.9,11.77,9.61,.01),(17.12,12.38,10.7,.36),(20.44,13.33,13.26,.54),
           (23.35,16.47,15.6,.71),(25.84,18.87,17.52,.24),(28.63,23.06,19.94,.006)],
          bronze,weight=fringe,depth=(.39,1),n=16)
    panel([(16.11,11.99,10.85,.01),(19.44,14.57,12.06,.33),
           (21.94,14.31,12.9,.38),(24.71,16.81,15.97,.005)],ivory,weight=fringe,depth=(.45,.82))
    panel([(13.13,10.97,9.88,.01),(15.05,12.2,9.35,.49),(16.51,12.48,10.03,.41),
           (18.69,13.58,11.87,.01)],gold,depth=(.43,.67))
    facet('dress',(13.84,13.78,9.37),(.98,1.69,.33),gold,s,.39,-.36,gate(.54))
    facet('dress',(10.56,12.56,7.38),(.63,.92,.26),ivory,s,.4,-.32,gate(.4))
    panel([(3,8.7,2.69,.02),(4.5,10.35,3.9,.58),(4.16,13.42,6.35,.58),(5.91,17.91,10.43,.01)],
          straw,weight=inner,depth=(0,.62))
    skirt_detail(s,gate,inner,fringe)

def locks(s):
    # The outer fan of hair has multiple growing locks, with their own depth and highlights.
    fan=[(1.25,-6.81,3.89,1.63),(2.71,-2.5,5.42,2.09),(5.36,2.18,8.43,2.13),
         (9.07,6.73,12.66,2.37),(13.82,11.84,18.51,2.21),(17.45,15.48,23.48,1.55),
         (19.68,18.89,26.46,.006)]
    main=chain('veil',fan,s,6)
    def lock(p,m=hair,**kw):
        blade('veil',p,m,s,weight=kw.pop('weight',main),**kw)
    lock(fan,n=24,rounding=True,thick=.44,roll=(6,-6))
    lock([(1.62,-7.08,4,.45),(3.37,-2.82,5,1.11),(6.52,2.17,7.72,1.58),
          (11.23,6.44,12.09,1.48),(15.91,11.57,17.85,1.34),
          (19.04,15.23,23.19,.76),(21.6,17.53,25.18,.008)],n=21,thick=.33,roll=(21,-6))
    lock([(1.64,-5.44,4.63,.03),(2.81,-1.81,6.62,.65),(6.1,3.75,10.87,1.26),
          (11.64,9.24,17.63,1.29),(16.31,14.61,23.42,1.24),
          (17.1,18.62,27.95,.007)],n=24,thick=.4)
    lock([(2.44,-3.63,5.06,.02),(5.52,.8,6.4,.27),(13.72,7.66,14.03,.23),
          (19.4,13.09,20.18,.01)],ivory,n=19,depth=(.07,.85))
    lock([(3.89,-1.55,5.39,.02),(6.86,2.66,9.99,.13),(11.97,8.81,17.59,.18),
          (17.94,14.31,23.7,.22),(19.71,18.79,26.72,.01)],straw,n=17,depth=(.14,1))
    # Inner curled side locks
    curl=[(.51,-6.18,4.15,1.16),(1.58,-1.14,6.37,1.84),(3.58,4.37,10.79,1.56),
          (6.27,9.12,15.68,1.98),(8.22,13.81,22.92,2.34),(9.02,17.36,27,1.71),
          (7.78,20.64,30.53,.01)]
    inner=chain('veil',curl,s,6)
    lock(curl,weight=inner,n=25,thick=.44,rounding=True,roll=(-16,22))
    lock([(.72,-6.37,4.62,.38),(1,-1.54,7.62,1.44),(2.91,4.66,11.81,1.37),
          (6.7,10.9,18.86,1.12),(7.44,15.61,24.48,.86),(5.06,20.29,30.92,.01)],
          weight=inner,n=21,thick=.31,roll=(7,-28))
    lock([(2.69,-2,6.39,.04),(4.71,3.9,10.7,.85),(7.62,8.75,15.93,1.41),
          (10.8,14.77,21.23,1.53),(10.88,18.04,24.41,.97),(12.3,20.57,27.27,.01)],
          weight=inner,n=19,depth=(.14,.94))
    # Long, crossing luminous tails. Keep one above the other along the braid.
    tail=[(.04,-5.71,4.58,.012),(.25,-2.61,6.64,.24),(.4,.24,8.59,.77),(2.42,5.19,14.58,.61),
          (7.92,10.5,22.54,.91),(6.39,14.74,28.68,.82),
          (5.9,19.45,34.56,.87),(7.68,22.91,39.83,.005)]
    ribbon=chain('veil',tail,s,7)
    lock(tail,braid,n=33,weight=ribbon,thick=.51,roll=(0,21))
    loop=[(.045,-5.05,6.14,.006),(.14,-4.56,6.53,.108),(.69,-3.44,7.31,.28),
          (1.82,-1.93,8.29,.439),(2.12,-.3,10.45,.56),(.88,4.92,15.57,.63),
          (2.13,9.94,23.86,.87),(5.59,13.78,30.43,1.04),(11.56,17.51,35.22,.89),
          (15.46,20.48,38.74,.56),(16.41,22.9,40.39,.006)]
    twist=chain('veil',loop,s,7)
    lock(loop,braid,n=36,weight=twist,thick=.59,roll=(7,-32))
    lock([(0,-4.95,6.39,.006),(.079,-3.59,7.29,.115),(.06,-1.13,9.32,.133),(.65,2.31,12.61,.18),(3.41,8.74,20.79,.21),
          (7.21,13.9,29.57,.25),(12.72,18.01,35.62,.14),(17.1,22.04,40.81,.004)],
          amber,n=30,weight=twist,depth=(.08,1))
    lock([(2.63,5.06,14.34,.01),(4.22,9.19,20.47,.28),(3.43,15.16,28.23,.2),
          (4.44,19.77,34.71,.17),(6.1,22.11,38.09,.01)],amber,n=21,weight=ribbon,depth=(.32,.96))
    hair_detail(s,main,inner,twist,ribbon)
    blendLocks(s,main,inner,twist,ribbon)

def diadem(s):
    def h(p,m,**kwargs):blade('clip',p,m,s,**kwargs)
    h([(.91,-2.57,-4.10,.016),(1.92,-2.38,-4.11,.119),(2.77,-2.45,-4.11,.19),(3.39,-2.81,-4.13,.01)],navy,thick=.17,n=7)
    h([(1.07,-3.99,-4.04,.01),(1.94,-4.12,-4.04,.079),(2.64,-4.01,-4.03,.01)],ivory,n=6)
    # Arched crown rail, spears and night-blue four-pointed stars.
    h([(.02,-7.85,-4.7,.13),(1.46,-7.26,-4.79,.39),(3.45,-6.54,-4.46,.24),
       (5.24,-6.63,-2.91,.29),(5.41,-7.16,-.43,.4),(5.27,-7.61,1.62,.25),(4.46,-7.41,4,.03)],ivory,n=19,thick=.68)
    h([(.26,-7.43,-4.64,.02),(.87,-8.87,-4.43,.23),(.86,-9.78,-3.57,.12),(.46,-10.3,-2.99,.01)],gold)
    h([(1.29,-7.1,-4.78,.05),(2.07,-7.97,-4.48,.51),(2.64,-9.04,-4.13,.37),
       (3.38,-9.98,-3.88,.005)],pearl,thick=.58)
    h([(2.54,-6.88,-4.49,.06),(3.78,-7.72,-4.31,.54),(4.49,-8.94,-3.49,.51),
       (5.64,-9.95,-2.81,.004)],ivory,thick=.69)
    h([(5.09,-6.02,-2.3,.02),(5.56,-7.15,-1.5,.36),(5.82,-8.98,.36,.01)],bronze,thick=.85)
    facet('clip',(3.48,-6.57,-4.96),(1.02,1.38,.46),navy,s,.38,.08)
    facet('clip',(5.27,-6.02,-3.38),(.69,1.03,.44),navy,s,.33,.14)
    facet('clip',(3.43,-6.58,-5.45),(.15,.29,.08),azure,s)
    h([(0,-8.7,-4.76,.02),(.84,-7.36,-4.95,.24),(.59,-6.68,-5.17,.21),(0,-5.24,-5.02,.008)],gold,n=8)
def surface(name,pts,coords,sign,weights=None):
    rows,cols=pts.shape[:2]
    norms=unit(np.cross(np.gradient(pts,axis=0),np.gradient(pts,axis=1)))*sign
    if name=='clip' and cols in (65,28):
        # Rounded normal field across the shared edge of the top and temples.
        x,y,z=pts.transpose(2,0,1)
        seam=unit(np.stack((np.sign(x)*.86,-.68*np.ones_like(x),.21*z),axis=-1))
        if cols==65:
            mask=np.clip((abs(x)-4.16)/.54,0,1)*np.clip((-y-6.5)/1.0,0,1)
        else:
            mask=np.clip(1.-np.arange(rows)[:,None]/4.,0,1)*np.clip((-y-6.5)/1.0,0,1)
        norms=unit(norms*(1-mask[...,None])+seam*mask[...,None])
    if name=='clip' and cols==65 or name=='veil' and cols==33:
        # Root and drape use one lighting profile across the pinned rows.
        x,y,z=pts.transpose(2,0,1)
        u=x/4.56
        if name=='veil':
            # Undo the pre-shift used by the veil at the stiff root.
            u=u*(1-.054*np.clip((-1.3-y)/3.3,0,1))
        soft=unit(np.stack((.216*u+1.29*u**9+.125*np.sin(7*pi*u),-.259-.038*np.cos(7*pi*u),np.ones_like(x)),axis=-1))
        strength=np.clip((2.03-abs(y+4.96))/1.25,0,1)*np.clip(z-2,0,1)
        strength=strength**2*(3-2*strength)
        norms=unit(norms*(1-strength[...,None])+soft*strength[...,None])
    faces=[]
    for i in range(rows-1):
        for j in range(cols-1):
            a=i*cols+j
            face=[a,a+cols,a+cols+1,a+1]
            faces.append(face if sign>0 else face[::-1])
    put(name,pts,norms,coords,faces,weights)
def scalp():
    # Sweep a continuous crown from the forehead over the top to the gathered nape.
    # The outer edges curl around the two rear corners of the player head.
    section=np.array([
      [-6.1,-4.05,4.26,.10],[-7.24,-4.5,4.46,.18],[-8.02,-4.31,4.56,.17],
      [-8.55,-3.86,4.56,.42],[-8.96,-2.29,4.6,.79],[-9.11,-.38,4.62,.95],
      [-9.01,1.65,4.64,.86],[-8.7,3.28,4.68,.65],[-8.35,4.04,4.69,.37],
      [-7.92,4.45,4.68,.23],[-7.25,4.8,4.6,.09],[-6.33,5.03,4.56,.01],
      [-5.28,5.24,4.56,0],[-4.72,5.39,4.62,0],[-3.86,5.7,4.85,0],
      [-2.9,6.21,5.19,0],[-1.87,6.87,5.62,0],[-.22,7.19,6.37,0],[1.1,7.23,7.03,0]])
    rows=np.linspace(0,len(section)-1,43)
    across=np.linspace(-1,1,65)
    surf=[]; tex=[]
    for v,(y,z,w,r) in zip(rows,CubicSpline(np.arange(len(section)),section)(rows)):
        row=[]
        for u in across:
            k=abs(u)
            strand=cos(7*pi*u+.25*sin(v*.9)*u)
            f=min(1,max(0,(v-9)/4))
            # The central part converges at the barrette then fans out below it.
            x=u*w-.27*sin(u*pi*1.3)*np.exp(-((v-12.6)/2.7)**2)
            yp=y+r*(.58*k**2+.53*k**7)
            x+=u**7*.064*max(0,1-((v-5.5)/5)**4)
            yp+=min(1,max(0,(v-15)/3))**2*(.44*strand+.21*cos(3*pi*u)-.22)
            yp-=1.17*min(1,max(0,(v-15)/3))*k**4
            yp+=max(0,1-v/2.5)*(.86*cos(3*u)-.34)
            zp=z-(.72*k**9+.49*k**2)*f
            zp+=.048*strand*f+.067*sin(5*pi*u+1.2)*f
            zp-=max(0,(v-16)/2)**2*(1.09+.54*k)
            yp-=.063*strand*min(1,max(0,(v-1)/2))*min(1,max(0,(11-v)/3))
            zp-=.56*min(1,max(0,(v-12.56)/1.31))
            x*=1-.16*k**5*np.clip((v-14.76)/2.9,0,1)**1.5
            row.append([x,yp,zp])
            tex.append(uv(16,(u+1)/2,v/18))
        surf.append(row)
    surface('clip',np.array(surf),tex,-1)
    # Fit each lifted strip to the crown's exact underlying curve. Roll its ends
    # flush with that curve at the roots and just before it reaches the clasp.
    from scipy.interpolate import RectBivariateSpline
    surf0=np.asarray(surf)
    field=[RectBivariateSpline(rows,across,surf0[:,:,i]) for i in range(3)]
    for si in [-1,1]:
        for j in range(3):
            pts=[];tex=[]
            for t in np.linspace(0,1,27):
                v=1.65+t*(9.66-.39*j)
                q=.14+j*.282+.057*sin((t-.2)*5+.47*j)
                breadth=.003+.134*sin(t*pi)**.83
                us=np.linspace(q-breadth,q+breadth,9)*si
                raw=np.stack([fn.ev(np.full_like(us,v),us) for fn in field],axis=1)
                dv=np.stack([fn.ev(np.full_like(us,v),us,dx=1) for fn in field],axis=1)
                du=np.stack([fn.ev(np.full_like(us,v),us,dy=1) for fn in field],axis=1)
                n=unit(np.cross(du,dv))
                z=np.linspace(-1,1,9)
                h=(.014+.223*sin(t*pi)**2)*(1-abs(z)**1.65)
                pts.append(raw+n*h[:,None])
                for u in us:tex.append(uv(16,.5+.5*u,v/18))
            surface('clip',np.array(pts),tex,-si)
    # Fold a smooth temple layer from the same rail to cover the side faces.
    for side in [-1,1]:
        outer=np.array(surf)[4:32,0 if side<0 else -1]
        pts=[]; tex=[]
        for t in np.linspace(0,1,14):
            row=[]
            for j,(x,y,z) in enumerate(outer):
                u=j/(len(outer)-1)
                x+=side*(.062*sin(t*pi)+t*t*(.01+.44*u)-.26*t**1.18*(1-u))
                y=y*(1-t)+(.12-.57*sin(u*3.14)+u*.46+.32*cos(6.3*u*4))*t
                z=z+t*t*(.24+1.44*u)+sin(t*pi)*.14
                row.append([x,y,z])
                tex.append(uv(16,.12+.75*u,.36+.54*t))
            pts.append(row)
        surface('clip',np.array(pts),tex,side)
        # Reflected light follows the curve around the shoulder of the cap.
        blade('clip',[(4.53,-7.04,3.98,.003),(5.18,-7.31,2.88,.072),
                (5.48,-6.49,.33,.114),(5.48,-6.72,-1.91,.139),
                (5.42,-7.25,-2.59,.006)],ivory,side,axis=[0,1,0],n=17,thick=.56)
        blade('clip',[(5.19,-7.46,1.91,.015),(5.42,-7.2,.44,.25),
                (5.46,-6.74,-1.37,.31),(5.38,-6.42,-3.41,.008)],
                gold,side,axis=[0,1,0],n=14,thick=.48)
        facet('clip',(5.5,-6.8,.36),(.19,.45,.34),navy,side,.4)
    # Jewel sits directly on the gathered centre.
    facet('clip',(0,-4.91,5.83),(.44,.93,.17),ivory,star=.41)
    facet('clip',(0,-4.92,6.025),(.19,.38,.082),ice)
def nape(s):
    def h(p,mat,**kw):blade('clip',p,mat,s,**kw)
    h([(.04,-4.84,5.83,.012),(1.15,-5.48,5.74,.145),(2.21,-5.5,5.58,.17),
       (3.18,-5.2,5.19,.155),(4.01,-4.63,4.85,.005)],ivory,n=15)
    h([(.07,-4.77,5.85,.007),(1.27,-5.13,5.86,.14),(2.24,-5.39,5.68,.16),
       (3.24,-5.82,5.22,.13),(3.67,-6.34,4.86,.005)],gold,n=13)
    h([(.21,-4.98,5.83,.005),(1.32,-5.9,5.7,.058),(2.44,-5.73,5.44,.09),(3.69,-5.18,5.02,.004)],pearl,n=12)
    facet('clip',(1.95,-5.38,5.89),(.35,.57,.16),navy,s,.36,.07)
    facet('clip',(1.93,-5.41,6.059),(.092,.162,.025),azure,s)
def blendLocks(s,main,inner,twist,ribbon):
    # Crescent contours comb across the base locks. Each has a pointed, concealed start.
    for j in range(5):
        u=j/4
        pts=[(.21+3.45*u,-6.6-.78*u,3.56-.43*u,.006),
             (.39+3.5*u,-4.37,4.84-.59*u,.44),
             (.42+4.62*u,-2.63,6.39-.91*u,.77),
             (.74+5.75*u,-.38,8.82-1.68*u,.91+.31*u),
             (1.04+7.78*u,2.73,12.73-2.23*u,1.04+.21*sin(5*u)),
             (1.57+11.69*u,6.57,16.51-2.37*u,.76),
             (2.01+14.53*u,9.6+1.03*cos(6*u),19.84-1.9*u,.006)]
        blade('veil',pts,hair,s,weight=inner if j<2 else main,n=26,rounding=1,thick=.33,
              depth=(0,.6+.08*u),tex=(.02,.56+.08*u))
    # A gathered layer follows the simulated veil from the jewel into the curls.
    # Match the crown UVs at the upper lip. Taper the hem between alternating ridges.
    rails=np.array([
        [-5.55,5.06,4.40,1.06],[-5.01,5.43,4.53,1.05],[-4.63,5.73,4.63,.99],
        [-3.91,6.33,4.93,1.06],[-3.06,7.05,5.33,1.03],[-2.03,7.89,5.93,1.1],
        [ -1.06,8.88,6.64,1.52],[ .07,10.47,7.52,2.05],[1.89,12.78,8.97,2.42],
        [3.9,15.31,10.38,2.6],[6.16,18.96,12.57,2.92],[9.63,21.53,15.13,3.57]])
    fn=CubicSpline(np.arange(len(rails)),rails)
    rows=np.linspace(0,11,26)
    points=[];tex=[];wts=[]
    for r in rows:
        row=[]
        for u in np.linspace(0,1,33):
            phase=pi*(7*u+.145*sin(.91*r)*sin(5.44*u))
            lobe=cos(phase)
            extend=max(0,(r-6)/5)**1.56
            yp,zp,width,fall=fn(r)
            low=np.clip((r-1.45)/4.3,0,1)
            x=u*width-.29*sin(u*pi*1.3)*np.exp(-((r-1.33)/2.7)**2)
            x+=.27*sin(u*3.6)*low+.084*sin(phase)*low
            z=zp-fall*(.48*u**2+.52*u**8)+(.035+.136*low)*lobe
            z+=.053*sin(5*pi*u+1.2)
            z-=extend*(4.15-2.15*lobe+1.59*sin(14*u))
            z-=np.clip((r-4)/3,0,1)*np.clip((u-.84)/.16,0,1)**2*.42
            # Keep the edge inside the long locks at the transition.
            x-=4.56*u**2.7*np.clip((r-4.6)/6.4,0,1)**1.63
            z+=3.21*u**4*extend
            y=yp+extend*(1.19*lobe+.55*cos(3*pi*u))
            # Continue the same profiles and texture phase at the crown seam.
            if r<4:
                rowv=11.74+r*.535
                strand=cos(7*pi*u+.25*sin(rowv*.9)*u)
                crownZ=5.24+.242*(rowv-12)+.087*(rowv-12)**2
                crownX=u*(4.56+.066*(rowv-12)**2)-.27*sin(u*pi*1.3)*np.exp(-((rowv-12.6)/2.7)**2)
                crownZ+=.048*strand+.067*sin(5*pi*s*u+1.2)-.72*u**9-.49*u**2
                f=1-np.clip((r-1.26)/2.74,0,1)
                f=f*f*(3-2*f)
                x=f*crownX+(1-f)*x
                z=f*(crownZ-.055+.053*r)+(1-f)*z
                y=f*(-5.28+.78*(rowv-12))+(1-f)*y
            if y<-1.3:
                t=np.clip((-1.3-y)/3.3,0,1)
                z+=.72*t
                x/=1-.054*t
            row.append([s*x,y,z])
            tex.append(uv(16,(1+s*u)*.5,.6522+.328*r/11))
            wts.append((inner if u<.44 else main)(.65*(r/11)**1.27))
        points.append(row)
    surface('veil',np.array(points),tex,-s,wts)
    # The central golden fork rejoins the longer ribbon pair.
    blade('veil',[(.01,-5.11,6.21,.004),(.132,-3.63,7.37,.138),(.08,-.74,10.28,.271),
            (.93,2.43,13.58,.34),(1.73,5.32,16.7,.15),(.89,9.86,23.84,.006)],
          braid,s,weight=twist,depth=(0,.56),n=25,thick=.25)


def armKey(s):
    return 'sleeveL' if s==1 else 'sleeveR'
def legKey(s):
    return 'bootL' if s==1 else 'bootR'
def enamelwork(s):
    key=armKey(s)
    def a(p,m=pearl,**kw): blade(key,p,m,s,**kw)
    # Concave saddle over each shoulder. Foils fan away into air on the outside.
    a([(3.91,1.61,-2.31,.01),(4.9,1.16,-2.72,.58),(6.18,1.1,-2.93,.78),
       (7.45,1.72,-2.31,.65),(8.52,2.54,-1.12,.27),(9.51,2.9,-.19,.006)],
       bronze if s>0 else pearl,n=18,thick=.84,roll=(8,36))
    a([(4.04,1.8,-2.28,.02),(5.21,2.25,-2.72,.4),(6.29,2.8,-2.76,.41),
       (7.57,3.04,-2.04,.27),(8.59,3.87,-.13,.006)],pearl,n=13,thick=.73,roll=(0,18))
    a([(4.31,1.73,-2.79,.004),(5.62,1.81,-3.36,.15),(6.66,1.6,-3.42,.17),
       (7.82,1.96,-2.82,.13),(8.97,2.73,-1.23,.004)],gold,n=14)
    a([(5.67,1.77,-3.11,.004),(6.5,2.78,-3.09,.27),(7.28,3.76,-2.35,.35),
       (7.96,5.21,-.62,.005)],azure,n=13,thick=.55)
    # Curved officer's crest on the left shoulder only, as in the reference.
    if s>0:
        a([(5.01,2.36,-3.07,.02),(6.41,1.52,-3.13,.86),(7.09,.23,-2.69,.73),
           (6.97,-1.52,-2.13,.52),(7.88,-3.27,-.47,.008)],bronze,n=17,thick=.87,roll=(0,21))
        a([(5.54,2.48,-3.52,.006),(6.77,.99,-3.91,.23),(7.06,-.13,-3.35,.185),
           (6.83,-1.62,-2.41,.09),(7.86,-3.27,-.52,.008)],ivory,n=14)
        a([(5.52,.7,-3.19,.01),(6.77,1.44,-3.78,.34),(7.53,1.56,-3.27,.42),
           (8.34,1.66,-2.6,.005)],ivory,thick=.56)
    else:
        a([(4.53,1.27,-2.7,.012),(5.79,.71,-3.17,.34),(7.06,.31,-2.49,.31),
           (7.92,-.61,-1.51,.004)],ivory,n=13,roll=(-11,18),thick=.69)
    facet(key,(5.99,1.86,-3.72),(.53,.81,.27),ivory,s,.49,.23)
    facet(key,(5.99,1.86,-4.02),(.23,.424,.14),azure,s,0,.23)
    # Raised outer bracer and hollow leaf-shaped gold cuff with a deep-set crystal.
    a([(6.58,3.61,-2.08,.01),(6.92,5.1,-2.14,.36),(7.21,6.74,-1.68,.47),
       (7.33,8.54,-1.38,.49),(6.92,10.37,-.51,.004)],pearl,n=16,thick=.81,roll=(0,40))
    a([(7.78,5.23,-.42,.007),(7.11,7.04,-2.11,.37),(6.7,8.74,-2.45,.44),
       (5.92,9.83,-2.78,.27),(5.51,11.26,-2.37,.004)],ivory,n=16,thick=.84)
    a([(4.19,6.03,-1.82,.004),(4.53,7.91,-2.2,.27),(4.72,9.34,-2.42,.29),
       (5.2,10.01,-2.81,.21),(5.51,11.26,-2.37,.004)],pearl,n=15,thick=.78)
    a([(7.35,7.22,-1.35,.004),(7.39,9.1,-1.5,.35),(7.18,10.47,-1.26,.29),
       (7.42,11.82,-.82,.004)],azure,n=12,thick=.54)
    for t in [-1,1]:
        a([(5.53,6.12,-2.24,.005),(5.53+.37*t,7.8,-2.71,.136),
           (5.53+.65*t,8.78,-2.89,.163),(5.53+.21*t,9.6,-2.96,.11),
           (5.53,10.86,-2.81,.006)],gold,n=16)
    facet(key,(5.53,8.7,-2.71),(.54,1.23,.42),navy,s)
    facet(key,(5.53,8.7,-3.08),(.34,.83,.22),ice,s)
    facet(key,(5.53,8.65,-3.32),(.14,.29,.081),pearl,s,.39)
    # Split greave, knee plates, fins at the ankle and a small projecting toe.
    key=legKey(s)
    def l(p,m=pearl,**kw): blade(key,p,m,s,**kw)
    l([(4.54,12.14,-1.27,.008),(3.31,14.33,-2.31,.44),(1.78,15.74,-2.42,.61),
       (1.08,17.33,-2.51,.32),(.89,18.76,-2.52,.007)],pearl,n=18,thick=.58)
    l([(4.09,12.98,-.44,.006),(3.99,14.73,-1.81,.36),(3.73,16.07,-2.17,.43),
       (2.81,17.34,-2.26,.34),(2.14,19.32,-2.18,.005)],pearl,n=15,thick=.74)
    l([(4.22,13.24,-1.66,.004),(3.34,15.22,-2.63,.102),(1.92,16.16,-2.96,.114),
       (.89,18.68,-2.61,.003)],ivory,n=14)
    l([(.82,16.67,-2.52,.006),(1.12,17.71,-2.71,.22),(1.77,18.53,-2.43,.26),
       (2.29,20.67,-2.21,.004)],azure,n=14,thick=.61)
    facet(key,(1.07,17.96,-2.89),(.41,.84,.21),ivory,s,.52,.14)
    facet(key,(1.07,17.99,-3.09),(.15,.4,.12),ice,s,0,.14)
    l([(4.89,18.68,.31,.006),(4.18,20.34,-1.24,.34),(3.8,21.71,-1.92,.52),
       (3.36,22.79,-2.31,.27),(2.16,23.65,-2.36,.006)],ivory,n=16,thick=.63,roll=(30,0))
    l([(4.7,20.43,1.88,.007),(4.22,21.37,.49,.33),(4.06,22.68,-.66,.287),
       (3.5,23.43,-1.65,.004)],pearl,n=12,thick=.84,roll=(25,0))
    l([(2.13,20.22,-2.15,.005),(2.4,21.78,-2.29,.29),(2.83,22.79,-2.56,.45),
       (2.32,23.61,-2.65,.005)],pearl,n=12,thick=.55)
    l([(.52,23.5,-2,.002),(1.4,23.31,-2.47,.26),(2.09,23.33,-2.83,.4),
       (3.28,23.38,-2.5,.29),(3.98,22.83,-1.84,.004)],pearl,n=13,thick=.71)
    l([(.27,23.82,-2,.003),(1.27,23.71,-2.53,.08),(2.02,23.74,-2.89,.115),
       (3.19,23.64,-2.54,.084),(3.94,23.06,-1.91,.005)],gold,n=13)
    # Attach curved leaves along the outside of each upper arm. Cross-sections
    # fold around the shoulder and the gauntlet with a rolled edge.
    key=armKey(s)
    def wrap(key,curves,m):
        shape=CubicSpline(np.linspace(0,1,len(curves)),np.array(curves))
        rows=[];tex=[]
        for t in np.linspace(0,1,21):
            y,rx,rz,hw,lift=shape(t)
            row=[]
            for a in np.linspace(-1,1,7):
                angle=-1.91+3.76*t
                u=np.cos(angle);v=np.sin(angle)
                d=max(.006,hw)
                dx=rx*np.sign(u)*abs(u)**.63
                dz=rz*np.sign(v)*abs(v)**.66
                k=(1-abs(a)**1.6)*lift
                row.append([s*(5.52+dx+k*u),y+a*d,dz+k*v])
                tex.append(uv(m,(1+a)*.5,t))
            rows.append(row)
        surface(key,np.array(rows),tex,-s)
    wrap(key,[(1.69,1.67,2.24,.014,0),(1.35,1.87,2.41,.55,.24),
              (.59,2.04,2.49,.67,.34),(.43,2.24,2.48,.64,.37),
              (1,2.06,2.28,.75,.41),(1.48,1.75,2.29,.56,.23),
              (2.49,1.6,2.3,.005,.004)],bronze if s>0 else pearl)
    wrap(key,[(1.6,1.71,2.09,.009,.005),(2.51,1.81,2.31,.34,.33),
              (1.76,1.94,2.4,.57,.37),(1.53,2.14,2.49,.74,.41),
              (2.17,2.05,2.46,.53,.32),(3.13,1.92,2.38,.19,.19),(3.71,1.88,2.1,.008,0)],ivory)
    wrap(key,[(9.06,1.77,2.41,.009,0),(8.6,1.92,2.32,.42,.24),
              (7.04,1.94,2.45,.61,.3),(7.94,1.87,2.45,.38,.18),
              (8.91,1.75,2.43,.54,.24),(9.46,1.77,2.49,.36,.19),(8.45,1.83,2.32,.005,0)],ivory)
    a([(7.52,1.27,-1.59,.005),(7.93,1.66,-.29,.43),(7.97,2.21,1.61,.62),
       (8.07,2.57,3.31,.41),(8.42,2.77,5.47,.007)],pearl,n=15,axis=[0,1,0],thick=.69)
    a([(7.41,1.93,-1.67,.005),(7.63,2.78,-.21,.42),(7.56,3.48,1.8,.49),
       (7.77,4.37,3.92,.008)],plume,n=14,axis=[0,1,0],thick=.6,tex=(.11,.87))
    a([(7.37,5.59,-1.31,.005),(7.47,6.96,-.64,.52),(7.43,8.62,.55,.63),
       (7.53,9.46,1.77,.42),(7.97,9.64,3.21,.004)],pearl,n=15,axis=[0,0,1],thick=.67)
    a([(7.45,8.77,-1.92,.008),(7.8,8.99,-.53,.21),(7.68,8.61,1.29,.23),
       (7.37,7.63,2.74,.004)],gold,n=14,axis=[0,1,0],thick=.64)
    key=legKey(s)
    l([(4.02,14.52,-1.34,.009),(4.26,16.53,-.83,.44),(4.19,17.82,.53,.55),
       (4.26,19.21,1.42,.35),(4.36,19.71,2.9,.007)],pearl,n=15,thick=.67,axis=[0,0,1])
    l([(4.12,22.94,-1.37,.008),(4.32,21.77,.36,.43),(4.45,20.97,2.31,.51),
       (4.63,19.31,3.47,.005)],ivory,n=14,thick=.66,axis=[0,1,0])
    # Store the geometry in the four animated vanilla part coordinate frames.
    for tag,origin in [(armKey(s),(5*s,2,0)),(legKey(s),(1.9*s,12,0))]:
        verts=np.asarray(parts[tag]['v']).reshape(-1,8)
        verts[:,:3]-=np.array(origin)/16
        parts[tag]['v']=verts.round(6).flatten().tolist()

def cuirass(s):
    def b(p,m=pearl,**kw):blade('clasp',p,m,s,**kw)
    # A floating folded collar curves down from the neck and cups the shoulders.
    b([(.62,.1,-2.14,.01),(1.21,1.16,-2.96,.24),(2.31,1.72,-3.49,.57),
       (3.3,1.49,-3.34,.58),(4.43,.19,-2.54,.004)],pearl,n=18,thick=.77,roll=(19,-26))
    b([(.07,2.41,-3.56,.012),(1.52,2.43,-3.78,.19),(2.77,2.35,-3.75,.35),
       (3.81,1.79,-3.37,.36),(4.5,1.6,-2.76,.004)],ivory,n=16,thick=.63)
    b([(1.96,1.82,-3.94,.01),(2.94,1.88,-3.97,.122),(3.73,1.36,-3.47,.17),
       (4.43,.23,-2.61,.005)],gold,n=13)
    # An open eye frame that stands well clear of the recessed centre.
    b([(.04,3.69,-4.18,.014),(.97,2.79,-4.12,.146),(2.18,2.71,-3.93,.148),
       (3.3,2.12,-3.58,.012)],ivory,n=16)
    b([(.02,3.71,-4.2,.013),(1.24,3.89,-4.07,.125),(2.36,3.58,-3.8,.19),
       (3.23,2.32,-3.58,.013)],gold,n=14)
    b([(.21,3.88,-4.12,.009),(.62,4.81,-3.87,.122),(.58,5.47,-3.71,.092),
       (0,6.82,-3.14,.008)],ivory,n=14)
    # Slender, overlapping white plates. The exposed central field is sapphire.
    b([(3.62,1.06,-2.17,.016),(3.52,3.04,-2.69,.74),(2.94,4.36,-3.03,.75),
       (2.32,6.05,-3.16,.58),(2.37,7.54,-2.98,.35),(2.97,8.88,-2.64,.007)],
       pearl,n=20,thick=.71,roll=(-6,14))
    b([(3.71,2.33,-3.14,.015),(2.49,4.27,-3.59,.24),(1.75,5.89,-3.71,.22),
       (1.55,7.11,-3.17,.096),(2.12,8.64,-2.93,.005)],ivory,n=17)
    b([(2.12,3.55,-3.63,.012),(1.51,4.82,-3.51,.29),(1.18,6.03,-3.24,.24),
       (1.48,7.96,-2.84,.005)],plume,tex=(.13,.79),n=15,thick=.73)
    b([(3.94,3.45,-2.06,.003),(3.57,5,-2.49,.38),(3.2,6.53,-2.57,.47),
       (3.61,8.5,-2.38,.007)],plume,tex=(.2,.92),n=14)
    # Pair of asymmetric-length, fine spiral tendrils, anchored to the collar
    # so that they stay clear of the face as the player looks around.
    k=.51*(s+1)
    b([(3.82,-.99,-3.42,.005),(4.14,.11,-4.28,.276),(4.9,1.44,-4.27,.206),
       (5.57,2.74,-4.11,.19),(5.49,3.89+k*.64,-3.86,.142),
       (4.62,5.22+k*.52,-3.4,.008)],hair,n=22,thick=.61,tex=(.18,.82))
    b([(3.81,-.91,-3.42,.005),(4.34,.49,-4.46,.09),(5.34,1.65,-4.27,.087),
       (5.89,2.46,-3.97,.111),(5.84,3.58+k*.42,-3.74,.005)],hair,n=15,tex=(.19,.83))
    # Raised, airy hip ornaments sweep around rather than crossing the lower torso.
    b([(2.14,6.99,-2.87,.004),(2.49,8.86,-3.09,.38),(3.37,10.2,-3.18,.44),
       (3.54,11.52,-3.04,.51),(2.14,12.78,-3.19,.37),(1.11,14.54,-2.74,.007)],
       bronze,n=20,thick=.83)
    b([(4.01,7.55,-2.28,.008),(3.69,9.22,-2.89,.48),(3.68,10.25,-3.36,.42),
       (3.09,11.53,-3.59,.38),(1.87,12.74,-3.39,.006)],pearl,n=16,thick=.71)
    b([(4.49,8.86,-2.45,.007),(4.11,10.85,-3.46,.24),(3.49,11.65,-3.67,.18),
       (2.47,12.19,-3.51,.005)],gold,n=14,thick=.67)
    b([(1.83,9.49,-2.69,.005),(2.3,10.17,-3.35,.14),(2.68,11.34,-3.61,.22),
       (2.31,12.53,-3.86,.009)],ivory,n=11)
    b([(.08,9.98,-2.47,.005),(.73,11.43,-2.98,.25),(1.49,12.54,-3.11,.42),
       (1.04,14.49,-2.85,.36),(.32,16.59,-2.48,.006)],azure,n=19,thick=.74,roll=(-4,7))
    b([(3.43,10.73,-2.49,.004),(4.34,11.98,-2.69,.5),(5.44,12.63,-2.24,.61),
       (6.47,14.3,-1.08,.51),(6.12,17.24,.21,.004)],plume,n=18,tex=(.12,.83),thick=.65,roll=(0,27))
    b([(3.41,10.28,-2.66,.004),(4.63,11.84,-3.16,.25),(5.57,12.36,-2.83,.27),
       (6.6,13.48,-2.01,.14),(6.1,17.22,.19,.004)],ivory,n=16)
    b([(3.57,11.04,-1.22,.01),(5.31,12.49,-1.09,.53),(7.22,13.46,.23,.56),
       (8.21,15.44,1.73,.43),(8.98,16.44,2.96,.006)],pearl,n=16,thick=.68,roll=(-19,-31))
    facet('clasp',(3.52,10.66,-3.76),(.58,1.06,.293),ivory,s,.47,.39)
    facet('clasp',(3.52,10.66,-4.09),(.24,.57,.175),navy,s,0,.39)
    facet('clasp',(3.52,10.66,-4.24),(.112,.27,.07),ice,s,0,.39)
def jewels():
    def center(y,z,w,h,d,m,st=0):
        facet('clasp',(0,y,z),(w,h,d),m,star=st)
    center(1.44,-2.84,.73,1.15,.41,navy)
    center(1.42,-3.22,.4,.83,.24,ice)
    center(3.68,-4.17,.76,.91,.32,gold,.36)
    center(3.68,-4.52,.35,.49,.21,navy)
    center(3.68,-4.74,.257,.324,.13,opal)
    center(5.05,-3.8,.278,.71,.23,ice)
    center(7.96,-2.91,.43,1.28,.35,navy,.42)
    center(7.96,-3.27,.121,.43,.114,ice)
    center(11.69,-3.1,.618,1.03,.35,gold,.47)
    center(11.69,-3.47,.28,.52,.15,azure)

def coiffure(s):
    def h(p,**kw):blade('clip',p,kw.pop("m",hair),s,**kw)
    # The front is a swept part. The long cheek locks split beneath the dark stars.
    h([(.02,-7.87,-4.07,.11),(.82,-7.01,-4.66,.72),(1.86,-5.79,-4.91,.69),
       (2.93,-4.02,-4.91,.62),(3.98,-2.42,-4.73,.42),(5.5,-1.42,-3.47,.005)],
       n=23,thick=.66,rounding=1,tex=(0,.56))
    h([(.8,-8.17,-3.76,.014),(2.41,-6.58,-4.35,.99),(3.29,-5.09,-4.56,.71),
       (3.74,-3.32,-4.42,.68),(4.6,-1.32,-4.08,.39),(6.69,-.12,-3.38,.006)],
       tex=(.06,.64),n=22,thick=.49,rounding=1)
    h([(.52,-7.89,-4.59,.01),(1.05,-6.47,-5.17,.22),(1.74,-5.2,-5.41,.28),
       (2.89,-4.09,-5.45,.24),(3.99,-3.57,-5.09,.1),(4.55,-2.67,-4.76,.005)],
       n=21,tex=(.01,.64),thick=.7)
    h([(.23,-7.37,-4.88,.01),(.81,-5.89,-5.28,.16),(1.5,-4.88,-5.48,.13),
       (2.71,-4.14,-5.47,.005)],n=13,tex=(.07,.69),thick=.81)
    h([(1.54,-7.53,-4.52,.005),(2.47,-5.54,-5.01,.45),(3.1,-4.01,-5.24,.3),
       (3.3,-2.63,-5.29,.24),(3.79,-1,-4.97,.21),(4.91,.54,-4.46,.003)],
       tex=(.01,.64),n=22,rounding=1,thick=.58)
    h([(2.29,-6.18,-4.8,.01),(3.31,-4.2,-5.1,.24),(3.92,-2.67,-5.09,.21),
       (5.36,-1.37,-4.67,.23),(6.72,-1.24,-3.56,.005)],n=18,tex=(.1,.65),thick=.68)
    h([(3.11,-5.5,-4.22,.003),(3.67,-3.79,-4.99,.117),(4.38,-2.92,-5.17,.1),
       (5.15,-2.61,-4.82,.008)],n=12,tex=(.17,.69),thick=.81)
    # Cover the rail with three fine loops descending from above the tiara.
    h([(1.51,-8.87,-.47,.004),(2.98,-8.95,-.16,.37),(4.46,-8.09,.12,.42),
       (4.91,-7.12,.93,.24),(4.93,-5.54,1.27,.005)],n=17,
       axis=[0,0,1],thick=.57,tex=(.08,.49))
    h([(1.02,-8.81,1.04,.01),(2.24,-8.94,1.68,.41),(3.96,-8.38,2.11,.461),
       (4.69,-7.43,2.63,.45),(4.86,-6.03,3.52,.22),(4.86,-4.78,4.12,.006)],
       n=20,axis=[0,0,1],tex=(.06,.47),thick=.54)
    # The temple layers move backward as they fall. Break the line at the jaw,
    # keeping clear of the shoulder while leaving a few wisps out in space.
    for j in range(4):
        u=j/3
        h([(2.22,-8.79,-3.1+4.81*u,.005),(3.69,-8.27,-3.38+4.9*u,.45),
           (4.44,-7.17,-3.56+5.46*u,.64),(4.72,-5.06,-3.37+5.91*u,.65),
           (4.79+.23*u,-3.19,-2.91+6.84*u,.46),(5.08+.36*u,-1.56+.46*u,-2.34+8.01*u,.274),
           (5.42+1.09*u,.43+.33*sin(u*8),-.54+7.77*u,.005)],
           n=24,thick=.59,rounding=1,axis=[.32,0,1],tex=(.01,.6+.07*u))
    h([(3.44,-7.05,-3.72,.008),(4.25,-5.49,-3.84,.44),(4.75,-3.21,-3.34,.42),
       (5.39,-1.94,-2.57,.34),(6.68,-1.08,-1.31,.204),(8.37,-1.21,.54,.005)],
       n=19,tex=(.05,.65),thick=.61,roll=(15,1))
    h([(4.15,-6.82,-2.11,.003),(4.83,-4.84,-1.63,.34),(5.06,-2.69,-.58,.332),
       (5.82,-.73,1.47,.21),(6.53,.36,2.87,.17),(8.74,.89,4.68,.006)],
       n=20,tex=(.06,.66),thick=.67,roll=(31,8))
    h([(4.17,-6.7,1.12,.007),(4.81,-4.45,1.74,.52),(5.19,-2.71,2.87,.47),
       (5.95,-1.06,4.13,.27),(7.74,-.12,6.27,.005)],n=19,tex=(.08,.62),thick=.51,axis=[.36,0,1])
    h([(4.63,-4.18,.4,.004),(4.98,-2.92,1.95,.131),(5.71,-2.25,3.44,.142),
       (7.13,-1.79,5.49,.012)],n=16,tex=(.12,.72),thick=.7)

    # Two long temple curls are swept out of the way of the sleeve.
    h([(3.33,-6.72,-2.81,.005),(4.54,-4.97,-2.75,.38),(4.85,-2.01,-2.4,.4),
       (4.92,-.73,-1.09,.43),(5.07,.14,.21,.36),
       (5.44,.54,2.38,.24),(6.38,.22,4.96,.004)],
       n=23,thick=.7,roll=(12,34),axis=[0,0,1],tex=(.025,.72))
    h([(3.87,-5.57,-1.97,.01),(4.49,-3.37,-1.82,.49),(4.74,-1.47,-.91,.54),
       (4.93,-.21,1.23,.59),(5.42,.28,3.63,.38),(6.37,1.34,6.21,.005)],
       n=21,rounding=1,thick=.64,axis=[.1,0,1],tex=(.05,.67))
    h([(3.72,-5.74,.61,.01),(4.81,-3.41,.88,.42),(4.93,-1.38,2.23,.53),
       (5.36,-.24,4.03,.49),(6.5,.81,6.31,.29),(8.78,1.23,9.23,.004)],
       n=17,thick=.67,axis=[.1,0,1],tex=(.08,.63))
    # Fine crossing strands over the upper temple.
    h([(1.88,-7.98,-3.37,.005),(3.52,-7.12,-3.91,.14),(4.38,-5.43,-3.87,.27),
       (4.43,-4.1,-4.1,.14),(4.14,-3.16,-4.38,.005)],n=18,tex=(.05,.53),thick=.66)
    h([(1.06,-9.04,-1.71,.004),(2.19,-9.09,-1.46,.35),(3.86,-8.68,-.23,.456),
       (4.74,-7.52,1.07,.49),(4.97,-5.88,1.91,.27),(4.94,-4.98,2.86,.004)],
       n=21,tex=(.03,.41),axis=[0,0,1],thick=.62)
    # An airy pair of narrow locks follows the front edge of the mantle.
    h([(2.28,-5.61,-4.28,.01),(3.32,-3.49,-4.94,.18),(3.51,-1.46,-5.18,.19),
       (4.09,.12,-4.93,.13),(5.49,.61,-4.07,.094),(6.06,.23,-3.42,.004)],
       n=21,thick=.67,tex=(.13,.78))
    h([(2.81,-6.58,-4.13,.004),(3.79,-4.16,-4.51,.39),(4.21,-2.11,-4.81,.31),
       (5.17,-.28,-4.18,.25),(6.58,.31,-3.18,.16),(7.44,.28,-2.77,.006)],
       n=21,thick=.47,tex=(.05,.67))
    h([(3.47,-4.87,-4.19,.01),(4.22,-2.89,-4.9,.12),(5.33,-2.11,-4.48,.108),
       (6.62,-2.19,-3.61,.081),(7.29,-2.51,-2.73,.005)],n=14,thick=.57,tex=(.07,.7))

def assemble():
    for s in [-1,1]:
        wings(s);panels(s);locks(s);diadem(s);cuirass(s);enamelwork(s);coiffure(s)
        regalia(s)
        nape(s)
    halo()
    for k in ['wing','eye_core']:mark(k,4)
    PathRanges=pathlib.Path('ranges.json')
    PathRanges.write_text(json.dumps(ranges))
    facet('clip',(0,-8.98,-4.49),(.36,1.94,.37),gold)
    facet('clip',(0,-6.97,-4.97),(.53,1.4,.37),pearl)
    scalp()
    jewels()
    blade('clip',[(-.49,-.97,-4.03,.01),(0,-.94,-4.03,.056),(.49,-.97,-4.03,.01)],enamel,n=6)
    # Pre-shape the rest mesh to counter the veil simulator's downward pull at idle.
    def rest(point,idx):
        x,y,z=point
        t=np.clip(y/12,0,1)
        outer=idx%26<12
        return [x*(1+.11*t),y-max(y,0)*(.35 if outer else .455),z*(1-(.095 if outer else .035)*t)]
    for i,bone in enumerate(rig['veil']):
        for tag in ['head','tail']:
            bone[tag]=[round(x,5) for x in rest(bone[tag],i)]
    # Lift the lower petals out of the collision plane so the points stay visible.
    def rise(x,y,z):
        f=max(0,(y-16.)/9.05)**1.4*max(0,min(1,(abs(x)-14)/4))
        return x,y-f*2.05,z-1.32*f
    for bone in rig['dress']:
        for tag in ['head','tail']:
            bone[tag]=list(rise(*bone[tag]))
    ptr=parts['dress']['v']
    for j in range(0,len(ptr),8):
        ptr[j:j+3]=[round(i/16,6) for i in rise(*(np.array(ptr[j:j+3])*16))]
    # Bury the exposed strip ends inside the continuous crown.
    for i,w in enumerate(parts['veil']['w']):
        seq=parts['veil']['v']
        p=rest(np.array(seq[i*8:i*8+3])*16,w[0])
        if seq[i*8+3]>.5 and seq[i*8+3]<.75 and .25<seq[i*8+4]<.5:
            p[2]-=.87*np.exp(-((p[1]+1.54)/3.63)**2)
        if p[1]<-1.3:
            t=np.clip((-1.3-p[1])/3.3,0,1)
            p[2]-=t*.72
            p[0]*=(1-.054*t)
        if p[2]>5.4:
            spread=np.clip((abs(p[0])-5.6)/5,0,1)*np.clip((p[1]+.65)/4,0,1)
            # Delay the flare of the hair until it passes the shoulders.
            ease=np.clip((p[2]-5.4)/10,0,1)
            ease=ease*ease*(3-2*ease)
            lateral=np.clip((abs(p[0])-4.6)/4.5,0,1)*ease
            p[0]*=1-.255*lateral*np.exp(-((p[2]-14)/8.9)**2)
            p[1]+=1.02*lateral*np.exp(-((p[2]-15)/8.1)**2)
        seq[i*8:i*8+3]=[round(x/16,6) for x in p]
    # Reference proportions in player pixels. The wing's paired ribbons sit above the blue panels.
    for name,sections in ranges.items():
        start=0
        data=np.array(parts[name]['v']).reshape(-1,8)
        for end,part in sections:
            a=data[start:end,:3]
            x,y,z=(a*16).T.copy()
            side=np.sign(x)
            if part==1:
                t=np.clip((abs(x)-10)/35,0,1)
                # Open out the wing eye while keeping the tip, base and feather roots.
                core=np.exp(-((abs(x)-24.0)/7.9)**2)
                y+=(y-.53)*.172*core
                x+=side*(3.68-3.58*t+1.57*core*np.tanh((abs(x)-23.3)/4.45))
                y+=1.39+2.59*np.sin(t*1.34)
            if part==2:
                x=side*(16.85+(abs(x)-17.16)*1.075)
                y=10.79+1.07*(y-7.19)
                z-=1.13
            if part==4:
                y=-15.79+.89*(y+16.87)
                x*=1.055
            if part==3:
                x=side*(9.96+1.48*(abs(x)-7.7)-.122*(y-6.88))
                z-=3.27
                y+=.53
            a[:]=np.column_stack([x,y,z])/16
            start=end
        parts[name]['v']=data.round(6).flatten().tolist()
    # Clip geometry includes the paired temple stars, so the mirrored pin pass is unnecessary.
    files={'custom_wing_mesh':{k:parts[k] for k in ['wing','wing_glow','eye_core','sleeveR','sleeveL','bootR','bootL']},
           'custom_wing_glints':[], 'custom_pin_mesh':{},
           'custom_dress':dict(dress=parts['dress'],bones=rig['dress'],clasp=parts['clasp']),
           'custom_veil':dict(veil=parts['veil'],bones=rig['veil'],clip=parts['clip'])}
    for name,data in files.items():
        (base/'meshes'/f'{name}.json').write_text(json.dumps(data,separators=(',',':'),allow_nan=False))
    for k,g in parts.items():
        print(k,len(g['v'])//8,'vertices',len(g['q'])//4,'quads',len(rig.get(k,[])),'bones')
if __name__=='__main__':assemble()

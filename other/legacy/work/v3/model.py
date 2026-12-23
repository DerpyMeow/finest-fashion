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
    # Raised cuirass with twin flanges narrowing from the chest to the waist.
    b([(3.66,.42,-2.27,.01),(3.42,2.36,-2.47,.58),(2.31,4.43,-2.76,.9),
       (1.97,6.97,-2.62,.82),(2.29,8.83,-2.61,.68),(1.53,11.18,-2.79,.04)],pearl,
       n=21,thick=.47)
    b([(3.55,1.94,-2.57,.03),(2.35,3.57,-2.88,.41),(1.61,5,-2.96,.34),
       (1.37,7.02,-2.96,.23),(2.13,8.87,-2.79,.005)],azure,thick=.39,n=17)
    b([(3.71,1.55,-2.72,.005),(3.39,3.72,-2.88,.21),(2.66,6.42,-2.93,.21),
       (3,8.93,-2.89,.01)],bronze,n=13)
    b([(3.81,4.13,-2.38,.003),(3.22,5.89,-2.53,.51),(3.21,7.4,-2.56,.6),
       (3.83,9.57,-2.57,.02)],plume,tex=(0,.58))
    b([(3.79,8.17,-2.33,.006),(4.23,9.55,-2.51,.39),(3.81,10.86,-2.61,.51),
       (2.05,12.15,-2.69,.29),(1.34,14.03,-2.61,.002)],pearl,thick=.49,n=15)
    b([(4.59,8.84,-2.52,.004),(4.22,10.33,-2.8,.16),(2.45,11.75,-2.89,.24),
       (1.84,13.17,-2.68,.007)],gold)
    b([(.14,10.11,-2.55,.005),(.53,11.97,-2.69,.32),(.97,13.08,-2.63,.26),
       (.13,15.73,-2.55,.003)],azure,thick=.39)
    b([(4.83,1.23,-2.41,.01),(3.81,1.91,-2.7,.26),(3.21,2.55,-2.79,.17),
       (2.28,3.46,-2.69,.003)],ivory)
    b([(2.15,.19,-2.36,.005),(2.07,1.04,-2.76,.28),(3.34,1.43,-2.89,.24),
       (4.21,1.1,-2.71,.006)],pearl)
    facet('clasp',(3.92,9.8,-3.12),(.51,1.06,.28),gold,s,.4,.18)
    facet('clasp',(3.92,9.8,-3.41),(.21,.42,.12),navy,s)
    # Fine fringe and temple decorations. Their edges frame the eyes when the head turns.
    h([(.43,-7.59,-4.59,.01),(1.41,-6.21,-5.12,.28),(2.79,-4.59,-5.23,.31),
       (3.29,-3.19,-5.12,.14),(4.83,-1.07,-4.56,.003)],hair,n=15,tex=(.01,.55))
    h([(2.33,-7.18,-4.26,.05),(3.49,-5.08,-4.14,.61),(3.87,-2.89,-4.05,.56),
       (4.71,-1.26,-3.91,.44),(5.13,1.52,-3.09,.006)],hair,tex=(.05,.58),thick=.58,n=15)
    h([(2.59,-6.36,-4.48,.01),(3.67,-4.32,-4.19,.11),(4.63,-2.38,-3.99,.19),
       (5.85,-.69,-3.51,.23),(7.68,.44,-2.29,.01)],hair,n=16,tex=(.1,.68))
    h([(3.97,-6.49,.3,.02),(4.67,-3.49,.73,.53),(5.23,-1.31,.92,.41),
       (7.24,-.05,1.39,.21),(9.44,.27,2.19,.004)],hair,n=16,tex=(.07,.71),thick=.67)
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
    # Side locks, fringe and wispy gold strands curving away from the cheeks.
    h([(.02,-7.84,-4.01,.46),(.97,-6.89,-4.41,.94),(2.15,-5.31,-4.74,.85),
       (3.04,-3.78,-4.83,.6),(4.47,-2.05,-4.35,.39),(5.89,-1.04,-3.09,.01)],hair,thick=.35,tex=(0,.46),n=16)
    h([(1.22,-7.47,-3.69,.47),(2.34,-6.46,-4.03,1.15),(3.58,-4.21,-4.08,.64),
       (4.68,-1.35,-3.39,.71),(5.44,.11,-2.36,.006)],hair,tex=(.04,.59),thick=.52)
    h([(3.51,-7.01,-2.91,.76),(4.15,-4.01,-1.85,.69),(4.47,-1.75,-1.01,.71),
       (5.81,.99,.65,.59),(8.23,2.09,1.81,.008)],hair,thick=1.25,roll=(32,26),tex=(0,.64))
    h([(3.99,-5.11,-.9,.01),(4.58,-2.96,-.42,.28),(6.09,-1.01,.43,.31),
       (9.27,.47,2.84,.009)],amber,thick=.6)
    h([(3,-7.35,2.59,.33),(4.34,-3.21,2.67,.89),(4.57,.38,3.01,.91),
       (6.44,3.28,4.49,.02)],hair,thick=1.31,tex=(.07,.63),roll=(41,-13))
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
def bodice(s):
    def b(p,m,**kw):blade('clasp',p,m,s,**kw)
    b([(.04,1,-2.32,.03),(1.92,1.78,-2.65,.59),(3.86,1.27,-2.65,.55),(5.36,.1,-2.21,.01)],pearl,thick=.51)
    b([(.03,3.08,-2.78,.04),(1.57,2.24,-2.81,.19),(3.53,1.91,-2.89,.13),
       (4.36,1.38,-2.72,.01)],ivory)
    b([(.01,3.17,-2.86,.03),(1.44,3.56,-2.8,.15),(2.67,2.96,-2.82,.14),(3.59,1.99,-2.83,.01)],gold)
    b([(.05,3.21,-2.65,.02),(.87,4.37,-2.54,.13),(0,6.94,-2.47,.01)],gold)
    b([(3.89,2.01,-2.53,.04),(2.77,5.19,-2.45,.39),(1.61,7.26,-2.5,.27),
       (1.22,9.71,-2.47,.02)],ivory)
    b([(3.81,6.6,-2.22,.01),(3.31,8.48,-2.77,.61),(3.79,9.94,-2.68,.48),
       (2.11,11.47,-2.58,.31),(1.19,13.5,-2.41,.02)],bronze,thick=.54)
    b([(2.34,11.41,-2.56,.01),(4.16,10.88,-2.52,.41),(5.52,9.16,-2.23,.01)],ivory)
    b([(3.42,8.72,-1.27,.01),(4.76,11.28,-.41,.57),(5.94,12.19,1.44,.33),
       (6.54,15.36,3.49,.005)],pearl,thick=.82)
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
            x+=u**7*.24*max(0,1-((v-5.5)/5)**4)
            yp+=min(1,max(0,(v-15)/3))**2*(1.14*strand+.71*cos(3*pi*u)-.22)
            yp+=max(0,1-v/2.5)*(.86*cos(3*u)-.34)
            zp=z-(.72*k**9+.49*k**2)*f
            zp+=.048*strand*f+.067*sin(5*pi*u+1.2)*f
            zp-=max(0,(v-16)/2)**2*(1.09+.54*k)
            yp-=.063*strand*min(1,max(0,(v-1)/2))*min(1,max(0,(11-v)/3))
            zp-=.56*min(1,max(0,(v-12.56)/1.31))
            row.append([x,yp,zp])
            tex.append(uv(16,(u+1)/2,v/18))
        surf.append(row)
    surface('clip',np.array(surf),tex,-1)
    # Fold a smooth temple layer from the same rail to cover the side faces.
    for side in [-1,1]:
        outer=np.array(surf)[4:32,0 if side<0 else -1]
        pts=[]; tex=[]
        for t in np.linspace(0,1,14):
            row=[]
            for j,(x,y,z) in enumerate(outer):
                u=j/(len(outer)-1)
                x+=side*(sin(t*pi)*.16+t**2*(.32+1.53*u)+.354*(1-np.exp(-t*12))*np.exp(-((t-.18)/.45)**2)*(1-.72*u**3))
                y=y*(1-t)+(-.48+sin(u*6.28)*.61+u*2.48)*t
                z=z+t*t*(.29+1.93*u)+sin(t*pi)*.14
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
    # Very fine face-framing strands with staggered edges.
    h([(1.22,-7.67,-4.56,.02),(2.09,-6.09,-4.89,.36),(2.79,-4.3,-4.7,.14),
       (3.73,-2.35,-4.64,.17),(4.8,-1.12,-4.03,.003)],hair,n=21,tex=(.06,.53))
    h([(3.36,-7.64,-3.11,.01),(4.34,-5.73,-3.6,.47),(4.65,-3.27,-3.03,.55),
       (4.78,-1.37,-2.92,.37),(6.33,1.57,-2.5,.005)],hair,n=18,tex=(.12,.59),thick=.66)
    h([(4.13,-6.81,1.3,.006),(4.68,-4.6,1.51,.35),(4.87,-1,1.91,.48),
       (5.36,1.04,3.04,.4),(7.8,3.42,4.29,.006)],hair,tex=(.05,.67),thick=.88,n=18)
    # Little strand passing over the edge of the tucked temple.
    h([(3.31,-8.11,3.29,.005),(4.28,-7.68,3.43,.56),
       (4.74,-6.53,3.35,.9),(5.12,-4.14,3.69,1.0),
       (5.63,-1.71,5.17,.79),(6.21,-.28,6.77,.37),(7.58,1.97,8.84,.005)],
       hair,n=23,tex=(.02,.57),rounding=1,thick=.31,axis=[.15,0,1])
    # Soft, swept sideburns flowing past the outer corners of the head.
    for j in range(3):
        u=j*.5
        h([(4.08,-8.08,-2.56+3.56*u,.01),(4.36,-7.71,-2.39+3.65*u,.265),(4.75,-7.06,-2.4+3.65*u,.72),
           (5.02,-5.3,-1.95+3.78*u,1.14),(5.19,-3.37,-1.62+4.46*u,1.18),
           (5.36,-1.21,-.76+5.04*u,1.12),(5.81,.51+u,1.64+5.11*u,.81),
           (6.83,1.18+u*2.7,4.16+5.39*u,.006)],
           hair,n=25,thick=.24,tex=(.025,.55),rounding=1,axis=[0,0,1])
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


def assemble():
    for s in [-1,1]:
        wings(s);panels(s);locks(s);diadem(s);bodice(s)
        regalia(s)
        nape(s)
    halo()
    for k in ['wing','eye_core']:mark(k,4)
    PathRanges=pathlib.Path('ranges.json')
    PathRanges.write_text(json.dumps(ranges))
    facet('clip',(0,-8.98,-4.49),(.36,1.94,.37),gold)
    facet('clip',(0,-6.97,-4.97),(.53,1.4,.37),pearl)
    scalp()
    facet('clasp',(0,3.17,-3.02),(.51,.61,.29),opal)
    facet('clasp',(0,8.16,-2.34),(.43,1.28,.25),navy,star=.42)
    facet('clasp',(0,11.79,-2.39),(.85,1.37,.31),gold,star=.35)
    facet('clasp',(0,11.75,-2.74),(.21,.47,.16),ice)
    blade('clip',[(-.49,-.97,-4.03,.01),(0,-.94,-4.03,.056),(.49,-.97,-4.03,.01)],enamel,n=6)
    # Star at the sternum.
    facet('clasp',(0,3.15,-3.3),(.24,.33,.09),pearl,star=.58)
    # Raised left pauldron.
    blade('clasp',[(4.23,1.73,-1.86,.02),(5.66,.98,-2.48,1.02),(6,-.58,-2.33,.89),
                   (5.88,-1.97,-1.77,.49),(6.39,-3.24,-.68,.01)],bronze,n=12,thick=1.04)
    blade('clasp',[(4.13,.19,-2.38,.01),(5.19,1.9,-2.94,.59),(6.04,2.58,-2.78,.56),
                   (7.66,2.97,-1.96,.01)],ivory,n=11,thick=.72)
    blade('clasp',[(5.64,-.47,-2.58,.01),(6.87,.44,-2.29,.44),(7.51,1.69,-1.14,.31),
                   (7.78,3.18,-.69,.01)],gold,thick=.92)
    facet('clasp',(5.81,1.65,-3.53),(.34,.75,.21),ice,star=.43)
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
                x+=side*(1.68-1.58*t+1.57*core*np.tanh((abs(x)-23.3)/4.45))
                y+=.56+3.37*np.sin(t*1.34)
            if part==2:
                x=side*(16.85+(abs(x)-17.16)*1.075)
                y=10.79+1.07*(y-7.19)
                z-=1.13
            if part==4:
                y=-15.79+.89*(y+16.87)
                x*=1.055
            if part==3:
                x-=side*.06
                y+=.27
            a[:]=np.column_stack([x,y,z])/16
            start=end
        parts[name]['v']=data.round(6).flatten().tolist()
    # Clip geometry includes the paired temple stars, so the mirrored pin pass is unnecessary.
    files={'custom_wing_mesh':{k:parts[k] for k in ['wing','wing_glow','eye_core']},
           'custom_wing_glints':[], 'custom_pin_mesh':{},
           'custom_dress':dict(dress=parts['dress'],bones=rig['dress'],clasp=parts['clasp']),
           'custom_veil':dict(veil=parts['veil'],bones=rig['veil'],clip=parts['clip'])}
    for name,data in files.items():
        (base/'meshes'/f'{name}.json').write_text(json.dumps(data,separators=(',',':'),allow_nan=False))
    for k,g in parts.items():
        print(k,len(g['v'])//8,'vertices',len(g['q'])//4,'quads',len(rig.get(k,[])),'bones')
if __name__=='__main__':assemble()

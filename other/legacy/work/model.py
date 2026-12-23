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
    for face in [-1,1]:
        m=material if face==-1 or back is None else back
        xs=np.array([-1,-.64,0,.64,1]) if rounding else np.array([-1,0,1])
        profile=1-abs(xs)**(1.65 if rounding else 1)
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
def wings(s):
    def w(p,m,**kw):blade('wing',p,m,s,**kw)
    def shine(p,**kw):blade('wing_glow',p,white,s,**kw)
    # Outer ivory flight feathers, staggered in depth behind the two interlocking spars.
    for a in range(3):
        w([(26,-2.25,11.4+a*.73,.08),(30,-1.4+a*.66,11.8+a*.73,.96),
           (35-a*1.8,.12+a*1.14,12.5+a*.74,1.13),(39.6-2.6*a,.53+1.35*a,13.4+a*.84,.91),
           (43.2-2.75*a,-.25+a*1.88,14.4+a*.8,.005)],straw,n=14,thick=.46,roll=(-10,9))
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
    # Fine floating radial ornaments at the hips.
    w([(7.76,3.68,1.2,.01),(7.32,6.37,1,.17),(7.41,8.07,1,.13),(8.1,10.15,.9,.01)],gold)
    w([(7.76,3.68,1.2,.01),(8.06,5.81,1.1,.11),(8.1,7.62,1.1,.21),(8.1,10.15,.9,.01)],gold)
    facet('eye_core',(7.7,6.88,.86),(.36,1.76,.18),opal,s,star=.39)
def crest():
    # Two open arcs and a hovering central spear, visible from the back of the head as well.
    for s in (-1,1):
        def c(points,m):blade('wing',points,m,s,thick=.46,n=11)
        c([(0,-16.94,1,.03),(1.58,-15.78,1.45,.54),(3.23,-15.38,2,.45),
           (3.91,-14.22,2.56,.38),(3.55,-12.93,2.72,.23),(2.68,-11.27,2.92,.004)],ivory)
        c([(2.62,-12.04,2.89,.004),(3.91,-13.03,2.39,.34),(5.3,-13.62,1.9,.4),
           (6.42,-14.67,1.37,.51),(8.04,-15.74,1.1,.006)],bronze)
        c([(4.99,-13.23,1.9,.005),(5.93,-13.52,1.3,.43),(7.12,-15.21,.91,.01)],gold)
        c([(.01,-12.76,.61,.008),(.48,-14.64,.75,.27),(1.55,-15.8,1.04,.37),
           (2.93,-15.64,1.45,.016)],gold)
        c([(0,-18.91,.85,.02),(.67,-17.18,1,.26),(1.61,-16.28,1.1,.01)],ivory)
    facet('wing',(0,-16.87,.91),(1.73,4.62,.64),gold,star=.32)
    facet('wing',(0,-16.72,.19),(.5,1.13,.19),navy)
    facet('eye_core',(0,-16.72,-.034),(.23,.59,.11),opal)
def panels(s):
    # Wide flared overskirt, two distinct back surfaces and an enamel side blade.
    main=[(2.5,7.85,2.61,.22),(5.98,9.5,5.3,1.94),(11.5,12.25,9.33,2.16),
          (17,14.4,13.67,2.97),(20.63,18.64,18.03,2.37),(22.84,23.16,23,.01)]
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
    outer=[(3.71,7.78,3.27,.01),(8.16,10.51,6.53,1.05),(14.71,12.69,10.22,1.06),
           (20.99,14.68,13.83,1.59),(25,17.88,16.48,.98),(28.66,23.06,19.92,.01)]
    fringe=chain('dress',outer,s,5)
    panel(outer,lining,back=lining,weight=fringe,n=21,thick=.41,roll=(10,-17))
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
    curl=[(.51,-6.18,4.15,.86),(1.58,-1.14,6.37,1.84),(3.58,4.37,10.79,1.56),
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
    tail=[(.27,-5.71,4.58,.65),(.62,.24,8.59,.86),(2.42,5.19,14.58,.61),
          (7.45,10.5,22.54,.91),(6.39,14.74,28.68,1.07),
          (5.9,19.45,34.56,.87),(7.68,22.91,39.83,.005)]
    ribbon=chain('veil',tail,s,7)
    lock(tail,braid,n=33,weight=ribbon,thick=.51,roll=(0,21))
    loop=[(.79,-5.12,4.84,.51),(2.33,-.53,9.26,.61),(.67,4.92,15.57,.63),
          (1.6,9.94,23.86,.87),(5.59,13.78,30.43,1.04),(11.56,17.51,35.22,.89),
          (15.46,20.48,38.74,.56),(16.41,22.9,40.39,.006)]
    twist=chain('veil',loop,s,7)
    lock(loop,braid,n=36,weight=twist,thick=.59,roll=(7,-32))
    lock([(0,-2.78,6.73,.01),(.65,2.31,11.94,.18),(3.41,8.74,20.79,.21),
          (7.21,13.9,29.57,.25),(12.72,18.01,35.62,.14),(17.1,22.04,40.81,.004)],
          amber,n=30,weight=twist,depth=(.08,1))
    lock([(2.63,5.06,14.34,.01),(4.22,9.19,20.47,.28),(3.43,15.16,28.23,.2),
          (4.44,19.77,34.71,.17),(6.1,22.11,38.09,.01)],amber,n=21,weight=ribbon,depth=(.32,.96))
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
    # The slim skin supplies distance eyes when the close-up facial layer is culled.
    face=np.array([[.99,-3.01,-4.04],[3.01,-3.01,-4.04],[3.01,-1.99,-4.04],[.99,-1.99,-4.04]])
    faceIds=[0,3,2,1]
    put('clip',face*[s,1,1],[[0,0,-1]]*4,[uv(enamel,.07,.12)]*4,[faceIds if s==1 else faceIds[::-1]])
    # Arched crown rail, spears and night-blue four-pointed stars.
    h([(.02,-7.85,-4.7,.13),(1.46,-7.26,-4.79,.39),(3.45,-6.54,-4.46,.24),
       (4.42,-6.63,-2.91,.29),(4.52,-7.16,-.43,.4),(3.61,-7.41,4,.03)],ivory,n=19,thick=.68)
    h([(.26,-7.43,-4.64,.02),(.87,-8.87,-4.43,.23),(.86,-9.78,-3.57,.12),(.46,-10.3,-2.99,.01)],gold)
    h([(1.29,-7.1,-4.78,.05),(2.07,-7.97,-4.48,.51),(2.64,-9.04,-4.13,.37),
       (3.38,-9.98,-3.88,.005)],pearl,thick=.58)
    h([(2.54,-6.88,-4.49,.06),(3.78,-7.72,-4.31,.54),(4.49,-8.94,-3.49,.51),
       (5.64,-9.95,-2.81,.004)],ivory,thick=.69)
    h([(4.02,-6.02,-2.3,.02),(4.81,-7.15,-1.5,.36),(5.35,-8.98,.36,.01)],bronze,thick=.85)
    facet('clip',(3.48,-6.57,-4.96),(1.02,1.38,.46),navy,s,.38,.08)
    facet('clip',(4.99,-6,-3.13),(.58,1.05,.29),navy,s,.33,.14)
    facet('clip',(3.43,-6.58,-5.45),(.15,.29,.08),azure,s)
    h([(0,-8.7,-4.76,.02),(.84,-7.36,-4.95,.24),(.59,-6.68,-5.17,.21),(0,-5.24,-5.02,.008)],gold,n=8)
    # Small back clasp diverts part of the hair over the nape.
    h([(0,-4.24,5.44,.01),(1.01,-4.45,5.33,.26),(2.4,-5.42,4.88,.31),(3.67,-6.68,4.38,.006)],ivory)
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
def assemble():
    for s in [-1,1]:
        wings(s);panels(s);locks(s);diadem(s);bodice(s)
    crest()
    facet('clip',(0,-8.98,-4.49),(.36,1.94,.37),gold)
    facet('clip',(0,-6.97,-4.97),(.53,1.4,.37),pearl)
    facet('clip',(0,-4.33,5.56),(.81,1.04,.32),gold,star=.51)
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
        return [x*(1+.11*t),y-max(y,0)*(.31 if outer else .445),z*(1-(.12 if outer else .045)*t)]
    for i,bone in enumerate(rig['veil']):
        for tag in ['head','tail']:
            bone[tag]=[round(x,5) for x in rest(bone[tag],i)]
    for i,w in enumerate(parts['veil']['w']):
        seq=parts['veil']['v']
        p=rest(np.array(seq[i*8:i*8+3])*16,w[0])
        seq[i*8:i*8+3]=[round(x/16,6) for x in p]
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

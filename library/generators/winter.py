"""VV2. Custom cutting patterns on the Wardrobe 1.0 geometry primitives."""
from .core import grid,join,orb,path,unit,tube,TAU,seal
from .materials import rgb
from .couture import ermine as fluff
import numpy as np
from numpy import pi,sin,cos,exp

from functools import lru_cache

@lru_cache(maxsize=3)
def damask(res):
    # Acanthus repeat, rendered with tapered strokes and paired leaves.
    canvas=np.zeros((res,res))
    def brush(pt,r,intensity):
        x,y=pt*res;r*=res
        l=max(0,int(x-r-1));u=min(res,int(x+r+2))
        t=max(0,int(y-r-1));b=min(res,int(y+r+2))
        if l>=u or t>=b:return
        yy,xx=np.ogrid[t:b,l:u]
        area=canvas[t:b,l:u]
        np.maximum(area,np.clip(r+.52-np.hypot(xx-x,yy-y),0,1)*intensity,out=area)
    def draw(x,y,w,k=1):
        for i,p in enumerate(np.stack([x,y],1)):
            for xx in [p[0],1-p[0]]:brush(np.array([xx,p[1]]),w[i],k)
    def leaf(x,y,dx,dy,w,k=1):
        t=np.linspace(0,1,130)
        draw(x+dx*t+.16*dy*sin(t*pi),y+dy*t-.15*dx*sin(t*pi),w*sin(t*pi)**.82+.0007,k)
    t=np.linspace(0,1,800)
    for x,y,size,flip in [(.224,.54,.211,1),(.355,.278,.127,-1),(.114,.836,.091,1)]:
        a=(.525+flip*t*1.23)*TAU
        r=size*(1-.93*t)
        draw(x+cos(a)*r,y+sin(a)*r*(1.05 if size>.15 else 1),.0015+.008*(1-t)+.007*t**8)
        for d in [.055,.14,.265,.38,.59]:
            i=int(d*799)
            b=a[i];l=r[i];x0=x+cos(b)*l;y0=y+sin(b)*l
            leaf(x0,y0,size*.44*(cos(b)-flip*sin(b)),size*.43*(sin(b)+flip*cos(b)),size*.081,.97)
    draw(.5-.22*sin(t*pi*.91)**2,.96-.66*t,.003+.006*sin(pi*t))
    for x,y,dx,dy,w in [(.5,.44,-.045,-.31,.019),(.50,.48,-.09,-.175,.018),(.49,.78,-.046,-.18,.021),(.49,.88,-.19,-.15,.026),(.49,.91,-.157,-.036,.015),(.26,.33,-.12,-.18,.023),(.25,.34,-.185,-.092,.018),(.21,.32,-.03,-.115,.015),(.02,.52,.038,-.25,.011)]:
        leaf(x,y,dx,dy,w)
    for i in range(5):
        a=TAU*i/5
        leaf(.5,.12,.042*sin(a),.072*cos(a),.009)
    return canvas

def textile(kind,color,res,seed=8,accent='#c9d3e7'):
    x,y=np.meshgrid(np.arange(res)/res,np.arange(res)/res)
    X=x*TAU;Y=y*TAU
    c=rgb(color);a=rgb(accent)
    noise=np.random.default_rng(seed).normal(0,1,(res,res,1))
    def blend(c,l,f):return c+(l-c)*np.clip(f,0,1)[:,:,None]
    if kind=='vv_scroll':
        base=blend(c,a,.64*y**2.4)
        m=damask(res)
        crop=m[np.minimum(res-1,np.maximum(0,((y-.55)*res/.408).astype(int))),np.arange(res)[None,:]]
        crop*=((y>.55)&(y<.96))
        base=blend(base,rgb('#edf2fb'),np.roll(crop,2,axis=0)*.47)
        base=blend(base,rgb('#303e63'),crop*.89)
        base=blend(base,rgb('#465578'),(abs(y-.969)<.003)+(abs(y-.985)<.002))
        glint=.042*cos(2*X+.16*sin(Y))+.021*sin(5*X+Y)
    elif kind=='vv_damask':
        m=damask(res)
        mask=np.maximum(m,np.flip(m,axis=0)*.38)
        base=blend(c,a,mask*.72)
        base=blend(base,c*.72,np.roll(mask,2,axis=0)*(1-mask)*.48)
        glint=.085*cos(X+.3*sin(Y))+.04*cos(3*X-Y)
    elif kind=='vv_snow':
        m=damask(res)
        base=blend(c,a,.42*m)
        glint=.036*sin(X)*cos(Y)+.045*cos(4*X+sin(Y))
    elif kind=='vv_ermine':
        base=blend(c,rgb("#decfbf"),.21*(1-cos(Y))*.5+.08*sin(4*X+Y)**2)
        wind=X+.14*sin(Y*2+X)+.06*cos(Y*4+X*2)
        glint=.023*cos(5*wind)+.021*cos(9*wind-Y)+.022*sin(wind*21+Y)+.012*sin(wind*42+Y*3)+.011*cos(63*wind+Y)
    elif kind=='vv_blonde':
        xi=X+.025*sin(Y*2+X)
        base=c
        glint=.075*cos(2*xi)+.083*sin(3*xi)+.027*cos(17*xi)+.015*sin(53*xi)+.16*cos(Y+.07*sin(X*3))**24
    elif kind=='vv_fan':
        base=blend(c,a,y**1.2)
        m=damask(res)
        base=blend(base,rgb('#edf2fb'),m[:,np.arange(res)*4%res]*.95)
        glint=.05*cos(16*X)
    else:raise ValueError(kind)
    z=base*(1+glint[:,:,None])+noise*2
    return np.dstack([z,np.full_like(x,255)]).clip(0,255).astype('uint8')

def unitmesh(p,zscale=1):
    return grid(p,True)
def lathe(profile,n=40,roundness=1.,pleat=0,cx=0,cz=0):
    y,x,z=np.array(profile).T[:,:,None]
    a=np.linspace(0,TAU,n+1)[None,:]
    def sp(t):return np.sign(t)*np.abs(t)**roundness
    r=1+pleat*cos(10*a+.43*y)
    return grid(np.stack([cx+x*r*sp(sin(a)),y+a*0,cz-z*r*sp(cos(a))],2),True)
def cord(p,r=.05,n=18,facets=6,flat=1):
    return tube(path(p,n),r,facets,flat)
def ring(x,y,z,r,cx=0,n=40):
    a=np.linspace(0,TAU,n+1)
    return tube(np.stack([cx+x*sin(a),a*0+y,-z*cos(a)],1),r,6,closed=True)
def mount(center,size,back=False):
    x,y,z=center;sign=1 if back else -1
    yield 'silver',orb(center,np.array([.78,1,.37])*size,12,6)
    yield 'ice',orb([x,y,z+sign*.22*size],np.array([.57,.8,.31])*size,10,5,True)
    for j in range(8):
        a=TAU*j/8
        yield 'pearl',orb([x+.75*size*sin(a),y+.99*size*cos(a),z+sign*.12*size],.125*size,6,4)
def bow(x,y,z,w,h,mat='navy',back=False):
    face=1 if back else -1
    for side in [-1,1]:
        u,t=np.meshgrid(np.linspace(0,TAU,19),np.linspace(0,1,9))
        spread=(.12+.82*t**.78)
        p=np.stack([x+side*w*(.04+t-.11*t**3*cos(u)**2),y+h*(.58*t+spread*sin(u)*.75),z+face*(.37*h*cos(u)*spread-.15*t+.08*sin(3*u)*t)],2)
        yield mat,grid(p,True,side*face<0)
        yield 'deep',tube(p[-1],max(.017,w*.025),5,closed=True)
    yield mat,orb([x,y,z+face*.1],[w*.226,h*.39,.37*h])
    yield from mount([x,y,z+face*(.1+h*.30)],.251*h,back)
def ribbon(points,width,mat='navy'):
    v=path(points,16);t=np.linspace(0,1,16)[:,None];u=np.linspace(-1,1,8)[None]
    z=.1*cos(u*4+.7*t)+.12*t*u
    p=v[:,None]+np.stack([u*width*(.38+.15*t),-.39*np.abs(u)*t**8,z*width],2)
    yield mat,grid(p, reverse=v[0,2]>0)
    for j in [0,-1]:yield 'deep',tube(p[:,j],.021,5)
def skirt(train=0):
    # A softly gathered split redingote. Matching lining follows the same profile.
    def cut(a,t,extra):
        front=cos(a);back=np.maximum(0,-front)
        extension=train*back**2*t**2.35
        x=3.45+7.20*(1-(1-t)**1.49)
        z=2.27+5.43*(1-(1-t)**1.43)
        phase=14*a+.26*sin(5*a+1.95*t)+.42*sin(3*a-2*t)
        fold=(.44*cos(phase)-.162*cos(2*phase)+.105*sin(8*a))*(.26+.74*t**.65)
        w=fold+extra
        y=9.18+13.97*t+.18*t*t*sin(7*a+.42)+.13*cos(14*a)*t**4
        y=np.minimum(y+.25*extension,23.73)
        return np.stack([(x+w+extension*.29)*sin(a),y,-(z+.85*w+1.43*back*t**2)*front+extension],2)
    u,t=np.meshgrid(np.linspace(0,1,129),np.linspace(0,1,25))
    p=cut(TAU*u,t,-.24);p[:,:,1]+=.34*t
    yield 'ivory',grid(p,True)
    h=p[-1]
    r,v=np.meshgrid(np.linspace(0,TAU,len(h)),np.linspace(0,1,4))
    edges=h[None]+np.stack([(.098*cos(48*r)+.10)*sin(r)*v,.32*v+.094*cos(48*r)*v,-(.098*cos(48*r)+.10)*cos(r)*v],2)
    edges[:,:,1]=np.minimum(edges[:,:,1],23.93)+v*.013
    yield 'pearl',grid(edges,True)
    # Independent front opening. Separate repeats keep the ornament sharp at normal game scale.
    for i in range(8):
        u,t=np.meshgrid(np.linspace(0,1,17),np.linspace(0,1,27))
        notch=.094+.25*t**.93
        a=notch+(TAU-2*notch)*(i+u)/8
        p=cut(a,t,.102)
        yield 'scroll',grid(p)
        if i in (0,7):
            edge=p[:,0 if i==0 else -1]
            yield 'deep',tube(edge,.078,6)
            yield 'silver',tube(edge-[0,0,.06],.035,6)
        yield 'deep',tube(p[-1],.054,6)
        yield 'silver',tube(p[-1]+[0,.045,0],.024,5)

def bodice():
    prof=[[-.58,1.96,1.88],[-.04,2.74,2.13],[.66,4.25,2.38],[1.88,4.37,2.58],[3.64,4.1,2.62],[5.9,3.62,2.34],[8.25,3.35,2.23],[9.44,3.69,2.48]]
    yield 'brocade',lathe(prof,48,.75)
    collar=lathe([[-.65,2.19,2.12],[-.22,2.38,2.36],[.12,2.77,2.47]],36,.75,.027)
    yield 'ivory',collar
    # Bare neck rising from the collar.
    yield 'skin',seal(collar,36,.95)
    # Inset silk bib, V seams, pearls and frost pendant
    u,t=np.meshgrid(np.linspace(-1,1,19),np.linspace(0,1,16))
    p=np.stack([u*(1.86-.86*t),.07+6.99*t+.78*(1-abs(u))*t**4,-2.59-.226*sin(t*pi)+.11*t+.146*u*u],2)
    yield 'ivory',grid(p)
    for s in [-1,1]:
        edge=p[:,0 if s<0 else -1]
        yield 'navy',tube(edge,.086,7)
        yield 'silver',tube(edge-[0,0,.079],.032,6)
        yield 'silver',cord([[s*3.4,.75,-1.66],[s*2.82,3.1,-2.35],[s*2.4,6,-2.11],[s*1.45,8.99,-2.27]],.055)
        chain=path([[s*2.43,.16,-2.31],[s*1.65,1.21,-2.84],[0,1.98,-2.99]],10)
        yield 'silver',tube(chain,.033,5)
        for q in chain:yield 'pearl',orb(q,.084,6,4)
    yield from mount([0,1.96,-3.03],.59)
    for y in (3.36,4.31,5.26,6.21,7.16):
        yield 'silver',orb([0,y,-2.77],[.152,.152,.12],8,5)
        yield 'ice',orb([0,y,-2.88],[.095,.095,.055],7,4)
    yield 'navy',lathe([[8.14,3.52,2.48],[8.61,3.61,2.56],[9.39,3.95,2.72]],40,.72)
    for x,y,z in [(3.52,8.14,2.51),(3.94,9.39,2.74)]:yield 'silver',ring(x,y,z,.044)
    yield from mount([0,8.74,-2.69],.58)

def arm(side=1,glove=True):
    cx=side*5.95
    sleeve=lathe([[-.08,.22,.24],[.28,1.21,1.33],[1.12,1.42,1.53],[2.19,1.36,1.46],[3.33,1.2,1.27],[5.6,1.12,1.17],[6.6,1.14,1.16],[8.76,1.31,1.29],[9.35,1.46,1.36]],28,.74,.037,cx)
    yield 'brocade',sleeve
    yield 'brocade',seal(sleeve,28,.04,2)
    yield 'navy',lathe([[8.18,1.38,1.38],[8.64,1.44,1.4],[8.99,1.45,1.41]],24,.75,0,cx)
    yield 'silver',ring(1.44,8.48,1.42,.057,cx)
    a=np.linspace(0,TAU,37)
    yield 'fur',fluff(np.stack([cx+1.31*sin(a),9.28+.061*sin(a*6),-1.34*cos(a)],1),.398,44)
    yield 'ivory' if glove else 'skin',lathe([[9.08,.93,.94],[10.26,.92,.88],[10.59,.97,.91],[11.48,.935,.87],[11.86,.69,.64],[11.98,.035,.038]],24,.72,0,cx)
    if glove:
        yield 'silver',ring(.946,10.14,.916,.042,cx)
        yield 'ice',orb([cx,10.15,-.928],[.14,.17,.086],7,4,True)
def boot():
    yield 'deep',lathe([[11.88,1,1],[16,1.11,1.15],[19.98,.91,1],[22.47,.87,.98]],22)
    yield 'ivory',lathe([[20.58,1.09,1.15],[22.38,1.03,1.09],[22.93,1.16,1.29],[23.8,1.15,1.23]],24,.73)
    yield 'ivory',orb([0,23.22,-1.05],[1.15,.597,1.74],18,8)
    yield 'deep',orb([0,23.77,-.84],[1.18,.2,2.036],18,6)
    yield 'silver',ring(1.09,20.73,1.16,.066)
    yield 'ice',orb([0,22.58,-1.42],[.28,.24,.27],7,4,True)

def cape():
    # The shoulder stays fitted. The hem descends to a low continuous arc across the back.
    def shape(u,t):
        gap=.074+.43*t**1.63
        a=gap+(TAU-2*gap)*u
        front=cos(a)
        pleat=(.21*sin(12*a+.38*sin(5*a)+.62*t)+.094*cos(24*a))*(.13+.87*t)
        x=3.0+4.83*(1-(1-t)**6)+1.12*t**1.78
        z=2.73+1.08*(1-(1-t)**3)+1.37*t**2
        y=-.18+(8.46-1.8*front+1.38*cos(2*a)*t)*t+.16*cos(8*a)*t**2
        # A cutaway over the elbows leaves room for hand poses.
        y-=1.18*t**2*np.maximum(0,front)
        p=np.stack([(x+pleat)*sin(a),y,-(z+pleat)*front],2)
        return p
    for i in range(6):
        u,t=np.meshgrid(np.linspace(0,1,17),np.linspace(0,1,18))
        p=shape((i+u)/6,t)
        yield 'brocade',grid(p)
        yield 'silver',tube(p[:,-1],.032,5)
        yield 'deep',tube(p[-3],.06,6)
    u,t=np.meshgrid(np.linspace(0,1,97),np.linspace(0,1,18))
    p=shape(u,t)
    edge=np.vstack((p[:-1,0],p[-1],p[-2::-1,-1]))
    yield 'fur',fluff(edge,.796,255)
    for s in [-1,1]:
        # Rear ribbon pairs under the waves.
        yield from bow(s*3.06,7.21,4.72,1.23,.84,'navy',True)
        for d in [-1,1]:
            yield from ribbon([[s*3.06,7.31,4.81],[s*3.07+d*.33,8.34,4.87],[s*3.08+d*.51,9.69,5.09]],.69)
def collar():
    for s in [-1,1]:
        p=path([[0,.53,-3.37],[s*1.62,1.41,-3.66],[s*3.74,1.79,-3.35],[s*5.36,.95,-2.14],[s*4.15,.19,1.7],[s*2.7,.32,2.87],[0,.42,3.16]],34)
        yield 'fur',fluff(p,1.115,82)
    yield from bow(0,2.64,-4.48,2.04,1.41)
def ties():
    for s in [-1,1]:
        yield from ribbon([[0,2.91,-4.69],[s*.63,4.7,-4.49],[s*.68,6.24,-4.23],[s*1.19,7.97-.38*s,-4.3]],1.05)
def bonnet():
    # Swept U-shaped shell with padded lining, embroidered side panels and piped brim.
    def rim(w):
        v=path([[-4.67,-.72,-2.37],[-5.14,-3.63,-3.51],[-4.89,-6.78,-4.08],[-3.24,-8.72,-4.32],[0,-9.35,-4.44],[3.24,-8.72,-4.32],[4.89,-6.78,-4.08],[5.14,-3.63,-3.51],[4.67,-.72,-2.37]],w)
        return v
    r=rim(57);t=np.linspace(0,1,26)[:,None]
    x=r[None,:,0]*(1+.077*sin(t*pi)-.14*t**4)
    y=r[None,:,1]-.48*sin(t*pi)+.67*t**4
    z=r[None,:,2]*(1-t)+(4.75-.6*(r[None,:,1]+9.35)/9)*t
    p=np.stack((x,y,z),axis=2)
    yield 'brocade',grid(p,reverse=True)
    yield 'fur',fluff(r,.739,154)
    yield 'fur',fluff(p[-1],.48,84)
    for row in [3,4,18,20]:yield 'silver' if row in (4,18) else 'navy',tube(p[row],.058,6)
    for j in [0,-1]:
        yield 'fur',fluff(p[:,j],.56,42)
        s=1 if j==-1 else -1
        # Faceted pearl side clasps with narrow satin ties at each temple.
        for rad,mat in [(.7,'navy'),(.57,'silver'),(.45,'ice')]:
            yield mat,orb([s*(5.67+.32*(.7-rad)),-3.25,-.63],[.24,rad*1.25,rad],12,6,mat=='ice')
        for k in range(10):
            yield 'pearl',orb([s*5.82,-3.25+.83*sin(k*TAU/10),-.63+.68*cos(k*TAU/10)],.119,7,4)
        yield 'navy',cord([[s*4.72,-1.04,-2.42],[s*4.0,-.36,-3.53],[s*2.43,.19,-4.16],[0,.44,-4.36]],.137,23,8,.6)
    yield from bow(0,.45,-4.51,.87,.53)
def bangs():
    for side in [-1,1]:
        for j in range(3):
            q=[[-1.12+.17*j,-8.07,-3.71],[-.53+side*.78,-7.93+.29*j,-4.39],
               [side*2.48,-7.21+.28*j,-4.3],[side*3.7,-5.23+.33*j,-4.06],
               [side*4.19,-4.1+.22*j,-3.16]]
            if side>0:
                q[1][1]+=.18;q[2][1]+=.43;q[2][0]-=.34
            yield ('honey' if j==1 else 'flax'),cord(q,[.11,.34,.31,.24,.018],19,8,.71)
def wisps():
    for s in [-1,1]:
        yield 'flax',cord([[s*3.36,-5.83,-3.52],[s*3.61,-3.93,-3.81],[s*3.41,-2.61,-3.97],[s*3.93,-1.65,-4.15],[s*3.66,-.34,-4.15],[s*3.25,.46,-4.41],[s*3.58,1.2,-4.62]], [.2,.185,.114,.08,.005],29,8,.71)
def waves(outer=True):
    # Three depth planes with an off-centre part and independently tapered S waves.
    for layer,count in [(0,7),(1,6),(2,4)]:
        for k in range(count):
            t=np.linspace(0,1,28);b=k-(count-1)*.5
            phase=b*.57+layer*.87
            s=b/max(.5,(count-1)/2)
            length=(13.02 if outer else 15.56)-.89*layer-1.13*abs(s)+.77*cos(k*5+layer)
            y=-5.65+t*length
            m=t**.71
            x=s*(3.63+1.8*m-layer*.32)+(.36+.74*m)*sin(phase+t*TAU*1.76)+.28*t*cos(8*t)
            z=3.62-abs(s)*1.34+layer*.48+(.76+1.22*outer)*np.minimum(1,t*2.55)+.36*sin(phase+t*TAU*1.85)+.85*t**2
            z+=.47*t*(1-s*s)
            q=np.stack((x,y,z),1)
            radius=[.31,.94,1.04,.93,.83,.73,.49,.016]
            if layer==2:radius=np.array(radius)*.75
            yield ['honey','flax','flax'][layer],tube(q,radius,11,.69,twist=.5*sin(k))
            if layer:
                q[:,2]+=.43
                q[:,0]+=.29*cos(phase+t*11)
                yield 'flax',tube(q,[.09,.25,.18,.16,.012],6,.74)
def fan():
    for i in range(16):
        u,t=np.meshgrid(np.linspace(0,1,7),np.linspace(0,1,7))
        a=-1+(i+u)/8
        z=-.086*cos(u*TAU)
        radius=1.4+t*(3.67+.25*sin(pi*u))
        p=np.stack([a,-radius,z],2)
        m=grid(p,reverse=True);m.vertices[:,3]=(a.ravel()+1)*.5
        yield 'fan',m
        for y,r,mat in [(1.53,.135,'silver'),(4.81,.09,'navy'),(5.06,.122,'ivory'),(5.176,.046,'silver')]:
            e=np.stack([a[0],-y-.23*sin(pi*u[0])*(y>3),z[0]-.021],1)
            yield mat,grid([e,e-[0,r,0]],reverse=True)
        v=(i+.5)/8-1
        yield 'silver',grid([[[v-.017*d,-h,-.116],[v+.017*d,-h,-.116]] for d,h in [(.03,4.03),(1.,4.43),(.04,4.73)]],reverse=True)
    for a in np.linspace(-1,1,17):
        yield 'silver',grid([[[a-w,-h,-.092],[a+w,-h,-.092]] for h,w in [(.02,.012),(1.68,.014),(4.9,.005),(5.17,.009)]],reverse=True)
    for a in [-1,1]:
        yield 'navy',grid([[[a-.019,-h,-.113],[a+.019,-h,-.113]] for h in [.01,5.18]],reverse=True)
def handle():
    yield 'silver',lathe([[-.25,.04,.04],[0,.31,.27],[.4,.16,.14],[1.35,.14,.14],[1.56,.28,.23],[1.78,.02,.02]],12)
    yield 'ice',orb([0,.024,-.23],[.228,.228,.15],10,6,True)

parts=dict(skirt=skirt,bodice=bodice,arm=arm,boot=boot,cape=cape,collar=collar,ties=ties,bonnet=bonnet,bangs=bangs,wisps=wisps,waves=waves,fan=fan,handle=handle)

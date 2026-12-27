"""PV2. Folded satin, a crystal neckline and layered star-field skirts."""
import numpy as np
from numpy import sin,cos,exp,pi
from .core import TAU,grid,path,unit,tube,orb,seal
from .winter import lathe,cord,ring,boot,fan as ribs,handle as pivot
from .penelope import lock
from .court import scalp,bun,bangs,curls,wisps,brush
from .materials import rgb

def noise(rng,x,y,n):
    knots=rng.normal(size=(n,n))
    a=x*n;b=y*n
    i=np.floor(a).astype(int);j=np.floor(b).astype(int)
    def fade(u):return u*u*(3-2*u)
    u=fade(a-i);v=fade(b-j)
    def row(j):return knots[j%n,i%n]*(1-u)+knots[j%n,(i+1)%n]*u
    return row(j)*(1-v)+row(j+1)*v

def dust(img,rng,amount,region):
    size=len(img)
    y,x=(rng.random((2,amount))*size).astype(int)
    power=rng.uniform(.19,1.07,amount)**1.35*region[y,x]
    hue=np.array([[218,229,255],[255,251,239],[251,198,254],[161,194,249]])[rng.integers(4,size=amount)]
    np.add.at(img,(y,x),power[:,None]*hue)
    for i in range(0,amount,33):
        if power[i]<.11:continue
        r=3 if i%4 else 7
        u,v=np.mgrid[-r:r+1,-r:r+1]
        w=.9*exp(-(u*u+v*v)/1.21)+.32*exp(-.13*(u*u+v*v))
        if r==7:w+=.6*exp(-.55*(abs(u)+abs(v))-.95*abs(u*v))
        img[(y[i]+v)%size,(x[i]+u)%size]+=w[:,:,None]*power[i]*hue[i]
    return img

# Keep the base glove tile for the shoes. Two dedicated cuts share tile eight.
def embroidery(mesh,gauntlet=False):
    v=mesh.vertices
    v[:,3]=(.608+.392*v[:,3]) if gauntlet else .592*v[:,3]
    if gauntlet:v[:,4]=np.clip((v[:,1]-4.71)/7.23,0,1)
    return 'velvet',mesh

def brocade(x,y,cloth,rng):
    from .winter import damask
    def bell(v,w):return exp(-(v/w)**2)
    def motif(u,v):
        stamp=damask(192)
        return stamp[(192*v).astype(int)%192,(192*u).astype(int)%192]
    # Silk ribs and relief on the front and back of the bodice.
    u=np.clip(x/.592,0,1)
    a=TAU*u
    w=abs(u-.5)
    roll=cos(5*a+.45*sin(5*y))
    shine=(.5+.5*roll)**6
    base=cloth*(.92+.13*roll+.14*cos(2*a)+.29*shine)[...,None]
    vine=motif(5*u,3*y+.25*cos(5*a))
    center=motif(3*u,1.57*y+.05)
    relief=(.84*vine+.69*center*bell(w,.148))*(1-.73*y*y)
    ribs=bell(w-.192-.022*cos(6*y),.006)+bell(w-.32-.011*sin(5*y),.006)
    satin=bell(w-.24-.04*cos(3*y),.023)
    base+=relief[...,None]*[22,21,36]+satin[...,None]*[8,9,17]+ribs[...,None]*[15,15,29]
    base-=np.roll(relief,1,axis=0)[...,None]*[6,6,9]
    # Maintain the taper of existing stardust towards the waist.
    base=dust(base,rng,4900,np.clip(.064+.89*bell(y-.085,.132)+.54*bell(w,.087)*bell(y-.16,.28),0,1))
    # Embroidered opera gloves with scrolling leaves, a scalloped edge and
    # small silver flower centres. A single opaque pass also works with shaders.
    u=np.clip((x-.608)/.392,0,1)
    a=u*TAU
    phase=4*a
    cuff=.112+.038*cos(phase)
    vine=motif(4*u+.5,3.3*y+.32*cos(phase))
    petal=motif(3*u+.5,3.3*y+.13)
    lower=.64-.039*cos(phase)
    fade=.19+.77*bell(y-.14,.17)+.4*bell(y-.61,.12)
    net=(np.maximum(abs(cos(14*a+58*y)),abs(cos(14*a-58*y)))**11)
    stitch=bell(y-cuff,.006)+.52*bell(y-cuff-.017,.004)+.64*bell(y-lower,.005)
    petalX=sin(phase)*.225
    petalY=(y-.202-.029*cos(phase))*2.8
    rad=np.hypot(petalX,petalY)
    flower=bell(rad-.091-.038*cos(5*np.arctan2(petalY,petalX)),.017)
    bead=bell(rad,.035)
    silk=.89+.087*cos(3*a+.56*sin(5*y))+.16*(.5+.5*cos(3*a+.27))**9
    arm=rgb('#282545')*silk[...,None]+bell(y-.93,.145)[...,None]*[15,14,23]
    thread=(.23*net+vine*.78+petal*.33)*fade
    arm+=thread[...,None]*[43,42,59]+flower[...,None]*[44,42,65]
    arm+=(.68*stitch+bead)[...,None]*[107,113,138]
    return np.where(x[...,None]<.60,base,arm)

def textile(kind,res,color):
    y,x=np.mgrid[:res,:res]/res
    X=x*TAU;Y=y*TAU
    rng=np.random.default_rng(150+sum(map(ord,kind)))
    cloth=rgb(color);alpha=np.ones_like(y)
    def bell(t,w):return exp(-(t/w)**2)
    wave=3*X+.71*cos(2*X+.5*Y)+.63*sin(Y+X)
    ripple=.91+.145*cos(wave)+.21*np.maximum(0,cos(wave+.37))**9+.054*sin(9*X+.4*Y)
    if kind=='sky_brush':
        img=brush(x,y,cloth)
    elif kind in ('sky_cosmos','sky_mist','sky_midnight'):
        u=x+.042*cos(Y*.89+X)+.012*cos(3*X+2*Y)
        v=y+.115*sin(X+.36*Y)+.033*cos(3*X)
        clouds=sum(noise(rng,u,v,j)*k for j,k in [(4,.36),(8,.21),(17,.18),(38,.13),(72,.099),(140,.079)])
        b=np.clip(.63+.58*clouds,0,1.37)
        if kind=='sky_cosmos':
            band=bell(y-.77+.072*sin(2*X)+.045*clouds,.23)
            base=[24,25,53];a=[43,64,133];c=[49,36,56];stars=4200
        elif kind=='sky_mist':
            band=bell(y-.89+.05*sin(X+.5)+.05*clouds,.274)
            base=[35,33,65];a=[80,75,152];c=[133,75,108];stars=5900
        else:
            band=.51*bell(y-.97+.074*cos(2*X),.216)
            base=[10,12,27];a=[46,42,99];c=[52,32,55];stars=2850
        img=cloth+y[...,None]**1.25*base+(band*b)[...,None]*a
        img+=np.clip((y-.65)*2.6+.35*clouds,0,1)[...,None]*c
        img+=((b**3)*band*.47)[...,None]*[70,67,76]
        img*=ripple[...,None]
        img=dust(img,rng,stars,np.clip(.11+1.04*y**1.48+.38*band+.18*clouds,0,1))
    elif kind=='sky_velvet':
        img=brocade(x,y,cloth,rng)
    elif kind=='sky_gem':
        v=np.maximum(0,cos(X+.84*sin(Y)))**8
        img=cloth*(.84+.21*sin(2*X)+.14*cos(Y))[...,None]+v[...,None]*[61,122,111]
    elif kind=='sky_fan':
        p=16*x%1-.5
        d=np.hypot(p,(y-.816)*3)
        petals=cos(8*np.arctan2(3*(y-.816),p))
        thread=bell(d-.202-.087*petals,.031)+bell(y-.697-.046*cos(16*X),.011)+bell(y-.957,.018)
        net=np.maximum(abs(cos(53*X+14*Y)),abs(cos(53*X-14*Y)))**9
        img=cloth+(y**1.64)[...,None]*[75,61,123]
        img=dust(img,rng,1950,.8*alpha)
        img+=np.minimum(1,thread)[...,None]*[149,165,188]
        alpha=np.where(y<.64,1,.08+.35*net+.84*thread)
    else:
        img=cloth*(.94+.097*cos(wave)+.155*np.maximum(cos(wave+.2),0)**7)[...,None]
        if kind=='sky_glove':
            img+=bell(y-.84,.22)[...,None]*[19,20,31]
        else: img+=y[...,None]*[29,22,23]
    return np.dstack((img,255*alpha)).clip(0,255).astype('uint8')

def gem(q,r,mat='pearl',dim=(1,1,1),cut=False):
    return mat,orb(q,np.array(dim)*r,8 if cut else 9,5 if cut else 6,cut)

def sparkle(q,r,normal):
    # Four diamonds in the local fabric plane, wound to the surface normal.
    n=unit(np.array(normal,float));b=unit(np.cross(n,[0,1,0]));v=unit(np.cross(b,n))
    a=np.linspace(0,TAU,9)
    k=np.array([1,.195,.77,.195,1,.195,.77,.195,1])
    p=np.asarray(q)+.066*n
    edge=p+r*k[:,None]*(cos(a)[:,None]*v+sin(a)[:,None]*b)
    # Split the concave silhouette into four planar quadrants.
    verts=np.array([p,*edge[:8]])
    from .core import Mesh
    f=np.array([[0,1+(i+7)%8,i+1,i+2] for i in range(0,8,2)])
    return 'pearl',Mesh(np.column_stack([verts,np.full((9,2),.46),np.tile(n,(9,1))]),f)

def chain(points,beads=6,r=.063,mat='pearl',wire=.027):
    q=path(points,2*beads+1)
    yield 'silver',tube(q,wire,5)
    for j in range(1,len(q),2):
        yield mat,orb(q[j],r,6,4)

def comb():
    yield 'silver',cord([[1.27,-10.12,.51],[2.45,-9.48,1.34],[3.36,-8.23,2.13]],.065,17,6)
    for j in range(6):
        t=j/5
        q=[1.84+1.52*t,-9.98+1.71*t,1.16+.98*t]
        yield gem(q,.24 if j!=2 else .34,'silver',(1,1.5,.78),True)
        yield gem(np.array(q)+[.12,-.094,-.137],.153)
        yield gem(np.array(q)+[.28,-.39,.13],.104)

def drops():
    for s in (-1,1):
        yield gem([s*4.04,-2.03,-2.82],.128,'silver',cut=True)
        yield 'silver',cord([[s*4.04,-1.96,-2.84],[s*4.17,-1.57,-2.96],[s*4.18,-1.18,-3.06]],.037,9,5)
        yield gem([s*4.16,-1.48,-2.95],.094)
        yield gem([s*4.18,-1.02,-3.11],.244,'rose',(1,1.24,1))
        yield gem([s*4.14,-1.116,-3.34],.067)

def pearls():
    yield 'silver',ring(2.42,.43,2.26,.07)
    for j in range(30):
        a=j*TAU/30
        yield gem([2.42*sin(a),.413+.044*cos(a),-2.26*cos(a)],.164 if j%2 else .206,'pearl' if j%2 else 'silver',(1,1.14,1),j%2==0)
    yield gem([0,.7,-2.37],.36,'silver',(1,1,.66),True)
    yield gem([0,.72,-2.57],.297,'rose')
    yield gem([-.072,.619,-2.843],.076)
    for k in range(3):
        yield gem([0,3.41+.82*k,2.89-.13*k],.141,'silver',(1,1.41,.91),True)

def pendant():
    for s in [-1,1]:
        yield 'silver',cord([[0,1.87,-2.64],[s*1.71,1.12,-2.38],[s*2.53,.57,-1.65],[s*2.36,.44,.32],[s*1.86,.39,1.83],[0,.56,2.31]],.028,30,5)
    yield gem([0,1.83,-2.67],.106,'silver')
    a=np.linspace(0,TAU,13)
    r=np.where(np.arange(13)%2==0,.48,.187)
    p=np.stack([sin(a)*r,2.31-1.1*cos(a)*r,-2.69+0*a],1)
    yield 'silver',grid([p,.05*p+.95*np.array([0,2.31,-2.91])],True)
    yield gem([0,2.31,-2.91],.139,'pearl',cut=True)

def torso(a,t):
    f=cos(a);s=sin(a)
    arch=3.05+.61*np.maximum(f,0)**16-.49*abs(sin(2*a))**1.45+.14*np.minimum(f,0)
    y=arch+(9.56+.44*f**12-arch)*t
    x=np.interp(y,[2,3.84,5.15,7.99,9.25,10],[4.25,4.29,3.96,3.14,3.41,3.67])
    z=np.interp(y,[2,3.84,5.15,7.99,9.25,10],[2.55,2.76,2.57,2.14,2.33,2.53])
    return np.stack([x*np.sign(s)*abs(s)**.79,y,-z*np.sign(f)*abs(f)**.73],-1)

def corset():
    chest=lathe([[-.71,1.93,1.73],[.27,2.25,2.01],[.74,3.91,2.09],[1.16,4.93,2.21],[2.49,4.67,2.39],[3.76,4.12,2.45]],46,.72)
    yield 'skin',chest
    # The updo exposes the top of the neck when the head tilts.
    yield 'skin',seal(chest,46,.95)
    for s in [-1,1]:
        a,t=np.meshgrid(np.linspace(-.5*pi,.5*pi,45)+(0 if s==1 else pi),np.linspace(0,1,23))
        p=torso(a,t)
        yield embroidery(grid(p))
        yield 'silver',tube(p[0],.043,5)
        # Curved boning fitted to the shell. The highlights narrow at the waist.
        for sign in (-1,1):
            v=np.linspace(.036,.978,24)
            angle=sign*(.55+.105*cos(v*4.17)-.07*v)+(0 if s==1 else pi)
            for delta,r,mat in [(0,.061,'midnight'),(.028,.023,'glove')]:
                k=torso(angle+sign*delta,v)
                k[:,[0,2]]*=1.009
                yield mat,tube(k,r,6)
    # Off-shoulder neckline facing and dipping front crystal seam.
    for side in (-1,1):
        u,v=np.meshgrid(np.linspace(0,1,29),np.linspace(0,1,8))
        x=.085+4.84*u
        y=3.59-1.55*u**.56-.29*sin(pi*u)+(.67+.39*u)*v
        z=-2.73+.77*u**5-.129*sin(pi*v)-.031*sin(3*pi*v)
        # A rolled satin fold radiates towards the shoulder. The inset leaves
        # the original crystal swags and animated star positions exposed.
        b=.55+.43*v-.28*(1-u)**3
        fold=3.59-1.55*u**.56-.29*sin(pi*u)+(.67+.39*u)*b
        depth=-2.73+.77*u**5-.129*sin(pi*b)-.031*sin(3*pi*b)
        depth-=.013+.067*sin(pi*v)*(.32+.68*u)
        strip=np.stack([side*x,fold,depth],2)
        yield 'glove',grid(strip,reverse=side<0)
        yield 'glove',tube(strip[0],.036,6)
        yield 'midnight',tube(strip[-1],.051,6)
        yield 'midnight',grid(np.stack([side*x,y,z],2),reverse=side<0)
        yield 'silver',tube(np.stack([side*x[0],y[0],z[0]],1),.049,5)
        # Scatter small cut stones on the facing, tapering into the point.
        for i in range(12):
            k=(i+.4)/12
            yield gem([side*(.25+2.74*k),3.86-1.2*k+.091*sin(14*k),-2.93+.31*k**5],.092+.042*sin(i*2.41),'silver' if i%4 else 'rose',(.81,1.23,.62),True)
        yield from chain([[side*1.41,2.65,-2.79],[side*2.67,3.06,-2.92],[side*3.67,2.76,-2.69],[side*4.49,1.92,-2.01]],10,.062)
        yield from chain([[side*.31,3.53,-2.84],[side*2.14,3.54,-3.01],[side*3.17,2.43,-2.79]],8,.054)
        yield from chain([[0,2.94,2.72],[side*1.54,3.58,2.79],[side*3.02,3.21,2.52],[side*4.49,2.24,1.61]],13,.062)
        yield from chain([[side*4.27,2.95,1.74],[side*3.57,3.54,2.42],[side*1.88,3.61,2.74],[0,2.82,2.71]],10,.048)
        # Fine herringbone appliqué on the pointed insert.
        q=path([[side*1.33,3.15,-2.89],[side*.61,4.08,-2.87],[0,5.64,-2.56]],23)
        yield 'silver',tube(q,.029,5)
        q[:,0]+=side*np.linspace(.22,.03,len(q))
        q[:,2]+=.034
        yield 'glove',tube(q,.047,6)
        for i in range(5):
            v=i/4
            x0=.7-.52*v
            y0=3.87+1.29*v
            z0=-2.928+.26*v
            tip=[side*(x0+.33-.125*v),y0-.048,z0+.074]
            start=[side*x0,y0+.29,z0+.04]
            yield 'glove',lock([start,[side*(x0+.143),y0+.149,z0],tip],[.005,.108,.004],8,[1,1,0],.36,sides=6)
            yield gem([side*x0,y0+.14,z0],.051,'silver',(.73,1.31,.61),True)
    for s in (-1,1):
        # A continuous folded back collar underneath the crossing swags.
        t,u=np.meshgrid(np.linspace(0,1,7),np.linspace(0,1,22),indexing='ij')
        x=s*u*5.44
        y=2.74-.79*u*u+.92*t
        z=2.66-1.08*u**5+.09*sin(pi*t)
        yield 'midnight',grid(np.stack([x,y,z],2),reverse=s>0)
        yield 'silver',tube(np.stack([x[0],y[0],z[0]],1),.04,5)
    yield gem([0,3.55,-2.89],.222,'pearl',(.71,1.7,.68),True)
    yield gem([0,5.57,-2.58],.104,'silver',(1,1.6,.92),True)

def buststars():
    for s in (-1,1):
        for x,y,z,r in [(.51,3.77,-2.96,.16),(.91,3.24,-2.94,.104),(1.52,2.89,-2.94,.149),(1.98,3.11,-2.97,.072),(2.66,2.47,-2.86,.121),(3.18,2.73,-2.71,.118),(.24,4.53,-2.75,.11)]:
            yield sparkle([s*x,y,z],r,[0,0,-1])

def arm(side=1,glove=False):
    s=side;cx=5.95*s
    upper=lathe([[.66,.108,.17],[.84,.87,1.0],[1.18,1.33,1.34],[1.91,1.45,1.43],[3.43,1.26,1.3],[4.89,1.078,1.14]],30,.77,0,cx)
    yield 'skin',upper
    yield 'skin',seal(upper,30,.02,2)
    # A soft shoulder inset covers the hinge while the arm swings.
    yield 'skin',orb([cx-s*.94,1.58,0],[1.02,.73,1.17],16,7)
    # Folded cuff with a straight top edge and scalloped lower chain.
    a,t=np.meshgrid(np.linspace(0,TAU,41),np.linspace(0,1,9))
    h=1.95-.37*s*sin(a)+1.07*t+.11*sin(2*a)*t
    r=1.64+.08*t+.081*sin(t*pi)
    p=np.stack([cx+r*sin(a),h,-r*cos(a)],2)
    yield 'midnight',grid(p,True)
    yield 'silver',tube(p[0],.037,5,closed=True)
    yield embroidery(tube(p[-1],.072,6,closed=True))
    for j in range(4):
        b=np.linspace(j*pi/2,(j+1)*pi/2,11)
        q=np.stack([cx+1.81*sin(b),2.81-.31*s*sin(b)+.86*abs(sin(2*b)),-1.81*cos(b)],1)
        yield from chain(q,7,.068)
    yield from chain([[cx-s*1.59,2.04,-.81],[cx-s*.96,2.66,-1.69],[cx+s*.67,2.75,-1.86],[cx+s*1.66,1.93,-.86]],10,.057)
    forearm=lathe([[4.71,1.154,1.205],[5.69,1.03,1.06],[6.58,1.086,1.134],[8.21,.948,.988],[9.94,.799,.83],[10.38,.83,.86],[11.32,.893,.89],[11.87,.62,.63],[11.94,.02,.03]],26,.77,0,cx)
    yield embroidery(forearm,True) if glove else ('skin',forearm)
    if glove:
        a=np.linspace(0,TAU,65)
        h=4.84+.112*(1-cos(8*a))
        def edge(t):return np.sign(t)*abs(t)**.77
        yield 'glove',tube(np.stack([cx+1.16*edge(sin(a)),h,-1.208*edge(cos(a))],1),.034,5,closed=True)
        yield 'midnight',ring(1.152,4.79,1.198,.069,cx)
        yield 'silver',ring(1.151,4.75,1.196,.03,cx)
    if side==1:
        yield 'ribbon',lathe([[9.48,.921,.939],[9.75,.901,.913],[9.85,.883,.901]],26,.77,0,cx)
        for sign in (-1,1):
            yield 'ribbon',cord([[cx+.63,9.77,-.59],[cx+.83+sign*.54,9.3,-.819],[cx+.76+sign*.67,9.64,-.86],[cx+.65,9.77,-.63]],[.068,.159,.117,.047],15,6,.43)
        yield gem([cx+.63,9.77,-.68],.19)

def tails():
    for s in [-1,1]:
        t,u=np.meshgrid(np.linspace(0,1,25),np.linspace(-1,1,4),indexing='ij')
        x=6.58+s*(.52*t+.231*sin(7*t))+.196*u*(.58+.42*t)
        y=9.78+(4.64+s*.73)*t-.194*abs(u)*t**7
        z=-.69-.83*t-.39*sin(t*pi)+.103*u*cos(6*t)
        p=np.stack([x,y,z],2)
        yield 'ribbon',grid(p)
        yield 'pearl',tube(p[:,0],.021,4)

def shoes():
    for m,p in boot():yield dict(deep='midnight',ivory='glove',silver='silver',ice='rose')[m],p
def fan():
    for m,p in ribs():yield dict(silver='silver',navy='midnight',ivory='lining',fan='fan')[m],p
    for j in range(8):
        x=-.875+.25*j;y=-3.54+.241*cos(3*j)
        a=np.linspace(0,TAU,9)
        r=np.where(np.arange(9)%2==0,1,.207)
        q=np.stack([x+.063*r*sin(a),y+.347*r*cos(a),0*a-.127],1)
        yield 'pearl',grid([q,q*.03+.97*np.array([x,y,-.14])],True)
        if j:
            yield 'silver',grid([[[x-.25,prev,-.123],[x,y,-.123]],[[x-.25,prev+.029,-.123],[x,y+.029,-.123]]])
        prev=y
def handle():
    for m,p in pivot():yield 'silver' if m=='silver' else 'rose',p

def silhouette(a,h,depth,train):
    d=np.clip((h-9.15)/14.31,0,1)
    back=np.maximum(0,-cos(a))
    train=back**2.4*(1.31+train)*d**2.46
    pleat=12*a+.63*sin(4*a+2*d)+.24*cos(6*a-3*d)
    fold=(.47*cos(pleat)-.14*sin(2*pleat)+.19*cos(7*a-3.44*d)+.11*sin(5*a))*(.19+.81*d**.6)
    rx=3.19+7.38*(.52*d+.48*d**1.41)+fold+depth+.128*train
    rz=2.17+5.68*d**.89+1.03*back*d+depth*.91+.78*fold
    return np.stack([rx*sin(a),np.minimum(23.79,h+.022*train),-rz*cos(a)+train],axis=-1)

def skirt(tier=0,train=0,stars=False):
    if tier==3:
        yield from falls(train)
        return
    rng=np.random.default_rng(150+tier)
    # Rectangular cuts sample different regions of a continuous sky. The top skirt
    # opens over the back while the front falls lower on the wearer's left.
    for j in range(4):
        u,t=np.meshgrid(np.linspace(0,1,29),np.linspace(0,1,25))
        sweep=((j+u)/4-.5)*2
        gap=[0,.295,.47][tier]*t**.79
        a=sweep*(pi-gap)+.085*t*sin(sweep*pi)+.097*tier*t*(1-sweep*sweep)
        if tier==0:
            hem=23.39+.127*sin(7*a)+.14*cos(5*a+.47)
            off=.017
        elif tier==1:
            hem=21.35+.97*sin(a+.41)+.33*cos(3*a)+.096*sin(6*a)
            off=.15+.66*t
        else:
            hem=19.19+2.19*sin(a+.23)+.54*sin(a*3-.57)+.11*cos(7*a)-1.42*np.maximum(0,-cos(a))
            off=.291+1.26*t+.42*sin(t*pi)*cos(6*a+2*t)+.42*t**3*sin(5*a+.4)
        y=9.22+(hem-9.22)*t
        p=silhouette(a,y,off,train)
        if stars:
            # Inlays use the actual grid vertices, with matching motion settings.
            for k in range([10,9,16][tier]):
                row=rng.integers([21,20,9][tier],24)
                col=rng.integers(1,28)
                n=unit(np.cross(p[row+1,col]-p[row-1,col],p[row,col+1]-p[row,col-1]))
                yield sparkle(p[row,col],rng.uniform(.113,.31) if k%5 else .401,n)
            continue
        yield ['mist','midnight','cosmos'][tier],grid(p)
        yield 'midnight',tube(p[-1],.039,5)
        if tier==0:
            yield 'lining',tube(p[-1]+[0,-.077,0],.024,4)
        else:
            # Rolled pale selvage shows under the dark outer fold.
            edge=a[-1:];z=np.linspace(0,1,5)[:,None]
            lip=silhouette(edge,hem[-1:]+.41*z-.077*z*z,off[-1:]-.62*z+.17*sin(pi*z),train)
            yield 'lining',grid(lip)
            if j in (0,3):
                k=0 if j==0 else -1
                yield 'midnight',tube(p[:,k],.052,5)

def falls(train):
    # A folded centre-back godet with alternating turned linings.
    for j in range(4):
        u,t=np.meshgrid(np.linspace(0,1,33),np.linspace(0,1,14))
        s=(-1)**j
        top=10.12+2.59*j
        a=pi+(u-.5)*(.53+.092*j+.14*t)+s*(.067*cos(pi*t)+.072*sin(pi*u))
        y=top+t*(3.59-.21*j)+s*(u-.5)*(2.41-.09*j)+.31*sin(u*pi*2+.33*j)
        y=np.minimum(22.79,y+.32*sin(pi*u)*t)
        loft=.61+.12*j+.95*t+(.65+.26*j)*sin(pi*u)**1.34+.24*cos(2*u*pi+t)-.71*(2*u-1)**6
        p=silhouette(a,y,loft,train)
        yield 'cosmos' if j%2==0 else 'midnight',grid(p)
        # Flipped hem follows the contour all the way back into the pleat.
        a0=a[-1:];h0=y[-1:]
        q=np.linspace(0,1,11)[:,None]
        p=silhouette(a0+.028*s*q,np.minimum(23.61,h0+q*(1.95+.39*cos(u[-1:]*TAU))),
                     loft[-1:]+.18*sin(pi*q)-.98*q,train)
        yield 'lining',grid(p)
        yield 'midnight',tube(p[0],.057,5)

parts=dict(scalp=scalp,bangs=bangs,bun=bun,curls=curls,wisps=wisps,comb=comb,drops=drops,
           corset=corset,pearls=pearls,pendant=pendant,buststars=buststars,arm=arm,tails=tails,
           skirt=skirt,shoes=shoes,fan=fan,handle=handle)

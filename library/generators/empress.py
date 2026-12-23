"""SV1. The Crimson Empress: wrapped bodice, banked flounces, two black hairstyles and a lacquer headpiece."""
import numpy as np
from numpy import sin,cos,exp,pi
from .core import TAU,Mesh,grid,path,unit,tube,orb,seal
from .winter import lathe,boot
from .penelope import lock,head,face
from .court import scalp
from .accused import torso,strand,put
from .materials import rgb

def bell(t,w):return exp(-(t/w)**2)
def ease(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)

# ---------------------------------------------------------------- face
def portrait(n,color,closed):
    """A new face on the shared eight-pixel square: long red eyes, level lids and a still mouth."""
    y,x=np.mgrid[:n,:n]/(n-1)
    X=(x-.5)*8;Y=y*8;a=abs(X)
    def mix(c,b,t):return c+(b-c)*np.clip(t,0,1)[...,None]
    base=mix(rgb(color),rgb('#cf9ba4'),.22*(a/4)**4+.30*(1-y)**3+.20*y**14)
    def paint(c,t):
        nonlocal base
        base=mix(base,rgb(c) if isinstance(c,str) else c,t)
    def spot(dx,dy,w,h):return exp(-(dx/w)**2-(dy/h)**2)
    def cut(t):return np.clip(.5+t*62,0,1)
    def stroke(y0,start,end,weight,tint,opacity=1,taper=.57):
        t=np.clip((a-start)/(end-start),0,1)
        paint(tint,opacity*cut(weight*sin(t*pi)**taper-abs(Y-y0))*cut(a-start)*cut(end-a))
    # Cool shade under the fringe, a trace of warmth on the cheek, a clean lit nose bridge.
    paint('#c79aa8',.30*bell(Y-3.35,.62))
    paint('#d98a90',.17*spot(a-2.45,Y-5.66,.95,.36))
    paint('#fff6f0',.42*spot(X+.03,Y-5.45,.13,.42))
    paint('#c58c8c',.34*spot(X-.19,Y-5.62,.10,.34))
    paint('#a9646b',.50*spot(a-.10,Y-5.99,.085,.022))
    paint('#fffaf4',.80*spot(X+.03,Y-5.82,.075,.075))
    # Small closed mouth: dark rose, deeper upper lip, corners level.
    s=a/.60;up=6.60+.018*cos(8.5*a)-.012*s*s
    top=up-.105*np.maximum(0,1-s*s)**.8*(1-.34*bell(a,.085));bot=up+.150*np.maximum(0,1-(s/.86)**2)**.9
    paint('#a63c50',.88*cut(Y-top)*cut(up-Y)*cut(.60-a))
    paint('#c05766',.86*cut(Y-up)*cut(bot-Y)*cut(.54-a))
    paint('#e9a0a2',.60*spot(X+.05,Y-6.695,.19,.026))
    paint('#5d1c30',cut(.024*(1-s**4)-abs(Y-up))*cut(.62-a))
    paint('#c58a8a',.42*spot(a,Y-6.90,.30,.05))
    # Slim dark brows, one quiet angle at the inner end.
    u=(a-1.88)/1.20
    stroke(3.80-.20*u+.20*u*u+.05*u**3,.70,3.20,.060,'#2c2430',.95,.5)
    # Long almond eye. The upper lid climbs outwards and flattens the iris.
    paint('#a4606c',.30*spot(u-.15,Y-4.45+.22*u,1.0,.30))
    tilt=-.215*u
    lo=4.965+tilt+.335*np.maximum(0,1-u*u)**.85+.03*u
    lid=np.maximum(0,1-u*u)**.62*(1+.10*u)
    hi=4.965+tilt-.425*lid
    stroke(hi-.175-.03*u,1.12,2.92,.020,'#8a5561',.78)
    if closed:hi=4.99+.165*(1-u*u)+tilt
    else:
        inside=cut(Y-hi)*cut(lo-Y)*cut(1-abs(u))
        paint(mix(rgb('#fdf7f4'),rgb('#a78f9f'),exp(-np.maximum(0,Y-hi)*5.2)*.84),inside)
        dx=a-1.86;dy=Y-4.862
        r=np.hypot(dx/.97,dy)/.500;theta=np.arctan2(dy,dx)
        iris=mix(rgb('#4d0a1a'),rgb('#a81e30'),(dy+.33)*1.9)
        iris=mix(iris,rgb('#d8574a'),np.clip((dy-.03)*2.3,0,.78))
        iris=mix(iris,rgb('#6e1022'),.36*bell(r-.80,.10)+.12*(1+cos(theta*21+3*r)))
        iris=mix(iris,rgb('#eb9a6c'),.75*bell(r-.60,.15)*np.maximum(sin(theta*9+.5),0)**3*np.maximum(0,sin(theta)))
        iris=mix(iris,rgb('#2c0713'),.94*cut(r-.915))
        iris=mix(iris,rgb('#1b0510'),cut(.37-r))
        paint(iris,inside*cut(1-r))
        paint('#1e0913',.56*inside*exp(-np.maximum(Y-hi,0)*6.4))
        for xx,yy,sz in [(-.17,-.15,.072),(.17,.19,.036)]:
            paint('#fffaf6',cut(sz-np.hypot(dx*np.sign(X)-xx,dy-yy))*inside)
        stroke(lo,1.25,3.05,.017,'#8a4f5c',.85)
    stroke(hi-.035,.74,3.06,.085,'#1d1420',1,.42)
    # Tapered outer lashes only. The lower lid stays clean.
    paint('#1d1420',cut(.105-.25*(a-2.92)-abs(Y-(4.735-.52*(a-2.92))))*cut(a-2.86)*cut(3.36-a))
    for x0,slope,end in ((2.56,1.05,.20),(2.76,.88,.26)):
        z=(x0-1.88)/1.20;y0=(4.99+.165*(1-z*z) if closed else 4.965-.425*(1-z*z)**.62)-.215*z
        stroke(y0-.05-slope*(a-x0),x0-.03,x0+end,.030,'#1d1420')
    return np.dstack((base,np.full_like(x,255))).clip(0,255).astype('uint8')

# ---------------------------------------------------------------- textiles
# Sixteen steps from the hip to the hem. Each flounce tile carries four of them as bands.
RAMP=['#942a31','#892329','#7c1e26','#701a24','#621722','#551520','#4a131e','#40121c',
      '#36111a','#2e1119','#281218','#241217','#201217','#1d1216','#1b1216','#191216']
VBAND=np.array([.03,.24,.50,.70,.80,.86,.97])  # Root, body, lip and underside of a flounce.

def textile(kind,color,res,step=0):
    if kind in ('sv_face','sv_blink'):return portrait(res,color,kind=='sv_blink')
    y,x=np.mgrid[:res,:res]/res
    X=x*TAU;Y=y*TAU;c=rgb(color)
    rng=np.random.default_rng(910+sum(map(ord,kind))+step)
    grain=rng.normal(0,1,(res,res));grain=(grain+np.roll(grain,1,1)+np.roll(grain,2,1)+np.roll(grain,3,1))/4
    def out(img):return np.dstack((img,np.full_like(x,255))).clip(0,255).astype('uint8')
    if kind=='sv_flounce':
        # x is the depth of the fold, from hollow to crest. y crosses the cloth from seam to lip.
        q=np.minimum((y*4).astype(int),3);v=y*4-q
        ground=np.array([rgb(RAMP[4*step+i]) for i in range(4)])[q]
        fold=.34+.78*ease(x*1.05)
        body=.36+.72*ease(v/.50)-.10*bell(v-.70,.09)
        sheen=bell(x-.70,.20)*bell(v-.47,.17)+.45*bell(x-.36,.10)*bell(v-.55,.14)
        thread=.035*cos(TAU*v*26)+.022*cos(TAU*v*11+1.3)
        lip=bell(v-.815,.035);under=ease((v-.865)/.04)
        img=ground*(fold*body*(1+thread+.02*grain))[...,None]
        img+=sheen[...,None]*(ground*.34+[7,6,7])+(lip*(.35+.65*x))[...,None]*(ground*.36+[15,11,13])
        return out(img*(1-.50*under)[...,None])
    if kind=='sv_wrap':
        # Matte satin wound round the body. y crosses one band.
        roll=.88+.10*cos(2*X)+.06*cos(5*X+.8*sin(Y))
        tuck=cos(TAU*7*y+1.2*sin(2*X)+.6*sin(5*X))
        body=.50+.56*ease(y/.38)-.12*bell(y-.72,.10)+.045*tuck*ease((.8-y)/.2)
        img=c*(roll*body*(1+.028*cos(TAU*60*y)+.025*grain))[...,None]
        img+=(bell(y-.48,.17)*(.55+.45*cos(3*X+.7)))[...,None]*[27,9,11]
        img+=bell(y-.815,.030)[...,None]*[34,13,15]
        return out(img*(1-.48*ease((y-.865)/.04))[...,None])
    if kind=='sv_deep':
        fold=.86+.16*cos(18*X+.5*sin(3*Y))+.05*cos(41*X)
        g=c+(rgb('#120d12')-c)*ease(y*1.25)[...,None]
        return out(g*(fold+.03*grain)[...,None])
    if kind=='sv_hair':
        # Continuous fibre with soft plum glints that follow the bend of a lock.
        a=X+.05*sin(3*Y+X)
        fibre=.050*cos(9*a+.5*sin(2*Y))+.040*cos(23*a+sin(Y))+.030*cos(47*a+.6*Y)+.018*cos(90*a)
        side=.93+.20*cos(2*a+.35*sin(2*Y))
        bend=sum(w*bell(y-q-.022*sin(2*a+q*9),s) for q,s,w in ((.11,.05,.9),(.33,.055,.62),(.55,.05,.50),(.77,.045,.42)))
        gloss=np.maximum(0,bend*(.40+.40*cos(2*a-.3)+.20*cos(13*a)+.12*cos(29*a)))
        return out(c*(side+fibre+.05*(1-y))[...,None]+gloss[...,None]*[62,57,70])
    if kind=='sv_glove':
        soft=.92+.12*cos(2*X+.5)+.05*cos(5*X+2*Y)
        fine=bell(((y*17+.35*sin(2*X))%1)-.5,.10)*(bell(y-.27,.10)+bell(y-.70,.10))
        img=c*(soft+.03*grain-.20*fine)[...,None]
        img+=(bell(x-.36-.03*sin(2*Y),.055)+.6*bell(x-.70+.03*sin(3*Y),.045))[...,None]*[44,40,48]
        return out(img+bell(y-.022,.012)[...,None]*[22,20,25])
    if kind=='sv_comb':
        # Close comb teeth across a curved plate, darker at the root.
        tooth=(x*34)%1
        g=.72+.42*sin(pi*tooth)**.7-.40*bell(tooth,.10)-.40*bell(tooth-1,.10)
        edge=bell(y-.04,.03)+bell(y-.96,.03)+.7*bell(y-.5,.02)
        img=c*(g*(.72+.42*sin(pi*y))*(1-.35*np.clip(edge,0,1)))[...,None]
        return out(img+(sin(pi*tooth)**6*bell(y-.34,.16))[...,None]*[58,24,24]+edge[...,None]*[16,5,7])
    if kind=='sv_lacquer':
        img=c*(.86+.18*cos(X)+.03*grain)[...,None]
        return out(img+(bell(x-.30,.045)+.35*bell(x-.68,.03))[...,None]*[74,66,74])
    if kind=='sv_metal':
        # Dark links read as small light and dark facets along a thread.
        link=.5+.5*cos(TAU*44*y+cos(X));facet=.5+.5*cos(3*X+.4)
        img=c*(.46+.50*link+.24*facet)[...,None]
        return out(img+((link*facet)**5)[...,None]*[92,92,102])
    if kind=='sv_leaf':
        # Folded fan cloth. Sixteen pleats, woven along the ribs, with a self-coloured edge.
        p=(x*16)%1
        pleat=.60+.62*p-.30*bell(p-1,.08)-.12*bell(p,.10)
        img=c*(pleat*(.74+.34*y)*(1+.04*cos(TAU*70*y)+.03*grain))[...,None]
        img+=(bell(p-.62,.16)*(.35+.65*bell(y-.60,.26)))[...,None]*[42,15,19]
        rim=bell(y-.965,.012)+.6*bell(y-.905,.005)+.45*bell(y-.885,.003)+.6*bell(y-.05,.02)
        img+=rim[...,None]*[58,22,27]
        return out(img*(1-.5*bell(y-.935,.012))[...,None])
    raise ValueError('Unknown cloth '+kind)

# ---------------------------------------------------------------- layered cloth
def bands(surface,lips,bulge,depth,shade,n):
    """Lapped cloth in one closed run. Each strip starts under the lip above it, swells and rolls back in.

    surface(turn,q,off) is the garment below. lips, bulge: lists of (q, turn shift, offset) over turn.
    Neighbouring strips share their edge points exactly, so no motion can open a gap between them."""
    turn=np.linspace(0,1,n)
    for k in range(1,len(lips)):
        q0,s0=lips[k-1];q1,s1=lips[k]
        b0=bulge[k-1]-depth[k-1];b1=bulge[k];d=depth[k]
        t=np.array([0,.32,.64,.88,1])[:,None]
        q=q0+(q1-q0)*t;b=b0+(b1-b0)*t**1.35+.10*(b1-b0+.2)*sin(pi*t);s=s0+(s1-s0)*t
        gap=np.clip(q1-q0,.1,1)
        q=np.vstack([q,q1+.13*gap,q1]);b=np.vstack([b,b1-.045*np.minimum(1,d/.3),b1-d]);s=np.vstack([s,s1,s1])
        m=grid(surface(turn[None]+s,q,b),True)
        name,u,v0,v1=shade(k,turn)
        m.vertices[:,3]=np.clip(np.tile(u,len(q)),0,1)
        m.vertices[:,4]=v0+(v1-v0)*np.repeat(VBAND,n)
        yield name,m

# ---------------------------------------------------------------- bodice
def neckline(turn):
    """Curved upper edge, slightly higher on the wearer's left and low across the back."""
    a=TAU*np.asarray(turn)
    return 3.02-.30*sin(a)*np.maximum(0,cos(a)+.35)/1.35+.16*bell(sin(a),.20)*(cos(a)>0)+1.55*ease((.05-cos(a))/.95)

def raised(p,y):
    """Lift the outer shoulder so chest, joint and arm share one line."""
    p[...,1]-=.28*bell(y-1.15,.30)
    return p

def skin():
    """Neck, shoulders, chest and back in one opaque surface that continues inside the bodice."""
    yield 'skin',seal(lathe([[-.45,2.02,1.78],[.7,2.1,1.85]],40,.72),40,.95)
    y=np.r_[-.5,-.1,.35,.55,.75,.95,1.15,1.4,1.8,2.3,2.9,3.5,4.2,5.0,5.8][:,None]
    yield 'skin',grid(raised(torso(np.linspace(0,1,69)[None]+0*y,y),y),True)

def bodice():
    n=97;turn=np.linspace(0,1,n);a=TAU*turn
    top=neckline(turn);bottom=9.95
    # Broad bands over the bust, narrower ones pulled together at the waist.
    cuts=np.array([0,.125,.245,.365,.475,.575,.665,.75,.83,.91,1.])
    lips=[(top-.05,0*turn)];bulge=[.13+0*turn];depth=[.02+0*turn]
    for k,c in enumerate(cuts[1:],1):
        slant=(.46*sin(a+.5+.55*k)+.20*sin(2*a+1.1*k))*sin(pi*c)**.7
        pull=.10*sin(5*a+1.7*k)*sin(pi*c)
        lips.append((top+(bottom-top)*c+slant+pull,0*turn))
        bulge.append(.175+.030*sin(3*a+1.3*k)+.02*sin(7*a+k))
        depth.append(.125+0*turn)
    yield from bands(torso,lips,bulge,depth,lambda k,t:('wrap',.04+.92*(.5+.5*cos(TAU*t+.55*k)),0,1),n)
    # Rolled upper edge and a fitted shell below every band.
    yield 'wrap',tube(torso(turn,top-.03,.10),.055,6)
    y=np.linspace(0,1,12)[:,None]
    yield 'deep',grid(torso(np.linspace(0,1,45)[None],neckline(np.linspace(0,1,45))+.10+(9.9-neckline(np.linspace(0,1,45))-.10)*y,.03),True)

# ---------------------------------------------------------------- gown
_Y=np.array([9.0,9.6,10.4,11.6,13.0,15.0,17.4,20.0,22.0,23.8])
_X=np.array([3.34,3.44,3.82,4.62,5.45,6.45,7.70,8.95,9.90,10.45])
_F=np.array([2.30,2.40,2.74,3.36,4.05,4.92,5.95,6.95,7.65,8.05])
_B=np.array([2.30,2.44,2.90,3.70,4.55,5.55,6.70,7.80,8.60,9.05])
def envelope(turn,y,off=0,grand=0):
    """Resting shape under the flounces. The train is part of the same surface."""
    a=TAU*np.asarray(turn);y=np.asarray(y,float)
    wide=grand*np.clip((y-14)/9.8,0,1)**1.4
    rx=np.interp(y,_Y,_X)+.95*wide
    front=np.interp(y,_Y,_F)+.35*wide;back=np.interp(y,_Y,_B)+.55*wide
    e=.80+.18*np.clip((y-9)/6,0,1)
    sx=np.sign(sin(a))*abs(sin(a))**e;cz=np.sign(cos(a))*abs(cos(a))**e
    rz=np.where(cos(a)>0,front,back)
    rear=np.maximum(0,-cos(a))
    d=np.clip((y-12.5)/11.2,0,1)
    tail=(1.1+6.6*grand)*rear**1.7*d**1.9
    # The hip swings out on the wearer's left and the hem answers on the right.
    sway=.42*bell(y-13.6,2.0)*np.maximum(0,sin(a))**2-.36*bell(y-20.5,2.4)*np.maximum(0,-sin(a))**2
    return np.stack(np.broadcast_arrays((rx+off)*sx+sway+.9*grand*d**2*rear**2*.35,y,-(rz+off)*cz+tail),-1)

def shell(grand):
    """Offsets leave the cloth at right angles, so lips also stand up from the train."""
    def surface(turn,q,off):
        turn,q,off=np.broadcast_arrays(turn,q,off)
        h=.004;j=.06
        p=envelope(turn,q,0,grand)
        n=unit(np.cross(envelope(turn+h,q,0,grand)-envelope(turn-h,q,0,grand),envelope(turn,q+j,0,grand)-envelope(turn,q-j,0,grand)))
        flat=unit(p*[1,0,1]);n=np.where((n*flat).sum(-1,keepdims=True)<0,-n,n)
        n=unit(n+[0,.10,0])
        p=p+n*off[...,None]
        p[...,1]=np.minimum(p[...,1],23.70)
        return p
    return surface

# Lip heights at rest, first lobe count, and swell of each bank towards its rim.
BANKS=[dict(q=[10.05,10.58,11.14,11.74,12.38,13.06,13.80,14.62],lobes=6,swell=(.08,1.05),wave=(.16,1.15),drop=(.10,.66),curl=(.15,.95),warp=(-1.25,-.75),phase=.9,slip=.12),
       dict(q=[15.20,15.86,16.58,17.36,18.18,19.02,19.90],lobes=7,swell=(.05,.95),wave=(.35,1.20),drop=(.22,.85),curl=(.40,1.15),warp=(1.3,.6),phase=2.3,slip=-.16),
       dict(q=[20.46,21.06,21.68,22.32,22.98,23.62],lobes=11,swell=(.05,.62),wave=(.50,1.05),drop=(.30,.14),curl=(.60,1.20),warp=(1.2,.8),phase=1.2,slip=.18)]

def diagonal(turn,y):
    """The strips do not run level. In two places they plunge together and climb slowly back."""
    def fall(c,w,size):
        d=(np.asarray(turn)-c+.5)%1-.5
        # Steep over w, then a long return round the body.
        return size*(ease(d/w+.5)-(d+.5))
    level=np.clip((y-9.7)/(23.6-9.7),0,1)
    env=sin(pi*level)**.75
    return env*(-fall(.035,.15,2.5)+fall(.57,.17,1.9)+.18*sin(TAU*3*turn+1))

def gown(grand=0):
    n=177;turn=np.linspace(0,1,n);a=TAU*turn
    lips=[(9.35+0*turn,0*turn)];bulge=[.16+0*turn];depth=[.24+0*turn];crest=[.5+0*turn]
    for b in BANKS:
        for i,q in enumerate(b['q']):
            t=i/(len(b['q'])-1)
            def grow(r,e=1.25):return r[0]+(r[1]-r[0])*t**e
            f=b['lobes']*a+b['warp'][0]*sin(a+b['phase'])+b['warp'][1]*sin(2*a+1.7*b['phase'])+b['slip']*i+b['phase']
            uneven=np.clip(.66+.34*cos(2*a+b['phase']*2)+.22*cos(3*a+1+b['phase']),.30 if b is not BANKS[-1] else .55,1.25)
            c=cos(f)+.10*cos(2*f+.8)
            y=q+diagonal(turn,q)+.20*sin(2*a+1.15*i+b['phase'])*(i>0)+grow(b['drop'])*uneven*(.75*c+.35*sin(f+.5))
            around=6.0+.55*(q-9)
            shift=grow(b['curl'])*uneven*(sin(2*f)*.26+.18*sin(f))/(TAU*around)*1.35
            lips.append((np.minimum(y,23.68),shift))
            bulge.append(grow(b['swell'],1.5)+grow(b['wave'])*uneven*(.5+.5*c))
            depth.append(.26+.50*grow(b['wave'])*(.6+.4*c)+(.75 if i==len(b['q'])-1 else 0)*(b is not BANKS[-1]))
            crest.append(np.clip(.5+.42*c*np.minimum(1,.45+uneven),0,1))
    # Keep every strip below the one it leaves.
    for k in range(1,len(lips)):
        lips[k]=(np.maximum(lips[k][0],lips[k-1][0]+.16),lips[k][1])
    top=len(lips)-1
    def shade(k,t):
        s=int(round((k-1)*15/(top-1)));tile,row=divmod(s,4)
        return 'flounce'+'abcd'[tile],crest[k],row/4,(row+1)/4
    yield from bands(shell(grand),lips,bulge,depth,shade,n)

def lining(grand=0):
    """Opaque undergown. It closes every view between and below the flounces."""
    turn=np.linspace(0,1,73)[None];t=np.linspace(0,1,17)[:,None]
    y=8.9+(23.2-8.9)*t
    yield 'deep',grid(envelope(turn,y,-.42-.10*t+.08*t*cos(TAU*18*turn),grand),True)

def shoes():
    for m,p in boot():yield dict(deep='glove',ivory='lacquer',silver='metal',ice='metal')[m],p

# ---------------------------------------------------------------- arms
ARM=np.array([[.74,.09,.12],[.80,.46,.54],[.94,.78,.86],[1.20,1.06,1.12],[1.62,1.25,1.29],[2.15,1.31,1.34],[3.43,1.20,1.24],[4.89,1.078,1.13],[5.69,1.03,1.06],[6.58,1.05,1.09],[8.21,.93,.97],[9.6,.79,.82],[10.3,.80,.84],[10.9,.86,.89],[11.4,.87,.87],[11.75,.74,.73],[11.93,.42,.42],[11.98,.03,.03]])
def limb(rows,cx,off=0,n=28):
    rows=np.asarray(rows,float);p=[[y,np.interp(y,ARM[:,0],ARM[:,1])+off,np.interp(y,ARM[:,0],ARM[:,2])+off] for y in rows]
    return lathe(p,n,.88,0,cx)
def thumb(s,cx,w=0):
    return lock([[cx-s*.30,10.15,-.35],[cx-s*.50,10.60,-.68],[cx-s*.58,11.05,-.86],[cx-s*.54,11.44,-.88],[cx-s*.50,11.60,-.84]],np.array([.22,.30,.29,.25,.03])+w,13,[1,0,0],.92,sides=9,polish=.8)
def shoulder(side=1):
    cx=5.95*side
    upper=limb(np.r_[.74,.80,.94,1.2,1.4,1.62,2.15,2.8,3.43,4.2,4.89,5.4],cx)
    yield 'skin',upper
    yield 'skin',seal(upper,28,.02,2)
    yield 'skin',orb([cx-side*1.18,1.62,0],[1.55,.80,.98],18,8)
def bare(side=1):
    cx=5.95*side
    yield 'skin',limb(np.r_[5.3,5.7,6.58,7.4,8.21,9.0,9.6,10.3,10.9,11.4,11.75,11.93,11.98],cx)
    yield 'skin',thumb(side,cx)
def glove(side=1):
    """Fitted opera glove. Small creases gather at the elbow and wrist only."""
    s=side;cx=5.95*s
    y=np.r_[3.72,3.78,np.linspace(3.95,11.4,40),11.6,11.75,11.88,11.95,12.03]
    a=np.linspace(0,TAU,31)[None]
    r=np.stack([np.interp(np.minimum(y,11.98),ARM[:,0],ARM[:,i]) for i in (1,2)],1)[:,:,None]
    crease=(.050*bell(y-5.75,.85)+.055*bell(y-9.25,.75)+.012*(y<11))[:,None]*(cos(6.3*y[:,None]+.9*sin(a+.6)+.8*sin(2*a))+.35*cos(11*y[:,None]-1.6*sin(a)))
    off=(.075-.04*ease((y-11.5)/.5))[:,None]+crease
    def sp(t):return np.sign(t)*abs(t)**.88
    yield 'glove',grid(put([cx+(r[:,0]+off)*sp(sin(a)),y[:,None],-(r[:,1]+off)*sp(cos(a))],2),True)
    yield 'glove',thumb(s,cx,.05)
    # Turned edge that lies on the bare arm.
    q=np.linspace(0,TAU,31);rx,rz=[np.interp(3.74,ARM[:,0],ARM[:,i])+.055 for i in (1,2)]
    yield 'glove',tube(put([cx+rx*sp(sin(q)),3.74+.05*sin(q+1),-rz*sp(cos(q))],1),.045,5,closed=True)

# ---------------------------------------------------------------- hair
def fringe():
    """Fine straight fringe. Thin tapered sections leave a soft centre peak and end just above the lashes."""
    tips=[(-3.62,-3.05,.84),(-3.24,-3.86,.98),(-2.76,-4.30,1.0),(-2.26,-4.02,.95),(-1.74,-4.42,1.0),(-1.20,-4.10,.95),(-.68,-3.86,.90),(-.20,-4.24,.80),
          (.28,-3.74,.80),(.78,-4.18,.92),(1.30,-4.40,1.0),(1.84,-4.04,.95),(2.36,-4.36,1.0),(2.86,-4.00,.98),(3.32,-3.62,.92),(3.70,-2.90,.78)]
    for i,(x,y,wide) in enumerate(tips):
        t=abs(x)/3.7;s=np.sign(x);k=sin(2.3*i+.7)
        q=[[.10*x,-8.92,-.35+.10*k],[.34*x,-9.14+.20*t*t,-2.15+.35*t],[.63*x,-8.62+.22*t*t,-3.62+.45*t*t],[.84*x+.05*k,-7.52+.10*t,-4.24+.50*t**3],
           [.97*x+.04*k,-6.20,-4.40+.50*t**3-.05*k],[x+.05*s,-5.05,-4.32+.46*t**3-.05*k],[x+.06*k-.03*s,y+.42,-4.16+.44*t**3],[x+.13*k-.06*s,y,-4.06+.46*t**3]]
        m=lock(q,np.array([.20,.46,.52,.45,.38,.28,.13,.005])*wide,28,flat=.40,twist=.16*k,sides=8)
        v=m.vertices;blend=np.clip((-v[:,1]-4.6)/2.2,0,1)
        v[:,5:]=unit(v[:,5:]+blend[:,None]*np.array([x*.10,-.50,-1.0]))
        yield 'berry',m
    # See-through hairs between the sections.
    for i,(x,y) in enumerate([(-2.95,-3.42),(-1.92,-3.60),(-.86,-3.66),(.10,-3.55),(1.12,-3.62),(2.18,-3.52),(3.14,-3.30)]):
        t=abs(x)/3.7;k=cos(2.1*i)
        yield 'berry',lock([[.80*x,-7.7,-4.02+.2*t],[.95*x+.06*k,-6.5,-4.50+.46*t**3],[x+.08*k,-5.3,-4.45+.44*t**3],[x-.05*k,-4.3,-4.26+.42*t**3],[x+.12*k,y,-4.12+.42*t**3]],[.05,.11,.10,.06,.004],20,sides=5)

def temple(q,w,s,n=30,flat=.42,twist=.3,sides=8,mat='berry'):
    return mat,lock(np.array(q,float)*[s,1,1],w,n,[0,0,1],flat,twist*s,sides)

def updo():
    """Court scalp under a coiled knot. Every tuck starts at the hairline and enters the knot."""
    for m,p in scalp():
        if len(p.vertices)==81*32:
            # The knot and sweeps cover most of this sheet. Half its columns are enough.
            i=np.arange(81*32).reshape(32,81)[:,::2].ravel();a=np.arange(41*32).reshape(32,41)[:-1,:-1].ravel()
            q=np.stack((a,a+41,a+42,a+1),1);p=Mesh(p.vertices[i],q if np.array_equal(p.faces[0],[0,81,82,1]) else q[:,::-1])
        if m=='skin' and len(p.vertices)>150:
            v=p.vertices;v[:,2]*=1-.13*np.clip((v[:,1]+2.2)/1.4,0,1)*(v[:,2]>.5)
        if m=='skin' and len(p.vertices)==112:
            # Tuck the rear corners of the jaw plane under the hair.
            v=p.vertices;v[:,0]*=1-.42*np.clip((v[:,2]+1.6)/2.6,0,1)
        yield m,p
    for s in (-1,1):
        # Overlapping sweeps cover the join between fringe and scalp.
        for j in range(5):
            f=j/4
            q=[[.50+.5*f,-8.95,-1.5+1.2*f],[2.2+.35*f,-8.70,-2.75+1.5*f],[3.45+.25*f,-7.55+.15*f,-3.25+1.6*f],[4.18+.10*f,-6.0-.55*f,-2.75+1.75*f],
               [4.42-.05*f,-5.0-1.3*f,-1.35+1.9*f],[4.20-.25*f,-5.55-1.35*f,.75+1.5*f],[3.35-.4*f,-7.1-.9*f,2.55+.8*f],[2.0-.4*f,-8.55-.5*f,3.0+.3*f]]
            yield temple(q,[.20,.52,.62,.64,.60,.56,.44,.05],s,28,.36,-.35)
        q=[[3.10,-7.0,-3.55],[3.84,-5.35,-3.30],[4.22,-4.15,-2.65],[4.44,-3.75,-1.45],[4.56,-4.20,.15],[4.36,-5.30,1.95],[3.55,-6.70,3.35],[2.3,-7.9,3.7]]
        yield temple(q,[.10,.34,.42,.42,.40,.34,.24,.03],s,32,.40,.3)
    # Knot: a firm core, then five tapered coils laid over each other.
    c=np.array([.05,-9.70,2.0])
    # Seat below the knot. It closes the middle of the scalp from every angle.
    yield 'wine',orb([0,-8.15,2.45],[2.55,1.05,2.12],20,8)
    yield 'wine',orb(c,[2.35,1.72,2.15],22,10)
    for j in range(6):
        t=np.linspace(0,1,9);a0=TAU*j/6+.3
        a=a0+2.35*t;lift=-1.25+2.75*t-.25*sin(pi*t)
        r=2.42*np.sqrt(np.clip(1-(lift/1.92)**2,.05,1))*(1+.05*sin(3*j))
        q=c+put([r*sin(a)*1.04,-lift,-r*cos(a)*.95],1)
        yield 'berry',lock(q,[.10,.50,.74,.84,.86,.80,.66,.42,.04],34,[0,1,0],.44,.5,9)
    for s,h in ((1,-10.7),(-1,-10.45)):
        q=[[s*2.45,-8.9,.5],[s*2.35,h+.35,.15],[s*1.2,h-.55,-.10],[-s*.35,h-.85,.65],[-s*1.55,h-.45,1.9],[-s*1.85,h+.65,3.25],[-s*.9,-8.6,4.05]]
        yield 'berry',lock(q,[.05,.42,.58,.64,.60,.45,.04],36,[0,1,0],.50,.6*s,9)

def tendrils():
    """Two fine curls in front of the ears for the updo."""
    for s in (-1,1):
        q=[[3.55,-5.9,-3.45],[3.98,-4.7,-3.30],[4.02,-3.5,-3.05],[3.84,-2.4,-3.12],[4.10,-1.3,-3.22],[3.86,-.35,-3.18],[4.06,.55+.2*s,-3.05]]
        yield temple(q,[.16,.26,.25,.22,.19,.12,.006],s,40,.50,.9,7)
        p=path(np.array(q)*[s,1,1],36);t=np.linspace(0,1,36)
        p[:,0]+=s*(.20*sin(9*t+.4)+.08);p[:,2]-=.12
        yield 'berry',lock(p,[.05,.10,.09,.05,.004],34,sides=5,flat=.6)

def crown():
    """Loose style: smooth cap with two soft peaks at the parting."""
    yield from head()
    for s in (-1,1):
        for j in range(3):
            q=[[.06,-8.86,.9-.2*j],[.40+.32*j,-9.30+.07*j,-.85],[1.12+.58*j,-9.10+.18*j,-2.30],[2.15+.50*j,-8.25+.26*j,-3.30+.15*j],[3.08+.34*j,-6.8+.35*j,-3.62+.25*j],[3.80+.18*j,-5.0+.4*j,-3.18+.4*j]]
            yield temple(q,[.16,.46,.60,.58,.46,.04],s,26,.42,-.25)

def sides():
    """Long front sections. They leave the parting, pass the cheek and rest over the collarbone."""
    for s in (-1,1):
        for j in range(3):
            q=[[.30+.3*j,-9.02,-1.9+.75*j],[1.95+.25*j,-8.78,-2.95+1.0*j],[3.25+.18*j,-7.55,-3.40+1.15*j],[3.98+.10*j,-5.8,-3.05+1.25*j],
               [4.24+.04*j,-4.1,-2.45+1.25*j],[4.26,-2.4,-1.80+1.3*j],[4.38-.10*j,-.9,.15+1.05*j],[4.60-.30*j,.7,2.05+.60*j],[5.10-.50*j,2.9,2.75+.50*j],[5.25-.7*j,5.0+.4*j,3.15+.50*j],[5.6-.8*j,7.2+.5*j,3.5+.5*j]]
            yield temple(q,[.2,.62,.84,.86,.84,.80,.74,.62,.40,.01],s,42,.36,.25,9)
        long=1 if s>0 else .86
        q=[[2.1,-8.35,-3.0],[3.42,-6.9,-3.50],[3.98,-4.9,-3.30],[4.00,-3.0,-3.08],[3.94,-1.2,-3.12],[3.98,.5*long,-3.42],[3.74,2.3*long,-3.72],[3.92,4.1*long,-3.80],[3.62,6.0*long,-3.55]]
        yield temple(q,[.26,.44,.46,.42,.42,.44,.38,.24,.008],s,50,.50,.35,9)
        p=path(np.array(q)*[s,1,1],44);t=np.linspace(0,1,44)
        p[:,0]+=s*(.18*sin(t*9+.5)+.16)*np.clip(t*3,0,1);p[:,2]-=.14;p[:,1]-=.5*t
        yield 'berry',lock(p,[.06,.13,.14,.12,.08,.005],42,flat=.6,twist=.4*s,sides=6)

def fall():
    """Long black lengths. Almost straight at the crown, opening into slow S curves over the back."""
    for i in range(7):
        d=(i-3)/3.2
        q,w=strand(d,-.55,11.6+.6*cos(i*2.1),.8*d+.6,1.72,.55,9.4)
        yield 'wine',lock(q,w,36,[1,0,-.6*d],.36,0,7)
    middle=[(-1.0,10.4),(-.76,12.0),(-.51,11.0),(-.25,12.7),(.02,11.6),(.27,12.5),(.52,10.9),(.77,12.1),(1.0,10.2)]
    for i,(d,end) in enumerate(middle):
        q,w=strand(d,.02+.20*(i%2),end,1.1*d+.45*sin(i*1.9),1.26,.62,9.0)
        yield 'berry',lock(q,w,52,[1,0,-.7*d],.46,.50*sin(i*2.1),9)
    top=[(-.88,9.8,.60),(-.63,11.7,.74),(-.36,10.3,.58),(-.10,12.2,.76),(.16,10.6,.60),(.41,11.9,.72),(.66,9.9,.58),(.90,11.2,.62)]
    for i,(d,end,wide) in enumerate(top):
        q,w=strand(d,.52,end,1.1*d+.35+.6*sin(i*2.7),wide,.78,8.4+.4*sin(i))
        yield 'berry',lock(q,w,50,[1,0,-.6*d],.52,.60*cos(i*1.7),8)
    for i,d in enumerate((-.86,-.45,.38,.84)):
        q,w=strand(d,.50,11.6+.8*cos(i*1.8),1.1*d+.9+.3*i,.14,.8)
        yield 'berry',lock(q,w,44,sides=5,flat=.6)

# ---------------------------------------------------------------- headpiece
def plate(spine,across,width,n=41,rows=9,camber=.32,thick=.10,mat='comb'):
    """Curved comb plate with a rounded outline, a lacquer back and a closed edge."""
    p=path(spine,n);t=np.linspace(0,1,n)
    tangent=unit(np.gradient(p,axis=0));side=unit(np.asarray(across,float)-tangent*(tangent@np.asarray(across,float))[:,None])
    out=np.cross(tangent,side)
    w=width*np.maximum(.03,sin(pi*np.clip(t,.004,.996)))**.42*(1+.10*sin(pi*t))
    v=np.linspace(-1,1,rows)
    def sheet(off):return p[:,None]+side[:,None]*(w[:,None]*v[None])[...,None]+out[:,None]*(camber*(1-v[None]**2)*np.minimum(1,w[:,None]/width)+off)[...,None]
    a=sheet(0);b=sheet(-thick)
    front=grid(a.transpose(1,0,2));back=grid(b.transpose(1,0,2),reverse=True)
    yield mat,front
    yield 'lacquer',back
    rim=np.concatenate([a[:,0],a[-1,1:],a[::-1,-1][1:],a[0,::-1][1:]]);low=np.concatenate([b[:,0],b[-1,1:],b[::-1,-1][1:],b[0,::-1][1:]])
    yield 'lacquer',tube((rim+low)/2,.075,5,closed=True)

def headpiece():
    """Asymmetric comb, a small rolled accent and slender lacquer rods anchored inside the knot."""
    yield from plate([[.55,-12.35,-.55],[1.75,-12.05,-.45],[3.05,-11.05,-.10],[4.15,-9.55,.55],[4.85,-7.75,1.35],[5.05,-6.35,2.0]],[.62,-.42,.62],1.16)
    # Rolled ribbed accent on the other side of the parting.
    c=np.array([-1.35,-10.75,-.65]);u=np.linspace(0,1,37)[None];t=np.linspace(0,1,15)[:,None]
    a=TAU*(.05+1.30*t);r=.98-.42*t
    length=1.38*(1-.10*cos(TAU*t))
    pinch=np.maximum(.10,sin(pi*np.clip(u,.02,.98)))**.20
    ax=unit(np.array([.93,.20,-.30]));up=unit(np.array([.15,-1,.10])-ax*(np.array([.15,-1,.10])@ax));fw=np.cross(ax,up)
    p=c+ax*((2*u-1)*length)[...,None]+up*(r*pinch*cos(a))[...,None]+fw*(r*pinch*sin(a))[...,None]
    yield 'comb',grid(p);yield 'comb',grid(p,reverse=True)
    for e in (0,-1):yield 'lacquer',tube(p[e],.05,5)
    # Dark band that seats both pieces on the hair.
    yield 'lacquer',tube(path([[-2.6,-9.35,-.35],[-1.3,-10.35,-.95],[.2,-10.95,-1.0],[1.7,-10.75,-.45],[2.9,-9.55,.55]],24),[.05,.17,.20,.17,.05],7,.6)
    rods=[([.55,-9.0,1.6],[-5.75,-16.1,-.55],.175),([.10,-9.0,1.3],[2.05,-16.6,.35],.165),([-.6,-9.35,1.7],[8.05,-11.75,.75],.150),
          ([1.0,-9.2,1.9],[-4.9,-12.6,2.7],.085),([-.2,-9.0,2.0],[4.35,-14.3,2.4],.075)]
    for a,b,r in rods:
        q=path([a,(np.array(a)+b)/2+[0,-.10,0],b],22);t=np.linspace(0,1,22)
        yield 'lacquer',tube(q,r*np.array([.75,1.0,.95,.80,.58,.34,.05]),7)
        yield 'metal',orb(q[6],[r*1.5,r*1.5,r*1.5],8,5)

# ---------------------------------------------------------------- jewelry
def beadline(q,n,r,sides=5):
    """Fine chain. Small swellings read as links without separate geometry."""
    p=path(q,n);k=np.arange(n)
    return 'metal',tube(p,r*(.72+.38*(k%2)),sides)
def drop(c,size):
    c=np.asarray(c,float)
    yield 'metal',orb(c,np.array([.42,1,.42])*size,8,6,True)
    yield 'metal',orb(c-[0,size*1.15,0],size*.30,6,4)

def necklace():
    """Dark collar with graduated chains that lie on the skin and just reach the bodice."""
    turn=np.linspace(0,1,73)
    for y,off,r in ((-.02,.10,.075),(.20,.11,.060)):
        p=torso(turn,y+.10*cos(TAU*turn),off);k=np.arange(73)
        yield 'metal',tube(p,r*(.75+.35*(k%2)),6,closed=True)
    # Every chain hangs from the collar itself and widens as it falls.
    for k,(half,low,r) in enumerate([(.150,1.30,.050),(.170,2.02,.050),(.190,2.78,.052),(.210,3.66,.055)]):
        t=np.linspace(-1,1,57)
        y=.20+(low-.20)*(1-abs(t)**2.3)**.95+.08*(1 if k%2 else -1)*t*(1-t*t)
        ledge=ease((y-2.75)/.35)*.20
        # Extra room where the chain turns over the edge of the shoulder.
        edge=bell(y-.85,.50)
        p=raised(torso(half*t,y,.105+ledge+.05*(1-t*t)+.09*edge),y);p[:,1]-=.13*edge
        # Ease the bend where a chain leaves the neck.
        for _ in range(2):p[1:-1]=.25*p[:-2]+.5*p[1:-1]+.25*p[2:]
        yield 'metal',tube(p,r*(.70+.42*(np.arange(57)%2)),5)
        for j in ((-.34,0,.34) if k%2 else (0,)):
            i=int(round((j+1)*28));yield from drop(p[i]+[0,.24+.05*k,-.05],.19 if j==0 else .13)
    # One fine line down the bare back.
    yield beadline([torso(.5,y,.10) for y in (.25,1.1,2.1,3.1,3.75)],25,.042)
    yield from drop(torso(.5,4.05,.17),.16)

def earrings():
    """Clustered links in narrow falls. They start at the lobe and clear the cheek."""
    for s in (-1,1):
        top=np.array([s*4.22,-1.72,-2.25])
        yield 'metal',orb(top,[.15,.20,.20],8,6,True)
        yield 'metal',tube([top+[0,.18,-.36],top+[s*.05,.30,0],top+[0,.18,.36]],.05,5)
        for z,l,r in ((-.34,1.55,.050),(-.12,2.15,.056),(.12,1.95,.056),(.34,1.35,.050)):
            q=[top+[s*.03,.22,z],top+[s*.12,.22+l*.5,z*1.08],top+[s*.10,.22+l,z*1.05]]
            yield beadline(q,17,r*1.25)
            yield from drop(q[-1]+[0,.16,0],.15)

# ---------------------------------------------------------------- fan
def fan():
    """Cloth leaf with deep knife pleats, dark metal ribs and lacquer guards."""
    for i in range(16):
        u,t=np.meshgrid(np.linspace(0,1,7),np.linspace(0,1,6))
        a=-1+(i+u)/8;z=-.100*cos(u*TAU)
        m=grid(put([a,-(1.75+t*(3.35+.10*sin(pi*u))),z],2),reverse=True);m.vertices[:,3]=(a.ravel()+1)*.5
        yield 'leaf',m
        e=put([a[0],-5.09-.10*sin(pi*u[0]),z[0]-.012],1)
        yield 'comb',grid([e,e-[0,.055,0]],reverse=True)
    for i,a in enumerate(np.linspace(-1,1,17)):
        # Ribs swell into a slender pierced blade below the cloth.
        yield 'metal',grid([[[a-w,-h,-.110],[a+w,-h,-.110]] for h,w in [(.02,.020),(.55,.030),(1.05,.036),(1.55,.022),(1.95,.010),(3.6,.0055),(5.00,.004)]],reverse=True)
    for a in (-1,1):
        yield 'lacquer',grid([[[a-.030*w,-h,-.118],[a+.030*w,-h,-.118]] for h,w in [(.01,1.1),(.7,1.5),(1.7,1.0),(3.4,.72),(5.05,.62),(5.24,.25)]],reverse=True)
def handle():
    yield 'lacquer',lathe([[-.22,.04,.04],[0,.27,.24],[.35,.15,.13],[1.25,.12,.12],[1.45,.20,.17],[1.62,.02,.02]],12)
    yield 'metal',orb([0,.02,-.20],[.19,.19,.13],10,6,True)
    yield 'metal',tube([[0,1.55,0],[.05,1.95,.02],[0,2.35,.03]],[.045,.055,.045],5)
    yield 'metal',orb([0,2.62,.03],[.12,.29,.12],8,6,True)

parts=dict(face=face,skin=skin,bodice=bodice,gown=gown,lining=lining,shoes=shoes,shoulder=shoulder,bare=bare,glove=glove,
           fringe=fringe,updo=updo,tendrils=tendrils,crown=crown,sides=sides,fall=fall,headpiece=headpiece,
           necklace=necklace,earrings=earrings,fan=fan,handle=handle)

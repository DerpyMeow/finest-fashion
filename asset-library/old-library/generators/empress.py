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
    """Painted in soft layers like the first accepted portrait: washes, then lids, iris and lashes as tapered brush strokes.

    a is the distance from the middle of the face, so both halves match. Only the light falls from one side."""
    y,x=np.mgrid[:n,:n]/(n-1)
    X=(x-.5)*8;Y=y*8;a=abs(X)
    def mix(c,b,t):return c+(b-c)*np.clip(t,0,1)[...,None]
    def tint(c):return rgb(c) if isinstance(c,str) else c
    base=mix(rgb(color),rgb('#e3a7a0'),.20*(a/4)**4+.20*(1-y)**3+.16*y**12)
    def paint(c,t):
        nonlocal base
        base=mix(base,tint(c),t)
    def spot(dx,dy,w,h):return exp(-(dx/w)**2-(dy/h)**2)
    def cut(t,soft=1):return np.clip(.5+t*62/soft,0,1)
    def curve(points,m=48):return path(np.array([[p[0],p[1],0] for p in points],float),m)[:,:2]
    def brush(points,width,c,opacity=1,soft=1,across=None,fade=(0,0)):
        """A stroke along a curve. width: half thickness along it. fade: share of each end that dissolves."""
        q=curve(points);t=np.linspace(0,1,len(q));w=np.interp(t,np.linspace(0,1,len(width)),width)
        H=a if across is None else across
        pad=max(width)+.05*soft
        box=(H>q[:,0].min()-pad)&(H<q[:,0].max()+pad)&(Y>q[:,1].min()-pad)&(Y<q[:,1].max()+pad)
        if not box.any():return
        P=np.stack([H[box],Y[box]],1);best=np.full(len(P),9.);at=np.zeros(len(P))
        for k in range(len(q)-1):
            d=q[k+1]-q[k];f=np.clip(((P-q[k])@d)/max(1e-9,d@d),0,1)
            gap=np.hypot(*(P-q[k]-f[:,None]*d).T)-(w[k]+(w[k+1]-w[k])*f)
            near=gap<best;best[near]=gap[near];at[near]=(t[k]+(t[k+1]-t[k])*f)[near]
        ink=np.clip(.5-best*62/soft,0,1)*opacity
        if fade[0]:ink*=ease(at/fade[0])
        if fade[1]:ink*=ease((1-at)/fade[1])
        layer=np.zeros((n,n));layer[box]=ink;paint(c,layer)
    # Washes. Warm cheeks and lids, a light centre and gentle depth at the jaw.
    paint('#ffe3d4',.55*spot(X,Y-5.2,1.5,2.2))
    paint('#ea8f93',.26*spot(a-2.62,Y-5.50,.98,.42))
    paint('#f4b3a6',.18*spot(a-2.30,Y-5.86,1.2,.60))
    paint('#d99a94',.17*spot(a-3.95,Y-6.9,.85,1.5))
    paint('#c98a94',.24*bell(Y-3.02,.62))
    paint('#b9707e',.30*spot(a-2.15,Y-4.10,1.12,.36))
    paint('#8d4a63',.20*spot(a-2.95,Y-4.24,.52,.30))
    # Nose. One shaded side of the bridge, a lit tip and a short warm line.
    paint('#d18d86',.24*spot(X-.23,Y-5.15,.12,.50))
    paint('#e39a8f',.42*spot(X-.03,Y-5.77,.33,.20))
    paint('#fff9f0',.60*spot(X+.05,Y-5.34,.070,.38)+.72*spot(X+.05,Y-5.67,.095,.105))
    brush([(-.02,5.905),(.075,5.945),(.19,5.895)],[.004,.017,.004],'#a65c5c',.80,1.5,X)
    paint('#b56c69',.30*spot(X+.17,Y-5.90,.055,.030))
    # Mouth. Muted rose with soft borders. Only the parting is drawn.
    s=np.clip(a/.56,0,1);seam=6.506+.026*cos(8.2*a)*ease((.46-a)/.2)-.024*s*s
    top=seam-.100*(1-s*s)**.75*(1-.30*bell(a,.075));low=seam+.150*(1-s*s)**.80
    paint('#d47a7c',.32*spot(X,Y-6.53,.60,.17))
    paint('#b04a59',.74*cut(Y-top,4)*cut(seam-Y,2)*ease((.56-a)/.30))
    paint('#ca6670',.66*cut(Y-seam,2)*cut(low-Y,6)*ease((.52-a)/.34))
    paint('#ffe4dc',.62*spot(X+.05,Y-6.582,.150,.022))
    brush([(0,6.523),(.10,6.497),(.24,6.503),(.40,6.494),(.55,6.478)],[.017,.017,.015,.012,.003],'#6a2135',.96)
    paint('#bd7a74',.34*spot(X,Y-6.775,.27,.050))
    # Brows. Slim, almost level, lifted towards the outer third.
    line=[(.74,3.985),(1.26,3.815),(1.92,3.620),(2.56,3.490),(3.04,3.525),(3.40,3.665)]
    brush(line,[.030,.066,.074,.062,.036,.004],'#5b4048',.50,3,None,(.30,.10))
    brush(line,[.018,.050,.058,.047,.024,.003],'#2a2027',.93,1.4,None,(.26,0))
    # Almond eye, narrower than the blonde portrait and lifted at the outer corner.
    upper=[(.90,5.105),(1.20,4.835),(1.62,4.585),(2.12,4.430),(2.60,4.405),(2.94,4.475),(3.14,4.535)]
    lower=[(.90,5.105),(1.24,5.195),(1.70,5.245),(2.20,5.180),(2.64,4.995),(2.95,4.750),(3.14,4.535)]
    shut=[(.92,5.045),(1.26,5.115),(1.70,5.145),(2.20,5.080),(2.64,4.920),(2.95,4.715),(3.14,4.555)]
    def level(points):
        q=curve(points,90);return np.interp(a,q[:,0],q[:,1])
    hi=level(upper);lo=level(lower)
    brush([(1.22,4.610),(1.64,4.385),(2.14,4.230),(2.64,4.205),(3.06,4.290)],[.004,.013,.016,.013,.003],'#9a5660',.78,1.5)
    if closed:
        paint('#d79a92',.42*cut(Y-hi,8)*cut(level(shut)-Y,3)*cut(a-.92,6)*cut(3.08-a,6))
        paint('#fff0e6',.34*spot(a-1.92,Y-4.68,.52,.16))
        lid=shut
    else:
        inside=cut(Y-hi)*cut(lo-Y)*cut(a-.90)*cut(3.14-a)
        depth=np.maximum(0,Y-hi)
        paint(mix(mix(rgb('#fffaf3'),rgb('#e9c9c6'),.45*spot(a-.98,Y-5.05,.22,.16)+.35*bell(a-3.0,.22)),rgb('#9c8193'),.80*exp(-depth*6.2)),inside)
        # Iris: dark wine rim, ruby body, warm lower light, fibres and a clear pupil.
        dx=a-1.94;dy=Y-4.835
        r=np.hypot(dx/.985,dy)/.525;th=np.arctan2(dy,dx)
        fibre=.5+.5*cos(th*37+2.6*sin(5*th)+3*r);wide=.5+.5*cos(th*13+1.1+1.7*sin(3*th))
        iris=mix(rgb('#560a1d'),rgb('#b0203a'),(dy+.36)*1.75)
        iris=mix(iris,rgb('#e0606a'),.86*ease((dy-.02)/.44)*(.72+.28*wide))
        iris=mix(iris,rgb('#7c1229'),.42*fibre*ease((r-.36)/.22)*ease((1.02-r)/.24))
        iris=mix(iris,rgb('#f39a8c'),.62*wide**3*fibre*bell(r-.63,.20)*ease((dy+.10)/.34))
        iris=mix(iris,rgb('#6b0c22'),.62*bell(r-.44,.085))
        iris=mix(iris,rgb('#2b0613'),.94*ease((r-.80)/.17))
        iris=mix(iris,rgb('#1c0410'),cut((.375-r)*.545,1.6))
        paint(iris,inside*cut((1-r)*.545,1.3))
        paint('#f8b7ab',.70*inside*bell(r-.735,.050)*ease((sin(th)-.42)/.40))
        paint('#1f0813',inside*(.72*exp(-depth*7.5)+.20*exp(-depth*2.6))*cut((1-r)*.545,1.3))
        # Catchlights share one light, on the wearer's right, in both eyes.
        side=dx*np.sign(X)
        paint('#fffaf5',inside*cut(1-np.hypot((side+.185)/.112,(dy+.165)/.132),9))
        paint('#fff1ec',.95*inside*cut(.044-np.hypot(side+.045,dy+.045),1.2))
        paint('#ffe6e0',.90*inside*cut(.054-np.hypot(side-.215,dy-.185),1.4))
        # Lower lid: a warm broken line, a light rim and a few short lashes.
        brush([(1.30,5.210),(1.70,5.250),(2.20,5.186),(2.64,5.004),(2.96,4.755)],[.003,.013,.019,.023,.014],'#8a4650',.86,1.4,None,(.35,0))
        paint('#fff3ea',.38*bell(Y-lo-.060,.034)*(a>1.2)*(a<2.7))
        for x0,y0,x1,y1 in ((2.36,5.135,2.48,5.262),(2.58,5.040,2.73,5.155),(2.78,4.910,2.95,5.005)):
            brush([(x0,y0),((x0+x1)/2+.012,(y0+y1)/2-.012),(x1,y1)],[.015,.011,.002],'#5a2c38',.88)
        lid=upper
    # Upper lid. It opens thin at the tear duct, swells past the iris and leaves in one lifted wing.
    end=(3.50,4.160) if not closed else (3.48,4.300)
    brush(lid[:-1]+[(3.17,lid[-1][1]-.035),end],[.010,.024,.041,.050,.058,.066,.054,.003],'#4b1f2b',.80,2.4)
    brush([(p[0],p[1]-.016) for p in lid[:-1]]+[(3.18,lid[-1][1]-.045),end],[.006,.021,.037,.045,.052,.058,.045,.002],'#1b1118')
    # Separate lashes. Each has its own length and bend.
    top=curve(lid,90)
    for x0,dx1,dy1,w in ((2.02,.035,-.105,.017),(2.24,.075,-.165,.021),(2.45,.125,-.205,.024),(2.64,.180,-.245,.026),(2.82,.245,-.255,.027),(2.98,.315,-.225,.026)):
        y0=np.interp(x0,top[:,0],top[:,1])-.020
        if closed:dx1,dy1=dx1*1.05,.36*abs(dy1)+.045
        bend=.030 if not closed else -.02
        brush([(x0,y0),(x0+.62*dx1+bend,y0+.46*dy1),(x0+dx1,y0+dy1)],[w,.70*w,.002],'#1b1118')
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
    """Soft straight fringe of broad sculpted locks. They leave an off-centre part together and overlap down to the brow."""
    part=.62
    # Wide shaded under-locks close the forehead behind the visible ones.
    for i,(x,y) in enumerate([(-3.05,-4.75),(-1.72,-5.05),(-.36,-4.85),(1.05,-5.10),(2.48,-4.80)]):
        d=x-part;t=abs(x)/3.7
        q=[[part+.12*d,-8.78,-.5],[part+.42*d,-8.93+.16*t*t,-2.25+.35*t],[part+.72*d,-8.36+.2*t*t,-3.52+.42*t*t],[part+.93*d,-7.2,-4.02+.48*t**3],[x,-5.95,-4.14+.46*t**3],[x+.05,y,-4.00+.44*t**3]]
        m=lock(q,[.3,.66,.88,.98,1.0,.94,.70,.36,.02],20,flat=.20,sides=8)
        yield 'wine',m
    # Tip, height, bow and width. Neighbours differ in reach, so no two gaps match.
    tips=[(-3.70,-2.30,.16,.84),(-3.12,-3.62,.34,1.04),(-2.40,-4.38,.42,1.12),(-1.66,-4.10,.38,1.06),(-.92,-4.52,.34,1.04),(-.26,-3.92,.28,.94),
          (.46,-4.40,-.16,.92),(1.16,-4.12,-.32,1.06),(1.96,-4.52,-.40,1.12),(2.72,-4.06,-.40,1.08),(3.34,-3.30,-.30,.94),(3.76,-2.10,-.16,.80)]
    order=[1,3,5,7,9,0,2,4,6,8,10,11]
    for i in order:
        x,y,bow,wide=tips[i];d=x-part;t=min(1,abs(x)/3.7);k=sin(2.3*i+.7);lift=.10*(i%2)
        q=[[part+.10*d,-8.90,-.40],[part+.37*d,-9.10+.20*t*t,-2.20+.35*t],[part+.68*d,-8.56+.22*t*t,-3.68-lift*.6+.46*t*t],[part+.90*d-.25*bow,-7.42+.08*t,-4.32-lift+.50*t**3],
           [x-.62*bow,-6.20,-4.50-lift+.50*t**3],[x-.78*bow,.5*y-3.02,-4.46-lift+.46*t**3],[x-.42*bow,y-.42,-4.27-.5*lift+.44*t**3],[x+.62*bow,y+.10,-4.08+.46*t**3]]
        m=lock(q,np.array([.20,.42,.57,.66,.70,.70,.66,.58,.46,.31,.15,.006])*wide,30,flat=.30,twist=.14*k,sides=9,polish=.42)
        v=m.vertices;f=np.clip((-v[:,1]-4.3)/2.2,0,1)
        v[:,5:]=unit(v[:,5:]+f[:,None]*np.array([x*.10,-.46,-.80]))
        yield 'berry',m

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

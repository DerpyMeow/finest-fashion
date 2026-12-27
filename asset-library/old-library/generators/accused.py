"""PV3. The Accused Duchess: pin-tucked blouse, crossed waistcoat, pleated skirt and long S waves."""
import numpy as np
from numpy import sin,cos,exp,pi
from .core import TAU,grid,path,unit,tube,orb,seal
from .winter import lathe,ring,boot,fan as ribs,handle as pivot
from .penelope import lock,head
from .materials import rgb

def put(v,axis=0):
    return np.stack(np.broadcast_arrays(*v),axis)

# ---------------------------------------------------------------- textiles
PLEATS=7  # Knife pleats per quarter skirt. The cloth texture shades the same folds.

def textile(kind,res,color):
    y,x=np.mgrid[:res,:res]/res
    X=x*TAU;Y=y*TAU
    rng=np.random.default_rng(300+sum(map(ord,kind)))
    c=rgb(color);alpha=np.ones_like(y)
    def bell(t,w):return exp(-(t/w)**2)
    grain=rng.normal(0,1,(res,res));grain=(grain+np.roll(grain,1,0)+np.roll(grain,2,0))/3
    twill=.5+.5*cos(TAU*(x+y)*res/7)
    if kind=='ac_skirt':
        f=x*PLEATS%1
        fold=.70+.47*f**1.4-.52*bell(f-1,.055)-.20*bell(f,.10)
        sheen=.30*bell(f-.74,.10)*(.55+.45*cos(2.3*Y+1.1*sin(3*X)))
        img=c*(fold+.05*twill+.022*grain)[...,None]+sheen[...,None]*[44,44,54]
        # Tonal vine near the hem. It stays a shade above the ground cloth.
        k=x*PLEATS*TAU
        vine=y-.915-.018*sin(k)
        thread=bell(vine,.0032)+.8*bell(y-.968,.0026)+.6*bell(y-.978,.0018)
        for phase,s in ((.25,1),(.75,-1)):
            u=(x*PLEATS-phase+.5)%1-.5;v=y-.915+.026*s
            r=np.hypot(u/.21,v/.021);a=np.arctan2(v/.021,u/.21)
            thread+=.85*bell(r-.78-.16*cos(5*a),.11)*(r<1.3)+.6*bell(r,.2)
        img+=np.clip(thread,0,1)[...,None]*[30,29,38]
    elif kind=='ac_stripe':
        n=24
        s=(x*n)%1-.5
        line=bell(s,.052)*(.80+.20*cos(TAU*y*res/9))
        body=.86+.13*cos(2*X+.4)+.05*twill+.03*grain
        img=c*body[...,None]+line[...,None]*[104,101,110]
        seam=sum(bell(x-q,.0022) for q in (.27,.56))
        img*=(1-.62*np.clip(seam,0,1))[...,None]
        img+=(.35*sum(bell(x-q-.006,.002) for q in (.27,.56)))[...,None]*[60,60,68]
    elif kind=='ac_blouse':
        t=(x*46)%1
        tuck=.80+.30*t-.34*bell(t-1,.10)-.14*bell(t,.10)
        soft=.93+.09*cos(3*X+.6*sin(Y))+.05*cos(5*X-2*Y)
        img=c*(tuck*soft+.025*grain)[...,None]+(.16*bell(t-.7,.16))[...,None]*[40,40,50]
    elif kind=='ac_crepe':
        wave=cos(6*X+.8*sin(2*Y))+.4*cos(11*X-1.3*Y)
        img=c*(.93+.10*wave+.03*grain)[...,None]+np.maximum(0,wave-.7)[...,None]*[26,26,33]
        hem=bell(y-.955,.006)+.6*bell(y-.93,.0035)*(cos(60*X)>0)
        img+=hem[...,None]*[34,33,41]
    elif kind=='ac_ruffle':
        wave=cos(22*X+.5*sin(3*Y))
        img=c*(.90+.09*wave+.02*grain-.16*(1-y)**2)[...,None]
        img*=(1-.22*bell(y-.93,.012)-.10*bell(y-.89,.006))[...,None]
        img+=(.55*bell(y-.985,.012))[...,None]*[52,51,56]
    elif kind=='ac_ivory':
        wave=cos(14*X+.3*sin(2*Y))
        img=c*(.95+.055*wave+.012*grain)[...,None]
        net=.5+.5*cos(56*X)*cos(28*Y)
        img*=(1-(.16*net*bell(y-.86,.07)+.20*bell(y-.94,.006)+.14*bell(y-.78,.005)))[...,None]
    elif kind=='ac_ribbon':
        rib=.5+.5*cos(TAU*y*res/5)
        img=c*(.90+.07*rib+.13*bell(x-.5-.12*sin(Y),.18))[...,None]
        edge=bell(y-.045,.012)+bell(y-.955,.012)
        img*=(1-.27*np.clip(edge,0,1))[...,None]
    elif kind=='ac_band':
        img=c*(.86+.16*cos(2*X)+.05*twill)[...,None]
        img+=(bell(y-.12,.03)+bell(y-.88,.03))[...,None]*[62,50,74]
        d=abs((x*20)%1-.5)*.55+abs(y-.5)
        img+=(.7*bell(d-.2,.035)+.5*bell(d,.05))[...,None]*[52,38,66]
    elif kind=='ac_rope':
        # Three plies crossing the length, with fine fibres laid along each ply.
        q=(3*x+22*y)%1
        ply=sin(pi*q)**.55
        fibre=.5+.5*cos(TAU*(20*x-9*y)*2)
        img=c*(.42+.66*ply+.13*fibre*ply+.05*grain)[...,None]+(.6*bell(q-.42,.12))[...,None]*[42,32,34]
    elif kind=='ac_fan':
        # Black lace. Woven rosettes and scallops hang from an opaque inner band.
        n=8;p=(x*n)%1-.5
        def rosette(yy,size,petals):
            r=np.hypot(p,(y-yy)*n/2.6)/size;a=np.arctan2((y-yy)*n/2.6,p)
            return bell(r-.72-.2*cos(petals*a),.10)+bell(r-.25,.10)*(r<.5)+(r<.12)
        motif=rosette(.80,.37,6)+rosette(.52,.25,5)
        q=((x*n+.5)%1)-.5
        rr=np.hypot(q,(y-.665)*n/2.6)/.17
        motif=motif+bell(rr-.7,.17)
        edge=bell(y-.945-.03*cos(n*X),.010)+.8*bell(y-.905-.03*cos(n*X),.006)
        vine=bell(y-.665-.045*cos(n*X),.006)+bell(y-.395,.008)+bell(y-.41,.004)
        net=np.maximum(abs(cos(26*X+13*Y)),abs(cos(26*X-13*Y)))**12
        t=np.clip(motif+edge+vine,0,1)
        img=c*(.85+.2*y)[...,None]+t[...,None]*[92,90,99]+(.35*net)[...,None]*[40,40,46]
        alpha=np.where(y<.36,1,np.clip(.10+.42*net+.92*t,0,1))
        alpha=np.where(y>.962+.03*cos(n*X),0,alpha)
    elif kind=='ac_hair':
        # Continuous fibres with soft glints where each S bends towards the light.
        a=X+.05*sin(3*Y+X)
        strand=.040*cos(9*a+.5*sin(2*Y))+.030*cos(23*a+sin(Y))+.022*cos(47*a+.6*Y)+.012*cos(90*a)
        side=.96+.15*cos(2*a+.35*sin(2*Y))
        bend=sum(w*bell(y-q-.022*sin(2*a+q*9),s) for q,s,w in ((.10,.045,.8),(.29,.05,.62),(.47,.045,.55),(.65,.04,.5),(.82,.035,.42)))
        gloss=bend*(.42+.36*cos(2*a-.3)+.16*cos(13*a))
        img=c*(side+strand+.06*(1-y))[...,None]+np.maximum(0,gloss)[...,None]*[66,60,66]
    else:raise ValueError('Unknown cloth '+kind)
    return np.dstack((img,255*alpha)).clip(0,255).astype('uint8')

# ---------------------------------------------------------------- fitting
# Height, half width and half depth of the dressed torso.
FORM=np.array([[-.5,2.12,1.88],[.35,2.3,1.98],[.72,3.2,2.1],[1.12,4.55,2.22],[1.6,4.78,2.33],[2.6,4.58,2.52],
               [3.9,4.28,2.72],[5.2,3.93,2.62],[6.6,3.5,2.36],[7.9,3.22,2.2],[9.2,3.36,2.3],[10.8,3.86,2.78]])
SHAPE=.72
def spread(n):
    """Angles giving even steps round the rounded-square torso section."""
    a=np.linspace(0,TAU,4001)
    def sp(t):return np.sign(t)*abs(t)**SHAPE
    p=put([4*sp(sin(a)),2.5*sp(cos(a))],1)
    s=np.r_[0,np.linalg.norm(np.diff(p,axis=0),axis=1).cumsum()]
    return np.interp(np.asarray(n)%1*s[-1],s,a)+TAU*np.floor(n)
def form(y):
    return np.interp(y,FORM[:,0],FORM[:,1]),np.interp(y,FORM[:,0],FORM[:,2])
def torso(turn,y,off=0):
    """turn 0 is centre front, .25 the wearer's left, .5 centre back."""
    a=spread(turn);rx,rz=form(y)
    def sp(t):return np.sign(t)*abs(t)**SHAPE
    return np.stack(np.broadcast_arrays((rx+off)*sp(sin(a)),y,-(rz+off)*sp(cos(a))),-1)
def chest(x,y,off=0):
    rx,rz=form(y)
    z=-rz*np.clip(1-abs(np.asarray(x)/rx)**(2/SHAPE),.02,1)**(SHAPE/2)-off
    return np.stack(np.broadcast_arrays(x,y,z),-1)
def frill(p,out,lift,width,waves,amp,rows=5,reverse=False):
    """A gathered edge along p. It spreads towards out and ripples along lift."""
    p=np.asarray(p,float);n=len(p)
    s=np.linspace(0,1,n)[None,:,None];v=np.linspace(0,1,rows)[:,None,None]
    out=np.broadcast_to(out,p.shape)[None];lift=np.broadcast_to(lift,p.shape)[None]
    w=np.asarray(width);w=w[None,:,None] if w.ndim else w
    phase=TAU*waves*s
    return grid(p[None]+out*w*(v+.07*v*cos(phase+.6))+lift*amp*v**.8*(sin(phase)+.22*sin(2*phase+.5)),reverse=reverse)

# ---------------------------------------------------------------- bodice
def blouse():
    n=np.linspace(0,1,85)
    y=np.r_[-.5,-.1,.35,.55,.75,.95,1.15,np.linspace(1.4,7.2,14)][:,None]
    yield 'skin',seal(lathe([[-.45,2.02,1.78],[.7,2.1,1.85]],40,.72),40,.95)
    for i in range(2):
        yield 'blouse',grid(torso(n[42*i:42*i+43][None]+0*y,y))
    # Stand collar with a small frilled edge under the jaw.
    a=np.linspace(0,TAU,111)[None];t=np.linspace(0,1,7)[:,None]
    r=.13+.10*t+.055*cos(22*a)*t**2
    yh=.98-1.02*t
    yield 'crepe',grid(put([(2.42+r)*np.sign(sin(a))*abs(sin(a))**.82,yh,-(2.12+r)*np.sign(cos(a))*abs(cos(a))**.82],2),True)
    t=np.linspace(0,1,4)[:,None]
    r=.20+.62*t+.13*cos(22*a)*t
    yield 'crepe',grid(put([(2.42+r)*np.sign(sin(a))*abs(sin(a))**.82,.20-.30*t+.07*cos(22*a+1)*t,-(2.12+r)*np.sign(cos(a))*abs(cos(a))**.82],2),True)
    # Pale shirt in the V below the jabot, edged with two gathered plackets.
    u,t=np.meshgrid(np.linspace(-1,1,9),np.linspace(0,1,9))
    yield 'ivory',grid(chest(u*(1.25-1.12*t),4.2+2.35*t,.055))
    for s in (-1,1):
        q=np.linspace(0,1,45)
        edge=chest(s*(1.30-1.17*q),4.0+2.6*q,.10)
        yield 'crepe',frill(edge,[s*.95,.28,0],[0,0,-1],.36,8,.075,reverse=s>0)
        yield 'crepe',frill(edge,[-s*.95,-.28,0],[0,0,-1],.15,8,.05,rows=3,reverse=s<0)
        yield 'crepe',tube(edge+[0,0,-.05],.035,5)
        # Gathered shoulder seam, set over the top of the sleeve.
        q=np.linspace(-1,1,49)
        seam=put([s*(4.42+.10*cos(q*pi/2)),1.02+1.75*abs(q)**2.6,1.95*np.sign(q)*abs(q)**.9],1)
        yield 'crepe',frill(seam,[s*.86,-.50,0],[s*.35,-.9,0],.50,11,.075,reverse=s<0)
        yield 'crepe',tube(seam,.055,6)
    for k in range(3):
        yield 'crepe',orb(chest(0,5.0+.55*k,.13),[.085,.085,.05],8,5)

def jabot():
    """Folded cravat over two paler gathered layers."""
    def cloth(u,t,off,folds,amp,extra=0):
        half=.72+2.62*t**.74
        ph=folds*u*pi
        f=cos(ph)+.25*cos(2*ph+.7)
        y=1.12+2.72*t+.46*t*(1-u*u)+extra+.11*t*cos(ph+.5)
        return chest(half*u,y,off+.10+.34*sin(pi*np.minimum(1,t*.72))+amp*t**.7*f-.10*u**4)
    u=np.linspace(-1,1,73)[None]
    for wide,drop,off,waves in ((1.0,1.06,.03,7.0),(.95,.66,.13,6.0)):
        t=np.linspace(.90,1,3)[:,None]
        top=cloth(u*wide,t,off-.02,4.5,.10)
        v=np.linspace(0,1,7)[1:,None]
        ph=waves*u*pi
        low=top[-1:]+np.stack(np.broadcast_arrays(.10*v*sin(ph*2)+.16*u*v,drop*v*(1-.30*u**4)+.07*v*cos(2*ph),-.17*v*cos(2*ph)-.05*v),-1)
        yield 'ruffle',grid(np.concatenate([top,low]))
    t=np.linspace(0,1,17)[:,None]
    p=cloth(u,t,.24,4.5,.13)
    yield 'crepe',grid(p)
    yield 'crepe',tube(p[-1],.032,5)

def bow():
    c=np.array([0,1.22,-2.99])
    # Band round the collar.
    a=np.linspace(0,TAU,61)[None];t=np.linspace(0,1,4)[:,None]
    r=.25+.05*sin(pi*t)
    yield 'ribbon',grid(put([(2.42+r)*np.sign(sin(a))*abs(sin(a))**.82,.74+.36*t+.09*np.maximum(0,cos(a))**6,-(2.12+r)*np.sign(cos(a))*abs(cos(a))**.82],2),True)
    for s in (-1,1):
        u,v=np.meshgrid(np.linspace(0,1,15),np.linspace(-1,1,7))
        for depth in (-.24,.05):
            half=.09+.33*u**.8
            x=s*(.08+1.48*u-.10*v*v*u)
            y=-.04-.20*sin(pi*u*.75)+.13*u**2+v*half
            z=depth*sin(pi*u)**.75-.035*sin(pi*u)*cos(2.5*pi*v)
            yield 'ribbon',grid(c+put([x,y,z],2),reverse=(s>0)==(depth>0))
        # Folded tails with slanted ends.
        u,t=np.meshgrid(np.linspace(-1,1,5),np.linspace(0,1,17))
        w=.10+.16*t
        x=s*(.10+.86*t+.10*sin(pi*t))+w*u
        y=1.28+(2.46+.22*s)*t+.17*s*u*t**6
        yield 'ribbon',grid(put([x,y,-3.02-.33*sin(pi*np.minimum(1,.72*t))-.07*sin(2.4*pi*t+s)-.03*(1-u*u)],2))
    yield 'ribbon',orb(c+[0,-.02,-.12],[.19,.24,.15],12,7)
    for x in (-.07,.07):yield 'ribbon',tube([c+[x,-.24,-.20],c+[x*1.2,0,-.27],c+[x,.21,-.20]],.02,4)

def waistcoat():
    """Two pinstriped fronts crossing at the centre, with pointed hems and a clean back."""
    from .finish import backseams,cinch
    yield from cinch('crepe','gold',8.35);yield from backseams('crepe',6.2,9.5,((.10,.075),(.19,.15)),.19,.030)
    def top(X,z):
        return 6.02+np.where(z<0,.55*exp(-(X/1.5)**2),-.05)
    def hem(X,z):
        return 9.52+np.where(z<0,1.18*np.maximum(0,1-abs(X-1.72)/1.55)**.92,.16*exp(-(X/1.4)**2))
    for s,off,over in ((1,.25,.034),(-1,.17,.034)):
        q=np.linspace(0,1,85)
        turn=.5-q*(.5+over)
        base=torso(turn,8.);X=base[:,0]
        front=np.clip((q-.55)/.3,0,1);loft=.17+(off-.17)*front**2
        lo=top(X,base[:,2]);hi=hem(X,base[:,2])
        t=np.linspace(0,1,17)[:,None]
        y=lo+(hi-lo)*t
        p=torso(turn[None]+0*t,y,loft[None]+.035*sin(pi*t)*front)
        p[...,0]*=s
        yield 'stripe',grid(p,reverse=s>0)
        # Turned edges give the cloth a real thickness.
        for line in (p[0],p[-1],p[:,-1]):
            yield 'crepe',tube(line,.052,6)
        inner=put([p[-1],p[-1]*[.965,1,.95]-[0,.10,0]])
        yield 'crepe',grid(inner,reverse=s>0)
        # Narrow lapel turned back from the upper corner.
        v=np.linspace(0,1,9)[:,None];w=np.linspace(0,1,5)[None]
        x=s*(-.10+.12*v+w*(1.02-.70*v))
        yy=6.50+1.02*v-.40*w*(1-v)
        yield 'crepe',grid(chest(x,yy,.31+.07*sin(pi*w)*(1-.4*v)),reverse=s<0)
        for yb in (7.62,8.86):
            c=chest(s*1.42,yb,.29)
            yield 'gold',orb(c,[.235,.235,.105],14,6)
            yield 'gold',tube(put([c[0]+.2*cos(np.linspace(0,TAU,15)),c[1]+.2*sin(np.linspace(0,TAU,15)),0*np.linspace(0,1,15)+c[2]-.06],1),.045,5,closed=True)
            yield 'gold',orb(c+[0,0,-.085],[.085,.085,.045],8,5)

# ---------------------------------------------------------------- sleeves
def sleeve(side=1):
    s=side;cx=5.95*s
    upper=lathe([[.46,.10,.12],[.54,.48,.56],[.76,.86,.93],[1.12,1.16,1.2],[1.65,1.36,1.38],[2.6,1.40,1.43],[4.2,1.23,1.28],[5.8,1.10,1.15],[7.4,1.02,1.06],[8.5,1.0,1.03]],34,.8,0,cx)
    yield 'blouse',upper
    yield 'blouse',seal(upper,34,.03,2)
    yield 'crepe',orb([cx-s*.90,1.62,0],[1.0,.72,1.16],16,7)
    # Dark cuff, plum band and a pleated ivory flounce.
    yield 'crepe',lathe([[8.02,1.03,1.06],[8.12,1.13,1.16],[8.72,1.19,1.22],[9.36,1.27,1.30],[9.42,1.22,1.25],[9.36,1.0,1.03]],34,.85,0,cx)
    yield 'band',lathe([[8.55,1.20,1.23],[8.62,1.235,1.265],[8.98,1.265,1.295],[9.05,1.24,1.27]],34,.85,0,cx)
    for h,r in ((8.50,1.20),(9.10,1.265)):yield 'ruffle',ring(r,h,r+.03,.032,cx,34)
    a=np.linspace(0,TAU,97)[None];t=np.linspace(0,1,8)[:,None]
    r=1.0+.52*t**1.15+(.025+.095*t)*cos(16*a)
    h=9.28+1.22*t+.05*t*cos(16*a+.8)
    yield 'ivory',grid(put([cx+r*sin(a),h,-(r+.03)*cos(a)],2),True)
    r=.98+.36*t+(.02+.07*t)*cos(16*a+pi)
    yield 'ivory',grid(put([cx+r*sin(a),h-.20*t,-(r+.03)*cos(a)],2),True)
    yield 'skin',lathe([[8.9,.80,.83],[10.1,.77,.81],[10.6,.83,.87],[11.3,.88,.88],[11.72,.76,.75],[11.93,.42,.42],[11.98,.03,.03]],26,.8,0,cx)
    # Thumb resting along the inner front of the palm.
    yield 'skin',lock([[cx-s*.30,10.15,-.35],[cx-s*.50,10.60,-.68],[cx-s*.58,11.05,-.86],[cx-s*.54,11.44,-.88],[cx-s*.50,11.60,-.84]],[.22,.30,.29,.25,.03],13,[1,0,0],.92,sides=9,polish=.8)
    for k in range(3):
        yield 'gold',orb([cx+s*(1.42-.02*k),2.05+.62*k,-.34],[.055,.095,.095],8,5)

def wraps(side=1):
    s=side;cx=5.95*s
    for k,(h,r) in enumerate(((9.22,1.395),(9.50,1.40))):
        a=np.linspace(0,TAU,37)
        p=put([cx+r*sin(a),h+.07*sin(a+k),-(r+.03)*cos(a)],1)
        yield 'rope',tube(p,.145,8,closed=True)
    # Small bound knot on the inner side, where the connector begins.
    c=np.array([cx-s*1.44,9.37,-.40])  # KNOT in FinestFashion.java
    yield 'rope',orb(c,[.20,.29,.27],12,7)
    yield 'rope',tube([c+[-s*.03,-.25,-.20],c+[-s*.15,0,-.28],c+[-s*.03,.26,-.19]],.085,6)

def connector():
    """Unit rope along Y. The runtime lays it between the posed wrists."""
    for half in (0,.5):
        t=np.linspace(half,half+.5,13)[:,None];a=np.linspace(0,TAU,10)[None]
        r=.155*(1+.09*cos(3*a+TAU*11*t))
        yield 'rope',grid(put([r*sin(a),t+0*a,-r*cos(a)],2),True)

# ---------------------------------------------------------------- skirt
def flare(turn,y,depth,grand):
    """Narrow A-line. turn runs round the hem, depth is the height of the pleat."""
    a=TAU*np.asarray(turn);d=np.clip((y-8.7)/14.9,0,1)
    e=.80+.20*np.clip(d*2.2,0,1)
    sx=np.sign(sin(a))*abs(sin(a))**e;cz=np.sign(cos(a))*abs(cos(a))**e
    back=np.maximum(0,-cos(a))
    rx=3.12+(5.55+.45*grand)*(.60*d+.40*d**1.8)+depth
    rz=2.08+(4.45+.30*grand)*(.68*d+.32*d**1.7)+.55*back*d+depth
    tail=(.35+2.35*grand)*back**2*d**2.7
    return np.stack(np.broadcast_arrays(rx*sx,np.minimum(23.82,y),-rz*cz+tail),-1)

def skirt(grand=0):
    steps=np.array([0,.17,.38,.60,.80,.92])
    f=np.r_[(np.arange(PLEATS)[:,None]+steps).ravel(),PLEATS]
    lift=np.where(f%1<=.80,(f%1/.80)**1.2,(1-f%1)/.20)
    t=np.linspace(0,1,29)[:,None]
    for j in range(4):
        turn=(j+f/PLEATS)/4
        # Folds settle at slightly different lengths as they hang.
        hang=.10*sin(TAU*2*turn+.6)+.07*sin(TAU*5*turn)
        hem=23.42+.18*grand+hang
        y=8.75+(hem-8.75)*t
        sway=.004*sin(TAU*(1.4*t+3*turn))*t
        depth=(.05+.46*t**.9)*lift+.16*t**2*sin(TAU*6*turn+.8)
        p=flare(turn+sway,y,depth,grand)
        cloth=grid(p)
        # Knife pleats have uneven steps, so lay the woven folds along true width.
        cloth.vertices[:,3]=np.tile(f/PLEATS,len(t))
        yield 'silk',cloth
        yield 'crepe',tube(p[-1],.04,5)
        # Rolled facing closes the hem against the petticoat.
        e=np.linspace(0,1,3)[:,None]
        yield 'crepe',grid(flare(turn,hem+.02-.75*e*e,depth[-1:]*(1-e)-.38*e,grand),reverse=True)

def petticoat(grand=0):
    turn=np.linspace(0,1,73)[None];t=np.linspace(0,1,15)[:,None]
    y=8.8+(22.75-8.8)*t
    yield 'crepe',grid(flare(turn,y,-.16-.20*t+.10*t*cos(TAU*18*turn),grand),True)

def shoes():
    for m,p in boot():yield dict(deep='crepe',ivory='blouse',silver='gold',ice='gold')[m],p

def fan():
    for m,p in ribs():yield dict(silver='gold',navy='crepe',ivory='blouse',fan='lace')[m],p
def handle():
    for m,p in pivot():yield 'gold' if m=='silver' else 'crepe',p

# ---------------------------------------------------------------- hair
def crown():
    yield from head()
    # The parting lifts into two small peaks before the fringe falls away.
    for s in (-1,1):
        for j in range(3):
            q=[[s*.10,-8.80,.9-.2*j],[s*(.42+.30*j),-9.28+.06*j,-.9],[s*(1.05+.55*j),-9.12+.16*j,-2.35],
               [s*(2.0+.52*j),-8.36+.24*j,-3.42+.12*j],[s*(2.95+.35*j),-7.0+.35*j,-3.80+.2*j],[s*(3.62+.2*j),-5.35+.4*j,-3.42+.35*j]]
            yield 'berry',lock(q,[.16,.44,.58,.56,.42,.03],26,[0,0,1],.42,-.28*s,8)

def fringe():
    """Soft parted fringe. Pieces leave the part together and curl towards the temples."""
    # Tip, tip height, outward sweep and width. Long and short pieces alternate.
    right=[(.30,-3.62,.30,.80),(.78,-4.42,.62,1.0),(1.52,-3.86,.72,1.08),(2.06,-4.52,.86,1.0),(2.86,-3.92,.92,1.05),(3.44,-3.02,.80,.95),(3.92,-2.05,.62,.85)]
    left=[(.22,-4.30,.34,.85),(.94,-3.74,.60,1.05),(1.44,-4.47,.80,.95),(2.24,-3.98,.86,1.08),(2.78,-4.44,.92,.95),(3.40,-3.20,.86,1.0),(3.92,-2.25,.62,.85)]
    for s,tips in ((1,right),(-1,left)):
        for i,(x,y,sweep,wide) in enumerate(tips):
            t=x/3.92;k=sin(2.3*i+s)
            q=[[.08+.18*x,-8.90,-.40+.12*k],[.12+.34*x,-9.08+.20*t,-2.25+.25*t],[.10+.56*x,-8.50+.12*t,-3.66+.42*t*t],
               [.06+.76*x,-7.42+.05*k,-4.26+.50*t**3],[x*.90-.30*sweep,-6.22,-4.45+.48*t**3-.04*k],
               [x-.46*sweep,-5.22,-4.42+.44*t**3],[x-.16*sweep,y-.42,-4.22+.44*t**3],[x+.34*sweep,y,-4.02+.50*t**3]]
            m=lock(np.array(q)*[s,1,1],np.array([.22,.46,.62,.66,.60,.46,.24,.006])*wide,30,flat=.38,twist=.25*s*k,sides=8)
            v=m.vertices;blend=np.clip((-v[:,1]-4.4)/2.2,0,1)
            v[:,5:]=unit(v[:,5:]+blend[:,None]*np.array([s*x*.10,-.55,-1.05]))
            yield 'berry',m
        # See-through hairs cross the gaps in the same direction.
        for i,(x,y,sweep) in enumerate([(.55,-3.35,.7),(1.35,-3.42,.9),(2.35,-3.45,1.05),(3.1,-2.75,.95)]):
            t=x/3.92
            yield 'berry',lock(np.array([[.6*x,-7.6,-4.10],[.82*x-.1,-6.5,-4.55+.4*t**3],[x-.45*sweep,-5.4,-4.55+.4*t**3],[x-.25*sweep,-4.4,-4.36+.38*t**3],[x+.35*sweep,y,-4.12+.3*t**3]])*[s,1,1],[.05,.12,.11,.07,.004],22,sides=6)
def temples():
    """Corner pieces roll back over the ears, then fall and move with the long waves."""
    for s in (-1,1):
        for j in range(3):
            q=[[.35+.3*j,-9.02,-1.9+.75*j],[1.95+.25*j,-8.78,-2.95+1.0*j],[3.25+.18*j,-7.55,-3.40+1.15*j],[3.98+.10*j,-5.8,-3.05+1.25*j],
               [4.26+.04*j,-4.1,-2.35+1.25*j],[4.20,-2.5,-1.60+1.3*j],[4.36-.08*j,-1.0,-.45+1.2*j],[4.75-.35*j,.7,.75+1.05*j],[5.35-.6*j,2.7,2.0+.75*j],[5.25-.7*j,4.9+.4*j,3.0+.55*j],[5.75-.8*j,6.9+.5*j,3.6+.5*j]]
            yield 'berry',lock(np.array(q)*[s,1,1],[.2,.62,.84,.86,.84,.80,.74,.62,.40,.01],42,[0,0,1],.36,.25*s,9)

def strand(d,layer,end,phase,width,bend=1.,length=7.2):
    """One long S wave from the parting to the hip."""
    y=np.array([-8.95,-8.75,-7.7,-5.8,-3.6,-1.5,.5,2.4,4.3,6.2,8.1,10.0,11.9,13.5,end])
    y[6:]=.5+(y[6:]-.5)*(end-.5)/(y[-1]-.5)
    k=np.clip((y+7.4)/9,0,1)**1.3;low=np.clip((y-.5)/11,0,1)
    half=np.interp(y,[-9,-8.4,-6.6,-3.6,-.5,2.5,6,10,16],[.4,2.5,4.0,4.3,4.8,6.0,6.9,7.2,6.0])
    wave=sin(TAU*(y+phase)/length)
    x=half*d+k*bend*(.62+.42*low)*wave*(1+.25*abs(d))+.12*sin(1.3*y+phase)*k
    back=np.interp(y,[-9,-8.6,-7.0,-4,-1,2,6,10,16],[-.5,1.6,3.55,4.45,4.55,4.7,5.15,5.75,6.2])
    z=back-(1.75+.4*k)*abs(d)**2.2*np.interp(y,[-9,-6,0,6,16],[.6,1.7,1.6,1.15,.8])+layer*np.clip((y+9)/3,.3,1)+k*(.30+.30*low)*bend*cos(TAU*(y+phase)/length+.5)
    n=len(y);w=width*np.interp(np.linspace(0,1,n),[0,.06,.18,.4,.62,.80,.93,1],[.22,.62,.98,1.05,1.12,.90,.46,.008])
    w*=1+.16*cos(TAU*(y+phase)/length+1)
    # Ends turn into a loose curl instead of a straight point.
    curl=np.linspace(0,1,n)**7
    x+=curl*.45*sin(phase*3.1+d*4);z+=curl*.45*cos(phase*2.3)
    q=put([x,y,z],1)
    # Roots leave the parting and arch over the crown before falling.
    q[0]=[.30*d,-8.98,-.55];q[1]=[1.95*d,-9.08+.22*d*d,1.35-.35*d*d+.25*layer]
    return q,w

def waves():
    # Deep shaded layer, broad middle layer, then narrower locks riding on top.
    for i in range(7):
        d=(i-3)/3.2
        q,w=strand(d,-.55,14.6+.8*cos(i*2.1),.9*d+.6,1.75,.9)
        yield 'wine',lock(q,w,42,[1,0,-.6*d],.36,0,7)
    middle=[(-1.0,13.1),(-.74,14.8),(-.50,13.6),(-.24,15.6),(.03,14.3),(.30,15.4),(.52,13.4),(.77,14.9),(1.0,12.7)]
    for i,(d,end) in enumerate(middle):
        q,w=strand(d,.02+.20*(i%2),end,1.0*d+.42*sin(i*1.9),1.30)
        yield 'berry',lock(q,w,60,[1,0,-.7*d],.46,.55*sin(i*2.1),9)
    top=[(-.86,12.0,.62),(-.61,14.2,.76),(-.34,12.6,.60),(-.08,15.0,.78),(.17,12.9,.62),(.42,14.5,.74),(.66,12.2,.60),(.90,13.8,.66)]
    for i,(d,end,wide) in enumerate(top):
        q,w=strand(d,.52,end,1.0*d+.35+.55*sin(i*2.7),wide,1.08,7.0+.35*sin(i))
        yield 'berry',lock(q,w,56,[1,0,-.6*d],.52,.7*cos(i*1.7),8)
    # Loose fine strands leave the outline alive without fraying it.
    for i,d in enumerate((-1.04,-.45,.38,1.05)):
        q,w=strand(d,.50,14.0+.9*cos(i*1.8),1.0*d+.9+.3*i,.15)
        q[6:,0]+=.20*np.sin(np.linspace(0,7,len(q)-6)+i)*np.linspace(0,1,len(q)-6)
        yield 'berry',lock(q,w,50,sides=5,flat=.6)

def cheeks(tucked=False):
    """A swept curl on either side of the face. H tucks them behind the shoulders."""
    for s in (-1,1):
        q=[[s*2.1,-8.35,-3.0],[s*3.42,-6.9,-3.55],[s*3.98,-4.9,-3.36],[s*3.92,-3.0,-3.05],[s*3.86,-1.3,-3.02]]
        if tucked:
            q+=[[s*4.45,-.35,-1.7],[s*5.05,.25,.5],[s*5.2,1.5,2.6],[s*4.7,3.6,3.7],[s*5.3,5.4,4.0]]
        else:
            long=1 if s>0 else .72
            q+=[[s*4.15,.35,-3.35],[s*3.62,2.0*long+.1,-3.78],[s*4.18,3.9*long,-3.86],[s*4.72,5.6*long,-3.55],[s*4.12,7.3*long,-3.60],[s*4.55,8.9*long,-3.42]]
        yield 'berry',lock(q,[.26,.46,.47,.42,.44,.50,.46,.36,.20,.008],54,[0,0,1],.52,.55*s,9)
        p=path(q,46);t=np.linspace(0,1,46)
        p[:,0]+=s*(.26*sin(t*12+.5)+.12)*np.clip(t*3,0,1);p[:,2]-=.20
        yield 'berry',lock(p,[.07,.15,.17,.15,.11,.006],44,flat=.6,twist=.6*s,sides=6)
        p=path(q,40);t=np.linspace(0,1,40)
        p[:,0]+=s*.40*sin(t*10+2.4)*np.clip(t*2.5,0,1);p[:,1]+=.5*t;p[:,2]+=.18
        yield 'berry',lock(p,[.05,.09,.10,.07,.004],38,flat=.7,sides=5)

parts=dict(blouse=blouse,jabot=jabot,bow=bow,waistcoat=waistcoat,sleeve=sleeve,wraps=wraps,connector=connector,
           skirt=skirt,petticoat=petticoat,shoes=shoes,fan=fan,handle=handle,
           crown=crown,fringe=fringe,temples=temples,waves=waves,cheeks=cheeks)

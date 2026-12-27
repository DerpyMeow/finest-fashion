"""AV1. Obsidian Couture: ruched mermaid gown, sculptural hood, three trains, opera gloves and diamonds."""
import numpy as np
from numpy import sin,cos,exp,pi
from .core import TAU,Mesh,grid,path,unit,tube,orb
from .winter import lathe
from .penelope import lock
from .materials import rgb
from .anok import (put,bell,ease,power,patch,facing,trunk,chest,evenly,curve,limb,thumb,ARM,HAND,brow_point,skull,at,MARKS,F)

# ---------------------------------------------------------------- shared fold fields
# Geometry and cloth textures read the same functions, so painted sheen sits on the real folds.
def wrap(t):return (t+.5)%1-.5
def crest(d,w):
    """A rounded fold with a crisp top."""
    return 1/(1+(d/w)**2)**1.6

def between(q,lines):
    """Position inside the uneven band that holds q, with the band's width and number."""
    k=np.clip((q[None]>=lines).sum(0)-1,0,len(lines)-2)
    lo=np.take_along_axis(lines,k[None],0)[0];hi=np.take_along_axis(lines,k[None]+1,0)[0]
    return np.clip((q-lo)/np.maximum(hi-lo,1e-6),0,1),hi-lo,k

# Bodice tucks. Each band has its own width all the way round, so tucks narrow, meet and run out.
_r=np.random.default_rng(47);TUCKS=25
_amp=_r.normal(0,1,(TUCKS,4))*[.34,.20,.09,.03];_arg=_r.uniform(0,TAU,(TUCKS,4))
_wide=np.array([1,.8,1.5,.55,1.1,1.9,.5,.8,1.35,.45,1.7,.9,.55,1.25,.6,1.8,.7,1.15,.45,1.5,.6,1.0,1.55,.5,1.1])
def ruche(turn,h):
    """Height of the draped tucks. h runs 0 at the neckline to 1 at the hip seam."""
    turn,h=np.broadcast_arrays(np.asarray(turn,float),np.asarray(h,float));x=TAU*turn
    # The cloth is pulled across the body: it climbs to one side at the bust and to the other at the hip.
    slant=.062*sin(x+.35)*bell(h-.20,.26)-.055*sin(x-.25)*bell(h-.68,.26)
    q=np.clip(h+slant*ease(h*7)*ease((1-h)*7),0,.9999)
    w=np.stack([np.exp(sum(_amp[i,m]*cos((m+1)*x+_arg[i,m]) for m in range(4))) for i in range(TUCKS)])
    w=w*_wide.reshape((-1,)+(1,)*x.ndim);w=np.maximum(.10,w);w[0]=2.1;w[1]=.75+.35*cos(x+1)
    lines=np.concatenate((np.zeros((1,)+x.shape),w.cumsum(0)));lines=lines/lines[-1]
    s,wide,k=between(q,lines)
    # A broad tensioned face swells downwards, then turns sharply under.
    fold=sin(pi*s**1.55)**.85*(1-.25*s)
    return fold*np.clip(wide*TUCKS,.05,1.75)**.75
# Skirt gores: broad planes between deep creases. Widths, then the sideways drift of each crease towards the hem.
GORES=np.array([1.55,.62,1.30,.85,1.05,.50,1.25,1.10,.58,1.45,.72,1.15,.95,.48,1.35,.80])
DRIFT=np.array([.012,-.010,.014,-.006,.010,.016,-.012,.006,-.010,.012,-.014,.008,-.008,.013,-.012,-.006])
LEAN=np.array([.42,.60,.55,.40,.62,.50,.45,.58,.52,.40,.60,.46,.56,.50,.44,.58])
def cloth(turn,t):
    """Skirt fold height. turn runs round the hem and t from the hip seam to the floor."""
    turn,t=np.broadcast_arrays(np.asarray(turn,float),np.asarray(t,float))
    e=np.r_[0,GORES.cumsum()]/GORES.sum();q=(turn+.0532)%1;n=len(GORES)
    sway=np.interp(q,np.r_[e],np.r_[DRIFT,DRIFT[0]])
    q=np.clip((q-sway*sin(2.0*t)*1.0),0,.99999)
    lines=np.broadcast_to(e.reshape((-1,)+(1,)*q.ndim),(n+1,)+q.shape)
    s,wide,k=between(q,lines);lean=LEAN[k]
    p=np.where(s<lean,s/lean,(1-s)/(1-lean))
    gore=(1-(1-p)**3.1)*np.clip(wide*n,.4,1.5)**.7*(1-.32*ease((t-.62)/.38))
    # Shorter tucks leave the seam and die out inside the broad planes.
    tuck=(.5+.5*cos(TAU*(s*np.where(wide*n>1,3,2)+.13*k)))**2*bell(t-.10,.17)*sin(pi*s)
    # One soft diagonal break crosses each wide plane.
    brk=np.where(wide*n>.9,.20*(1-np.clip(abs(s-(.30+.55*t))/.22,0,1))**1.3*ease((t-.15)/.3)*ease((1.05-t)/.4),0)
    return 1.45*gore*ease(t*2.6+.12)+.42*tuck+brk-.80*ease(t*2.2)
def gathers(turn):
    """Uneven tucks caught in the hip seam."""
    x=TAU*turn
    return .5+.5*cos(30*x+1.3*sin(3*x)+.9*sin(7*x))*(.70+.30*sin(5*x+1))

# Hood pleats for one half, from the bust at c=0 to the crown at c=.5. Each line gives c at four depths,
# the flank widths on both sides, a height and the depths between which it lives.
PLEATS=[((.026,.034,.044,.054),.018,.010,.40,.06,1.1),((.048,.070,.094,.110),.028,.010,.85,.03,1.1),((.074,.112,.142,.160),.034,.011,1.0,.04,1.1),
        ((.112,.158,.188,.204),.032,.013,.95,.08,1.1),((.172,.205,.232,.248),.030,.016,.72,.14,1.1),((.236,.246,.268,.288),.020,.032,.60,.10,1.1),
        ((.318,.292,.294,.316),.013,.040,1.0,.05,1.1),((.372,.334,.326,.340),.013,.040,.74,.10,1.1),((.424,.386,.366,.370),.013,.038,1.0,.06,1.1),
        ((.470,.436,.410,.402),.014,.032,.66,.12,1.1),((.505,.484,.454,.440),.018,.028,.85,.24,1.1),((.505,.508,.502,.480),.020,.020,.50,.40,1.1)]
def pleat(c,v):
    """Crisp folded planes. Straight flanks meet at a narrow crest, as in pressed taffeta."""
    c,v=np.broadcast_arrays(np.asarray(c,float),np.asarray(v,float));h=np.zeros(c.shape)
    for keys,w0,w1,a,lo,hi in PLEATS:
        line=curve(np.column_stack(([0,.33,.67,1],keys)),np.clip(v,0,1))[0]
        d=c-line;w=np.where(d<0,w0,w1)*(1.15+.55*v)
        tent=1-(np.sqrt((d/w)**2+.02)-.1414)
        h=np.maximum(h,a*np.maximum(0,tent)*ease((v-lo)/.20)*ease((hi-v)/.16))
    # One tuck crosses the shoulder.
    h=h-.42*bell(v-(.70-.55*(c-.06)),.030)*ease((c-.05)/.03)*ease((.24-c)/.05)
    return h

# ---------------------------------------------------------------- textiles
def textile(kind,color,res):
    y,x=np.mgrid[:res,:res]/(res-1);X=x*TAU;Y=y*TAU;c=rgb(color)
    rng=np.random.default_rng(410+sum(map(ord,kind)))
    raw=rng.normal(0,1,(res,res));weave=(raw+np.roll(raw,1,1)+np.roll(raw,2,1)+np.roll(raw,3,1))/4
    def crinkle(seed,count,length):
        """Sparse soft creases, as in pressed taffeta."""
        r=np.random.default_rng(seed);out=np.zeros((res,res))
        for _ in range(count):
            a,b,q=r.uniform(0,1),r.uniform(0,1),r.uniform(0,pi)
            dx=wrap(x-a);dy=wrap(y-b);s=dx*cos(q)+dy*sin(q);d=dy*cos(q)-dx*sin(q)+.6*s*s*r.uniform(-1,1)
            k=exp(-(s/length)**2);out+=k*r.uniform(.4,1)*(bell(d,.006)-.8*bell(d-.010,.007))
        return out
    def light(h,scale):
        """Soft top light on a height field, with shaded valleys."""
        gx=np.gradient(h,axis=1)*res*scale
        n=(h-h.min())/(np.ptp(h)+1e-9)
        return .34+.98*n+.32*np.tanh(gx),np.maximum(0,n-.55)**1.5*3
    if kind in ('ob_silk','ob_train'):
        # Half the hem each: silk covers the front, train covers the back.
        turn=(x-.5)*.5+(0 if kind=='ob_silk' else .5)
        t=np.clip(y/.62,0,1);h=cloth(turn%1,t);tail=ease((y-.52)/.30)
        base,gloss=light(h,.035)
        tuck=bell(t,.16)*(gathers(turn)-.5)
        img=c*(base*(1+.14*tail)+.55*tuck+.018*weave+.15*crinkle(5 if kind=='ob_silk' else 6,46,.07))[...,None]
        img+=(gloss*(.80+.20*sin(3*Y+2*X))*(1-.50*tail))[...,None]*[30,30,35]
        img*=(1-.30*bell(t,.05)*(1-tail))[...,None]
    elif kind=='ob_ruche':
        h=ruche(x,y);dy=np.gradient(h,axis=0)*res
        base=.58+.36*np.clip(h,0,1.3)
        img=c*(base+.02*weave+.10*crinkle(11,30,.05))[...,None]
        img+=(np.clip(h-.55,0,1)**1.3*(.65+.35*cos(2*X+.6)))[...,None]*[38,38,43]
        img*=(1-.38*np.clip(dy/-26,0,1))[...,None]
    elif kind=='ob_taffeta':
        # One half of the hood fills the tile, so creases stay fine. The other half mirrors it.
        h=pleat(x*.5,y);gx=np.gradient(h,axis=1)*res;gy=np.gradient(h,axis=0)*res
        plane=np.tanh(gx*.045);deep=np.clip(.30-h,0,.6)/.6
        base=1.0+.46*plane-.50*deep**1.3+.14*np.tanh(-gy*.05)
        img=c*(base+.02*weave+.20*crinkle(21,70,.05)+.10*crinkle(22,46,.10))[...,None]
        img+=(np.clip(plane-.35,0,1)**1.2*(.55+.45*sin(5*Y+4*X)))[...,None]*[74,76,86]
        img+=(np.clip(h-.55,0,1)**2*(.6+.4*sin(7*Y+2*X)))[...,None]*[46,47,54]
    elif kind=='ob_lining':
        img=c*(.90+.12*cos(5*X+sin(2*Y))+.03*weave+.18*crinkle(31,26,.08))[...,None]
    elif kind=='ob_slip':
        img=c*(.95+.02*weave)[...,None]
    elif kind=='ob_leather':
        # Rows follow the arm. Wrinkles gather at the elbow and the wrist.
        crease=np.zeros_like(x)
        for at,spread,count in ((.17,.07,7),(.66,.055,6),(.42,.16,4)):
            r=np.random.default_rng(int(at*1000))
            for _ in range(count):
                q=at+r.normal(0,spread);slope=r.uniform(-.02,.02);u=wrap(x-r.uniform(0,1))
                d=y-q-slope*sin(X+q*40)-.012*sin(2*X+q*90)
                crease+=ease(1-abs(u)/.36)*(bell(d-.006,.007)-.9*bell(d,.0055))
        shine=.55*bell(wrap(x-.12-.012*sin(3*Y)),.050)+.85*bell(wrap(x-.88+.010*sin(4*Y)),.036)+.30*bell(wrap(x-.52),.07)
        img=c*(.92+.10*cos(X)+.25*crease)[...,None]+(np.clip(shine*(.75+.25*sin(9*Y+X))+.42*np.maximum(0,crease),0,1.2))[...,None]*[74,74,80]
    elif kind=='ob_gem':
        # Crisp facets: broad tonal planes with small bright flashes.
        k=np.floor(x*8)+np.floor(y*5)*3
        tone=.80+.24*(.5+.5*sin(k*2.4))
        img=c*tone[...,None]+(np.clip(sin(k*5.1),0,1)**3)[...,None]*[60,62,70]
    else:raise ValueError('Unknown couture material '+kind)
    return np.dstack((img,y*0+255)).clip(0,255).astype('uint8')

# ---------------------------------------------------------------- bodice
SEAM=13.0;NECK=3.62
def neckline(turn):
    """Folded upper edge: a soft dip at centre front, a little higher under the arms."""
    x=TAU*turn
    return NECK+.16*exp(-(wrap(turn)/.035)**2)-.10*exp(-((abs(wrap(turn))-.10)/.05)**2)+.34*(.5-.5*cos(x))**2
def bodice(section='upper'):
    """One continuous ruched tube. Its lower half moves with the hips and the skirt."""
    n=np.linspace(0,1,77);a=evenly(n);h=np.linspace(0,1,92)[:,None]
    top=neckline(n)[None];y=top+(SEAM+.25-top)*h
    fade=ease(h*14+.25)*ease((1-h)*9+.15)
    r=ruche(n[None],h)*fade
    p=trunk(a[None],y,.12+.02*h+.120*r)
    # Tucks sag slightly below their crest.
    p[...,1]+=.05*r
    split=66
    m=grid(p,True)
    if section=='upper':
        yield 'ruche',patch(m,77,rows=slice(0,split+1))
        # Rolled edge with a real return into the lining.
        rim=p[0]
        t=np.linspace(0,1,8)[:,None]
        off=.16+.10*sin(pi*t)-.30*t;yy=neckline(n)[None]+.05-.17*sin(pi*np.minimum(1,t*1.15))+.55*np.maximum(0,t-.5)
        yield 'taffeta',facing(grid(trunk(a[None],yy,off),True),[0,6,0])
    else:yield 'ruche',patch(m,77,rows=slice(split,None))

# ---------------------------------------------------------------- skirt and trains
FLARE=np.array([[12.65,3.52,2.26,2.60],[13.0,3.90,2.62,2.98],[13.5,4.36,3.05,3.48],[14.6,4.95,3.62,4.25],[16.4,5.85,4.45,5.40],[18.6,6.90,5.40,6.75],[20.6,7.80,6.20,7.95],[22.2,8.35,6.70,8.85],[23.0,8.40,6.75,9.15],[23.7,8.00,6.40,9.25]])
FLOOR=23.70;TOPY=12.65;DROP=FLOOR-TOPY
TRAIN=dict(practical=5.5,extended=17.0,runway=35.0)
def spread_tail(turn):
    d=np.clip(abs(wrap(turn-.5))/.25,0,1)
    return (1-d**2.5)**1.7
def gown(turn,p,length,off=0):
    """Point on the skirt. p runs from seam to hem. Rear columns continue along the floor."""
    turn,p=np.broadcast_arrays(np.asarray(turn,float),np.asarray(p,float))
    a=TAU*turn;back=spread_tail(turn);run=length*back
    s=p*(DROP+run);t=np.clip(s/DROP,0,1);e=np.maximum(0,s-DROP);f=np.where(run>.01,e/np.maximum(run,.01),0)
    y=TOPY+np.minimum(s,DROP)
    rx,rf,rb=curve(FLARE,y)
    c=cos(a);k=.86
    h=cloth(turn,t);g=gathers(turn)*bell(t-.05,.13)
    fold=(.12+1.02*t**.85)*h+.34*(g-.25)*ease(t*22)+off
    fold=fold*(1-.80*ease(e/5.))
    x=(rx+fold)*power(sin(a),k);z=np.where(c>0,-(rf+fold),rb+fold)*abs(c)**k
    # The rear leans outwards before it meets the ground, then runs level behind.
    lean=back*np.minimum(1,length/12)
    z=z+lean*2.4*t**3+e-lean*1.1*(1-exp(-e/1.1))
    x=x*(1+(.12+.42*length/36)*ease(f*1.15)*ease(back*2))
    ridge=np.maximum(0,h+.10)
    # Heavy silk pools in soft oblique waves that break against each other.
    b=wrap(turn-.5)*4
    pool=(.62*sin(.78*e+5.5*b+.9*sin(.33*e+3*b))+.42*sin(.46*e-7.5*b+1.3)+.24*sin(1.55*e+11*b))*ease(e/3)*(1-.45*f)*(.35+.65*length/36)
    ground=(.95*ridge*(1-.55*f)+np.maximum(0,pool)+.10)*ease(e/2.0)*ease((1-f)*7+.05)
    raw=y+.5*e
    y=y+(FLOOR-.55*np.log1p(exp((FLOOR-raw)/.55))-y)*ease(back*5)
    y=y-ground
    # Front and side hem: soft bubble, slightly uneven, turned under.
    y=y-(1-ease(back*3))*t**5*(.34+.16*cos(TAU*3*turn+.5)-.26*h)
    tuck=ease((t-.93)/.07)*(1-ease(back*4))
    x=x*(1-.035*tuck);z=z*(1-.035*tuck)
    return put([x,np.minimum(y-.0*off,23.74),z])
def skirt(train='practical'):
    L=TRAIN[train];rows={'practical':32,'extended':42,'runway':56}[train]
    n=np.linspace(-.25,.75,177);p=np.linspace(0,1,rows)
    q=(p**1.0)[:,None]
    pts=gown(n[None],q,L);m=grid(pts,True)
    s=q*(DROP+L*spread_tail(n)[None])
    v=np.where(s<DROP,.62*s/DROP,.62+.38*np.clip((s-DROP)/36,0,1))
    m.vertices[:,4]=v.ravel()
    for name,part,start in (('silk',slice(0,89),-.25),('train',slice(88,177),.25)):
        g=patch(m,177,cols=part);g.vertices[:,3]=np.clip((np.tile(n[part],rows)-start)/.5,0,1);yield name,g
    # Gathered heading that stands just above the hip seam.
    k=np.linspace(0,1,161);t=np.linspace(0,1,4)[:,None];ruff=gathers(k)
    a=evenly(k)
    yield 'taffeta',facing(grid(trunk(a[None],SEAM+.16-(.30+.20*ruff)*t,.30+.05*t+.10*ruff*(.4+t)),True),[0,12,0])
    # Returned hem. It closes the edge against the inner skirt.
    e=np.linspace(0,1,4)[:,None]
    edge=pts[-1][None];inner=np.array([.93,1,.93])*edge-[0,.75,0]
    tail=spread_tail(n)[None,:,None]
    inner=np.where(tail>.02,edge*[.985,1,1]-np.array([0,.10,.9])*np.minimum(1,tail*6),inner)
    yield 'lining',facing(grid(edge+(inner-edge)*(e**1.4)[...,None]+put([0*e,.05*sin(pi*e),0*e]),True),[0,60,0])
def foundation():
    """Opaque inner skirt. It closes every view up the hem and is shared by all trains."""
    n=np.linspace(0,1,65);a=TAU*n;y=np.linspace(12.6,22.8,14)[:,None]
    rx,rf,rb=curve(FLARE,y);d=.60+.45*ease((y-14.5)/7)
    c=cos(a)[None];wave=.12*cos(16*a)[None]*ease((y-14)/8)
    x=(rx-d+wave)*power(sin(a),.86)[None];z=np.where(c>0,-(rf-d+wave),rb-d+wave)*abs(c)**.86
    yield 'underdress',facing(grid(put([x,y,z]),True),[0,17,0])

# ---------------------------------------------------------------- hood
# Traced control net. Nine stations run from the bust, up the opening, to the crown.
# Seven rings run from the rim over the framing plane and the shoulder to the tucked hem.
RAISED=np.array([
 [[0,3.80,-2.98],[0,3.72,-3.16],[0,3.86,-3.26],[0,4.08,-3.26],[0,4.32,-3.14],[0,4.48,-2.96],[0,4.52,-2.60]],
 [[1.10,3.22,-3.05],[1.42,3.10,-3.42],[2.05,3.24,-3.74],[2.70,3.72,-3.86],[3.05,4.36,-3.68],[3.00,4.80,-3.26],[2.70,4.75,-2.60]],
 [[2.72,1.98,-3.30],[3.28,1.86,-3.90],[4.25,2.16,-4.42],[5.60,2.96,-4.56],[6.30,4.14,-4.10],[5.90,5.00,-3.42],[4.60,4.90,-2.45]],
 [[4.22,.55,-3.58],[5.00,.42,-4.12],[6.30,.66,-4.22],[7.85,1.80,-3.62],[8.50,3.60,-2.76],[7.75,5.02,-2.05],[6.00,4.95,-1.60]],
 [[4.86,-1.30,-3.76],[5.75,-1.40,-3.95],[7.10,-.75,-3.05],[8.70,.95,-1.80],[9.40,3.25,-.95],[8.55,5.10,-.55],[6.60,5.00,-.40]],
 [[4.55,-3.80,-3.84],[5.35,-3.98,-3.66],[6.35,-3.00,-1.95],[8.00,-.45,-.05],[9.10,2.60,.95],[8.45,5.00,1.15],[6.50,4.95,.75]],
 [[3.66,-6.45,-3.86],[4.32,-6.72,-3.36],[5.05,-5.55,-.45],[6.50,-2.45,2.05],[7.75,1.55,2.95],[7.40,4.70,3.00],[5.70,4.75,2.05]],
 [[2.10,-8.95,-3.80],[2.48,-9.42,-3.05],[2.95,-8.45,1.05],[4.05,-4.90,4.25],[5.05,.10,5.15],[4.95,4.45,4.65],[3.85,4.55,2.95]],
 [[0,-10.15,-3.75],[0,-10.75,-2.90],[0,-10.05,1.55],[0,-6.35,4.95],[0,-.90,6.05],[0,4.30,5.45],[0,4.45,3.35]]])
# The crown falls behind the neck in three heavy folds. The front stations keep the open neckline.
LOWERED=np.array([
 [[0,3.80,-2.98],[0,3.72,-3.16],[0,3.86,-3.26],[0,4.08,-3.26],[0,4.32,-3.14],[0,4.48,-2.96],[0,4.52,-2.60]],
 [[1.15,3.22,-3.05],[1.46,3.10,-3.42],[2.08,3.24,-3.72],[2.70,3.72,-3.82],[3.05,4.36,-3.66],[3.00,4.80,-3.26],[2.70,4.75,-2.60]],
 [[2.90,2.05,-3.15],[3.42,1.90,-3.72],[4.35,2.16,-4.20],[5.60,2.96,-4.32],[6.20,4.14,-3.95],[5.85,5.00,-3.36],[4.60,4.90,-2.45]],
 [[4.42,1.00,-2.75],[5.02,.55,-3.25],[6.30,.76,-3.50],[7.65,1.85,-3.20],[8.30,3.60,-2.56],[7.65,5.02,-2.00],[6.00,4.95,-1.60]],
 [[5.05,.30,-1.20],[5.75,-.40,-1.50],[7.00,-.15,-1.65],[8.35,1.30,-1.35],[9.00,3.30,-.90],[8.30,5.10,-.55],[6.60,5.00,-.40]],
 [[4.80,.00,.75],[5.55,-.95,.80],[6.85,-.85,.95],[8.15,.80,1.15],[8.75,3.10,1.20],[8.10,5.00,1.10],[6.40,4.95,.75]],
 [[3.85,-.25,2.35],[4.45,-1.45,2.80],[5.70,-1.65,3.65],[7.00,.10,4.15],[7.50,2.75,3.80],[6.95,4.85,3.05],[5.50,4.75,1.95]],
 [[2.15,-.45,3.15],[2.50,-1.85,3.95],[3.35,-2.30,5.60],[4.40,-.35,6.60],[4.85,2.65,6.00],[4.60,4.95,4.55],[3.70,4.65,2.70]],
 [[0,-.50,3.40],[0,-2.00,4.35],[0,-2.50,6.25],[0,-.45,7.45],[0,2.75,6.85],[0,5.05,5.10],[0,4.55,3.05]]])
def net(control,per=12,rows=39):
    """Smooth closed patch through a mirrored control net."""
    k=np.concatenate((control,control[-2::-1]*[-1,1,1]));m=len(k)
    k=np.concatenate((k[-4:-1],k,k[1:4]))
    rings=[path(k[:,j],(m+5)*per+1)[3*per:-3*per] for j in range(k.shape[1])]
    c=np.array(rings);w=c.shape[1]
    # Even steps down each column keep the pleats from bunching at the rim.
    out=[]
    for i in range(w):
        q=path(c[:,i],160);s=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()]
        mix=.55*s/s[-1]+.45*np.linspace(0,1,160);g=np.linspace(0,1,rows)
        out.append(np.stack([np.interp(g,mix,q[:,j]) for j in range(3)],1))
    out=np.array(out).transpose(1,0,2);out[:,-1]=out[:,0]
    return out
def hood(state='raised'):
    lowered=state=='lowered'
    base=net(LOWERED if lowered else RAISED);h,w=base.shape[:2]
    c=np.linspace(0,1,w);v=np.linspace(0,1,h)[:,None];half=np.minimum(c,1-c)[None]
    normal=facing(grid(base,True),[0,-1.5,0]).vertices[:,5:].reshape(h,w,3)
    # The wearer's left falls fuller. Its folds sit a little apart from the right side.
    left=(c<.5)[None]
    fold=np.where(left,pleat(half,v),pleat(half,np.clip(v*1.03-.015,0,1)))*np.where(left,1.22,1.05)
    fold=fold*ease(v*9)*ease((1-v)*6+.05)
    if lowered:
        rear=ease((half-.22)/.16)
        fold=fold*(1-.75*rear)+rear*(.62*np.maximum(0,sin(TAU*(2.35*v+.10*sin(TAU*3*half)))) **.8-.18+.20*sin(TAU*(5.1*v+.5*half)))*ease(v*6)*ease((1-v)*5)
    outer=base+normal*fold[...,None]
    outer[...,0]*=1+.03*ease(outer[...,0]/8)*ease((outer[...,1]+1)/4)
    m=facing(grid(outer,True),[0,-1.5,0])
    m.vertices[:,3]=np.clip(np.tile(2*half[0],h),0,1);yield 'taffeta',m
    # Lining: a smooth inner shell at a visible thickness.
    cols=np.r_[np.arange(0,w-1,4),w-1];rows=np.arange(0,int(h*.80),2)
    k=np.linspace(0,1,len(rows))[:,None,None]
    inner=base[np.ix_(rows,cols)]-normal[np.ix_(rows,cols)]*(.26+.12*k)
    if lowered:inner=base[np.ix_(rows,cols)]*[.90,1,.90]-normal[np.ix_(rows,cols)]*(.40+.80*k**.5)
    lin=facing(grid(inner,True),[0,-1.5,0]);lin.vertices[:,5:]*=-1;lin.faces=lin.faces[:,::-1]
    yield 'lining',lin
    # Folded rim, with a stitched return on the inside.
    a=np.linspace(0,1,7)[:,None,None];o=outer[0];i=inner[0]
    oi=np.stack([np.interp(np.arange(w),cols,i[:,j]) for j in range(3)],1)
    out=unit(outer[0]-outer[2]);r=(o+(oi-o)*a)+out[None]*(.13*sin(pi*a)**.7)
    m=facing(grid(r,True),[0,-3,2]);m.vertices[:,3]=np.clip(np.tile(2*half[0],7),0,1);m.vertices[:,4]*=.06;yield 'taffeta',m
    # Underside: gathers the lower folds back to the bodice and closes the drape from below.
    t=np.linspace(0,1,5)[:,None,None];low=outer[-1][None]
    keep=np.array([.66,1,.72])*low+[0,-.40,0];keep[...,1]=np.maximum(keep[...,1],4.0)
    yield 'lining',facing(grid(low+(keep-low)*t,True),[0,-20,0])

# ---------------------------------------------------------------- gloves and shoes
def glove(side=1):
    s=side;cx=5.95*s
    y=np.r_[np.linspace(3.95,9.4,44)];arm=np.column_stack((y,curve(ARM,y).T))
    crease=.05*bell(y-5.35,.75)*sin(TAU*(y*1.9))+.045*bell(y-9.0,.6)*sin(TAU*(y*2.4+.3))+.012*sin(TAU*y*1.3)
    arm[:,1:]+=(.085+crease)[:,None]
    hand=HAND[1:].copy();hand[:,1:]+=.055;hand[-3:,0]+=.05
    rows=np.vstack((arm,hand));m=limb(rows,cx,n=26)
    # Wrinkles travel diagonally round the arm.
    v=m.vertices;q=np.arctan2(v[:,0]-cx,-v[:,2]);w=bell(v[:,1]-5.35,.9)+.8*bell(v[:,1]-9.0,.7)
    v[:,1]+=.10*w*sin(q*s+v[:,1]*2);v[:,4]=(v[:,1]-3.8)/8.4
    v[:,4]=np.clip(v[:,4],0,1);yield 'leather',m
    yield 'leather',thumb(s,cx,.045)
    # Turned cuff with a visible edge, open above onto the bare arm.
    top=curve(ARM,np.array([3.95]))[:,0]
    yield 'leather',lathe([[4.30,top[0]+.10,top[1]+.10],[4.0,top[0]+.15,top[1]+.15],[3.86,top[0]+.14,top[1]+.14],[3.84,top[0]+.07,top[1]+.07],[3.98,top[0]-.02,top[1]-.02]],30,.86,0,cx)
def heels():
    """Slender pump on the standard foot anchor, with a covered leg above it."""
    y=np.array([11.6,13,15,16.8,18.0,19.2,20.4,21.3,21.9,22.35])
    yield 'skin',lathe(np.column_stack((y,[1.02,1.0,.90,.76,.74,.76,.62,.46,.44,.46],[1.05,1.04,.92,.80,.80,.84,.68,.50,.50,.54])),18,1,0,0,.28)
    foot=[[0,22.05,.62],[0,22.45,.30],[0,22.95,-.45],[0,23.36,-1.20],[0,23.50,-1.85],[0,23.58,-2.45]]
    yield 'skin',lock([[0,21.9,.50],[0,22.35,.15],[0,22.80,-.50],[0,23.15,-1.10]],[.40,.46,.50,.42],10,[1,0,0],.72,sides=12,polish=.8)
    m=lock(foot,[.44,.56,.60,.68,.56,.004],22,[1,0,0],.62,sides=14,polish=.7);m.vertices[:,1]=np.minimum(m.vertices[:,1],23.90);yield 'leather',m
    # Topline and stiletto.
    a=np.linspace(0,TAU,27)
    yield 'leather',tube(put([.52*sin(a),22.62-.52*cos(a),-.36+.98*-cos(a)]),.055,6,closed=True)
    yield 'leather',lathe([[22.0,.40,.36],[22.45,.42,.40],[22.8,.24,.24],[23.3,.13,.14],[23.88,.13,.15],[23.9,.002,.002]],12,1,0,0,.72)

# ---------------------------------------------------------------- jewelry and tears
def stone(c,size,deep=1.):
    yield 'diamond',orb(c,np.array(size)*[1,1,deep],8,5,True)
def drop(c,w,h,d):
    """Faceted pear stone."""
    v=np.array([-1,-.82,-.45,0,.42,.76,.96,1.0]);r=np.array([.02,.22,.52,.84,1.0,.80,.36,.02])
    m=lathe(np.column_stack((c[1]+v*h,r*w,r*d)),10,1,0,c[0],c[2])
    q=m.vertices[m.faces].copy();q[:,:,5:]=unit(np.cross(q[:,2,:3]-q[:,0,:3],q[:,3,:3]-q[:,1,:3]))[:,None]
    return Mesh(q.reshape(-1,8),np.arange(q.size//8).reshape(-1,4))
def necklace():
    """Graduated stones that follow the neck and collarbones to a single pear drop."""
    pts=[]
    for a,y in ((pi,-.20),(2.45,-.14),(1.9,.02),(1.42,.20)):pts.append(trunk(a,y,.13))
    for x,y in ((1.40,.62),(1.20,1.10),(.90,1.62),(.50,2.10),(0,2.40)):pts.append(chest(x,y,.11))
    half=path(np.array(pts),160);step=np.linalg.norm(np.diff(half,axis=0),axis=1);s=np.r_[0,step.cumsum()]
    n=21;at=s[-1]*(np.linspace(0,1,n)**.94)
    left=np.stack([np.interp(at,s,half[:,k]) for k in range(3)],1)
    for side in (1,-1):
        yield 'silver',tube(half[::4]*[side,1,1]+[0,0,.02],.030,5)
        for i,p in enumerate(left[:-1]):
            r=.078+.052*(i/n)**1.5
            c=p*[side,1,1]
            yield 'silver',orb(c+[0,0,.02],[r*1.12,r*1.12,r*.62],7,3)
            yield from stone(c+[0,0,-.045 if i>7 else 0],[r,r,r*.85])
    c=left[-1]
    yield 'silver',orb(c,[.16,.16,.09],10,5);yield from stone(c+[0,0,-.06],[.14,.14,.11])
    y=c[1]+.52;q=chest(0,y,.17)
    yield 'silver',drop([0,y,q[2]+.03],.235,.36,.10);yield 'diamond',drop([0,y+.01,q[2]-.03],.19,.31,.13)
    for k in range(9):
        a=TAU*k/9;yield 'diamond',orb([.25*sin(a),y+.05-.35*cos(a),q[2]],.045,6,4,True)
def earrings():
    for s in (-1,1):
        c=np.array([skull(np.array(s*1.62),at(.50))[0]+s*.20,at(.632),.26])
        yield 'silver',orb(c,[.10,.17,.17],10,6);yield from stone(c+[s*.06,0,-.02],[.09,.14,.14])
        yield 'silver',tube([c+[s*.02,.14,0],c+[s*.05,.34,0],c+[s*.04,.50,0]],.026,5)
        yield from stone(c+[s*.05,.38,0],[.075,.085,.085])
        e=c+[s*.05,.88,0]
        yield 'silver',drop(e,.175,.40,.20);yield 'diamond',drop(e+[s*.035,.01,-.03],.165,.34,.19)
        for k in range(7):
            a=TAU*k/7;yield 'diamond',orb(e+[s*.05,.03-.37*cos(a),.20*sin(a)],.036,6,4,True)
def tears():
    """Five fine uneven runs of gold, placed by the traced portrait. Each ends in a small bead."""
    for i,(x,t0,l) in enumerate(MARKS['tears']):
        t=np.linspace(0,1,26)[:,None];u=np.linspace(-1,1,7)[None]
        w=F*(.0033 if l>.1 else .0030)
        wide=w*(.50+.30*t+.16*sin(11*t+2*i))+w*1.05*bell(t-.94,.045 if l>.1 else .09)
        wide=wide*np.interp(t,[0,.05,.97,1],[.20,1,1,.12])
        px=F*x+.05*sin(3.1*t+i)*t+wide*u;py=at(t0)+F*l*t
        p=brow_point(px,py,.012);p[...,2]-=.026*np.sqrt(np.maximum(0,1-u*u))*(1+1.2*bell(t-.94,.06))
        yield 'gold',facing(grid(p),[0,-4,0])
parts=dict(bodice=bodice,skirt=skirt,foundation=foundation,hood=hood,glove=glove,heels=heels,necklace=necklace,earrings=earrings,tears=tears)

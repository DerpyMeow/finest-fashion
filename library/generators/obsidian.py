"""AV1. Obsidian Couture: ruched mermaid gown, sculptural hood, three trains, opera gloves and diamonds."""
import numpy as np
from numpy import sin,cos,exp,pi
from .core import TAU,Mesh,grid,path,unit,tube,orb
from .winter import lathe
from .penelope import lock
from .materials import rgb
from .anok import (put,bell,ease,power,patch,facing,trunk,chest,evenly,curve,limb,thumb,ARM,HAND,brow_point)

# ---------------------------------------------------------------- shared fold fields
# Geometry and cloth textures read the same functions, so painted sheen sits on the real folds.
def wrap(t):return (t+.5)%1-.5
def crest(d,w):
    """A rounded fold with a crisp top."""
    return 1/(1+(d/w)**2)**1.6

# Skirt folds: centre round the hem, width, height, drift and how early each begins.
FOLDS=[(.012,.030,.95,.012,.10),(.070,.024,.62,.020,.34),(.118,.034,1.0,.010,.06),(.182,.026,.72,-.012,.28),(.238,.036,.98,.014,.12),(.305,.028,.78,-.008,.22),
       (.360,.034,1.05,.010,.08),(.428,.028,.86,.006,.18),(.489,.032,1.0,-.004,.10),(.553,.026,.80,-.008,.24),(.612,.036,1.04,-.012,.07),(.684,.027,.74,.010,.26),
       (.742,.035,1.0,-.014,.11),(.812,.025,.66,.012,.32),(.870,.034,1.02,-.012,.07),(.938,.027,.80,-.016,.20)]
def cloth(turn,t):
    """Skirt fold height. turn runs round the hem and t from the hip seam to the floor."""
    turn,t=np.broadcast_arrays(np.asarray(turn,float),np.asarray(t,float))
    h=np.zeros(turn.shape)
    for c,w,a,drift,start in FOLDS:
        g=ease((t-start)/.55+.18)
        h=h+a*g*crest(wrap(turn-c-drift*sin(2.2*t)),w*(.62+.55*t))
    return (1.35+.35*t)*h-.60*ease(t*1.6)
def gathers(turn):
    """Uneven tucks caught in the hip seam."""
    x=TAU*turn
    return .5+.5*cos(34*x+1.1*sin(3*x)+.7*sin(7*x))*(.75+.25*sin(5*x+1))

def ruche(turn,h):
    """Horizontal draped tucks on the bodice. h runs 0 at the neckline to 1 at the hip."""
    turn,h=np.broadcast_arrays(np.asarray(turn,float),np.asarray(h,float))
    x=TAU*turn
    phase=17.5*h+.85*sin(x+.4+2.2*h)+.42*sin(2*x+6*h)+.13*sin(3*x-9*h+1.2)+.8*sin(3.1*h+.5)+.35*sin(9*h)*sin(x-1)
    f=phase%1;row=np.floor(phase)
    fold=np.where(f<.72,sin(f/.72*pi/2)**.85,np.maximum(0,cos((f-.72)/.28*pi/2))**1.1)
    size=np.clip(.62+.30*sin(2.4*row)+.34*sin(x*(1+row%2)+1.9*row),.10,1.15)
    fine=.16*(.5+.5*cos(TAU*(2.0*phase+.4*sin(4*x))))
    return fold*size+fine

# Hood folds: position round the opening, shear, width, height, and where they begin and end.
PLIES=[(.506,.03,.024,.24,.0,.75),(.435,-.07,.017,.30,.08,.95),(.572,.08,.018,.28,.05,.95),(.385,.07,.015,.27,.0,.8),(.632,-.07,.016,.30,.0,.85),
       (.335,-.06,.026,.46,.18,1.1),(.292,.05,.020,.40,.25,1.1),(.250,-.04,.026,.62,.22,1.1),(.208,.06,.018,.44,.30,1.1),(.170,-.05,.022,.58,.20,1.1),(.128,.05,.017,.40,.25,1.1),(.088,-.04,.018,.42,.10,1.1),(.045,.02,.014,.22,.10,1.1),
       (.672,.05,.024,.50,.18,1.1),(.712,-.05,.022,.38,.25,1.1),(.752,.05,.025,.60,.20,1.1),(.796,-.05,.019,.46,.30,1.1),(.836,.06,.022,.56,.20,1.1),(.876,-.04,.017,.42,.25,1.1),(.915,.04,.018,.40,.10,1.1),(.958,-.02,.014,.22,.10,1.1)]
def ply(c,v):
    c,v=np.broadcast_arrays(np.asarray(c,float),np.asarray(v,float));h=np.zeros(c.shape)
    for q,shear,w,a,lo,hi in PLIES:
        window=ease((v-lo)/.22)*ease((hi-v)/.2)
        h=h+a*window*crest(wrap(c-q-shear*(v-.5)),w*(.8+.45*v))
    # One deep valley separates two generous rolls over each shoulder.
    side=ease((abs(wrap(c-.5))-.10)/.12)*ease((abs(wrap(c))-.02)/.09)
    return 1.6*h-.80*side*bell(v-.645-.035*sin(9*c*pi),.052)-.20*side*bell(v-.40-.03*sin(13*c),.04)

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
        img=c*(base*(1-.16*tail)+.55*tuck+.018*weave+.15*crinkle(5 if kind=='ob_silk' else 6,46,.07))[...,None]
        img+=(gloss*(.60+.40*sin(5*Y+3*X))**2*(1-.62*tail))[...,None]*[78,78,87]
        img*=(1-.30*bell(t,.05)*(1-tail))[...,None]
    elif kind=='ob_ruche':
        h=ruche(x,y);dy=np.gradient(h,axis=0)*res
        base=.50+.62*np.clip(h,0,1.2)
        img=c*(base+.02*weave+.10*crinkle(11,30,.05))[...,None]
        img+=(np.clip(h-.55,0,1)**1.3*(.65+.35*cos(2*X+.6)))[...,None]*[46,45,50]
        img*=(1-.42*np.clip(dy/-26,0,1))[...,None]
    elif kind=='ob_taffeta':
        h=ply(x,y);base,gloss=light(h,.045)
        img=c*(base+.02*weave+.16*crinkle(21,60,.06))[...,None]
        img+=(gloss*.95)[...,None]*[70,71,80]
        # Long soft reflections over the crown of the hood.
        img+=((1-ease((y-.35)/.3))*(.5+.5*cos(3*X+1.1+3*y))**5)[...,None]*[22,22,26]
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
        tone=.60+.40*(.5+.5*sin(k*2.4))
        img=c*tone[...,None]+(np.clip(sin(k*5.1),0,1)**3)[...,None]*[60,62,70]
    else:raise ValueError('Unknown couture material '+kind)
    return np.dstack((img,y*0+255)).clip(0,255).astype('uint8')

# ---------------------------------------------------------------- bodice
SEAM=11.9;NECK=2.95
def neckline(turn):
    """Folded upper edge: a soft dip at centre front, a little higher under the arms."""
    x=TAU*turn
    return NECK+.16*exp(-(wrap(turn)/.035)**2)-.10*exp(-((abs(wrap(turn))-.10)/.05)**2)+.34*(.5-.5*cos(x))**2
def bodice(section='upper'):
    """One continuous ruched tube. Its lower half moves with the hips and the skirt."""
    n=np.linspace(0,1,81);a=evenly(n);h=np.linspace(0,1,80)[:,None]
    top=neckline(n)[None];y=top+(SEAM+.25-top)*h
    fade=ease(h*14+.25)*ease((1-h)*9+.15)
    p=trunk(a[None],y,.13+.02*h+.185*ruche(n[None],h)*fade)
    # Folds sag slightly below their crest.
    p[...,1]+=.07*ruche(n[None],h)*fade
    split=50
    m=grid(p,True)
    if section=='upper':
        yield 'ruche',patch(m,81,rows=slice(0,split+1))
        # Rolled edge with a real return into the lining.
        rim=p[0]
        t=np.linspace(0,1,8)[:,None]
        off=.16+.10*sin(pi*t)-.30*t;yy=neckline(n)[None]+.05-.17*sin(pi*np.minimum(1,t*1.15))+.55*np.maximum(0,t-.5)
        yield 'taffeta',facing(grid(trunk(a[None],yy,off),True),[0,6,0])
        for k,(d,r) in enumerate(((.20,.085),(.42,.07))):
            w=.05*sin(TAU*3*n+k*2)+.04*sin(TAU*5*n+k)
            yield 'taffeta',tube(trunk(a,neckline(n)+d+w,.25-.03*k),r,7,closed=True)
    else:yield 'ruche',patch(m,81,rows=slice(split,None))

# ---------------------------------------------------------------- skirt and trains
FLARE=np.array([[11.55,3.98,2.70,2.86],[12.0,4.42,3.10,3.32],[12.6,4.85,3.50,3.85],[13.6,5.30,3.95,4.45],[15.2,6.05,4.65,5.40],[17.2,7.15,5.60,6.60],[19.2,8.20,6.50,7.75],[21.0,8.95,7.15,8.65],[22.5,9.35,7.50,9.25],[23.4,9.35,7.55,9.50],[23.7,9.25,7.45,9.55]])
FLOOR=23.70;TOPY=11.55;DROP=FLOOR-TOPY
TRAIN=dict(practical=5.0,extended=17.0,runway=36.0)
def spread_tail(turn):
    d=np.clip(abs(wrap(turn-.5))/.27,0,1)
    return cos(d*pi/2)**2*(1+.35*sin(d*pi/2)**2)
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
    x=(rx+fold)*power(sin(a),k);z=np.where(c>0,-(rf+fold),rb+fold)*abs(c)**k
    # The rear leans outwards before it meets the ground, then runs level behind.
    lean=back*np.minimum(1,length/12)
    z=z+lean*2.4*t**3+e-lean*1.1*(1-exp(-e/1.1))
    x=x*(1+(.10+.10*length/36)*ease(f*1.2)*back)
    ridge=np.maximum(0,h+.10)
    pool=.32*sin(1.05*e+9*wrap(turn-.5)*pi+.8*sin(.41*e))*ease(e/3)*(1-.6*f)*(.4+.6*length/36)
    ground=(1.30*ridge*(1-.55*f)+np.maximum(0,pool)+.10)*ease(e/2.0)*ease((1-f)*7+.05)
    raw=y+.5*e
    y=y+(FLOOR-.55*np.log1p(exp((FLOOR-raw)/.55))-y)*ease(back*5)
    y=y-ground
    # Front and side hem: soft bubble, slightly uneven, turned under.
    y=y-(1-ease(back*3))*t**6*(.16+.16*cos(TAU*5*turn+.5)*.6+.10*h)
    tuck=ease((t-.93)/.07)*(1-ease(back*4))
    x=x*(1-.035*tuck);z=z*(1-.035*tuck)
    return put([x,np.minimum(y-.0*off,23.74),z])
def skirt(train='practical'):
    L=TRAIN[train];rows={'practical':34,'extended':45,'runway':60}[train]
    n=np.linspace(-.25,.75,161);p=np.linspace(0,1,rows)
    q=(p**1.0)[:,None]
    pts=gown(n[None],q,L);m=grid(pts,True)
    s=q*(DROP+L*spread_tail(n)[None])
    v=np.where(s<DROP,.62*s/DROP,.62+.38*np.clip((s-DROP)/36,0,1))
    m.vertices[:,4]=v.ravel()
    for name,part,start in (('silk',slice(0,81),-.25),('train',slice(80,161),.25)):
        g=patch(m,161,cols=part);g.vertices[:,3]=np.clip((np.tile(n[part],rows)-start)/.5,0,1);yield name,g
    # Gathered heading that stands just above the hip seam.
    k=np.linspace(0,1,161);t=np.linspace(0,1,4)[:,None];ruff=gathers(k)
    a=evenly(k)
    yield 'taffeta',facing(grid(trunk(a[None],SEAM+.16-(.30+.20*ruff)*t,.36+.05*t+.20*ruff*(.4+t)),True),[0,12,0])
    # Returned hem. It closes the edge against the inner skirt.
    e=np.linspace(0,1,4)[:,None]
    edge=pts[-1][None];inner=np.array([.93,1,.93])*edge-[0,.75,0]
    tail=spread_tail(n)[None,:,None]
    inner=np.where(tail>.02,edge*[.985,1,1]-np.array([0,.10,.9])*np.minimum(1,tail*6),inner)
    yield 'lining',facing(grid(edge+(inner-edge)*(e**1.4)[...,None]+put([0*e,.05*sin(pi*e),0*e]),True),[0,60,0])
def foundation():
    """Opaque inner skirt. It closes every view up the hem and is shared by all trains."""
    n=np.linspace(0,1,65);a=TAU*n;y=np.linspace(11.4,22.9,15)[:,None]
    rx,rf,rb=curve(FLARE,y);d=.55+.35*ease((y-14)/7)
    c=cos(a)[None];wave=.12*cos(16*a)[None]*ease((y-13)/8)
    x=(rx-d+wave)*power(sin(a),.86)[None];z=np.where(c>0,-(rf-d+wave),rb-d+wave)*abs(c)**.86
    yield 'underdress',facing(grid(put([x,y,z]),True),[0,17,0])

# ---------------------------------------------------------------- hood
# Control net. Seven stations run from the bust, over the shoulder, to the crown. Six rings run rim to tucked hem.
RAISED=np.array([
 [[0,2.75,-3.30],[0,3.02,-3.72],[0,3.55,-3.92],[0,4.20,-3.90],[0,4.72,-3.62],[0,4.72,-3.02]],
 [[2.45,1.75,-3.35],[2.85,2.10,-4.05],[3.45,2.90,-4.55],[3.85,3.95,-4.50],[3.85,4.85,-3.95],[3.50,4.85,-2.95]],
 [[4.25,-.15,-4.15],[5.05,.10,-4.85],[6.55,1.20,-4.95],[7.65,3.10,-4.30],[7.45,4.95,-3.35],[6.00,5.05,-2.30]],
 [[5.10,-3.0,-4.75],[5.95,-2.85,-4.75],[7.70,-.90,-2.95],[9.25,1.95,-.95],[9.00,4.75,-.25],[7.00,5.05,-.10]],
 [[4.75,-6.7,-5.05],[5.60,-6.75,-4.45],[6.60,-4.7,-.30],[7.95,-.6,2.55],[8.35,3.7,3.15],[6.40,4.7,2.30]],
 [[2.85,-9.55,-5.20],[3.30,-10.25,-4.35],[4.25,-8.7,1.20],[5.05,-4.1,4.95],[5.35,2.1,5.05],[4.10,4.3,3.30]],
 [[0,-10.45,-5.30],[0,-11.25,-4.30],[0,-10.15,1.30],[0,-5.1,5.85],[0,1.8,5.55],[0,4.3,3.60]]])
LOWERED=np.array([
 [[0,2.75,-3.30],[0,3.02,-3.72],[0,3.55,-3.92],[0,4.20,-3.90],[0,4.72,-3.62],[0,4.72,-3.02]],
 [[2.50,1.90,-3.30],[2.85,2.05,-4.00],[3.45,2.85,-4.45],[3.85,3.90,-4.40],[3.85,4.80,-3.90],[3.50,4.85,-2.95]],
 [[4.35,.75,-2.90],[4.85,.45,-3.75],[6.45,1.20,-4.25],[7.55,3.00,-3.90],[7.35,4.85,-3.15],[6.00,5.05,-2.30]],
 [[5.05,.10,-.35],[5.75,-.65,-.55],[7.65,.35,-.60],[9.00,2.30,-.55],[8.80,4.70,-.15],[7.00,5.05,-.10]],
 [[4.10,-.55,2.35],[4.75,-1.65,2.75],[6.85,-.75,3.75],[7.95,1.75,3.55],[7.70,4.35,3.05],[6.20,4.75,2.20]],
 [[2.45,-.95,3.75],[2.85,-2.35,4.55],[4.40,-1.55,6.55],[5.10,1.70,6.85],[4.95,4.55,5.30],[3.90,4.55,3.20]],
 [[0,-.95,4.15],[0,-2.55,5.15],[0,-1.75,7.35],[0,1.75,7.75],[0,4.95,5.85],[0,4.55,3.50]]])
def net(control,per=12,rows=34):
    """Smooth closed patch through a mirrored control net."""
    k=np.concatenate((control,control[-2::-1]*[-1,1,1]))      # 13 stations, first and last equal
    k=np.concatenate((k[-4:-1],k,k[1:4]))
    rings=[path(k[:,j],18*per+1)[3*per:-3*per] for j in range(k.shape[1])]
    c=np.array(rings);w=c.shape[1]
    out=np.array([path(c[:,i],rows) for i in range(w)]).transpose(1,0,2)
    out[:,-1]=out[:,0]
    return out
def drape(control,folds,volume):
    base=net(control);h,w=base.shape[:2]
    c=np.linspace(0,1,w)[None];v=np.linspace(0,1,h)[:,None]
    normal=facing(grid(base,True),[0,-1.5,0]).vertices[:,5:].reshape(h,w,3)
    lift=folds*ply(c,v)*ease(v*9)*ease((1-v)*6+.05)
    outer=base+normal*lift[...,None]
    # Fuller on the wearer's left, as the cloth falls in the photographs.
    outer[...,0]*=1+volume*ease(outer[...,0]/8)*ease((outer[...,1]+1)/4)
    return base,normal,outer
def hood(state='raised'):
    lowered=state=='lowered'
    base,normal,outer=drape(LOWERED if lowered else RAISED,1.12 if lowered else 1.0,.035)
    h,w=base.shape[:2]
    if lowered:
        # Collapsed volume: heavy crosswise folds stacked behind the neck.
        c=np.linspace(0,1,w)[None];v=np.linspace(0,1,h)[:,None];rear=ease((.30-abs(wrap(c-.5)))/.16)
        sag=rear*(.50*sin(TAU*(2.4*v+.25*sin(TAU*2*c)))+.24*sin(TAU*(4.3*v+.35*sin(TAU*3*c+1))))*ease(v*6)*ease((1-v)*5)
        outer=outer+normal*sag[...,None]
    m=facing(grid(outer,True),[0,-1.5,0]);yield 'taffeta',m
    # Lining follows the smooth net at a visible thickness, then returns into the lower folds.
    cols=np.r_[np.arange(0,w-1,2),w-1];rows=np.arange(0,int(h*.80),2)
    depth=.30+.10*np.linspace(0,1,len(rows))[:,None,None]
    inner=base[np.ix_(rows,cols)]-normal[np.ix_(rows,cols)]*depth*ease(np.linspace(.35,3,len(rows)))[:,None,None]
    if lowered:
        # The collapsed cloth is far thicker than the raised shell, so the lining stays well inside it.
        inner=base[np.ix_(rows,cols)]*[.90,1,.90]-normal[np.ix_(rows,cols)]*(.45+.75*np.linspace(0,1,len(rows))**.5)[:,None,None]
    lin=facing(grid(inner,True),[0,-1.5,0]);lin.vertices[:,5:]*=-1;lin.faces=lin.faces[:,::-1]
    yield 'lining',lin
    # Rolled rim: joins both layers all the way round the opening.
    a=np.linspace(0,1,8)[:,None,None];o=outer[0];i=inner[0];oi=np.zeros((w,3))
    oi=np.stack([np.interp(np.arange(w),cols,i[:,k]) for k in range(3)],1)
    out=unit(outer[0]-outer[2])
    r=(o+(oi-o)*a)+out[None]*(.20*sin(pi*a))
    yield 'taffeta',facing(grid(r,True),[0,-3,2])
    # Underside: gathers the lower folds back to the bodice and closes the roll from below.
    t=np.linspace(0,1,5)[:,None,None]
    low=outer[-1][None];n=np.linspace(0,1,w);x,z=low[0,:,0],low[0,:,2]
    keep=np.array([.70,1,.74])*low+[0,-.35,0]
    keep[...,1]=np.maximum(keep[...,1],3.3)
    yield 'lining',facing(grid(low+(keep-low)*t,True),[0,-20,0])

# ---------------------------------------------------------------- gloves and shoes
def glove(side=1):
    s=side;cx=5.95*s
    y=np.r_[np.linspace(3.95,9.4,44)];arm=np.column_stack((y,curve(ARM,y).T))
    crease=.05*bell(y-5.35,.75)*sin(TAU*(y*1.9))+.045*bell(y-9.0,.6)*sin(TAU*(y*2.4+.3))+.012*sin(TAU*y*1.3)
    arm[:,1:]+=(.085+crease)[:,None]
    hand=HAND[1:].copy();hand[:,1:]+=.055;hand[-3:,0]+=.05
    rows=np.vstack((arm,hand));m=limb(rows,cx,n=30)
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
    for a,y in ((pi,-.10),(2.45,-.06),(1.9,.06),(1.42,.22)):pts.append(trunk(a,y,.13))
    for x,y in ((1.46,.55),(1.16,.90),(.82,1.24),(.44,1.54),(0,1.72)):pts.append(chest(x,y,.12))
    half=path(np.array(pts),160);step=np.linalg.norm(np.diff(half,axis=0),axis=1);s=np.r_[0,step.cumsum()]
    n=21;at=s[-1]*(np.linspace(0,1,n)**.94)
    left=np.stack([np.interp(at,s,half[:,k]) for k in range(3)],1)
    for side in (1,-1):
        yield 'silver',tube(half[::4]*[side,1,1]+[0,0,.02],.030,5)
        for i,p in enumerate(left[:-1]):
            r=.078+.052*(i/n)**1.5
            c=p*[side,1,1]
            yield 'silver',orb(c+[0,0,.02],[r*1.12,r*1.12,r*.62],8,4)
            yield from stone(c+[0,0,-.045 if i>7 else 0],[r,r,r*.85])
    c=left[-1]
    yield 'silver',orb(c,[.16,.16,.09],10,5);yield from stone(c+[0,0,-.06],[.14,.14,.11])
    y=c[1]+.52;q=chest(0,y,.17)
    yield 'silver',drop([0,y,q[2]+.03],.235,.36,.10);yield 'diamond',drop([0,y+.01,q[2]-.03],.19,.31,.13)
    for k in range(9):
        a=TAU*k/9;yield 'diamond',orb([.25*sin(a),y+.05-.35*cos(a),q[2]],.045,6,4,True)
def earrings():
    for s in (-1,1):
        c=np.array([s*3.98,-2.86,.22])
        yield 'silver',orb(c,[.10,.17,.17],10,6);yield from stone(c+[s*.06,0,-.02],[.09,.14,.14])
        yield 'silver',tube([c+[s*.02,.14,0],c+[s*.05,.34,0],c+[s*.04,.50,0]],.026,5)
        yield from stone(c+[s*.05,.38,0],[.075,.085,.085])
        e=c+[s*.05,.88,0]
        yield 'silver',drop(e,.175,.40,.20);yield 'diamond',drop(e+[s*.035,.01,-.03],.165,.34,.19)
        for k in range(7):
            a=TAU*k/7;yield 'diamond',orb(e+[s*.05,.03-.37*cos(a),.20*sin(a)],.036,6,4,True)
def tears():
    """Five uneven gold runs. Shallow relief that follows the cheeks, below the blinking lids."""
    # Wearer x, start height, length, half width and drift.
    for x,y,l,w,d in ((-.98,-3.34,1.42,.036,-.06),(-2.42,-3.52,.44,.030,.02),(1.02,-3.36,.52,.032,.03),(1.86,-3.40,1.92,.036,.07),(2.52,-3.56,1.10,.034,.05)):
        t=np.linspace(0,1,24)[:,None];u=np.linspace(-1,1,7)[None]
        wide=w*(.45+.35*t+.12*sin(9*t+x))+w*1.15*bell(t-.93,.055)*(l>.6)+w*.8*bell(t-.88,.10)*(l<=.6)
        wide=wide*np.interp(t,[0,.05,.97,1],[.25,1,1,.15])
        px=x+d*sin(2.6*t)*t+wide*u;py=y+l*t
        p=brow_point(px,py,.022);p[...,2]-=.030*np.sqrt(np.maximum(0,1-u*u))*(1+1.1*bell(t-.93,.06))
        yield 'gold',facing(grid(p),[0,-4,0])
parts=dict(bodice=bodice,skirt=skirt,foundation=foundation,hood=hood,glove=glove,heels=heels,necklace=necklace,earrings=earrings,tears=tears)

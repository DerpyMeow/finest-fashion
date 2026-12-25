"""Hair of the 2.1 collection. Every style closes the whole head, so it holds with and without a hat, and is made of two tones, wine below and berry above."""
from .modern import *
from .atelier import fringe,scalped,sweeps,combed,ringlet

W,B='wine','berry'
def cap(line=((0,-6.9),(35,-6.0),(62,-4.2),(90,-2.6),(130,-1.9),(180,-1.6)),mat=W,off=.10):
    """Combed ground from the hairline to the nape, without a gap at the ears."""
    n=65;a=np.linspace(-180,180,n)[None];y1=along([(d,y) for d,y in line],abs(a[0]))[None];t=np.linspace(0,1,17)[:,None];y=-9.12+(y1+9.12)*t;r=np.radians(a)
    # From the crown out to the widest place, then down.
    k=np.minimum(1,t*2.2+.04)**.55;q=np.stack(np.broadcast_arrays(4.3*sin(r)*k,y,.25-4.2*cos(r)*k),-1);p=onhead(q,(off-.10*(t>.97))[...,None]);v=np.clip(.35+.30*(.5+.5*cos(np.radians(a)*2+1))+.18*sin(37*r+3*t),.05,.95);n_=unit(p-np.array([0,-4.55,.25]));yield mat,piece(p,n_,.5+.48*sin(9*r),v)
def parted(part=0.,down=-2.6,back=1.0,lift=.22,mats=(B,W),width=.86,close=0.,rows=6):
    """Hair combed from a parting over the temples. It leaves the brow open and hides the join of face and hair."""
    for s in (-1,1):
        for i in range(rows):
            f=i/(rows-1);x0=part+s*.10;z=-3.25+4.4*f
            q=[[x0,-8.98,z-.15],[x0+s*1.35,-9.02+.05*f,z-.25],[s*3.0+part*.4,-8.30,z-.30+.10*f],[s*4.05,-6.95,z+.10+.12*f],[s*(4.42+close),-5.35,z+.55+.25*f],[s*(4.46+close),-3.8,z+.95*back+.35*f],[s*4.38,down,z+1.35*back+.45*f]]
            p=onhead(np.array(q),np.array([.05,.16,.22,.24,.22,.18,.10])[:,None]+lift*(.5+.5*(i%2)));yield mats[i%2],lock(p,np.array([.20,.74,.96,1.02,.98,.86,.50])*width,26,(0,0,1),.26,.10*s,8)
def crownlocks(mats=(W,B),end=-3.2,n=7,lift=.18,spread_=1.):
    """Broad locks from the crown down the back of the head."""
    for layer,m in ((0,n),(1,n-1)):
        for i in range(m):
            u=(i/(m-1)-.5)*2;t=np.linspace(0,1,9);x=3.7*u*(.30+.75*t**.7)*spread_;y=-9.0+(end+9.0)*t**1.5;z=.4+4.0*sin(pi/2*np.minimum(1,t*1.5))*np.sqrt(np.clip(1-(x/5.2)**2,0,1));p=onhead(np.stack([x,y,z],1),(lift+.18*layer)*sin(pi*np.clip(.12+.80*t,0,1))[:,None]);yield mats[(i+layer)%2],lock(p,np.array([.18,.70,.95,1.02,1.02,.96,.80])*1.02,20,(1,0,0),.28,.08*sin(3*i),7)

# ---- 1: long loose waves, dark, for a cap
def waves_top():
    yield from cap();yield from parted(.55,-1.4,.75,.26,(B,W),.92,.10,7);yield from crownlocks((W,B),-1.5,7);yield from curtainlocks(.55)
def waves_flat():
    """The same under a hat: everything above the brow lies close."""
    yield from cap();yield from parted(.55,-1.4,.75,.04,(B,W),.80,.06,7);yield from crownlocks((W,B),-1.5,7,.04);yield from curtainlocks(.55,-8.0)
def curtainlocks(part=0.,top=-8.75,mats=(B,W),long=1.):
    """Two soft locks that open over the brow like a curtain."""
    for s in (-1,1):
        for i,(x,y,w) in enumerate(((3.75,-5.2,.50),(3.05,-6.1,.40),(2.05,-6.9,.30))):
            q=np.array([[part+s*.15,top,-3.7],[part+s*(.35+.55*x*.4),top+.75,-4.1],[s*x*.74+part*.5,(top+y)/2+.35,-4.22],[s*x*.97,y-.35,-4.12],[s*(x+.42),y+.75*long,-3.85],[s*(x+.62),y+1.7*long,-3.55]]);q=onhead(q,np.array([.05,.16,.22,.24,.26,.28])[:,None]+.05*i);yield mats[i%2],lock(q,np.array([.16,.70,1.,1.02,.85,.05])*w,24,(0,0,1),.34,.35*s,7)
def waves_front():
    """Loose lengths before the shoulders. The right side falls lower, as in the photograph."""
    for s,L in ((-1,8.4),(1,5.6)):
        for i,(x,z,w,dy,m) in enumerate(((4.35,-2.9,.62,0,B),(4.75,-1.9,.74,-.6,W),(4.95,-.7,.78,-1.6,B),(4.15,-3.35,.40,-2.2,W),(5.15,.5,.70,-2.4,W))):
            y=np.linspace(-6.4,L+dy,11);k=ease((y+4)/4);beat=TAU*(y+6)/5.2+.9*i;q=np.stack([s*(np.interp(y,[-6.4,-4,-1,2,9],[3.5,x,x+.10,x-.25,x-1.35])+.34*k*sin(beat)),y,np.interp(y,[-6.4,-3,0,2.4,9],[z*.8,z,z-.35,z-1.35,z-2.35+.15*i])+.22*k*cos(beat)],1);q[:4]=onhead(q[:4],.22+.08*(i%2));yield m,lock(q,np.array([.10,.62,.95,1.05,1.08,1.0,1.04,.92,.80,.46,.03])*w,34,(0,0,1),.42,.5*s,8)
def waves_back(long=10.4):
    e=long-10.4;yield from tresses([(x,z,y+e,1.24,0) for x,z,y in ((-4.2,2.2,7.0),(-3.0,3.8,8.6),(-1.5,4.35,9.4),(0,4.5,9.8),(1.5,4.35,9.2),(3.0,3.8,8.4),(4.2,2.2,6.8))],(W,B),.52,5.2,.3)
    yield from tresses([(x,z,y+e,w,2.4) for x,z,y,w in ((-4.75,1.2,7.6,.90),(-3.7,3.3,9.8,1.08),(-2.2,4.3,10.8,1.14),(-.7,4.65,10.1,1.12),(.85,4.65,11.2,1.16),(2.35,4.3,10.2,1.12),(3.75,3.3,9.2,1.04),(4.75,1.2,7.0,.90))],(B,W,B),.72,5.2,.3,1.5,36)

# ---- 2: smooth head, low knot, loose strands
def smoothhead(part=0.,mats=(B,W)):
    """Drawn back over the ears to the nape."""
    yield from cap(((0,-7.1),(35,-6.2),(62,-4.4),(90,-2.9),(130,-2.1),(180,-1.9)))
    for s in (-1,1):
        for i in range(7):
            f=i/6;q=[[part+s*.10,-9.0,-2.9+3.6*f],[part*.6+s*1.9,-8.86,-2.75+3.7*f],[s*3.55,-7.75+.15*f,-2.45+3.6*f],[s*4.30,-6.0+.1*f,-1.45+3.2*f],[s*(4.35-.25*f),-4.35-.15*f,.55+2.5*f],[s*(3.1-.8*f),-3.15,3.15+.9*f],[s*(1.2-.5*f),-2.75,4.35+.15*f]];p=onhead(np.array(q),np.array([.04,.14,.18,.18,.17,.17,.16])[:,None]+.12*(i%2));yield mats[i%2],lock(p,np.array([.20,.72,.92,.96,.92,.76,.42]),26,(0,0,1),.24,.08*s,8)
def lowbun(c=(0,-2.35,5.35),size=1.55,mats=(B,W),loose=True,seed=3):
    """A soft knot of wound lengths. Ends slip out below it."""
    c=np.array(c,float);rng=np.random.default_rng(seed);yield mats[1],orb(c-[0,0,.25],[size*.86,size*.78,size*.62],16,9)
    for i in range(9):
        b=i*2.39996;t=np.linspace(0,1,9);r=size*(.30+.62*((i*.618)%1));a=b+t*4.2*(1 if i%2 else -1);q=c+np.stack([r*cos(a),r*.90*sin(a),size*(.42+.22*sin(pi*t+i))*np.sqrt(np.clip(1-(r/size/1.15)**2,.05,1))+0*a],1);yield mats[i%2],lock(q,np.array([.06,.7,1.,1.05,1.,.7,.05])*size*.27,26,(0,0,1),.55,.5,7)
    if loose:
        for i in range(5):
            b=rng.uniform(-1,1);q=[c+[b*size*.7,.4,-.1],c+[b*size*1.1,1.4,.1*i-.2],c+[b*size*1.0+.2*(-1)**i,2.4+.5*(i%3),-.35]];yield from waved(np.array(q),.14,mats[i%2],.10,1.3,i,16,.5,5)
def strands(mats=(B,W),long=1.):
    """Fine loose lengths before the ears."""
    for s in (-1,1):
        for i,(x,z,y1,w) in enumerate(((3.95,-3.35,1.2,.27),(4.25,-2.9,-.4,.24),(3.55,-3.75,-1.4,.17),(4.45,-2.2,.2,.18))):
            y1=y1*long+(.9 if s<0 else 0);q=np.array([[.9,-8.75,-2.9],[2.5,-8.05,-3.75],[3.5,-6.4,-3.95],[x+.05,-4.4,z-.55],[x+.12,-2.4,z-.45],[x-.12,(y1-2.4)/2+.1,z-.75],[x-.35,y1,z-1.05]])*[s,1,1];yield mats[i%2],lock(q,np.array([.20,.60,.90,1.05,1.,.75,.05])*w*1.25,30,(0,0,1),.55,.6*s,6)

# ---- 3: a full dark bob in soft curls
def bob_top():
    yield from cap();yield from crownlocks((W,B),-3.4,7,.34,1.1)
    for s in (-1,1):
        for i in range(6):
            f=i/5;x0=-.95;q=[[x0+s*.12,-9.15,-2.9+4.0*f],[x0+s*1.7,-9.62,-3.0+4.1*f],[s*3.6+x0*.3,-9.0,-2.9+4.0*f],[s*4.75,-7.3,-2.3+3.8*f],[s*5.05,-5.6,-1.8+3.5*f],[s*5.0,-4.2,-1.5+3.4*f]];yield (B,W)[i%2],lock(np.array(q),np.array([.2,.85,1.12,1.2,1.12,.8]),24,(0,0,1),.36,.25*s,8)
def bob_curls():
    """Curls that stand away from the cheeks and close round the neck."""
    P=[(5.05,-2.2,-2.6,.98),(5.45,-3.2,-1.0,1.10),(5.50,-1.6,.6,1.12),(4.9,-2.9,2.4,1.14),(3.9,-1.5,3.9,1.14),(2.3,-2.6,4.9,1.16),(.75,-1.4,5.15,1.14),(5.0,-.3,-1.5,.88),(4.75,.0,1.9,.94),(3.0,.1,4.3,.96),(1.1,.2,4.8,.92),(4.55,-.6,-3.05,.72)]
    for s in (-1,1):
        for i,(x,y,z,r) in enumerate(P):
            a=np.arctan2(x,-z);out=np.array([sin(a),0,-cos(a)]);side_=np.array([cos(a),0,sin(a)]);t=np.linspace(0,1,13);w=2*pi*1.35*t+.5*i;q=np.array([x,y,z])*1.0+np.outer(r*.62*cos(w)-.2,out)+np.outer(-r*.95+r*1.5*t+r*.30*sin(w),[0,1,0])+np.outer(r*.55*sin(w+.8)*(1 if i%2 else -1),side_);yield (B,W,B)[i%3],lock(q*[s,1,1],np.array([.10,.62,.95,1.05,1.05,1.,.8,.06])*r*.62,30,out*[s,1,1],.62,.9*s,8)
def bob_front():
    for s in (-1,1):
        q=np.array([[-.95+s*.2,-9.2,-3.0],[1.3*s,-9.55,-4.1],[3.1*s,-8.5,-4.55],[4.55*s,-6.7,-4.0],[4.85*s,-4.8,-3.35],[4.45*s,-3.3,-3.55],[4.75*s,-2.2,-3.3]]);yield B,lock(q,np.array([.2,.8,1.05,1.05,.95,.75,.06]),30,(0,0,1),.40,.7*s,9)

# ---- 4: curls piled high, with a curled fringe
def pile():
    yield from cap(((0,-7.0),(35,-6.2),(62,-4.4),(90,-2.9),(130,-2.1),(180,-1.9)))
    for s in (-1,1):
        for i in range(7):
            f=i/6;q=[[s*(3.5-.2*f),-6.6+.4*f,-3.0+3.8*f],[s*(4.35-.1*f),-5.1+.4*f,-1.9+3.8*f],[s*(4.35-.5*f),-5.9,-.7+3.9*f],[s*(3.6-.8*f),-7.7,.5+2.8*f],[s*(1.9-.6*f),-9.3,1.0+1.4*f]];yield (B,W)[i%2],lock(onhead(np.array(q),np.array([.05,.16,.2,.2,.4])[:,None]+.1*(i%2)),np.array([.3,.8,.95,.92,.55]),22,(0,0,1),.28,.1*s,8)
        q=[[s*.7,-2.0,4.3],[s*1.0,-4.3,4.6],[s*1.0,-7.0,4.1],[s*.8,-9.0,2.3]];yield W,lock(onhead(np.array(q),.2),[.5,.95,1.,.5],18,(1,0,0),.3,0,8)
    rng=np.random.default_rng(8)
    for i in range(30):
        b=i*2.39996;h=(i+.5)/30;r=np.sqrt(1-(1-h*1.15)**2) if h*1.15<1 else 1.;c=np.array([3.15*r*cos(b),-9.15-2.15*(1-h*1.05),1.05+2.75*r*sin(b)]);o=unit(c-np.array([0,-8.6,1.05]));z=rng.uniform(.78,1.02);yield from curlring(c,o,z,(B,W,B)[i%3],i)
def curlring(c,o,z,mat,i):
    """One loose pin curl: a lock that turns one and a half times and ends inside."""
    e,d,o=frame(o,(.2,-1,.3));t=np.linspace(0,1,13);a=i*1.7+t*TAU*1.55*(1 if i%2 else -1);r=z*(.86-.58*t);q=np.asarray(c,float)+np.outer(r*cos(a),e)+np.outer(r*sin(a),d)+np.outer(z*(.10+.42*t),o);yield mat,lock(q,np.array([.35,.9,1.05,1.05,.95,.75,.10])*z*.40,24,o,.85,0,7)
def pilefringe():
    """Short curls over the brow and long ones before the ears."""
    for i,x in enumerate((-2.9,-1.75,-.6,.55,1.7,2.85)):
        c=onhead(np.array([[x,-7.55+.10*x*x*.6,-3.9]]),.42)[0];yield from curlring(c,[x*.16,-.25,-1],.80+.08*(i%2),(B,W)[i%2],i+2)
    for i,x in enumerate((-2.3,-1.0,.2,1.4,2.5)):
        q=[[x*.6,-9.2,-1.6],[x*.85,-9.5,-3.0],[x,-8.6,-4.3],[x+.25*(-1)**i,-7.2,-4.55],[x+.45*(-1)**i,-6.35+.05*x*x,-4.35]];yield (W,B)[i%2],lock(np.array(q),[.2,.72,.85,.66,.04],22,(1,0,0),.42,.8*(-1)**i,7)
def pilesides():
    for s in (-1,1):
        yield from ringlet(np.array([[3.9,-5.9,-2.9],[4.45,-4.4,-2.95],[4.62,-2.6,-2.9],[4.45,-.8,-3.0],[4.25,.6,-3.2]])*[s,1,1],[.12,.36,.44,.42,.32,.08],2.7,B,phase=s)
        yield from ringlet(np.array([[4.2,-4.9,-1.6],[4.72,-3.4,-1.5],[4.7,-1.7,-1.6],[4.5,-.4,-1.75]])*[s,1,1],[.10,.30,.36,.30,.06],2.2,W,phase=1+s)
        yield from ringlet(np.array([[1.9,-2.6,4.4],[2.4,-1.0,4.7],[2.3,.6,4.6],[2.0,1.8,4.5]])*[s,1,1],[.10,.34,.40,.30,.06],2.3,W,phase=2+s)

# ---- 5 and 10: a bob that turns outwards
def flip_top(part=-1.2,rise=.34):
    yield from cap();yield from crownlocks((W,B),-2.6,7,.30,1.12)
    for s in (-1,1):
        for i in range(7):
            f=i/6;up=rise*(1.15 if s>0 else .7);q=[[part+s*.12,-9.15,-3.0+4.1*f],[part+s*1.6,-9.35-up,-3.25+4.2*f],[s*3.45+part*.3,-8.85-up*.5,-3.1+4.1*f],[s*4.62,-7.0,-2.6+4.0*f],[s*4.78,-5.0,-2.1+3.9*f],[s*4.62,-3.3,-1.75+3.8*f]];yield (B,W)[i%2],lock(np.array(q),np.array([.2,.90,1.14,1.12,1.04,.80]),26,(0,0,1),.32,.15*s,8)
def flip_ends(low=-.35,out=1.15,back=True):
    """The lengths swing in at the jaw and flick out and up."""
    A=np.r_[72,84,96,108,121,135,150,165,180]
    for s in (-1,1):
        for i,d in enumerate(A):
            for l in (0,1):
                b=np.radians(d+(7 if l else 0));o=np.array([sin(b)*s,0,-cos(b)]);R=np.interp(d,[72,90,130,180],[4.88,4.72,5.05,4.72])-.16*l;y0=low-.35*l+.30*(i%2);q=np.array([o*(R-.22)+[0,-5.6,.25],o*(R+.02)+[0,-3.9,.25],o*(R-.12)+[0,-2.3,.25],o*(R+.02)+[0,-1.0+y0*.4,.25],o*(R+out*.62)+[0,-.35+y0*.6,.25],o*(R+out*1.12)+[0,-1.10+y0*.6,.25],o*(R+out*.98)+[0,-1.75+y0*.6,.25]]);yield (B,W)[(i+l)%2],lock(q,np.array([.45,1.0,1.10,1.12,1.02,.66,.05])*(1.02-.10*l),30,np.cross(o,[0,1.,0]),.32,.10*s,8)
def flip_front(part=-1.5,mats=(B,W)):
    for s,k in ((1,1.),(-1,.72)):
        for i,(dy,w) in enumerate(((0,1.02),(.55,.78))):
            q=np.array([[part+s*.2,-9.2,-3.1],[part+s*(1.5+.2*i),-9.35+.2*i,-4.15],[s*3.05+part*.25,-8.35+dy*k,-4.55],[s*4.35,-6.8+dy,-4.0],[s*4.85,-5.1+dy*.5,-3.2],[s*4.7,-3.4,-2.7]]);yield mats[i],lock(q,np.array([.2,.8,1.05,1.05,.95,.5])*w,28,(0,0,1),.36,.35*s,9)

# ---- 7: set waves of the fifties
def set_top():
    yield from cap();yield from crownlocks((W,B),-3.0,7,.24,1.08)
    for s in (-1,1):
        for i in range(6):
            f=i/5;ph=.6*i;q=[[1.5+s*.12,-9.10,-3.0+4.2*f],[1.5+s*1.5,-9.45,-3.2+4.2*f],[s*3.5+.3,-8.65,-3.1+4.1*f],[s*4.55,-7.15,-2.65+3.9*f],[s*4.35,-5.9,-2.45+3.8*f],[s*4.75,-4.6,-2.1+3.7*f],[s*4.5,-3.3,-1.8+3.6*f]];yield (B,W)[i%2],lock(np.array(q),np.array([.2,.85,1.08,1.08,1.,1.,.7]),30,(0,0,1),.34,.25*s,8)
def set_curls():
    """Two rows of brushed-out rolls round the neck, turned under."""
    for s in (-1,1):
        for row,(y,R,r,n) in enumerate(((-1.9,4.75,1.06,7),(-.35,4.55,.90,7))):
            for i in range(n):
                b=np.radians(34+146*(i+.25*row)/(n-1+.25));o=np.array([sin(b)*s,0,-cos(b)]);t=np.linspace(0,1,13);w=-.6+TAU*1.25*t;c=o*R+np.array([0,y,.25]);h=np.cross(o,[0,1.,0]);q=c+np.outer(r*(.95-.5*t)*sin(w),o)+np.outer(-r*(.95-.5*t)*cos(w),[0,1,0])+np.outer(.42*(t-.5)*(1 if i%2 else -1),h);q[0]=c+[0,-r*1.7,0]-o*.3;yield (B,W,B)[(i+row)%3],lock(q,np.array([.35,.95,1.08,1.08,1.,.85,.3])*r*.66,28,h,.72,0,8)
def set_front():
    for i,(dy,w,m) in enumerate(((0,1.10,B),(.75,.85,W))):
        q=np.array([[1.5,-9.2,-3.1],[-.2,-9.75+.25*i,-4.45],[-2.2,-9.0+dy,-5.0],[-3.7,-7.5+dy,-4.6],[-4.15,-6.1+dy*.6,-4.0],[-4.75,-4.9+dy*.4,-3.55],[-4.45,-3.4,-3.2]]);yield m,lock(q,np.array([.2,.85,1.05,1.05,.98,.95,.5])*w,32,(0,0,1),.42,-.5,9)
    q=np.array([[1.5,-9.2,-3.1],[2.7,-9.1,-4.2],[3.9,-7.8,-4.15],[4.35,-6.4,-3.75],[4.75,-5.1,-3.3],[4.45,-3.6,-3.0]]);yield B,lock(q,np.array([.2,.7,.92,.95,.9,.45]),28,(0,0,1),.40,.5,9)

# ---- 8: long and straight from a middle parting
def straight_top():
    yield from cap();yield from parted(0,-1.2,.55,.16,(B,W),.90,.02,7);yield from crownlocks((W,B),-1.0,7,.14)
def straight_lengths(long=10.6):
    for layer,(lift,w) in enumerate(((0,1.22),(.30,1.02))):
        n=9-layer
        for i in range(n):
            u=(i/(n-1)-.5)*2;b=u*1.95;x=4.4*sin(b);z=.35+4.25*cos(b);o=unit(np.array([x,0,z]));y=np.linspace(-6.6,long-1.7*abs(u)-.35*((i+layer)%2),11);k=ease((y-1)/7);q=np.stack([x*(1+.05*k)+o[0]*lift,y,z+o[2]*lift+.95*k*(z>1)],1);q[:3]=onhead(q[:3],.14+lift);yield (W,B)[(i+layer)%2],lock(q,np.array([.45,.95,1.06,1.08,1.08,1.06,1.02,.95,.72,.10])*w,24,np.cross(o,[0,1.,0]),.22,.05*(-1)**i,8)
def straight_front(long=6.6):
    for s in (-1,1):
        for i,(x,z,w,dy) in enumerate(((4.38,-2.55,.72,0),(4.62,-1.35,.80,.5),(4.70,.1,.82,1.1))):
            y=np.linspace(-6.2,long+dy,10);q=np.stack([s*np.interp(y,[-6.2,-3,0,2.4,8],[3.9,x,x+.02,x-.10,x-.55]),y,np.interp(y,[-6.2,-2,0,2.4,8],[z-.1,z,z-.1,z-1.15,z-1.75])],1);q[:3]=onhead(q[:3],.18);yield (B,W)[i%2],lock(q,np.array([.35,.92,1.,1.02,1.02,1.,.95,.70,.10])*w,24,(0,0,1),.26,.12*s,8)

# ---- 9: a soft low roll
def romantic():
    yield from smoothhead(.9);yield from lowbun((0,-2.9,5.15),1.75,(B,W),False,5)
    for s in (-1,1):
        for i in range(3):q=[[s*4.35,-4.6+.7*i,-.4+.6*i],[s*4.3,-3.6+.4*i,1.8],[s*2.9,-2.9+.2*i,3.9],[s*1.2,-2.9+.3*i,5.0]];yield (W,B)[i%2],lock(np.array(q),np.array([.2,.72,.82,.5]),22,(0,1,0),.5,1.8*s,8)
def framed():
    for s in (-1,1):
        for q,w,m,k in (([[1.3,-8.8,-3.2],[3.1,-7.9,-4.05],[3.95,-6.0,-3.75],[4.2,-4.0,-3.45],[4.05,-2.0,-3.55],[4.2,-.2,-3.75],[3.95,1.2,-3.9]],.34,B,.4),([[3.75,-6.2,-2.5],[4.4,-4.6,-2.55],[4.5,-2.9,-2.5],[4.4,-1.5,-2.75]],.26,W,2.)):yield from waved(np.array(q)*[s,1,1],w,m,.20,1.8,k+s,34,.46,8,(0,0,1))
def tone(f):
    """The same style in the flaxen colors of Rudbeckia."""
    def g(gold=0,**k):
        for m,p in f(**k):yield (({'berry':'flax','wine':'honey'}.get(m,m)) if gold else m),p
    return g
parts={k:tone(f) for k,f in dict(waves_top=waves_top,waves_flat=waves_flat,waves_front=waves_front,waves_back=waves_back,smoothhead=smoothhead,lowbun=lowbun,strands=strands,bob_top=bob_top,bob_curls=bob_curls,bob_front=bob_front,pile=pile,pilefringe=pilefringe,pilesides=pilesides,
    flip_top=flip_top,flip_ends=flip_ends,flip_front=flip_front,set_top=set_top,set_curls=set_curls,set_front=set_front,straight_top=straight_top,straight_lengths=straight_lengths,straight_front=straight_front,romantic=romantic,framed=framed).items()}

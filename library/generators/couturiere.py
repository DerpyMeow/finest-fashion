"""RC1. The Rose Couturiere: jeweled corset, folded taffeta sleeves, embroidered swags against organza tiers, and a tilted straw hat."""
import numpy as np
from numpy import sin,cos,exp,pi
from .core import TAU,Mesh,grid,path,unit,tube,orb,seal
from .winter import lathe,boot
from .penelope import lock
from .accused import torso,put
from .empress import bell,ease,limb,shoulder,bare,ARM
from .empress import skin as shoulders
from .materials import rgb
from . import court

# ---------------------------------------------------------------- embroidery
class Thread:
    """Paints original needlework into a tile. Positions and widths are model pixels, so motifs keep their shape on any tile."""
    def __init__(self,res,w,h,seed):
        self.res=res;self.w=w;self.h=h;self.rng=np.random.default_rng(seed)
        y,x=np.mgrid[:res,:res]/res
        self.X=x*w;self.Y=y*h;self.px=max(w,h)/res
        self.silver=np.zeros((res,res));self.light=np.zeros((res,res));self.rose=np.zeros((res,res))
    def box(self,x0,y0,x1,y1):
        r=self.res
        a,b=[int(np.clip(np.floor(t/self.w*r)+k,0,r)) for t,k in ((x0,0),(x1,2))]
        c,d=[int(np.clip(np.floor(t/self.h*r)+k,0,r)) for t,k in ((y0,0),(y1,2))]
        return (slice(c,d),slice(a,b)) if b>a and d>c else None
    def stroke(self,points,width,layer='silver',strength=1):
        q=path(np.array([[*p,0] for p in points],float),max(8,5*len(points)))[:,:2]
        t=np.linspace(0,1,len(q));w=np.interp(t,np.linspace(0,1,len(width)),width);pad=max(width)+2*self.px
        s=self.box(q[:,0].min()-pad,q[:,1].min()-pad,q[:,0].max()+pad,q[:,1].max()+pad)
        if s is None:return
        P=np.stack([self.X[s],self.Y[s]],-1);best=np.full(P.shape[:2],9.)
        for k in range(len(q)-1):
            d=q[k+1]-q[k];f=np.clip(((P-q[k])@d)/max(1e-9,d@d),0,1)
            best=np.minimum(best,np.hypot(*np.moveaxis(P-q[k]-f[...,None]*d,-1,0))-(w[k]+(w[k+1]-w[k])*f))
        a=getattr(self,layer);a[s]=np.maximum(a[s],strength*np.clip(.5-best/self.px,0,1))
        if layer=='silver':self.light[s]=np.maximum(self.light[s],strength*np.clip(.35-(best+.45*max(width))/self.px,0,1))
    def dot(self,x,y,r,layer='light',strength=1):
        pad=r+2*self.px;s=self.box(x-pad,y-pad,x+pad,y+pad)
        if s is None:return
        a=getattr(self,layer);a[s]=np.maximum(a[s],strength*np.clip(.5-(np.hypot(self.X[s]-x,self.Y[s]-y)-r)/self.px,0,1))
    def crystal(self,x,y,r):
        self.dot(x,y,r*1.25,'silver');self.dot(x,y,r*.62,'light')
    def flower(self,x,y,r,turn=0,petals=5):
        for k in range(petals):
            a=turn+TAU*k/petals
            tip=[x+r*cos(a),y+r*sin(a)]
            self.stroke([[x+.25*r*cos(a),y+.25*r*sin(a)],[x+.68*r*cos(a),y+.68*r*sin(a)],tip],[.10*r,.27*r,.12*r],'rose',.9)
            for d in (-1,1):
                self.stroke([[x+.18*r*cos(a),y+.18*r*sin(a)],[x+.72*r*cos(a+d*.42),y+.72*r*sin(a+d*.42)],tip],[.05*r,.075*r,.05*r])
        self.crystal(x,y,.17*r)
    def leaf(self,x,y,a,r):
        self.stroke([[x,y],[x+.5*r*cos(a+.25),y+.5*r*sin(a+.25)],[x+r*cos(a),y+r*sin(a)]],[.02*r,.15*r,.01])
    def scroll(self,x,y,a,length,curl,w=.045,leaves=4):
        """A stem that bends and closes in a small spiral, with leaves along the outer side."""
        n=11;p=[[x,y]];d=a
        for k in range(n):
            d+=curl*(.10+.62*(k/n)**2.2)
            step=length/n*(1.15-.75*k/n);p.append([p[-1][0]+step*cos(d),p[-1][1]+step*sin(d)])
        self.stroke(p,[w*.8,w,w*.8,w*.45])
        self.crystal(*p[-1],w*1.35)
        for k in range(1,leaves+1):
            i=int(k*7/(leaves+1))+1;dx=np.array(p[i+1])-p[i-1];b=np.arctan2(dx[1],dx[0])-np.sign(curl)*(.75+.2*(k%2))
            self.leaf(*p[i],b,length*(.20-.015*k))

BLUSH='#ddb6c4'
def needlework(img,work,shade=1.):
    """Lay the stitched masks over cloth. Threads keep the light of the fold below them."""
    img=img*(1-.40*np.clip(np.roll(work.silver,(2,1),(0,1))+.5*np.roll(work.silver,(-1,-1),(0,1)),0,1))[...,None]
    s=shade[...,None] if isinstance(shade,np.ndarray) else shade
    for mask,c in ((.78*work.rose,'#f6e9ec'),(.94*work.silver,'#a3a2b1'),(work.light,'#ffffff')):
        img=img+(rgb(c)*s-img)*np.clip(mask,0,1)[...,None]
    return img

def textile(kind,color,res):
    y,x=np.mgrid[:res,:res]/res
    X=x*TAU;Y=y*TAU;c=rgb(color)
    rng=np.random.default_rng(2207+sum(map(ord,kind)))
    grain=rng.normal(0,1,(res,res));grain=(grain+np.roll(grain,1,1)+np.roll(grain,2,1)+np.roll(grain,1,0))/4
    weave=.012*cos(TAU*96*x)*cos(TAU*96*y)+.012*grain
    alpha=np.full_like(x,255.)
    def out(img):return np.dstack((img,alpha)).clip(0,255).astype('uint8')
    def ground(light,sheen=0):
        """Dusty rose in the fold, blush in the light, warm ivory only at the crest."""
        l=np.clip(light,0,1.25)[...,None]
        deep,mid,lit=rgb('#9f7189'),c,rgb('#f7e0e5')
        img=np.where(l<.5,deep+(mid-deep)*ease(l*2),mid+(lit-mid)*ease(l*2-1))
        return img*(1+weave)[...,None]+np.asarray(sheen)[...,None]*np.array([14,12,13]) if np.ndim(sheen) else img*(1+weave)[...,None]
    if kind in ('rc_satin','rc_scroll'):
        # y runs round a folded loop: 0 lower edge, .25 crest, .5 upper edge, .75 hidden side. x follows the cloth.
        front=np.maximum(0,sin(Y));drift=.45*sin(X+.6)+.22*sin(2*X+2)
        crease=.5+.5*cos(5*Y+3.0*drift);fine=.5+.5*cos(11*Y-4.2*drift+1)
        light=.20+.56*front**.7+.13*crease*front+.055*fine*front-.22*bell(np.minimum(y,1-y),.030)
        gloss=bell(y-.29-.022*sin(X+1)-.02*sin(3*X),.035)+.55*bell(y-.17-.03*sin(2*X+2),.020)
        img=ground(light,gloss*(.6+.4*cos(3*X+1)))
        if kind=='rc_satin':return out(img)
        # Needlework gathers along the lower edge and thins out towards plain satin.
        t=Thread(res,13.,13.,41)
        for k in range(9):
            u=.72+k*13/9;j=k%3
            t.flower(u,1.20+.18*(j-1),[.62,.46,.53][j],.4*k)
            t.scroll(u+.50,1.25,-.5-.35*(j==1),1.85,1.0 if k%2 else -1.0,.062)
            t.scroll(u-.10,1.70,1.25+.3*j,1.75-.15*j,-.9 if k%2 else .9,.056,3)
            if j!=1:
                t.scroll(u+.20,2.55,1.15,1.95,.95,.050,4);t.flower(u+.35,2.95,.36,k)
            for i in range(9):
                t.crystal(u+rng.uniform(-.7,.7),2.05+2.3*rng.random()**1.4,.042+.030*rng.random())
        for i in range(74):t.crystal(i*13/74+.06,.36+.035*cos(i*2.3),.078 if i%3 else .10)
        for i in range(120):t.dot(i*13/120,.20,.030,'silver')
        t.stroke([[0,.55],[13,.55]],[.020,.020])
        return out(needlework(img,t,(.70+.42*front)))
    if kind=='rc_corset':
        # One half of the body. x = .5 is the middle of it. Boning, seams and an uneven spray of flowers.
        m=x-.5;panel=np.zeros_like(x);seam=np.zeros_like(x)
        for q in (-.44,-.31,-.185,-.07,.07,.185,.31,.44):
            line=q*(1-.17*sin(pi*y));seam+=bell(m-line,.0032);panel+=.5*bell(m-line-.012,.016)
        light=.64+.11*cos(2*pi*m)+.10*panel-.50*seam-.10*y+.05*cos(8*X+.8*sin(Y))
        img=ground(light,.7*panel)
        t=Thread(res,12.6,7.2,77)
        for u,v,r,k in ((4.05,1.18,.44,0),(8.75,1.55,.36,1),(5.35,3.25,.30,2),(7.45,2.55,.33,.6),(3.15,3.75,.34,1.4),(9.55,3.95,.36,.2),(6.65,5.15,.30,.9),(1.55,1.95,.36,.5),(11.1,2.05,.34,1.2),(4.75,5.55,.27,.1),(8.35,5.75,.28,.8),(1.7,4.9,.30,.3),(10.95,5.2,.28,.7)):
            t.flower(u,v,r*1.12,k)
            t.scroll(u+.30,v+.12,.55+.7*k,1.55,.95,.046,4);t.scroll(u-.30,v-.05,3.4+.5*k,1.45,-.95,.043,4)
            t.scroll(u,v+.34,1.7,1.25,.8 if k>.5 else -.8,.038,3)
            for i in range(9):
                b=rng.uniform(0,TAU);d=r+.18+.7*rng.random();t.crystal(u+d*cos(b),v+d*sin(b),.022+.018*rng.random())
        for i in range(84):t.crystal(i*12.6/84,.13,.046)
        return out(needlework(img,t,1.0))
    if kind=='rc_under':
        # Gathered silk below the drapery. x crosses the pulled pleats.
        a=X*9+.7*sin(2*X+1.5*Y)+.5*sin(3*X)
        fold=.5+.5*cos(a);thin=.5+.5*cos(X*29+1.1*sin(Y+3*X))
        light=.30+.36*fold+.15*thin+.12*bell(y-.62,.25)-.20*bell(y,.10)
        return out(ground(light,.5*fold**6))
    if kind=='rc_organza':
        # Crisp pleated tier. The gathers are dark at the seam and the free edge carries a pale rolled trim.
        a=X*9+.5*sin(2*Y+X)
        fold=.5+.5*cos(a);thin=.5+.5*cos(X*23+2*sin(X*3)+.7*Y)
        light=.38+.27*fold+.11*thin+.24*ease(y/.7)-.30*bell(y,.11)
        img=ground(light)*.62+rgb('#efc6d3')*(.70+.24*fold+.07*thin+.04*y)[...,None]*.38
        edge=bell(y-.962,.020);hem=bell(y-.905,.008)
        img=img*(1-.13*hem)[...,None]+(rgb('#fbf3f3')-img)*np.clip(1.05*edge,0,1)[...,None]
        alpha=255*np.clip(.90-.26*ease(y/.75)+.07*(1-fold)+.40*edge+.12*hem,0,1)
        return out(img)
    if kind=='rc_straw':
        # Coiled straw braid. y runs from the middle of the crown to the edge of the brim.
        ring=y*34;q=ring%1
        braid=.80+.24*sin(pi*q)**.7-.10*bell(q,.10)-.10*bell(q-1,.10)
        plait=.045*cos(TAU*x*110+pi*np.floor(ring))+.03*cos(TAU*x*7+ring)
        img=c*(braid+plait+.02*grain)[...,None]
        return out(img+(bell(q-.45,.13)*(.55+.45*cos(3*X+1)))[...,None]*[12,12,13])
    if kind=='rc_bloom':
        # Left: a petal from root to rolled tip. Right: a soft grey-green leaf.
        u=(x*2)%1;m=abs(u-.5)*2
        vein=.05*cos(u*TAU*7+.8*sin(Y))*(1-.5*y)
        petal=rgb('#c98499')+(rgb('#f1ccd5')-rgb('#c98499'))*ease(y*1.5)[...,None]
        petal=petal+(rgb('#fdf1ee')-petal)*np.clip(ease((y-.55)/.45)*.85+.25*m**3,0,1)[...,None]
        leaf=c*(.72+.30*y+.18*bell(m,.10)-.08*cos(u*TAU*5+6*y))[...,None]
        return out(np.where((x<.5)[...,None],petal*(1+vein-.10*bell(m,.07))[...,None],leaf))
    if kind=='rc_silver':
        # Antique silver links. y follows the strand and reads as separate cut stones.
        link=.5+.5*cos(TAU*32*y);cut=.5+.5*cos(3*X+.6)
        img=c*(.55+.44*link+.22*cut)[...,None]
        return out(img+((link*cut)**4)[...,None]*[84,84,90])
    if kind=='rc_crystal':
        f=.5+.5*cos(5*X+2*Y);g=.5+.5*cos(3*Y-4*X)
        return out(c*(.80+.24*f+.14*g)[...,None]+((f*g)**3)[...,None]*[90,86,92])
    if kind=='rc_fan':
        # Ivory and blush lace. Sixteen folds, x across the open fan, y from the ribs to the edge.
        p=(x*16)%1;pleat=.84+.20*p-.12*bell(p,.10)
        net=np.maximum(abs(cos(TAU*(52*x+17*y))),abs(cos(TAU*(52*x-17*y))))
        t=Thread(res,9.4,3.4,19)
        for i in range(8):
            u=.60+i*9.4/8
            t.flower(u,2.00+.22*(i%2),.40,.3*i);t.scroll(u+.36,1.95,-.9,1.35,1.0,.036,4);t.scroll(u-.36,1.90,4.0,1.25,-1.0,.034,4)
            t.flower(u+.55,.95+.2*(i%2),.24,i);t.scroll(u+.55,1.2,1.4,.9,.9,.028,3)
        for i in range(32):
            u=(i+.5)*9.4/32
            t.stroke([[u-.147,2.86],[u-.09,3.04],[u,3.10],[u+.09,3.04],[u+.147,2.86]],[.026,.030,.030,.030,.026]);t.crystal(u,2.90,.038)
        motif=np.clip(t.silver+.8*t.rose+t.light,0,1)
        # Rose tulle below, ivory flowers with a fine silver outline above it.
        blush=c+(rgb('#e9b4c4')-c)*(ease((y-.70)/.30)*.55+.05)[...,None]
        img=blush*pleat[...,None]
        halo=np.clip(sum(np.roll(motif,s,(0,1)) for s in ((3,0),(-3,0),(0,2),(0,-2))),0,1)*(1-motif)
        img=img+(rgb('#a9a0ae')-img)*(.80*halo)[...,None]
        img=img+(rgb('#fffaf6')*(.92+.08*p)[...,None]-img)*(.96*motif)[...,None]
        rim=bell(y-.975,.017);img=img+(rgb('#d997ac')-img)*np.clip(rim,0,1)[...,None]
        alpha=255*np.clip(.66+.22*ease((net-.90)*11)+.40*motif+.35*halo+rim+.35*bell(y-.02,.03),0,1)
        return out(img)
    if kind=='rc_glove':
        # Sheer ivory lace that thickens at the wrist, the knuckles and the scalloped top.
        net=np.maximum(abs(cos(TAU*(26*x+19*y))),abs(cos(TAU*(26*x-19*y))))
        t=Thread(res,6.2,7.2,23)
        for u,v,r in ((1.0,1.35,.36),(3.0,1.7,.40),(5.1,1.25,.36),(2.0,3.0,.32),(4.2,3.25,.34),(.7,3.9,.28),(5.6,3.9,.28),(3.1,5.0,.38),(1.5,5.4,.28),(4.7,5.5,.28)):
            t.flower(u,v,r,u);t.scroll(u+.28,v+.1,.7,1.25,.95,.034,4);t.scroll(u-.28,v,3.7,1.15,-.95,.032,4)
        for i in range(18):t.crystal((i+.5)*6.2/18,.16,.05)
        motif=np.clip(t.silver+.7*t.rose+t.light,0,1)
        img=c*(.93+.05*cos(2*X))[...,None];img=img+(rgb('#ffffff')-img)*(.55*motif)[...,None]
        alpha=255*np.clip(.44+.30*ease((net-.90)*11)+.60*motif+.7*bell(y-.02,.02)+.25*ease((y-.80)/.2),0,.97)
        return out(img)
    if kind=='rc_hair':
        # Champagne strands in the tones of the long style: pale crests, honey in the partings.
        a=X+.07*sin(3*Y+X)
        fibre=.045*cos(9*a+.5*sin(2*Y))+.036*cos(23*a+sin(Y))+.026*cos(47*a+.6*Y)+.016*cos(83*a)
        side=.5+.5*cos(2*a+.35*sin(2*Y))
        shine=sum(w*bell(y-q-.022*sin(2*a+q*9),s) for q,s,w in ((.14,.06,.8),(.40,.065,.7),(.66,.06,.6),(.86,.04,.35)))
        img=rgb('#b98f62')+(c-rgb('#b98f62'))*np.clip(.42+.58*side+2.2*fibre,0,1.15)[...,None]
        return out(img+(np.maximum(0,shine*(.35+.45*side+.15*cos(13*a))))[...,None]*[26,28,32])
    raise ValueError('Unknown cloth '+kind)

def uv(m,u=None,v=None):
    """Rescale a mesh's texture coordinates to part of its tile."""
    for i,r in ((3,u),(4,v)):
        if r is not None:m.vertices[:,i]=np.clip(r[0]+(r[1]-r[0])*m.vertices[:,i],0,1)
    return m

# ---------------------------------------------------------------- corset
def neckline(turn):
    a=TAU*np.asarray(turn)
    return 2.62+.17*bell(sin(a),.16)*(cos(a)>0)-.16*bell(abs(sin(a))-.55,.30)*(cos(a)>0)+.42*ease((.1-cos(a))/1.1)
def onbody(turn,y,off):return torso(np.asarray(turn),np.asarray(y,float),off)
def beads(q,n,r,sides=5,closed=False):
    """A strand of cut stones. Every second ring is narrow, so it reads as separate stones."""
    p=path(q,n) if not closed else np.asarray(q,float);k=np.arange(len(p))
    return 'silver',tube(p,r*(.50+.62*(k%2)),sides,closed=closed)
def jewel(c,r,shape=(1,1,.62)):
    yield 'silver',orb(c,np.array(shape)*r*1.30,10,5)
    yield 'crystal',orb(np.asarray(c)-[0,0,.42*r],np.array(shape)*r*.92,8,5,True)
def tear(c,r):return 'crystal',orb(c,[r*.62,r*1.25,r*.62],6,4,True)

def corset():
    y=np.linspace(0,1,17)[:,None]
    for k in (0,1):
        # Front half, then back half. Both read the same embroidered tile.
        turn=np.linspace(-.25,.25,45)+.5*k
        top=neckline(turn)
        p=onbody(turn[None],top+(9.75-top)*y,.13+.03*cos(TAU*8*turn)[None]*sin(pi*y))
        yield 'corset',grid(p)
        yield 'satin',uv(tube(onbody(turn,top-.02,.13),.062,6),None,(.18,.34))
    turn=np.linspace(0,1,113)
    yield beads(onbody(turn,neckline(turn)+.10,.23),113,.074,closed=True)
    # Front curve of a strand from u0 to u1, hanging to height low.
    def drape(t0,y0,t1,y1,low,n=40,r=.066,off=.25):
        s=np.linspace(0,1,n);y=y0+(y1-y0)*s+low*(1-(2*s-1)**2)**.85
        return beads(onbody(t0+(t1-t0)*s,y,off+.05*sin(pi*s)),n,r)
    L,R=.105,-.105
    yield drape(R,2.62,L,2.62,1.55,46);yield drape(R,2.70,L,2.70,2.75,52);yield drape(R*.62,2.72,L*.72,2.70,.75,30,.056)
    # A V of stones meets the central fall, which ends at the waist brooch.
    for t0,s in ((R,1),(L,1)):
        s=np.linspace(0,1,36);yield beads(onbody(t0*(1-s)**1.15,2.75+3.55*s,.27),36,.078)
    for dt,y0,y1,r in ((0,2.80,8.75,.082),(-.017,6.2,8.35,.055),(.017,6.2,8.1,.055)):
        yield beads(onbody(dt+0*np.linspace(0,1,9),np.linspace(y0,y1,9),.28),int(9*(y1-y0)),r)
    # Vertical falls at the corners. The wearer's right one is longer.
    for t0,y1 in ((R,7.5),(R*1.16,6.1),(L,6.6),(L*1.16,5.2)):
        s=np.linspace(0,1,9);yield beads(onbody(t0*(1-.12*s),2.7+(y1-2.7)*s,.24),int(8*(y1-2.7)),.062)
        yield tear(onbody(t0*.88,y1+.16,.27),.13)
    for t,y,r in ((R,2.72,.23),(L,2.72,.23),(0,2.92,.24),(0,6.30,.27),(0,8.95,.33)):yield from jewel(onbody(t,y,.33),r)
    for t,y in ((-.017,8.52),(.017,8.27),(0,4.45)):yield tear(onbody(t,y,.31),.13)
    # Laced back edge and a short central fall.
    yield beads(onbody(.5+0*np.linspace(0,1,9),np.linspace(3.2,6.9,9),.24),30,.060)
    yield from jewel(onbody(.5,3.12,.27),.18,(1,1,.62))

# ---------------------------------------------------------------- sleeves
def around(p):return np.sign(p)*abs(p)**.88
def puff(side,y0,y1,out,front,back,droop,seams,seed,slope=0,lean=0,band=False,n=53,rows=15):
    """One folded taffeta loop. It leaves the arm at y0, swells outwards and tucks back under at y1.

    out, front, back: reach away from the arm. seams: (angle, slant, depth) of the gathers."""
    a=np.linspace(0,TAU,n)[None];t=np.linspace(0,1,rows)[:,None]
    cx=5.95*side
    # Angle 0 is the front, a quarter turn is always outwards.
    ox=np.maximum(0,sin(a));fz=np.maximum(0,cos(a));bz=np.maximum(0,-cos(a));inn=np.maximum(0,-sin(a))
    reach=.42+out*ox**.95+front*fz**1.35+back*bz**1.35-.30*inn**2
    swell=np.clip(1-abs(2*t-1)**2.9,0,1)**.62
    pinch=0;ridge=0
    for q,slant,depth in seams:
        d=(a-q-slant*(t-.5)+pi)%TAU-pi
        pinch=pinch+depth*bell(d,.15);ridge=ridge+.40*depth*(bell(d-.30,.17)+bell(d+.30,.17))
    # A second, softer fold runs round the loop, so it reads as doubled cloth.
    line=.60+.20*sin(a+seed)+.09*sin(3*a+2*seed)
    roll=(-.13*bell(t-line,.085)+.05*bell(t-line+.20,.12))*(.45+.55*sin(2*a+seed))
    r=np.interp(y0+(y1-y0)*t,ARM[:,0],ARM[:,1])+.12+reach*swell*(1-pinch+ridge+roll)
    y=y0+(y1-y0)*t+slope*(.35+.65*swell)*np.cos(a-lean)+droop*swell*(ox**1.3+.25*fz)+.16*swell*sin(3*a+seed)*ox
    p=np.stack(np.broadcast_arrays(cx+side*r*around(sin(a)),y,-r*around(cos(a))),-1)
    m=grid(p,True,reverse=side<0)
    # Upper edge at .5, crest at .25, lower edge at 0. The jeweled loop turns this over.
    v=np.broadcast_to(t,p.shape[:2]).ravel();m.vertices[:,4]=.09+.39*v if band else .46-.33*v
    m.vertices[:,3]=np.clip(np.broadcast_to((a/TAU+.08*seed)%1,p.shape[:2]).ravel(),0,1) if not band else m.vertices[:,3]
    return ('scroll' if band else 'satin'),m
def sleeve(side=1):
    """Fitted jeweled upper sleeve below the bare shoulder, then three folded loops of taffeta."""
    cx=5.95*side;n=33
    a=np.linspace(0,TAU,n)[None];t=np.linspace(0,1,9)[:,None]
    inner=np.maximum(0,-sin(a))
    top=1.72+.62*inner+.10*cos(a)**2;y=top+(4.7-top)*t
    r=np.stack([np.interp(y,ARM[:,0],ARM[:,i])+.12+.05*sin(pi*t) for i in (1,2)])
    p=np.stack([cx+side*r[0]*around(sin(a)),y,-r[1]*around(cos(a))],-1)
    yield 'corset',uv(grid(p,True,reverse=side<0),(.20,.72),(.02,.62))
    yield beads(p[0]+[0,.03,0],n,.074,closed=True)
    # The band continues behind and in front of the arm to meet the corset.
    s=side
    # The right sleeve is a little larger, like the heavier side of the skirt.
    k=1.08 if side<0 else 1.
    yield puff(side,3.05,6.15,1.95*k,1.05,1.05,.30,((.95,.5,.34),(2.05,-.4,.30),(3.10,.3,.25),(5.75,.2,.25)),1.1+.7*(side<0),.34,.5,True)
    yield puff(side,5.30,8.75,2.60*k,1.30,1.30,.62,((.55,-.5,.28),(1.45,.55,.38),(2.35,-.35,.30),(3.35,.2,.24),(5.55,.3,.22)),2.4+.9*(side<0),.42,2.7)
    yield puff(side,8.05,9.00,1.05*k,.55,.55,.22,((.80,.4,.30),(1.75,-.4,.32),(2.80,.2,.26)),.6+.5*(side<0))
    ring=np.linspace(0,TAU,29)
    rr=[np.interp(8.95,ARM[:,0],ARM[:,i])+.14 for i in (1,2)]
    q=put([cx+rr[0]*around(sin(ring)),8.95,-rr[1]*around(cos(ring))],1)
    yield 'satin',uv(tube(q,.105,6,closed=True),None,(.12,.36));yield beads(q+[0,.13,0],29,.055,closed=True)

def glove(side=1):
    """Sheer lace over the bare forearm. The skin stays below it."""
    cx=5.95*side;rows=np.r_[5.0,5.5,6.1,6.8,7.6,8.4,9.2,9.8,10.3,10.8,11.2,11.5,11.75,11.93,12.0]
    y=rows[:,None];a=np.linspace(0,TAU,29)[None]
    r=[np.interp(np.minimum(y,11.98),ARM[:,0],ARM[:,i])+.055 for i in (1,2)]
    p=np.stack(np.broadcast_arrays(cx+r[0]*around(sin(a)),y,-r[1]*around(cos(a))),-1)
    m=grid(p,True);m.vertices[:,4]=np.repeat((rows-5)/7,29);yield 'lace',m
    s=side
    m=lock([[cx-s*.30,10.15,-.35],[cx-s*.50,10.60,-.68],[cx-s*.58,11.05,-.86],[cx-s*.54,11.44,-.88],[cx-s*.50,11.62,-.84]],np.array([.26,.345,.335,.295,.03]),13,[1,0,0],.95,sides=9,polish=.8)
    yield 'lace',uv(m,None,(.70,.97))

# ---------------------------------------------------------------- skirt
_Y=np.array([9.0,9.7,10.5,11.4,12.4,13.8,15.6,17.8,20.2,22.2,23.8])
_X=np.array([3.30,3.42,3.85,4.45,5.35,6.85,8.30,9.55,10.65,11.35,11.75])
_F=np.array([2.28,2.38,2.75,3.40,4.20,5.20,6.25,7.30,8.25,8.85,9.20])
_B=np.array([2.28,2.44,3.00,3.85,4.80,5.95,7.10,8.30,9.40,10.10,10.50])
def envelope(turn,y,grand=0):
    """The gown without its drapery. turn 0 is the front, .25 the wearer's left."""
    a=TAU*np.asarray(turn,float);y=np.asarray(y,float)
    wide=grand*np.clip((y-14)/9.8,0,1)**1.3
    slim=(1-grand)*np.clip((y-15)/8.8,0,1)
    rx=np.interp(y,_Y,_X)+.75*wide-.55*slim
    front=np.interp(y,_Y,_F)+.30*wide-.2*slim;back=np.interp(y,_Y,_B)+.5*wide-.9*slim
    e=.82+.16*np.clip((y-9)/6,0,1)
    sx=np.sign(sin(a))*abs(sin(a))**e;cz=np.sign(cos(a))*abs(cos(a))**e
    rear=np.maximum(0,-cos(a));d=np.clip((y-13)/10.7,0,1)
    tail=(.5+6.0*grand)*rear**1.8*d**1.9
    return np.stack(np.broadcast_arrays(rx*sx,y,-np.where(cos(a)>0,front,back)*cz+tail),-1)
def surface(turn,y,off,grand=0):
    """A point off pixels away from the gown, measured at right angles to it. Every drape uses this, so all of them move and fit together."""
    turn,y,off=np.broadcast_arrays(np.asarray(turn,float),np.asarray(y,float),np.asarray(off,float))
    h=.004;j=.06
    n=unit(np.cross(envelope(turn+h,y,grand)-envelope(turn-h,y,grand),envelope(turn,y+j,grand)-envelope(turn,y-j,grand)))
    p=envelope(turn,y,grand);n=np.where((n*unit(p*[1,0,1])).sum(-1,keepdims=True)<0,-n,n)
    p=p+unit(n+[0,.06,0])*off[...,None];p[...,1]=np.minimum(p[...,1],23.72)
    return p

def swag(spine,half,thick,folds=(3,5),mat='satin',grand=0,n=34,sides=20,seed=0,depth=.27,crush=.42,span=(0,1)):
    """A long folded loop of cloth laid on the gown.

    spine: (degrees round the body, height, lift) points. half: half the cloth width along it. thick: how far it swells.
    Both ends narrow to a gather. Folds run along the cloth and deepen towards the gathers."""
    q=path(np.array(spine,float),n);t=np.linspace(0,1,n);turn=q[:,0]/360
    def along(v):return np.maximum(.03,path(np.array(v,float)[:,None]*[1,0,0],n)[:,0])
    w=along(half);h=along(thick)
    e=.002;arc=np.linalg.norm(envelope(turn+e,q[:,1],grand)-envelope(turn-e,q[:,1],grand),axis=1)/(2*e)
    d=np.gradient(np.stack([turn*0,q[:,1]],1),axis=0);d[:,0]=np.gradient(turn)*arc
    d=unit(d);side=np.stack([-d[:,1],d[:,0]],1)
    f=np.linspace(0,TAU,sides+1)[None]
    c,s=cos(f),sin(f)
    lateral=np.sign(c)*abs(c)**.80
    front=np.maximum(0,s)**.62;behind=np.maximum(0,-s)
    gather=ease(1-np.minimum(t,1-t)/.32)[:,None]
    drift=(.55*sin(TAU*t*.8+seed)+.25*sin(TAU*t*1.9+2*seed))[:,None]
    crease=(.5+.5*cos(folds[0]*f+2.2*drift+seed))**2+.55*(.5+.5*cos(folds[1]*f-2.8*drift+2*seed))**2
    lift=q[:,2][:,None]+h[:,None]*(front*(1-(depth+crush*.35*gather)*crease)-.10*behind)
    # Upper and lower edges wander separately, and soft puckers cross the loop.
    wander=np.where(lateral>0,sin(2.3*TAU*t+seed)[:,None],sin(1.7*TAU*t+2.4*seed+1)[:,None])
    b=w[:,None]*lateral*(1+.10*wander*(1-gather))
    pucker=sum(k*bell(t[:,None]-q-.26*c*(1 if k>.1 else -1),.045) for q,k in ((.30+.05*sin(seed),.13),(.52+.04*cos(seed),.08),(.71-.05*sin(2*seed),.12)))
    lift=lift-h[:,None]*front*pucker*(1-gather)
    p=surface(turn[:,None]+b*side[:,:1]/arc[:,None],q[:,1][:,None]+b*side[:,1:],lift,grand)
    m=grid(p,True)
    # x follows the cloth, y goes round it.
    m.vertices[:,3]=np.clip(span[0]+(span[1]-span[0])*np.repeat(t,sides+1),0,1);m.vertices[:,4]=np.tile(f[0]/TAU,n)
    return mat,m
def fringe(m,sides,count,size=.13,span=(.14,.86)):
    """Crystal drops sewn to the lowest line of a finished loop."""
    p=m.vertices[:,:3].reshape(-1,sides+1,3);low=p[np.arange(len(p)),p[:,:,1].argmax(1)]
    for i,t in enumerate(np.linspace(*span,count)*(len(p)-1)):
        k=int(t);c=low[k]+(low[min(k+1,len(p)-1)]-low[k])*(t-k)
        r=size*(1 if i%2 else .78);yield tear(c+[0,r*.95+.06*(i%2),0],r)

def under(grand=0):
    """Opaque gown below everything. Pulled pleats at the front, deep bubbled folds on the wearer's right and behind."""
    for k in range(4):
        turn=np.linspace(k/4,(k+1)/4,37)[None];a=TAU*turn
        t=np.r_[np.linspace(0,.86,20),.92,.97,1.0,1.0][:,None];y=8.95+14.75*t
        d=np.clip((y-10)/13,0,1)
        heavy=ease((.15-sin(a))/.9)
        fold=(.26+.34*heavy)*d**.8*cos(17*a+1.1*sin(2*a)+.8*d)+.14*d*cos(31*a+2*sin(3*a))
        # The satin side ends in a bubble hem: it swells above the floor and rolls back under.
        bubble=heavy*1.15*bell(y-21.4,1.25)*(.78+.34*cos(9*a+1.6*sin(2*a)))
        off=fold+bubble-.05
        off[-1]=-.75
        yield 'under',grid(surface(turn,y,off,grand))

TIERS=9
def tiers(grand=0):
    """Pleated organza on the wearer's left, from the central fall round to the back. One wave of pleats runs through every row."""
    top=np.linspace(10.75,21.35,TIERS)
    for i,y0 in enumerate(top):
        g=i/(TIERS-1)
        start=.022+.010*sin(1.3*i);end=.445+.018*sin(2.1*i+1)
        cols=[31,35,39,43,47,49,51,53,53][i]
        drop=1.88+.30*g
        for k in range(4):
            q=np.linspace(k/4,(k+1)/4,cols);turn=start+(end-start)*q
            t=np.array([0,.24,.60,.92,1])[:,None]
            side=ease(np.minimum(q/.08,(1-q)/.10))
            pleat=.72*cos(TAU*21*q+.9*sin(TAU*3*q+i)+1.7*i)+.38*cos(TAU*34*q+1.3*sin(TAU*2*q)+.8*i);slow=sin(TAU*(2.4*q+.21*i))+.5*sin(TAU*(5.3*q-.13*i))
            y=y0+.32*sin(TAU*q*.9+.5)*(1-g)+(drop+.13*slow)*t-.10*t**4*(1+pleat)
            off=.10+(.42+.34*g)*side*t**1.25+(.12+.12*g)*side*t**.8*pleat+.20*side*t**3*slow*.6+.12*side*t**6
            m=grid(surface(turn[None]+0*t,np.minimum(y,23.62),off,grand));yield 'organza',m

def peplum(grand=0):
    """Gathered roll at the waist. Uneven pinches pull it into soft lobes that dip on the wearer's left."""
    n=121;turn=np.linspace(0,1,n)[None];a=TAU*turn;t=np.linspace(0,1,14)[:,None]
    pinch=0;ridge=0
    for q,w in ((.045,.8),(.135,1),(.235,.7),(.335,1),(.43,.8),(.545,1),(.655,.8),(.765,1),(.865,.7),(.945,1)):
        d=(turn-q-.030*(t-.5)*(1 if int(q*100)%2 else -1)+.5)%1-.5
        pinch=pinch+w*bell(d,.013);ridge=ridge+.42*w*(bell(d-.034,.020)+bell(d+.034,.020))
    lobe=.94+.20*sin(3*a+.6)+.12*sin(5*a+2)
    dip=.70*bell((turn-.09+.5)%1-.5,.085)+.45*bell((turn-.80+.5)%1-.5,.09)+.40*bell(turn-.5,.12)
    swell=np.clip(sin(pi*t**1.45),0,1)**.62
    fold=.10*sin(TAU*2.6*t+1.1*sin(3*a))
    off=.10+1.12*lobe*swell*(1-.34*pinch+.20*ridge+fold)
    y=9.12+(2.15+dip-.35*pinch)*t+.18*swell*sin(4*a+1)
    m=grid(surface(turn+.012*sin(5*a)*swell,y,off,grand),True)
    m.vertices[:,4]=(.47-.33*np.broadcast_to(t,off.shape)).ravel();yield 'scroll',m
    # Waist seam covered by a narrow twisted cord of stones.
    b=np.linspace(0,1,81);yield beads(onbody(b,9.16+.10*cos(TAU*b),.27),81,.075,closed=True)

def drapery(grand=0):
    """The wearer's right: one plain sweep below, three jeweled loops, a smooth front loop and its jeweled turn."""
    g=dict(grand=grand)
    yield swag([(-122,14.8,.20),(-92,17.4,.25),(-60,19.6,.35),(-28,20.7,.45),(-6,20.6,.30),(8,19.9,-.20)],[.45,1.40,1.95,1.90,1.45,.60],[.4,1.05,1.30,1.25,.75,.12],(3,6),seed=.7,**g)
    m=swag([(-30,12.7,.35),(-58,14.6,.45),(-92,15.9,.45),(-124,15.5,.35),(-146,14.3,.2)],[.35,1.35,1.85,1.45,.35],[.4,1.65,2.05,1.45,.3],(3,5),'scroll',seed=2.1,**g);yield m;yield from fringe(m[1],20,12)
    m=swag([(-20,11.0,.35),(-50,12.3,.35),(-86,13.5,.15),(-118,12.9,.30),(-140,11.6,.2)],[.35,1.05,1.25,1.20,.30],[.4,1.05,1.0,1.1,.3],(3,5),'scroll',seed=.4,span=(.35,1),**g);yield m;yield from fringe(m[1],20,11)
    # A flat jeweled tail that hangs out from below the loops.
    yield swag([(-62,14.0,1.35),(-58,16.2,1.55),(-63,18.4,1.45),(-73,20.0,1.05),(-79,20.7,.8)],[.6,1.25,1.55,1.15,.10],[.35,.75,.80,.6,.1],(2,5),'scroll',seed=3.3,sides=18,n=28,**g)
    # The smooth loop is the largest quiet surface on this side.
    yield swag([(-10,10.7,.45),(-19,12.3,.85),(-26,14.5,1.10),(-27,16.8,1.05),(-24,18.8,.70)],[.55,1.75,2.60,2.75,1.9],[.45,1.15,1.65,1.65,.8],(2,5),seed=1.2,depth=.20,n=32,sides=24,**g)
    turned=[(-49,15.6,.75),(-44,17.7,1.35),(-33,19.2,1.60),(-19,19.4,1.50),(-7,18.3,1.05),(1,16.6,.10)]
    m=swag(turned,[.35,1.05,1.40,1.35,1.0,.35],[.3,.75,.95,.92,.65,.15],(2,5),'scroll',seed=.2,depth=.20,**g);yield m;yield from fringe(m[1],20,12)
    # Pulled fall between the two halves. It hides the first pleats of every tier.
    yield swag([(3,10.4,.40),(5,13.0,.55),(5,16.4,.62),(4,20.0,.70),(5,23.2,.55)],[.60,.95,1.25,1.55,1.85],[.35,.55,.65,.75,.65],(5,9),seed=2.6,depth=.42,crush=.1,sides=26,n=22,**g)
    # Pointed jeweled lappet over the first tiers.
    yield swag([(14,10.6,.95),(24,11.9,1.20),(35,13.3,1.15),(43,14.5,.90)],[.75,1.10,.85,.04],[.45,.55,.45,.05],(2,4),'scroll',seed=1.9,n=20,sides=16,**g)

def bustle(grand=0):
    """The back: the waist drape gathers into two crossing swags above one long fall that becomes the train."""
    g=dict(grand=grand)
    yield swag([(176,14.8,.15),(178,17.4,.35),(181,20.2,.45),(183,22.7,.40),(184,23.6,-.75)],[1.3,2.3,3.2,3.9,4.0],[.6,1.15,1.35,1.25,.25],(8,13),seed=.9,depth=.46,crush=.05,sides=46,n=26,**g)
    yield swag([(214,14.2,.2),(220,17.0,.35),(226,19.8,.40),(231,22.5,.35),(233,23.6,-.75)],[.6,1.5,2.1,2.5,2.5],[.5,1.05,1.2,1.0,.2],(6,10),seed=2.2,depth=.42,crush=.1,sides=34,n=24,**g)
    low=[(112,13.0,.3),(142,15.6,.45),(176,16.9,.55),(208,16.3,.50),(240,14.4,.3)]
    m=swag(low,[.35,1.25,1.65,1.40,.35],[.4,1.35,1.65,1.35,.3],(3,5),'scroll',seed=1.5,**g);yield m;yield from fringe(m[1],20,12)
    yield swag([(100,10.9,.3),(134,12.7,.45),(168,13.7,.50),(204,13.2,.45),(238,11.5,.3)],[.35,1.15,1.50,1.20,.30],[.4,1.30,1.55,1.25,.3],(3,6),seed=.1,**g)

def slippers():
    for m,p in boot():yield dict(deep='satin',ivory='satin',silver='silver',ice='silver')[m],p

# ---------------------------------------------------------------- hair
HAIR=dict(wine='honey',berry='flax')
def thin(m):
    """Halve the rows of the dense under-panels. Separate locks and the hat lie over them."""
    if len(m.faces)<1000:return m
    w=int(m.faces[0].max()-m.faces[0].min())-1;v=m.vertices.reshape(-1,w,8)
    h=len(v);keep=np.unique(np.r_[np.arange(0,h-1,2),h-1]);v=v[keep].reshape(-1,8)
    q=m.faces.reshape(h-1,w-1,4)[0]-m.faces[0].min();q=np.vstack([q+k*w for k in range(len(keep)-1)])
    return Mesh(v,q)
def taper(m):
    """Bring the root of a side strand to a point, so it slips out from under the lock before it."""
    w=int(m.faces[0].max()-m.faces[0].min())-1;v=m.vertices.reshape(-1,w,8);c=v[:,:-1,:3].mean(1)
    if len(m.faces)<1000 and c[0,1]>-7.2:
        k=ease(np.linspace(0,1,len(v))/.22)*.96+.04;v[:,:,:3]=c[:,None]+(v[:,:,:3]-c[:,None])*k[:,None,None]
    return m
def knot():
    for f in (court.scalp,court.bun):
        for m,p in f():yield HAIR.get(m,m),thin(p)
def sweep():
    yield from temples()
    for m,p in court.bangs():yield HAIR.get(m,m),thin(taper(p))
def temples():
    """Broad soft locks from the parting to the bun. They cover the square corners of the face."""
    for s in (-1,1):
        k=.10*s
        for mat,q,w,f in (
            ('honey',[[s*2.2,-8.65,-2.6],[s*3.35,-8.05,-2.85],[s*3.86,-6.9,-2.85],[s*4.02,-5.4,-2.1],[s*4.12,-4.2,-.7],[s*4.10,-3.4,.8]],[.30,.88,1.12,1.02,.72,.10],.30),
            ('flax',[[s*1.9,-8.80,-3.0],[s*3.05,-8.35,-3.45],[s*3.74,-7.35,-3.62],[s*4.00,-6.0,-3.52],[s*4.10,-4.8,-2.5],[s*4.18,-3.9,-1.2]],[.22,.58,.74,.66,.46,.03],.36),
            ('flax',[[s*2.1,-9.0,-1.6],[s*3.45,-8.45,-1.9],[s*4.02,-7.2,-1.75],[s*4.24,-5.8+k,-.9],[s*4.26,-4.6+k,.6],[s*4.12,-3.8,2.0]],[.25,.60,.76,.68,.46,.04],.36)):
            yield mat,lock(q,w,26,[1,0,0],f,.22*s,9)
def curls():
    for m,p in court.curls():yield HAIR.get(m,m),p
def wisps():
    for m,p in court.wisps():yield HAIR.get(m,m),p

# ---------------------------------------------------------------- hat
HAT=np.array([.10,-10.15,-.55]);UP=unit(np.array([.20,-.90,-.40]))
ACROSS=unit(np.array([1,0,0])-UP*UP[0]);FORE=np.cross(ACROSS,UP);FORE=FORE*(-1 if FORE[2]>0 else 1)
def onhat(a,r,h):
    """a = 0 faces forward, a quarter turn is the wearer's left. h rises from the brim."""
    a,r,h=np.broadcast_arrays(a,r,h)
    return HAT+ACROSS*(r*1.10*sin(a))[...,None]+FORE*(r*cos(a))[...,None]+UP*h[...,None]
def blossom(c,face,size,turn=0,mat='bloom'):
    """Two rings of curved petals round a pearl. Each petal cups and rolls at the tip."""
    c=np.asarray(c,float);f=unit(np.asarray(face,float));u=unit(np.cross(f,[.3,1,.2]));w=np.cross(f,u)
    for ring,(k,r,open_) in enumerate(((5,1.,.92),(5,.68,.55))):
        for i in range(k):
            b=turn+TAU*(i+.5*ring)/k+.12*sin(3*i+turn);d=u*cos(b)+w*sin(b);e=np.cross(f,d)
            s=np.linspace(-1,1,5)[None];t=np.linspace(0,1,5)[:,None]
            width=size*r*.62*np.clip(sin(pi*(.10+.80*t)),0,1)**.7
            up=size*r*((1-open_)*.95*t+.30*sin(pi*t)*open_-.16*t**4+.20*s*s*t)
            p=c+d*(size*r*(.10+.90*t)*(1-.10*s*s*t))[...,None]+e*(width*s)[...,None]+f*(up+.05*size*ring)[...,None]
            yield mat,uv(grid(p),(.03,.47))
    yield 'crystal',orb(c+f*size*.26,size*np.array([.15,.15,.15]),6,4)
def leaf(c,d,face,size):
    d=unit(np.asarray(d,float));f=unit(np.asarray(face,float)-d*np.dot(face,d));e=np.cross(f,d)
    s=np.linspace(-1,1,3)[None];t=np.linspace(0,1,5)[:,None]
    p=np.asarray(c,float)+d*(size*t*(1+0*s))[...,None]+e*(size*.30*s*np.clip(sin(pi*(.06+.90*t)),0,1))[...,None]+f*(size*(.18*sin(pi*t)+.10*s*s))[...,None]
    return 'bloom',uv(grid(p),(.53,.97))
def hat():
    """Shallow straw hat, tipped forward on the hair. The crown shows its coils from the front."""
    a=np.linspace(0,TAU,57)[None]
    brim=4.15+.16*sin(2*a+.6)
    # Radius, height and texture position from the middle of the crown to the edge.
    prof=np.array([[.02,1.22,0],[.8,1.20,.12],[1.6,1.13,.24],[2.15,1.00,.34],[2.45,.74,.42],[2.58,.36,.50],[2.66,.10,.56],[3.05,.03,.68],[3.55,.06,.82],[3.95,.18,.94],[4.15,.33,1.]])
    r=prof[:,:1]*np.where(prof[:,:1]>2.7,brim/4.15,1);h=prof[:,1:2]+.22*np.clip((prof[:,:1]-2.7)/1.4,0,1)*(sin(a+.9)*.9+.35*cos(2*a))
    top=onhat(a,r,h);m=grid(top,True);m.vertices[:,4]=np.repeat(prof[:,2],57);yield 'straw',m
    q=prof[6:];low=onhat(a,r[6:]-.02,h[6:]-.10);m=grid(low,True,True);m.vertices[:,4]=np.repeat(q[:,2],57);yield 'straw',m
    yield 'straw',uv(tube(onhat(a[0],r[-1],h[-1]-.05),.085,6,closed=True),None,(.90,.99))
    # Closed underside, resting on the hair.
    yield 'straw',uv(grid(onhat(a,np.array([[2.7],[1.6],[.03]]),np.array([[.0],[.05],[.1]])),True,True),None,(.2,.5))
    # Silk band with a folded upper edge and two soft tails behind.
    b=np.linspace(0,TAU,57)[None];t=np.linspace(0,1,6)[:,None]
    band=onhat(b,2.72+.13*sin(pi*t)+.05*cos(9*b+3*t),.06+.52*t+.05*sin(5*b))
    m=grid(band,True);m.vertices[:,4]=np.repeat(np.linspace(.08,.44,6),57);yield 'satin',m
    for k,(b0,b1,r1,h1) in enumerate(((2.55,2.35,5.4,-1.5),(2.80,3.05,5.7,-2.3))):
        s=np.linspace(0,1,17);w=np.interp(s,[0,.2,.7,1],[.16,.34,.42,.06])
        c=onhat(b0+(b1-b0)*s,2.7+(r1-2.7)*s,.45+.35*sin(pi*s)+(h1-.45)*s*s)+ACROSS*(.18*sin(7*s+k))[:,None]
        d=unit(np.cross(unit(np.gradient(c,axis=0)),UP));v=np.linspace(-1,1,5)[None]
        p=c[:,None]+d[:,None]*(w[:,None]*v)[...,None]+UP*(.10*cos(2.6*v)+.0*w[:,None])[...,None]
        m=grid(p,reverse=True);m.vertices[:,3]=np.repeat(s,5);m.vertices[:,4]=np.tile(np.linspace(.10,.42,5),17);yield 'satin',m
    # Main spray over the wearer's right temple, a smaller one low on the left front.
    def place(b,r,h):return onhat(np.array(b),np.array(r),np.array(h))
    for b,r,h,size,turn in ((-1.30,3.10,.72,1.22,.2),(-.78,3.30,.62,.98,1.1),(-1.88,3.15,.70,1.02,.7),(.62,3.20,.52,.86,.5)):
        out=unit(place(b,r+1,h)-place(b,r,h));yield from blossom(place(b,r,h),UP*.80+out*.65,size,turn)
    for b,r,h,size,turn in ((-1.05,3.95,.60,.52,.4),(-1.62,2.55,1.35,.55,1.3),(-2.30,3.35,.62,.55,.9),(-.42,3.62,.45,.46,.1),(.98,3.40,.45,.50,.2),(.30,3.42,.42,.44,.8)):
        out=unit(place(b,r+1,h)-place(b,r,h));yield from blossom(place(b,r,h),UP*.7+out*.8,size,turn)
    for b,r,h,db,size in ((-1.30,3.9,.35,-.35,1.25),(-.60,3.7,.35,.55,1.10),(-1.95,3.8,.40,-.5,1.20),(-1.55,3.1,1.0,.2,1.10),(.80,3.8,.30,.5,.95),(.42,3.7,.30,-.5,.85),(-2.45,3.5,.45,-.5,1.0)):
        c=place(b,r,h);yield leaf(c,place(b+db*.35,r+1.2,h+.22)-c,UP,size)
    for b,r,h,s in ((-.98,3.55,1.05,.15),(-1.55,3.75,.85,.13),(-2.08,2.75,1.05,.13),(.50,2.85,.72,.13),(.85,2.95,.60,.11),(-.60,2.80,.85,.12)):
        yield 'crystal',orb(place(b,r,h),[s,s,s],7,5)

# ---------------------------------------------------------------- jewelry, fan
def earrings():
    for s in (-1,1):
        c=np.array([s*4.20,-1.78,-2.30])
        yield from jewel(c,.17,(.7,1,1))
        for k in range(5):
            b=TAU*k/5;yield 'silver',orb(c+[s*.05,.20*cos(b),.20*sin(b)],[.055,.095,.095],6,4)
        yield beads([c+[0,.26,0],c+[s*.05,.72,.02],c+[s*.03,1.12,0]],9,.055)
        for z,l in ((-.16,1.18),(0,1.42),(.16,1.10)):yield tear(c+[s*.03,l,z],.13)
def necklace():
    """Fine crystal choker with one low pendant that stays above the corset."""
    turn=np.linspace(0,1,73)
    yield beads(onbody(turn,.06+.10*cos(TAU*turn),.10),73,.062,closed=True)
    s=np.linspace(-1,1,45);y=.22+1.15*(1-abs(s)**2.2)**.95
    p=onbody(.14*s,y,.12);p[:,1]-=.12*bell(y-.85,.5);yield beads(p,45,.050)
    yield from jewel(p[22]+[0,.20,-.05],.15,(.8,1.2,.6))
    for i in (14,18,26,30):yield tear(p[i]+[0,.17,-.03],.085)

def fan():
    """Lace leaf between slim silver ribs. The outer guards are thin and rounded."""
    for i in range(16):
        u,t=np.meshgrid(np.linspace(0,1,6),np.linspace(0,1,6))
        a=-1+(i+u)/8;z=-.095*cos(u*TAU)
        m=grid(put([a,-(1.78+t*(3.30+.13*sin(pi*u))),z],2),reverse=True);m.vertices[:,3]=(a.ravel()+1)*.5
        yield 'fan',m
    for a in np.linspace(-1,1,17):
        yield 'silver',uv(grid([[[a-w,-h,-.108],[a+w,-h,-.108]] for h,w in ((.02,.018),(.50,.026),(.95,.034),(1.25,.018),(1.55,.028),(1.90,.010),(3.4,.0055),(4.95,.004))],reverse=True),None,(.485,.505))
    for a in (-1,1):
        yield 'silver',uv(grid([[[a-.026*w,-h,-.116],[a+.026*w,-h,-.116]] for h,w in ((.01,1.),(.7,1.4),(1.7,.95),(3.4,.70),(4.95,.60),(5.16,.2))],reverse=True),None,(.485,.505))
def handle():
    yield 'silver',lathe([[-.22,.04,.04],[0,.25,.22],[.32,.13,.11],[1.2,.10,.10],[1.40,.17,.15],[1.56,.02,.02]],12)
    yield 'crystal',orb([0,.02,-.19],[.17,.17,.12],10,6,True)
    yield 'satin',uv(tube([[0,1.5,0],[.06,1.9,.02],[0,2.45,.03]],[.05,.075,.03],6),None,(.15,.35))
    yield tear([0,2.62,.03],.17)

parts=dict(shoulders=shoulders,shoulder=shoulder,bare=bare,corset=corset,sleeve=sleeve,glove=glove,under=under,tiers=tiers,peplum=peplum,drapery=drapery,
           bustle=bustle,slippers=slippers,knot=knot,sweep=sweep,curls=curls,wisps=wisps,hat=hat,earrings=earrings,necklace=necklace,fan=fan,handle=handle)

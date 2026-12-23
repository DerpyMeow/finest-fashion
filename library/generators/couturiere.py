"""RC1. The Rose Couturiere: jeweled corset, folded taffeta sleeves, embroidered swags against organza tiers, and a tilted straw hat."""
import numpy as np
from numpy import sin,cos,exp,pi
from pathlib import Path
from .core import TAU,Mesh,grid,path,unit,tube,orb,seal
from .winter import lathe,boot
from .penelope import lock
from .accused import torso,put
from .empress import bell,ease,limb,shoulder,bare,ARM
from .empress import skin as shoulders
from .drape import shade,normals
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
def rose(v):
    """Satin color for a light level: deep fold, dusty blush, pale crest."""
    ramp=np.array([[.0,.500,.318,.388],[.22,.622,.420,.488],[.45,.768,.558,.620],[.66,.868,.678,.728],[.85,.938,.785,.822],[1,.980,.868,.888]])
    return np.stack([np.interp(v,ramp[:,0],ramp[:,k])*255 for k in (1,2,3)],-1)
def needlework(img,work,shade=1.,thread='#a3a2b1'):
    """Lay the stitched masks over cloth. Threads keep the light of the fold below them."""
    img=img*(1-.40*np.clip(np.roll(work.silver,(2,1),(0,1))+.5*np.roll(work.silver,(-1,-1),(0,1)),0,1))[...,None]
    s=shade[...,None] if isinstance(shade,np.ndarray) else shade
    for mask,c in ((.78*work.rose,'#f6e9ec'),(.94*work.silver,thread),(work.light,'#ffffff')):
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
        img=rose(np.clip(light+.02,.05,.95))*(1+weave)[...,None]
        t=Thread(res,12.6,7.2,77)
        for u,v,r,k in ((4.05,1.18,.44,0),(8.75,1.55,.36,1),(5.35,3.25,.30,2),(7.45,2.55,.33,.6),(3.15,3.75,.34,1.4),(9.55,3.95,.36,.2),(6.65,5.15,.30,.9),(1.55,1.95,.36,.5),(11.1,2.05,.34,1.2),(4.75,5.55,.27,.1),(8.35,5.75,.28,.8),(1.7,4.9,.30,.3),(10.95,5.2,.28,.7)):
            t.flower(u,v,r*1.12,k)
            t.scroll(u+.30,v+.12,.55+.7*k,1.55,.95,.046,4);t.scroll(u-.30,v-.05,3.4+.5*k,1.45,-.95,.043,4)
            t.scroll(u,v+.34,1.7,1.25,.8 if k>.5 else -.8,.038,3)
            for i in range(9):
                b=rng.uniform(0,TAU);d=r+.18+.7*rng.random();t.crystal(u+d*cos(b),v+d*sin(b),.022+.018*rng.random())
        # A jeweled border follows the neckline and thins out over the ribs. Fine metal lines lie on the bones.
        for i in range(84):t.crystal(i*12.6/84,.13,.052)
        for i in range(14):
            u=(i+.5)*12.6/14;v=.62+.16*(i%2);t.flower(u,v,.30 if i%2 else .38,.5*i)
            t.scroll(u+.16,v+.30,1.0+.3*(i%3),1.15,.9 if i%2 else -.9,.036,3)
            for k in range(7):t.crystal(u+rng.uniform(-.5,.5),.35+1.7*rng.random()**1.4,.026+.024*rng.random())
        for q in (-.44,-.31,-.185,-.07,.07,.185,.31,.44):
            h=np.linspace(.10,.985,13);t.stroke([[12.6*(.5+q*(1-.17*sin(pi*k))),7.2*k] for k in h],[.017,.017])
            for k in np.linspace(.12,.97,26):t.crystal(12.6*(.5+q*(1-.17*sin(pi*k))),7.2*k,.024)
        t.stroke([[0,7.02],[6.3,7.02],[12.6,7.02]],[.03,.03])
        return out(needlework(img,t,1.0,'#b3b1be'))
    if kind=='rc_cloth':
        # Satin by light level. y climbs from the deepest fold to the lit crest, x follows the weave.
        drift=.018*sin(3*X+4*Y)+.014*sin(11*X-3*Y+1)+.010*sin(29*X+2*Y)
        return out(rose(y)*(1+drift+weave)[...,None])
    if kind=='rc_vine':
        # Silver flowers and scrolls on nothing. y = 0 is the jeweled edge, and the pattern thins out above it.
        t=Thread(res,13.,6.5,97)
        for i in range(62):t.crystal((i+.5)*13/62,.17,.085 if i%2 else .066)
        t.stroke([[0,.36],[4,.34],[9,.37],[13,.36]],[.026,.026])
        for k in range(8):
            u=.85+k*13/8;j=k%3;f=-1 if k%2 else 1
            t.flower(u,1.18+.20*(j-1),[.60,.46,.54][j],.4*k)
            t.scroll(u+.46,1.20,-.45-.3*(j==1),1.75,f,.050);t.scroll(u-.30,1.45,3.6+.3*j,1.35,-f,.042,3)
            t.scroll(u-.05,1.72,1.25+.25*j,1.9-.15*j,-f*.9,.046,5)
            if j!=1:t.flower(u+.25,2.95+.3*j,.40,k);t.scroll(u+.35,3.2,1.0+.2*j,1.65,f*.9,.040,4)
            if j==0:t.flower(u-.2,4.55,.30,k);t.scroll(u-.1,4.75,1.6,1.05,-f,.034,3)
            for i in range(15):t.crystal(u+rng.uniform(-.8,.8),1.6+4.3*rng.random()**1.5,.036+.030*rng.random())
        for i in range(150):t.crystal(rng.uniform(0,13),.55+5.2*rng.random()**2,.034+.030*rng.random())
        cover=np.maximum.reduce([t.silver,.95*(t.rose>.5),t.light]);edge=np.clip(cover-np.minimum.reduce([np.roll(cover,q,(0,1)) for q in ((2,0),(-2,0),(0,2),(0,-2))]),0,1)
        img=rgb('#b6b4c0')*np.ones((res,res,1));img=img+(rgb('#e9ccd4')-img)*(t.rose*(1-t.silver))[...,None]
        img=img*(1-.38*edge)[...,None];img=img+(rgb('#f7f5fa')-img)*np.clip(t.light,0,1)[...,None]
        alpha=np.where(cover>.42,255,0)
        return out(img)
    if kind=='rc_tulle':
        # Gathered organza. Dark at the seam, thin in the middle, with a rolled silver hem.
        a=X*7+.25*sin(2*Y+X);fold=(.5+.5*cos(a))**1.2;thin=.5+.5*cos(X*19+2*sin(X*3)+.7*Y)
        light=np.clip(.10+.46*fold+.10*thin+.34*ease(y/.85)-.22*bell(y,.14),0,1)[...,None]
        img=rgb('#a86f82')+(rgb('#f0c0cc')-rgb('#a86f82'))*light
        edge=bell(y-.968,.016);line=bell(y-.925,.010)
        img=img*(1-.26*line)[...,None];img=img+(rgb('#e6e2ea')-img)*np.clip(1.1*edge,0,1)[...,None]
        alpha=255*np.clip(.93-.23*ease(y/.7)+.07*(1-fold)+.5*edge+.2*line,0,1)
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
def sleeve(side=1):
    """Fitted jeweled band below the bare shoulder, then one settled length of taffeta."""
    cx=5.95*side;n=33
    a=np.linspace(0,TAU,n)[None];t=np.linspace(0,1,9)[:,None]
    inner=np.maximum(0,-sin(a))
    top=1.72+.62*inner+.10*cos(a)**2;y=top+(3.62-top)*t
    r=np.stack([np.interp(y,ARM[:,0],ARM[:,i])+.12+.05*sin(pi*t) for i in (1,2)])
    p=np.stack([cx+side*r[0]*around(sin(a)),y,-r[1]*around(cos(a))],-1)
    yield 'corset',uv(grid(p,True,reverse=side<0),(.20,.72),(.02,.45))
    yield beads(p[0]+[0,.03,0],n,.074,closed=True)
    q=SATIN()['left' if side>0 else 'right']
    q=q*[side,1,1]+[cx,0,0]
    yield cloth(q,True,side<0,base=.60)
    yield from stitched(q,(1,15),(4,38),.055,(.95,.10),side<0,True)
    b=np.vstack([q[-1],q[-1][:1]]);yield beads(b+[0,.10,0],len(b),.055,4,closed=True)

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
_X=np.array([3.30,3.42,3.85,4.55,5.75,7.55,9.35,11.00,12.40,13.25,13.70])
_F=np.array([2.28,2.38,2.75,3.40,4.30,5.55,6.90,8.20,9.30,9.95,10.30])
_B=np.array([2.28,2.44,3.05,4.00,5.15,6.55,7.95,9.30,10.50,11.25,11.65])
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

_SATIN={}
def SATIN():
    """Settled cloth from rosecloth.py, in model pixels."""
    if not _SATIN:
        with np.load(Path(__file__).resolve().parents[1]/'outfits/rc1/satin.npz') as f:_SATIN.update({k:f[k].astype(float) for k in f.files})
    return _SATIN
def grow(p,grand):
    """Carry settled cloth from the practical shape to the grand one. Everything at one place moves together, so no layer shifts against another."""
    if not grand:return p
    a=np.arctan2(p[...,0],-p[...,2])/TAU%1;turn=np.empty_like(a);t=np.linspace(0,1,721)
    for h in np.unique(np.round(p[...,1],1)):
        k=np.round(p[...,1],1)==h;e=envelope(t,h);b=np.arctan2(e[:,0],-e[:,2])/TAU%1;b[0]=0;b[-1]=1;turn[k]=np.interp(a[k],b,t)
    return p+envelope(turn,p[...,1],1)-envelope(turn,p[...,1],0)
def cloth(p,closed=False,reverse=False,base=.56,hidden=None):
    """Satin sheet. The texture height is the light level, so depth of fold and color always agree."""
    v=shade(-p if reverse else p,closed,base) if not reverse else shade(p[:,::-1],closed,base)[:,::-1]
    if closed:p=np.concatenate([p,p[:,:1]],1);v=np.concatenate([v,v[:,:1]],1)
    m=grid(p,closed,reverse);m.vertices[:,4]=v.ravel()
    if hidden is not None:
        c=hidden[:-1,:-1]&hidden[1:,:-1]&hidden[:-1,1:]&hidden[1:,1:];m=prune(m,m.faces[~c.ravel()])
    return 'cloth',m
def prune(m,faces):
    used,index=np.unique(faces,return_inverse=True);return Mesh(m.vertices[used],index.reshape(-1,4))
def stitched(p,rows,cols,gap,v,reverse=False,closed=False,width=13.):
    """Needlework laid over a settled sheet. v: texture height at the first and last row, 0 is the dense edge."""
    n=normals(p,closed)*(-1 if reverse else 1)
    q=(p+n*gap)[rows[0]:rows[1],cols[0]:cols[1]];a=np.r_[0,np.linalg.norm(np.diff(q,axis=1),axis=2).mean(0).cumsum()]
    start=0
    while start<len(a)-1:
        stop=max(start+1,int(np.searchsorted(a,a[start]+width,'right'))-1);stop=min(stop,len(a)-1)
        m=grid(q[:,start:stop+1],reverse=reverse);k=stop-start+1
        m.vertices[:,3]=np.tile(np.clip((a[start:stop+1]-a[start])/width,0,1),len(q));m.vertices[:,4]=np.repeat(np.linspace(*v,len(q)),k);yield 'vine',m
        start=stop
def hem(q,count,size=.12,r=.066,step=1):
    """Stones along an edge, with small drops below it."""
    q=q[::step];yield beads(q,2*len(q),r,4)
    for i,t in enumerate(np.linspace(.05,.95,count)*(len(q)-1)):
        k=int(t);c=q[k]+(q[min(k+1,len(q)-1)]-q[k])*(t-k);z=size*(1 if i%2 else .74);yield tear(c+[0,z*1.2+.05*(i%3),0],z)

def under(grand=0):
    """Opaque lining below every layer. Only its shade is ever seen, through the organza."""
    for k in range(4):
        turn=np.linspace(k/4,(k+1)/4,17)[None];y=np.r_[np.linspace(8.95,23.2,10),23.7][:,None]
        m=grid(surface(turn,y,-.16-.6*(y>23.5),grand));m.vertices[:,4]=.40+.10*cos(23*TAU*np.broadcast_to(turn,(11,17)).ravel());yield 'cloth',m

TIERS=8
def tiers(grand=0):
    """Organza cascade on the wearer's left, from the central fall round to the back. Each row is a gathered ruffle, not a shelf."""
    top=np.array([10.55,12.10,13.75,15.42,17.10,18.75,20.32,21.75])
    for i,y0 in enumerate(top):
        g=i/(TIERS-1);start=.024+.004*sin(1.3*i);end=np.interp(y0,[10.5,15,18,20.3,21.6],[.352,.385,.430,.468,.484])
        waves=round((16+10*g)*(end-start)/.456,1);n=5;cols=int(waves/n*5.4)+2;drop=2.42+.10*g+.10*sin(2.7*i)
        def phase(q):return TAU*waves*q+1.3*sin(TAU*(1.7*q+.31*i))+.8*sin(TAU*(4.1*q+.17*i))+2.1*i
        for k in range(n):
            q=np.linspace(k/n,(k+1)/n,cols);turn=start+(end-start)*q;t=np.array([0,.30,.70,1])[:,None]
            side=ease(np.minimum(q/.05,(1-q)/.07));ph=phase(q)
            amp=.80+.30*sin(TAU*(3.3*q+.27*i))+.18*sin(TAU*(7.9*q+.6*i));wave=cos(ph)+.18*cos(2*ph+1)
            slow=sin(TAU*(1.9*q+.23*i))+.6*sin(TAU*(4.7*q-.19*i))
            y=y0+.20*slow+(drop+.12*slow)*t-.10*t**3*wave*amp
            y=y0+(y-y0)*np.minimum(1,(23.6-y0)/np.maximum(.1,(y-y0).max(0)))
            off=.08+side*((.92+.42*g)*t**.7+(.22+.22*g)*t**.8*wave*amp+.14*t*slow)*(1-.75*(i==0)*np.exp(-((turn*360-24)/26)**2)-.25*(i==1)*np.exp(-((turn*360-24)/20)**2))
            m=grid(surface(turn[None]+.0030*side*t*sin(ph),y,off,grand))
            # The painted gathers follow the modeled ones.
            m.vertices[:,3]=np.tile(np.clip((ph-ph[0])/TAU/7+.0,0,1),4);yield ('organza',m)

def peplum(grand=0):
    """Pouf at the waist, caught under at uneven heights. It droops over the first tiers."""
    p=grow(SATIN()['pouf'],grand);yield cloth(p,True,base=.60)
    yield from stitched(np.concatenate([p,p[:,:1]],1),(0,8),(0,p.shape[1]+1),.05,(.98,.10))
    b=np.linspace(0,1,81);yield beads(onbody(b,9.13+.10*cos(TAU*b),.37),81,.075,closed=True)

def buried(names):
    """Parts of the first sheet that lie well below the others. They are left out."""
    q=[SATIN()[n] for n in names];p=q[0];out=np.zeros(p.shape[:2],bool);r=np.hypot(p[...,0],p[...,2]);a=np.arctan2(p[...,0],-p[...,2])
    for o in q[1:]:
        R=np.hypot(o[...,0],o[...,2]).ravel();d=np.arctan2(sin(a[...,None]-np.arctan2(o[...,0],-o[...,2]).ravel()),cos(a[...,None]-np.arctan2(o[...,0],-o[...,2]).ravel()))*r[...,None]
        h=p[...,1][...,None]-o[...,1].ravel();near=R-r[...,None]>.7
        full=np.ones_like(out)
        for dx,dy in ((.8,0),(-.8,0),(0,.8),(0,-.8)):full&=((abs(d-dx)<.42)&(abs(h-dy)<.42)&near).any(-1)
        out|=full
    return out
ORDER=['skirt','rear','plain','back','lower','upper','side','front']
def panel(name,grand,first=0,**k):
    i=ORDER.index(name);return cloth(grow(SATIN()[name],grand)[first:],hidden=buried(ORDER[i:]+['pouf'])[first:],**k)
def folded(name,grand,part,count,v=(.98,.04)):
    """A folded loop: satin, needlework that thickens towards the lowest fold, and stones on the fold itself.

    part: how much of the hanging face is embroidered, from the fold up."""
    raw=SATIN()[name];y=raw[...,1].mean(1);f=int(y.argmax());top=int(y[:f].argmin());p=grow(raw,grand)
    yield cloth(p,hidden=buried(ORDER[ORDER.index(name):]+['pouf']))
    if part:
        yield from stitched(p,(f-int((f-top)*part),f+2),(0,p.shape[1]),.05,v);yield from hem(p[f]+normals(p,False)[f]*.05,count)
def fall(grand=0):
    """Long gathered length from the waist to the floor, between the satin half and the organza half."""
    s=np.linspace(0,1,49)[None];t=np.array([0,.10,.28,.50,.74,.93,1])[:,None];y=10.4+13.25*t
    ph=TAU*(9*s+.35*sin(TAU*1.6*s+1)+.10*sin(TAU*(2.3*s+.6*t)));edge=np.minimum(1,np.minimum(s,1-s)/.07)
    turn=(-13+26*s+3.5*t*(s-.2)+.35*sin(ph))/360
    off=.06+ease(t/.16)*(.24+edge*(.42+.38*t+(.16+.30*t)*cos(ph)*(1+.35*sin(TAU*2.1*s+2))))
    m=grid(surface(turn,y,off,grand));m.vertices[:,4]=np.clip(.50+.30*cos(ph)*(.7+.3*t)+.06*sin(TAU*3*s)-.14*bell(t,.10),.08,.96).ravel();yield 'cloth',m
def drapery(grand=0):
    """The wearer's right: billowing skirt, a plain sheet, and embroidered folded loops over it."""
    yield panel('skirt',grand,base=.52);yield from fall(grand);yield panel('plain',grand,11)
    p=grow(SATIN()['plain'],grand);yield from hem(p[-1,2:50],1)
    yield from folded('side',grand,.55,8);yield from folded('front',grand,.58,12)
def bustle(grand=0):
    yield from folded('back',grand,.50,9);yield from folded('lower',grand,.55,9);yield from folded('upper',grand,.50,8);yield cloth(grow(SATIN()['rear'],grand))
    p=grow(SATIN()['rear'],grand);yield from stitched(p,(15,24),(4,56),.05,(.98,.04));yield from hem(p[-1,3:57],13)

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

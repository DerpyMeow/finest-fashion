"""City Check (Isolde): a cropped double-breasted jacket in black and sand wool, a pleated olive skirt and soft suede boots.

Everything is cut for the first figure. The skirt is short, so it lies close to the hips and the legs carry it."""
import numpy as np
from numpy import sin,cos,pi
from .modern import *
from .tailor import recolor,lean,tresses,waved,capped,button_,shared
from .atelier import onhead
from . import coiffure
from .penelope import lock
from .finish import onbody

# ---------------------------------------------------------------- textiles
def textile(kind,color='#292925',res=504,deep='#14140f',sand='#a59a77',beige='#c0ad87',threads=44,seed=0):
    """ct_check: one repeat of a woven overcheck. Warp and weft cross in twill, so black on black is solid and black on sand makes diagonals.
    ct_suede: brushed leather. y is the light of the fold."""
    y,x=np.mgrid[:res,:res]/res;rng=np.random.default_rng(700+seed);grain=rng.normal(0,1,(res,res));soft=sum(np.roll(grain,q,(0,1)) for q in((0,0),(1,0),(0,1),(1,1),(2,1),(1,2)))/2.45
    c,d,s,b=[rgb(q) for q in(color,deep,sand,beige)]
    if kind=='ct_check':
        N=threads;u,v=x*N,y*N;i,j=np.floor(u).astype(int),np.floor(v).astype(int);fu,fv=u-i,v-j;over=((i+j)%4)<2
        def stripe(k):
            # A broad dark ground, a mixed border and the pale stripe with one dark line in it.
            f=k/N;t=np.full(k.shape+(3,),c)
            for a,e,q in((.50,.56,s*.75+c*.25),(.62,.90,s),(.75,.775,c),(.66,.70,b),(.82,.86,b),(.95,.975,s*.7+c*.3)):t[(f>=a)&(f<e)]=q
            return t
        tone=np.where(over[...,None],stripe(i),stripe(j));across=np.where(over,fu,fv);along=np.where(over,fv,fu)
        slub=rng.uniform(.90,1.08,(N,N))[j,i];bump=np.clip(1-(abs(across-.5)*2)**2.6,0,1)**.5;twist=.5+.5*sin(TAU*(across+2*along))
        img=tone*(.66+.36*bump+.10*twist*bump)[...,None]*slub[...,None]*(1+.07*soft)[...,None]+d*(.30*(1-bump))[...,None]
    elif kind=='ct_suede':
        k=[0,.2,.45,.7,.9,1.];q=np.array([d*.8,d,d+(c-d)*.6,c,c+(s-c)*.55,s]);img=np.stack([np.interp(y,k,q[:,n]) for n in range(3)],-1);nap=.5+.5*sin(TAU*(3*x+2*sin(TAU*y)));img=img*(1+.045*soft+.03*(nap-.5))[...,None]
    else:raise ValueError('Unknown cloth '+kind)
    return np.dstack((img,np.full(x.shape,255.))).clip(0,255).astype('uint8')

# ---------------------------------------------------------------- jacket
R=2.05                                                      # pixels for one repeat of the check
P=Profile([(2.6,4.62,2.62),(3.9,4.44,2.86),(5.2,4.20,2.84),(6.6,3.98,2.70),(7.9,3.86,2.66),(8.8,3.86,2.72),(9.6,3.80,2.74),(10.4,3.84,2.80)],.26)
ROUND=2*(4.4+2.9)*1.72
def neck(t):return np.full_like(np.asarray(t,float),.58)
def jacket():
    """The shell with its lining. The front closes over to her right, and the check runs on across it."""
    n=133;t=np.linspace(-.5,.5,n);k=np.linspace(0,1,27)[:,None];y=.58+(9.55-.58)*k**.95;o=.10*bell(y-8.6,.8)-.10*ease((y-9.0)/.5);p=P.at(t[None]+0*y,y+0*t[None],o+0*t[None])
    yield from cloth(p,'check',R,closed=True);q=p-outwards(p,True)*.16;yield lit(q[::2,::2],'lining',.48,n=-outwards(q,True)[::2,::2])
    # The same counting of repeats as on the shell, so the overlap continues its pattern.
    L=np.r_[0,np.linalg.norm(np.diff(p,axis=1),axis=2).mean(0).cumsum()];K=max(1,round(L[-1]/R));at_=lambda a:np.interp(a,t,L/L[-1]*K)
    lo,hi=-.112,.074;s=np.linspace(lo,hi,33);h=np.linspace(.64,10.15,31)[:,None];edge=np.minimum(1,np.minimum(s-lo,hi-s)/.006)[None];off=.06+.10*edge;off=off+.10*bell(h-8.6,.8)*0;f=P.at(s[None]+0*h,h+0*s[None],off+0*h)
    D=np.linalg.norm(np.diff(f,axis=1),axis=2).mean(0).sum()/(at_(hi)-at_(lo));yield from cloth(f,'check',(D,R),start=(at_(lo),.03),back='lining',gap=.07)
    rim=np.concatenate([f[::-1,0],f[0,1:-1],f[:,-1]]);yield cord_(rim+unit(rim*[1,0,1])*.0,'edge',.040,5);yield cord_(f[-1],'edge',.040,5)
    yield cord_(P.at(np.linspace(.080,.888,81),np.full(81,3.35),.02),'edge',.024,4)
    for s_ in(-1,1):yield cord_(P.at(s_*np.interp(np.linspace(0,1,25),[0,1],[.118,.150]),np.linspace(3.35,9.3,25),.02),'edge',.022,4)
def collar():
    """A stand collar in two halves of cloth. It ends below the jaw."""
    a=np.linspace(-.5,.5,81);k=np.linspace(0,1,6)[:,None];w=np.interp(k,[0,.35,1],[3.36,3.02,3.18]);d=np.interp(k,[0,.35,1],[2.52,2.36,2.54]);y=1.06-1.00*k+.05*cos(TAU*a)[None]*k;b=spread(a)[None]
    def ring(o):return np.stack([(w+o)*np.sign(sin(b))*abs(sin(b))**.76,y,-(d+o)*np.sign(cos(b))*abs(cos(b))**.76],-1)
    p=ring(.09);yield from cloth(p,'check',(R,R*.9),start=(0,.35),closed=True);q=ring(-.09)[:, ::2];yield lit(q,'lining',.42,n=-outwards(q,True));yield cord_(np.stack([ring(.0)[-1]]).reshape(-1,3)-[0,.02,0],'edge',.095,6,closed=True)
    # The overlap of the collar and its hook.
    c=ring(.12)[:,33];yield cord_(c,'edge',.035,4)
def ribs(p,out,mat,count,depth=.055,closed=True):
    """Knitted ribs that stand out for real. p: rows by columns, with eight columns for a rib."""
    s=np.arange(p.shape[1])/4;f=.5+.5*cos(TAU*s);q=p+out*(depth*f)[None,:,None];return mat,piece(q,normals(q,closed) if (normals(q,closed)*out).sum()>0 else -normals(q,closed),np.linspace(0,1,p.shape[1])[None],np.broadcast_to(.26+.46*f,p.shape[:2]))
def waistrib():
    """A ribbed band draws the wool in at the waist. The front flap hangs over it."""
    c=4*66+1;t=np.linspace(-.5,.5,c)[None];y=np.linspace(9.12,10.42,6)[:,None];o=np.array([.02,.0,-.06,-.09,-.08,-.03])[:,None];p=P.at(t+0*y,y+0*t,o+0*t);n=outwards(p,True);yield ribs(p,n,'rib',66)
    q=P.at(t[:,::4]+0*y,y+0*t[:,::4],o-.10);yield lit(q,'lining',.40,n=-outwards(q,True));yield cord_(p[-1]-n[-1]*.03,'rib',.055,5,(.3,.6),closed=True)
def buttons():
    """Six large dark buttons with a raised rim, four holes and a thread shank."""
    for d in(-26,18):
        for y in(3.05,5.55,8.05):
            c,e,h,o=P.place(d,y,.20);yield 'horn',uv(orbat_(c,(e,h,o),(.45,.45,.13)),None,(.30,.62));a=np.linspace(0,TAU,17)
            yield 'horn',uv(tube(c+o*.10+cos(a)[:,None]*e*.40+sin(a)[:,None]*h*.40,.065,5,closed=True),None,(.45,.98))
            for i,j in((-1,-1),(1,-1),(-1,1),(1,1)):yield 'horn',uv(orbat_(c+o*.125+e*.085*i+h*.085*j,(e,h,o),(.040,.040,.02)),None,(.02,.10))
def orbat_(c,ax,size):
    from .tailor import orbat
    return orbat(c,ax,size,12,5)
def sleeve(side=1):
    y=np.r_[1.2,1.55,1.9,np.linspace(2.4,9.95,21)];off=lambda h:.36+.13*bell(h-8.8,.9)-.20*ease((h-9.35)/.6)
    yield from sleeve_(side,y,off,'check',R,None,crease=.055,n=41,cap=.37)
    a=np.linspace(0,TAU,41)[None]-pi/2;h=np.linspace(9.2,9.95,4)[:,None];q=armat(side,a,h,.12);yield lit(q,'lining',.35,n=-outwards(q,True,(5.95*side,0)))
def cuff(side=1):
    c=4*26+1;a=np.linspace(0,TAU,c)[None]-pi/2;y=np.linspace(9.62,11.0,6)[:,None];o=np.array([.13,.12,.10,.10,.13,.17])[:,None];p=armat(side,a,y,o+0*a);ax=(5.95*side,0);n=outwards(p,True,ax);yield ribs(p,n,'rib',26,.05)
    q=armat(side,a[:,::4],y[2:],.04);yield lit(q,'lining',.34,n=-outwards(q,True,ax));yield cord_(p[-1]-n[-1]*.03,'rib',.05,5,(.3,.6),closed=True)

# ---------------------------------------------------------------- what is under it
def topneck(t):
    t=abs(((np.asarray(t,float)+.5)%1)-.5);return np.interp(t,[0,.08,.16,.24,.5],[1.55,1.35,.92,.80,.72])
def top_():
    """A close charcoal top with a round neck and fine ribs. Its hem lies inside the skirt."""
    t=np.linspace(-.5,.5,97);k=np.linspace(0,1,23)[:,None];a=topneck(t)[None];y=a+(9.9-a)*k;p=onbody(t[None]+0*y,y,.13+.20*np.clip((y-9.0)/.9,0,1));yield 'jersey',piece(p,outwards(p,True),np.linspace(.01,.99,97)[None],(.55+.10*cos(TAU*2*t)[None]-.06*k))
    q=onbody(t[None]+0*y[:4],a+np.linspace(0,.6,4)[:,None],.05);yield lit(q,'jersey',.38,n=-outwards(q,True));yield cord_(p[0]+unit(p[0]*[1,0,1])*.02,'jersey',.055,6,(.45,.72),closed=True)
def tee(side=1):
    """Long close sleeves for the top, for when the jacket is off."""
    y=np.r_[1.2,1.55,1.9,np.linspace(2.4,9.9,17)];yield from sleeve_(side,y,.13,'jersey',None,'jersey',.55,.02,n=29,cap=.15)

# ---------------------------------------------------------------- skirt
S=Sheath([(8.9,3.44,2.36,2.40),(9.6,3.62,2.44,2.56),(10.6,3.98,2.52,2.86),(11.6,4.22,2.62,3.02),(12.6,4.36,2.80,3.10),(13.6,4.78,3.24,3.46),(14.6,5.26,3.74,3.92),(15.8,5.78,4.26,4.42)],.90)
HEM=15.75;GROUPS=32
def seam(t):return 12.45+.22*sin(TAU*np.asarray(t,float)+.6)
def band():
    """The smooth yoke with its waistband, two darts, a side zip and a fine seam."""
    t=np.linspace(-.5,.5,97)[None];k=np.linspace(0,1,9)[:,None];y=9.45+(seam(t)-9.45)*k;p=S.at(t+0*y,y,.09);yield lit(p,'olive',.60+.10*cos(TAU*2*t)-.10*k,True);q=S.at(t[:,::2]+0*k,y[:,::2],-.02);yield lit(q,'lining',.40,n=-outwards(q,True))
    b=np.linspace(0,1,5)[:,None];p=S.at(t+0*b,9.25+.62*b,.15+.05*sin(pi*b));yield lit(p,'olive',.52+.20*sin(pi*b),True);yield cord_(p[0]-[0,.0,0],'olive',.045,5,(.30,.6),closed=True)
    for d in(-34,34,-146,146):h=np.linspace(9.9,11.7,9);yield cord_(S.at(np.full(9,d/360),h,.095),'olive',.018,4,(.10,.30))
    h=np.linspace(9.5,12.2,13);yield cord_(S.at(np.full(13,.25),h,.10),'olive',.026,4,(.08,.28))
def pleats():
    """Pressed knife pleats. Every one lies over the next, with a sharp fold in front and a shaded one behind."""
    k=np.linspace(0,1,9)[:,None];P0,F0=[],[];D=lambda k:.05+.46*k**.8
    for i in range(GROUPS):
        a=-.5+i/GROUPS;w=1/GROUPS;y=lambda t:seam(t)-.06+(HEM-.10*sin(3*TAU*a)-seam(t)+.06)*k
        f=np.array([0,.35,.70,1.0]);t=a+w*f;q=S.at(t[None]+0*k,y(t[None]),D(k)*f[None]**1.2);yield 'olive',piece(q,_flat(q),np.linspace(.02,.98,4)[None]*.25+.25*(i%4)*.98,np.clip(.44+.42*f[None]+.06*k,0,.97))
        g=np.array([1.0,.88,.80]);t=a+w*g;q=S.at(t[None]+0*k,y(t[None]),D(k)*np.array([1.,.45,-.05])[None]);yield 'olive',piece(q,-_flat(q),np.linspace(.02,.20,3)[None],np.array([[.62,.25,.08]])+0*k)
        # The pressed edge catches the light.
        yield cord_(S.at(np.full(9,a+w),y(np.full((1,1),a+w))[:,0]*1.,D(k)[:,0]-.012)[:8]+[0,0,0],'olive',.016,3,(.72,.95))
    t=np.linspace(-.5,.5,97)[None];q=S.at(t+0*k,seam(t)-.1+(HEM-.15-seam(t))*k,-.14+0*k);yield lit(q,'lining',.42+.06*cos(TAU*24*t),n=-outwards(q,True));q=S.at(t+0*k,seam(t)-.1+(HEM-.15-seam(t))*k,-.10+0*k);yield lit(q,'olive',.14,True)
    p=S.at(np.linspace(-.5,.5,97),seam(np.linspace(-.5,.5,97)),.10);yield cord_(p,'olive',.032,4,(.30,.62),closed=True)
def _flat(q):n=normals(q,False);return n*np.sign((n*(q*[1,0,1])).sum())
def skirt():yield from band();yield from pleats()

# ---------------------------------------------------------------- boots
LEG=smooth([(16.9,.03,1.60,1.66),(17.8,.04,1.50,1.56),(19.0,.08,1.42,1.48),(20.2,.13,1.34,1.40),(21.3,.10,1.22,1.32),(22.1,-.02,1.08,1.28),(22.7,-.28,1.02,1.52),(23.1,-.52,1.05,1.86),(23.45,-.64,1.08,1.98),(23.74,-.66,1.08,1.95)],90)
def boot(a,y,off=0):
    a,y,off=np.broadcast_arrays(np.asarray(a,float),np.asarray(y,float),np.asarray(off,float));z,w,d=[np.interp(y,LEG[:,0],LEG[:,i]) for i in(1,2,3)];e=.86;return np.stack([(w+off)*np.sign(sin(a))*abs(sin(a))**e,y,z-(np.where(cos(a)>0,d,d*.92)+off)*np.sign(cos(a))*abs(cos(a))**e],-1)
def crease(a,y):
    """Soft leather that has slid down: folds of unequal height that run into each other and never close to rings."""
    ph=5.0*y+1.15*sin(a+.5)+.7*sin(2*a+1.9)+.9*sin(.8*y+a);r=1-abs(sin(ph/1.02));k=ease((y-17.2)/.9)*(1-ease((y-21.7)/.8));m=.55+.45*sin(1.7*y+2*a+.6);return k*(.24*r**1.4*m-.05)+.05*sin(3*a+2.1*y)*(1-ease((y-22)/.6)),k*r*m
def boots():
    """Slouched suede boots with a low heel. The folds gather above the ankle, the foot stays smooth."""
    a=np.linspace(0,TAU,45)[None];y=np.r_[np.linspace(16.95,22.2,40),np.linspace(22.4,23.74,9)][:,None];top=.20*cos(a-.4)*(1-ease((y-16.95)/1.3));o,l=crease(a+0*y,y+0*a);p=boot(a+0*y,y+top,.02+o);v=.66+.30*l-.12*(1-ease((y-17)/1.2))+.10*cos(a)*ease((y-22)/.8);yield 'suede',piece(p,outwards(p,True,(0,-.2)),np.linspace(.01,.99,45)[None],np.clip(v,.05,.95))
    q=boot(a+0*y[:9],y[:9]+top[:9],-.10);yield lit(q,'suede',.18,n=-outwards(q,True));yield cord_(boot(a[0],16.95+.20*cos(a[0]-.4),-.02),'suede',.10,6,(.40,.72),closed=True)
    # Sole and heel.
    s=np.array([[23.62,.03],[23.70,.08],[23.93,.07],[23.96,.02]]);e=np.stack([boot(a[0],np.full(45,min(h,23.74)),d)*[1,0,1]+[0,h,0] for h,d in s]);yield lit(e,'sole',np.array([[.7],[.55],[.4],[.3]]),True,(0,-.7));m=np.array([0,23.96,-.7]);u=m+(e[-1]-m)*np.array([1,.5,.02])[:,None,None];yield 'sole',piece(u,np.broadcast_to([0,1.,0],u.shape).copy(),np.linspace(0,1,45)[None],np.full((3,1),.35))
    # Two straps, each with a small dull buckle on the outside.
    for h,tilt in((22.0,.14),(17.45,-.06)):
        k=np.linspace(-1,1,5)[:,None];g=boot(a+0*k,h+.17*k+tilt*cos(a),.12+.05*(1-k*k));yield lit(g,'strap',.50+.25*(1-k*k),True);c=boot(np.array(pi/2),np.array(h),.20);b=np.linspace(0,TAU,13);yield 'buckle',uv(tube(c+np.stack([0*b,.24*np.sign(sin(b))*abs(sin(b))**.6,.20*np.sign(cos(b))*abs(cos(b))**.6],1),.035,5,closed=True),None,(.5,.95));yield 'buckle',uv(tube(c+np.array([[.02,0,-.2],[.03,0,.16]]),.022,4),None,(.6,.95))

# ---------------------------------------------------------------- hair
def crown():
    """Combed back loosely from the brow, with broad locks over the top that close down over the roots of the lengths."""
    yield from recolor(coiffure.low(),dict(flax='wine',honey='berry'));yield from lean(coiffure.top(('wine','berry'),-5.2,.20))
    # Fullness behind the ears, where the lengths leave the head.
    for s in(-1,1):
        for y0,w,m,l in((-7.2,.95,'berry',.34),(-5.9,.98,'wine',.40),(-4.5,.86,'berry',.38)):
            t=np.linspace(0,1,9);q=onhead(np.stack([s*(4.2+0*t),y0+2.0*t**1.4,-1.6+5.0*t],1),(l*np.minimum(1,.3+2*t))[:,None]);yield m,lock(q,np.array([.15,.62,.92,1.05,1.08,1.05,1.,.8,.4])*w,22,(0,1,0),.34,.1*s,7)
def spiral(q,w,mat,turns,r0,r1,phase=0,n=54,sides=7,start=.35,face=None):
    """A loose curl: the lock winds round its own path, wider towards the end, and closes to a tapered tip."""
    c=path(np.asarray(q,float),n);t=np.linspace(0,1,n);k=ease((t-start)/(1-start)*1.6);tan=unit(np.gradient(c,axis=0));e=unit(np.cross(tan,[0,0,1.]));o=np.cross(e,tan);b=TAU*turns*np.clip(t-start*.7,0,1)+phase;r=(r0+(r1-r0)*t)*k*(1-.55*ease((t-.86)/.14));c=c+e*(r*cos(b)-r*cos(phase)*0)[:,None]+o*(r*sin(b)*.85)[:,None]
    W=np.interp(t,[0,.06,.25,.6,.85,.96,1],[.55,.95,1.12,1.04,.86,.42,.02])*w;yield mat,lock(c,W,n,(1,0,.3) if face is None else unit(np.array([face[1],0,-face[0]],float)),.46,.5*sin(phase),sides)
def framing():
    """Curls in front of the ears. Her right side falls lower and fuller than her left."""
    for s,rows in((-1,((3.95,-3.0,4.9,.74,.4,'berry'),(4.45,-2.1,6.3,.86,2.1,'wine'),(4.2,-3.4,2.7,.50,3.7,'berry'))),(1,((4.00,-2.9,3.4,.70,1.0,'berry'),(4.45,-2.0,5.0,.82,2.9,'wine'),(4.15,-3.35,1.2,.42,4.4,'berry')))):
        for x,z,y1,w,ph,m in rows:
            y=np.linspace(-6.6,y1,9);t=np.linspace(0,1,9);g=ease((y+.8)/2.4);q=np.stack([s*(x+.18*t-.55*g),y,z-.25*t-.85*g],1);u=ease((y+5.6)/1.6)[:,None];q=onhead(q-[0,.6,0]*(1-u),-.45+.75*ease((y+6.6)/1.9)[:,None])*(1-u)+q*u;yield from spiral(q,w,m,2.6,.10,.62,ph*s,60,7,.40,(s*1.,-.75))
def lengths():
    """Large loose curls in three layers over the back and both shoulders, uneven at the ends."""
    yield from tresses([(x,z,y,1.24,0) for x,z,y in((-4.2,2.2,4.4),(-3.0,3.8,6.2),(-1.5,4.35,7.2),(0,4.5,7.6),(1.5,4.35,7.0),(3.0,3.8,5.8),(4.2,2.2,3.8))],('wine','berry'),.40,5.2,.7)
    for i,(x,z,y1,w,ph) in enumerate(((-4.75,1.1,6.4,1.16,.3),(-3.85,3.1,8.0,1.06,1.9),(-2.45,4.2,9.0,1.12,3.3),(-.9,4.65,8.2,1.10,.9),(.75,4.65,9.3,1.14,4.4),(2.3,4.25,8.2,1.10,2.5),(3.75,3.15,7.2,1.04,5.6),(4.75,1.1,5.4,1.14,3.0),(-4.70,-.55,5.2,1.16,1.1),(4.70,-.55,4.2,1.14,4.9))):
        y=np.linspace(-6.9,y1,11);t=np.linspace(0,1,11);k=ease((y+4.4)/3.);q=np.stack([x*(.86+.24*k),y,z*(1+.04*k)+.35*k+.55*ease((y-1.2)/6)*(z>1)],1);h=onhead(q,-.35+.80*ease((y+6.9)/2.2)[:,None]);k=k[:,None];q=h*(1-k)+q*k;yield from spiral(q,w,('berry','wine','berry')[i%3],3.0,.12,.86,ph,64,8,.36,(x,z*1.05))
    for i,(x,z,y1,w,ph) in enumerate(((-3.2,4.1,6.4,.62,4.),(-1.6,4.9,7.4,.70,1.2),(1.5,4.9,6.9,.66,2.9),(3.1,4.2,5.8,.58,.4))):
        y=np.linspace(-6.4,y1,11);k=ease((y+4.2)/3.);q=np.stack([x*(.9+.14*k),y,z+.55*k+.45*ease((y-1)/6)],1);h=onhead(q,-.25+.92*ease((y+6.4)/2.2)[:,None]);k=k[:,None];q=h*(1-k)+q*k;yield from spiral(q,w,('wine','berry')[i%2],3.3,.10,.74,ph,60,7,.38,(x,z))
def rings():
    """Small plain hoops."""
    for s in(-1,1):a=np.linspace(0,TAU,21);yield 'buckle',uv(tube(np.stack([0*a+s*4.42,-1.25+.42*cos(a),-1.9+.42*sin(a)],1),.055,6,closed=True),None,(.35,.98))
parts=dict(jacket=jacket,collar=collar,waistrib=waistrib,buttons=buttons,sleeve=sleeve,cuff=cuff,skin=bare_skin,top=top_,tee=tee,skirt=skirt,boots=boots,crown=crown,framing=framing,lengths=lengths,rings=rings)

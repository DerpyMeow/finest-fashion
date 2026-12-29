"""Ten fans of 3.0. Space, folding and guards are those of fans.py: angle, distance from the pivot, depth."""
import numpy as np
from numpy import sin,cos,pi
from .modern import TAU,unit,tube,uv,orb,normals,drop,piece,cord_
from .atelier import ease,bell,ramp,grainy,cutout
from .couturiere import Thread
from .materials import rgb
from .fans import FULL,FRONT,sheet,leaf,blade,line,ring_,bead,edge,guards,folding,turned,rivet,tassel,looped,disc,outline,brush,bent,c,gem,GOLD,SILVER,PEARL
def petal(a,x,r,turn,l,w,mat,z=-.09,u=(.03,.47),n=5,lift=.0,v0=.08):
    """A small leaf or petal on a blade. x, r: where it grows, turn: 0 points outwards."""
    t=np.linspace(0,1,n)[:,None];k=np.linspace(-1,1,3)[None];W=w*sin(pi*(.06+.90*t))**.8*k;X=x+l*t*sin(turn)+W*cos(turn);R=np.maximum(.2,r+l*t*cos(turn)-W*sin(turn));return sheet(a+X/(R*FULL),R,z-lift*sin(pi*t)+.012*k*k,mat,u[0]+(u[1]-u[0])*(k+1)/2,v0+(.96-v0)*t)
def spot(a,x,r,s,mat,z,seg=13):b=np.linspace(0,TAU,seg)[None];k=np.array([[1.],[.55],[.02]]);X=x+s*k*sin(b);R=np.maximum(.2,r+s*k*cos(b));return sheet(a+X/(R*FULL),R,z-.012*(1-k),mat,b/TAU*.9+.05,.55+.30*(1-k)+0*b)
def cog(a,x,r,s,teeth,w,mat,z,phase=0.):
    n=teeth*4;b=TAU*np.arange(n+1)/n+phase;q=np.where(np.arange(n+1)%4<2,s,s*.84);yield line(a,np.stack([x+q*sin(b),r+q*cos(b)],-1),w,mat,z,closed=True);yield ring_(a,x,r,s*.30,s*.30,w*.8,mat,z,11)
    for i in range(4):d=np.array([sin(TAU*i/4+phase),cos(TAU*i/4+phase)]);yield line(a,[(x+d[0]*s*.30,r+d[1]*s*.30),(x+d[0]*s*.82,r+d[1]*s*.82)],w*.7,mat,z)
def spline(P,n):
    """A closed line through points."""
    P=np.asarray(P,float);m=len(P);t=np.linspace(0,m,n);i=np.floor(t).astype(int)%m;f=(t%1)[:,None];A,B,C,D=(P[(i+k)%m] for k in(-1,0,1,2));return .5*((2*B)+(C-A)*f+(2*A-5*B+4*C-D)*f*f+(3*B-A-3*C+D)*f**3)
# ------------------------------------------------------------------ 1 · dragonfly
def dragonfly():
    n=11
    for i in range(n):
        a=-1+(2*i+1)/n;tall=5.22+.10*cos(a*pi);z=-.045+.035*(i%2);t=np.linspace(0,1,19)[:,None];W=.62*np.interp(t[:,0],[0,.06,.25,.55,.80,.93,1],[.10,.22,.52,.90,1.,.72,.10])[:,None];x=np.linspace(-1,1,5)[None];r=1.12+(tall-1.12)*t;b=.16*sin(pi*t)*(1 if i%2 else -1);yield sheet(a+(b+W*x)/(r*FULL),r,z-.030*(1-x*x),'wing',.5+.485*x,t*.97+.015)
        for s in(-1,1):yield line(a,np.stack([(b+s*W)[:,0],r[:,0]],-1),.028,'vein',z-.022)
        for k in(-.42,.16):q=slice(0,16 if k<0 else 14);yield line(a,np.stack([(b+k*W)[q,0],r[q,0]],-1),.017,'vein',z-.050)
        yield blade(a,[(.05,.045),(.5,.06),(.95,.10),(1.15,.13),(1.5,.05),(1.8,.015)],-.108,'silver');yield bead(a,0,1.20,.060,'stone',-.060,True)
    yield from guards([(.05,.08),(.6,.12),(1.1,.15),(2.0,.11),(3.4,.10),(4.6,.10),(5.1,.03)],'silver')
    # A dragonfly rests on either guard.
    for s in(-1,1):
        for k in range(8):yield bead(s,0,1.55+.19*k,.060-.004*k,'stone',-.165,True)
        yield bead(s,0,1.36,.085,'silver',-.165)
def dragonflyhold():
    yield from rivet('silver','stone',.15);p=np.array([0,1.05,.02])
    for k in range(9):yield 'stone',orb(p+[0,-.10+.145*k,.03*sin(k*.5)],[.10-.007*k]*3,8,5,True)
    yield 'silver',orb(p+[0,-.34,0],[.15,.15,.14],10,7);yield 'silver',uv(tube(np.array([[0,.16,.02],[0,.70,.02]]),.040,5),None,(.4,.95))
    for s in(-1,1):
        yield 'stone',orb(p+[s*.09,-.42,-.06],[.06]*3,7,5,True)
        for y,l,d in((-.06,.86,-.16),(.10,.74,.18)):
            t=np.linspace(0,1,11)[:,None];x=np.linspace(-1,1,5)[None];w=.15*np.interp(t[:,0],[0,.1,.6,.9,1],[.2,.45,1,.8,.1])[:,None];q=p+np.stack(np.broadcast_arrays(s*(.06+l*t),y+d*t+w*x,-.05-.10*t+.03*x*x),-1)
            for g in(1,-1):yield 'wing',piece(q-[0,0,g*.008],FRONT*g,.5+.485*x,t*.97+.015)
            yield 'vein',uv(tube(np.concatenate([q[:,0],q[::-1,-1]]),.015,4,closed=True),None,(.4,.95))
# ------------------------------------------------------------------ 2 · cranes over the sea
def cranes():
    n=17;yield leaf('painting',n,2.02,5.28,-.045,.045,9);yield edge(5.28,69,.050,'gold',-.095);yield edge(2.04,69,.040,'gold',-.095)
    for i,a in enumerate(np.linspace(-1,1,n+1)[1:-1]):
        yield blade(a,[(.05,.045),(.5,.07),(.9,.09),(1.35,.10),(1.75,.12),(2.08,.10)],-.105+.012*(i%2),'lacquer')
        for r in(.80,1.05,1.30):yield line(a,[(-.05,r-.05),(0,r+.05),(.05,r-.05)],.014,'gold',-.112)
        yield spot(a,0,1.62,.060,'gold',-.112,9);yield blade(a,[(2.1,.05),(3.6,.035),(5.0,.018)],.045,'lacquer')
    yield from guards([(.05,.09),(.6,.13),(1.4,.14),(2.4,.16),(4.0,.16),(5.0,.15),(5.36,.04)],'lacquer')
    for s in(-1,1):
        t=np.linspace(0,1,41);yield line(s,np.stack([.055*sin(TAU*4*t),.7+4.2*t],-1),.020,'gold',-.166)
        for k in range(4):yield bead(s,0,1.22+1.05*k,.055,'sun',-.168,True)
def craneshold():
    yield from rivet('gold','sun',.15);yield from looped('cord',.12,.92,.17);
    for y,r in((1.00,.15),(1.20,.11)):yield 'sun',orb([0,y,.02],[r]*3,10,7,True)
    yield from tassel((0,1.42,0),1.10,'cord','gold',13,.17)
# ------------------------------------------------------------------ 3 · masquerade
def masquerade():
    n=16;top=lambda a:4.92+.34*(1-abs(((a+1)*n/4)%1*2-1))**.9;yield leaf('silk',n,1.75,top,-.040,.045,8);yield leaf('lozenge',n,1.80,lambda a:top(a)-.05,-.052,.045,8);yield edge(top,129,.045,'gold',-.092)
    for k in range(n//4+1+n//4*1):pass
    for k in range(9):
        a=-1+2*(k+.5)/(n/2) if k<8 else None
        if a is None:continue
        a=-1+(k+.5)*.25;yield bead(a,0,float(top(a))+.07,.075,'gold',-.055);yield bead(a,0,float(top(a))+.20,.040,'gold',-.060)
    # The mask lies over the middle of the leaf and folds with it.
    a=np.linspace(-.44,.44,25)[None];t=np.linspace(0,1,9)[:,None];yield sheet(a,3.02+1.42*t,-.108,'mask',.02+.96*(a+.44)/.88,.98-.96*t)
    b=np.linspace(0,TAU,41);h=lambda b:np.stack([.415*np.sign(sin(b))*abs(sin(b))**.75,3.74+(.47+.16*abs(sin(b))**3)*cos(b)-.10*bell(sin(b),.22)*(cos(b)<0)*-1*2],-1);q=h(b);yield from ((bead(p[0],0,p[1],.040,'pearl',-.105)) for p in q[:-1])
    for s in(-1,1):
        for k in range(3):yield petal(s*.40,0,4.10,s*(.35+.34*k),1.05-.16*k,.13,'plume',-.112-.002*k,(.03,.97),7,0.)
    for i,a in enumerate(np.linspace(-1,1,n//2+1)[1:-1]):yield blade(a,[(.05,.045),(.5,.07),(1.0,.085),(1.4,.05),(1.75,.09),(2.0,.03)],-.110,'ebony');yield ring_(a,0,1.18,.050,.10,.018,'gold',-.116,11);yield bead(a,0,1.55,.045,'pearl',-.075)
    yield from guards([(.05,.09),(.6,.13),(1.3,.12),(2.2,.15),(3.8,.13),(4.7,.15),(5.05,.03)],'ebony')
    for s in(-1,1):
        for r in(1.3,2.4,3.5,4.5):yield line(s,[(0,r-.15),(.07,r),(0,r+.15),(-.07,r),(0,r-.15)],.020,'gold',-.166,closed=True)
def masqueradehold():
    yield from rivet('gold','pearl',.14)
    for s,l in((-1,1.35),(0,1.75),(1,1.15)):
        t=np.linspace(0,1,9);w=np.linspace(-1,1,3)[None];x=s*.24*t+.05*sin(5*t+s);y=.15+l*t;q=np.stack(np.broadcast_arrays(x[:,None]+.055*w,y[:,None],.02+.05*sin(6*t)[:,None]),-1)
        for g in(1,-1):yield ('silk' if s else 'band'),piece(q-[0,0,g*.008],FRONT*g,.5+.4*w,np.clip(.6-.2*sin(6*t)[:,None]*g,0,1))
        p=q[-1,1]+[0,.10,0];yield 'gold',orb(p,[.12,.13,.12],9,6);yield 'gold',orb(p+[0,.02,0],[.145,.035,.145],10,4);yield 'gold',orb(p+[0,-.12,0],[.04]*3,6,4)
# ------------------------------------------------------------------ 4 · velvet heart
def heartline(k=1.):
    t=np.linspace(0,TAU,181);x=16*sin(t)**3;y=13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t);x,y=x/16.*2.12*k,(y+2.2)/14.6*2.02*k;b=np.arctan2(x,y)%TAU;r=np.hypot(x,y);i=np.argsort(b);return lambda q:np.interp(np.asarray(q,float)%TAU,np.r_[b[i]-TAU,b[i],b[i]+TAU],np.tile(r[i],3))
HEART=heartline()
def heart():
    cy=-3.02;yield from disc(HEART,cy,'velvet','silk',-.05,.10,8,96,.05)
    # Two rows of gathered lace stand round it.
    b=np.linspace(0,TAU,289)[None];k=np.linspace(0,1,4)[:,None];e=HEART(b)
    for w,z,ph in((.58,.02,0.),(.38,-.03,1.4)):
        s=sin(60*b+ph);r=e-.03+w*k;p=np.stack([r*sin(b),cy-r*cos(b),z+(.10*k*s)],-1);u=abs(((b/TAU*40)%2)-1)*.97+.015
        for g in(1,-1):yield 'lace',piece(p-[0,0,g*.012],FRONT*g,u,np.clip(k*.96+.02+0*b,0,1))
    yield outline(HEART,cy,.060,'gold',-.06,120);yield outline(HEART,cy,.055,'gold',.06,120)
    for q in np.linspace(0,TAU,49)[:-1]:r=float(HEART(q))-.17;yield 'pearl',orb([r*sin(q),cy-r*cos(q),-.10],[.052]*3,7,5)
    yield 'stone',orb([0,cy-.05,-.14],[.24,.27,.12],12,7,True)
    for i in range(12):q=TAU*i/12;yield 'pearl',orb([.36*sin(q),cy-.05-.39*cos(q),-.11],[.055]*3,7,5)
    yield turned([-1.05,-1.0,-.84,-.66,-.50,-.36,.0,.5,1.1,1.45,1.58,1.74,1.90,2.02,2.06],[.06,.17,.24,.15,.20,.13,.14,.17,.15,.12,.20,.23,.17,.09,.01],'ebony',14)
    for y,r in((-.92,.23),(-.50,.225),(1.58,.225)):yield turned([y-.05,y-.03,y+.03,y+.05],[r-.05,r,r,r-.05],'gold',14)
    yield 'gold',uv(tube(np.array([[0,2.0,0],[0,2.16,0]]),.03,5),None,(.4,.95));yield from tassel((0,2.22,0),.52,'cord','gold',10,.12)
    for s in(-1,1):
        t=np.linspace(0,1,17);w=np.linspace(-1,1,3)[None];q=np.stack(np.broadcast_arrays((s*(.10+.62*sin(pi*t)*(1-.3*t)))[:,None]+.02*w,(-.62+.42*sin(TAU*t*.5)*-1*.6+.10*t)[:,None]+.085*w,(-.10-.10*sin(pi*t))[:,None]+0*w),-1)
        for g in(1,-1):yield 'ribbon',piece(q-[0,0,g*.008],FRONT*g,.5+.4*w,np.clip(.55+.3*sin(pi*t)[:,None]*g,0,1))
def heartpin():yield bead(0,0,.30,.10,'stone',-.02,True)
# ------------------------------------------------------------------ 5 · clockwork
def clockwork():
    n=12;yield leaf('dial',n,2.35,5.18,-.040,.035,8);yield edge(5.18,73,.060,'brass',-.088);yield edge(2.37,73,.055,'brass',-.088);yield edge(2.95,73,.018,'brass',-.088)
    for i in range(61):a=-1+i/30;yield line(a,[(0,5.16),(0,5.32 if i%5 else 5.44)],.022 if i%5 else .038,'brass',-.090)
    for i,a in enumerate(np.linspace(-1,1,n+1)[1:-1]):
        yield blade(a,[(.05,.05),(.4,.06),(.62,.05)],-.108,'steel');m='brass' if i%2 else 'steel';z=-.104+.018*(i%2);yield from cog(a,0,.98,.24,8,.020,m,z,i*.4);yield from cog(a,.03,1.44,.21,7,.018,'steel' if i%2 else 'brass',z+.006,i);yield from cog(a,-.02,1.90,.29,10,.022,m,z,i*.7);yield bead(a,0,.98,.050,'ruby',-.070,True);yield bead(a,-.02,1.90,.055,'ruby',-.070,True);yield blade(a,[(.6,.03),(1.6,.030),(2.36,.05)],-.088,'steel');yield blade(a,[(2.35,.05),(3.6,.03),(5.1,.02)],.040,'steel')
    # The guards are the hands of a clock.
    yield from guards([(.05,.10),(.6,.14),(1.0,.11),(1.7,.10),(2.4,.12),(3.2,.10),(4.0,.17),(4.6,.10),(5.32,.02)],'brass')
    for s in(-1,1):yield ring_(s,0,1.35,.085,.16,.024,'steel',-.166,13);yield ring_(s,0,3.98,.085,.22,.024,'steel',-.166,13);yield bead(s,0,1.35,.050,'ruby',-.168,True);yield bead(s,0,2.6,.060,'ruby',-.168,True)
def clockhold():
    yield from rivet('brass','ruby',.15)
    # A small pocket watch hangs from a chain.
    for i in range(5):a=np.linspace(0,TAU,13);b=i*pi/2;yield 'brass',uv(tube(np.stack([.055*sin(a)*cos(b),.28+.155*i-.095*cos(a),.02+.055*sin(a)*sin(b)],-1),.018,5,closed=True),None,(.4,.95))
    p=np.array([0,1.72,.02]);b=np.linspace(0,TAU,33)[None];k=np.linspace(0,1,5)[:,None]
    for g in(1,-1):q=np.stack(np.broadcast_arrays(.58*k*sin(b),1.72-.58*k*cos(b),.02-g*(.05+.075*np.sqrt(1-.97*k*k))),-1);yield 'brass',piece(q,unit(np.stack(np.broadcast_arrays(.5*k*sin(b),-.5*k*cos(b),-g*1.),-1)),b/TAU*.9+.05,.55+.35*(1-k)+.10*cos(b-.7)*k)
    yield 'face',piece(np.stack(np.broadcast_arrays(.43*k*sin(b),1.72-.43*k*cos(b),-.120+.030*k),-1),FRONT,.5+.49*k*sin(b),.5+.49*k*cos(b));yield 'brass',uv(tube(np.stack([.49*sin(b[0]),1.72-.49*cos(b[0]),-.075+0*b[0]],-1),.045,6,closed=True),None,(.4,.98));yield turned([1.0,1.03,1.10,1.13],[.05,.085,.085,.05],'brass',10)
    for d,l in((.5,.22),(2.3,.32)):yield 'steel',uv(tube(np.array([[0,1.72,-.135],[l*sin(d),1.72-l*cos(d),-.128]]),np.array([.022,.010]),4),None,(.3,.6))
    yield 'ruby',orb([0,1.72,-.14],[.035]*3,6,4,True);yield from hung(2.28,2.60,.13,'ruby','brass')
# ------------------------------------------------------------------ 6 · ferns and orchids
def conservatory():
    n=13
    for i in range(n):
        a=-1+(2*i+1)/n;tall=5.05-.42*(i%2)+.12*cos(a*pi/2);z=-.030-.032*(i%2);yield blade(a,[(.05,.045),(.5,.07),(1.2,.05),(2.4,.034),(tall,.012)],-.106,'stem')
        for j in range(15):
            t=j/14;r=1.05+(tall-1.25)*t;l=.60*sin(pi*(.10+.86*t))**.75*(.62+.5*t)+.05
            for s in(-1,1):yield petal(a,s*.02,r,s*(1.05-.35*t),l,.085+.03*(1-t),'frond' if (i%2) else 'fern',z-.004*(j%2),(.53,.97),4,.0,.10)
        yield petal(a,0,tall-.22,0,.34,.07,'frond' if i%2 else 'fern',z,(.53,.97),4,0.,.1)
        if i%2==0:
            # An orchid at the end of every second frond.
            r=tall-.04
            for k,(b,l,w) in enumerate(((0,.42,.15),(2.15,.40,.14),(-2.15,.40,.14),(1.18,.44,.21),(-1.18,.44,.21))):yield petal(a,0,r,b,l,w,'orchid',-.094-.004*(k>2),(.03,.47),5,.0,.05)
            yield petal(a,0,r+.03,pi,.30,.12,'lip',-.112,(.03,.47),5,0.,.05);yield bead(a,0,r,.045,'gold',-.070)
    yield edge(1.06,61,.035,'gold',-.095);yield from guards([(.05,.08),(.6,.12),(1.05,.15),(1.8,.10),(3.4,.10),(4.6,.09),(5.05,.03)],'stem')
    for s in(-1,1):
        t=np.linspace(0,1,31);yield line(s,np.stack([.05*sin(TAU*3*t),.9+3.6*t],-1),.018,'gold',-.166)
        for k in range(5):yield bead(s,.055*(-1)**k,1.5+.62*k,.042,'dew',-.166,True)
def conservatoryhold():
    yield from rivet('gold','dew',.14);t=np.linspace(0,1,21);q=np.stack([.10*sin(TAU*t*1.1),.15+2.05*t,.02+.10*cos(TAU*t*1.1)-.10],-1);yield 'stem',uv(tube(q,np.linspace(.085,.045,21),7),None,(.35,.92))
    for i in(5,9,13,17):
        for s in(-1,1):
            o=q[i];k=np.linspace(0,1,6)[:,None];x=np.linspace(-1,1,3)[None];d=np.array([s*.9,.55,-.1]);d=d/np.linalg.norm(d);e=np.array([-d[1],d[0],0]);w=.085*sin(pi*(.05+.9*k));p=o+d*(.42*k)[...,None]+e*(w*x)[...,None]
            for g in(1,-1):yield 'fern',piece(p-[0,0,g*.008],FRONT*g,.75+.22*x,.1+.85*k)
    yield 'gold',orb(q[-1],[.10,.08,.10],8,5);yield from hung(q[-1][1],2.60,.16,'dew','gold',q[-1][0],q[-1][2])
# ------------------------------------------------------------------ 7 · woven ribbons
def ribbons():
    n=14;A=np.linspace(-1,1,n*6+1)[None];k=np.linspace(-1,1,5)[:,None]
    for j,(r,w,m) in enumerate(((2.05,.24,'ribbona'),(2.62,.24,'ribbonb'),(3.19,.24,'ribbonc'),(3.76,.24,'ribbona'),(4.33,.24,'ribbonb'))):f=cos(A*pi*n/2+pi*(j%2));yield sheet(A,r+w*k,-.055-.040*f,m,.5+.47*k,np.clip(.58+.26*f-.14*k*k,0,1))
    # Loops of ribbon stand along the edge.
    for i in range(n):
        a=-1+(2*i+1)/n;t=np.linspace(0,1,13)[:,None];x=np.linspace(-1,1,3)[None];b=pi*t;R=4.58+.72*sin(b);X=(.98*4.8*FULL/n)*-cos(b)*.92;yield sheet(a+X/(R*FULL),R+.0*x+(.13*x)*sin(b),-.045+.028*(i%2)+.13*0*x,'ribbonc',.5+.45*x,np.clip(.40+.42*sin(b)-.1*x*x,0,1));yield sheet(a+(X*(1-.20*x))/(R*FULL),R-.12*(x+1)*sin(b)**.6,-.050+.028*(i%2),'ribbonc',.5+.45*x,np.clip(.45+.35*sin(b)-.1*x*x,0,1))
    yield edge(4.60,85,.050,'lacebraid',-.106)
    for i,a in enumerate(np.linspace(-1,1,n+1)[1:-1]):
        yield blade(a,[(.05,.05),(.5,.08),(.9,.10),(1.25,.07),(1.6,.095),(2.0,.075),(4.6,.055)],-.070,'ivory');yield blade(a,[(.5,.07),(.9,.09),(1.25,.06),(1.6,.085),(1.78,.04)],-.108,'ivory')
        for r in(.92,1.60):yield ring_(a,0,r,.040,.075,.014,'gold',-.114,9)
        # A rosette where stick and edge meet.
        for q in range(7):yield petal(a,0,4.60,TAU*q/7,.24,.075,'ribbonb' if i%2 else 'ribbona',-.106,(.03,.97),4,0.,.25)
        yield bead(a,0,4.60,.060,'pearl',-.066)
    yield from guards([(.05,.10),(.6,.14),(1.2,.12),(2.0,.16),(3.6,.14),(4.5,.16),(4.95,.10),(5.2,.03)],'ivory')
    for s in(-1,1):
        for r in(.95,1.75,2.65,3.55,4.45):yield ring_(s,0,r,.075,.13,.022,'gold',-.166,11);yield bead(s,0,r,.042,'pearl',-.166)
def ribbonshold():
    yield from rivet('gold','pearl',.14)
    for s,l,m in((-1,1.9,'ribbona'),(1,1.55,'ribbonb'),(0,2.25,'ribbonc')):
        t=np.linspace(0,1,15);w=np.linspace(-1,1,3)[None];x=s*(.10+.24*t)+.06*sin(6*t+s);q=np.stack(np.broadcast_arrays(x[:,None]+.10*w,(.35+l*t)[:,None]+.06*abs(w)*(t[:,None]>.99),.03+(.06*sin(7*t+s))[:,None]-.03*abs(s)*0),-1)
        for g in(1,-1):yield m,piece(q-[0,0,g*.008],FRONT*g,.5+.44*w,np.clip(.58-.28*cos(7*t+s)[:,None]*g,0,1))
    for s in(-1,1):
        t=np.linspace(0,1,15);w=np.linspace(-1,1,3)[None];b=TAU*t;q=np.stack(np.broadcast_arrays((s*.36*(1-cos(b))/2*1.25)[:,None]+0*w,.42+(.02*sin(b))[:,None]+(.06+.10*sin(pi*t))[:,None]*w,-.03-(.12*sin(b))[:,None]),-1)
        for g in(1,-1):yield 'ribbona',piece(q-[0,0,g*.008],FRONT*g,.5+.44*w,np.clip(.55+.3*sin(b)[:,None]*g,0,1))
    yield 'pearl',orb([0,.42,-.10],[.11,.12,.10],9,6)
# ------------------------------------------------------------------ 8 · luna moth
FORE=np.array([[.12,-2.75],[.55,-3.75],[1.35,-4.70],[2.35,-5.22],[2.95,-5.02],[2.78,-4.42],[2.45,-3.70],[1.95,-3.05],[1.10,-2.55],[.35,-2.45]]);HIND=np.array([[.12,-2.62],[.95,-2.72],[1.75,-2.55],[2.02,-1.98],[1.78,-1.42],[1.52,-.85],[1.62,-.25],[1.98,.22],[1.62,.30],[1.18,-.22],[1.00,-.95],[.70,-1.50],[.28,-1.95]])
def luna():
    for W,z,mat in((HIND,.02,'wing'),(FORE,-.03,'wing')):
        q=spline(W,81);m=W[0]+[.05,.02]
        for g in(-1,1):
            k=np.array([0,.34,.67,1.])[:,None];x=m[0]+(q[None,:,0]-m[0])*k;y=m[1]+(q[None,:,1]-m[1])*k;d=z-.10*(abs(x)/3)**1.5+.02*sin(5*k);u=.5+x/6.3;v=.5+(-y-2.48)/6.0
            for f in(1,-1):yield mat,piece(np.stack(np.broadcast_arrays(g*x,y,d-f*.010),-1),FRONT*f,u,v)
            e=np.c_[g*q[:,0],q[:,1],z-.10*(abs(q[:,0])/3)**1.5];yield 'edge',uv(tube(e,.032,5,closed=True),None,(.4,.95))
            for tip in([4,7] if W is FORE else [3,5,8]):r=np.linspace(0,1,9)[:,None];p=np.c_[m+(W[tip]*.97-m)*r,z-.022-.10*(abs(m[0]+(W[tip][0]-m[0])*r)/3)**1.5];p[:,0]*=g;yield 'edge',uv(tube(p,np.linspace(.026,.008,9),4),None,(.4,.95))
            c0=np.array([1.42,-3.92]) if W is FORE else np.array([1.12,-2.02]);R=.20 if W is FORE else .17
            for f in(1,-1):yield 'pearl',orb([g*c0[0],c0[1],z-.045-f*.035-.03],[R*.55,R*.55,.045],9,6);b=np.linspace(0,TAU,21);yield 'gold',uv(tube(np.stack([g*c0[0]+R*sin(b),c0[1]+R*1.15*cos(b),z-.045-f*.035+0*b-.03],-1),.026,5,closed=True),None,(.4,.97))
    # The furry body, and feathered feelers.
    yield 'fur',orb([0,-2.62,-.05],[.20,.36,.20],12,9)
    for i in range(6):yield 'fur',orb([0,-2.22+.21*i,-.05],[.165-.014*i,.135,.165-.014*i],10,7)
    yield 'fur',orb([0,-3.02,-.06],[.13,.13,.13],9,7)
    for s in(-1,1):
        t=np.linspace(0,1,9);q=np.stack([s*(.06+.62*t**.8),-3.08-.55*t,-.10-.03*t],-1);yield 'gold',uv(tube(q,.018,4),None,(.4,.95));yield 'stone',orb([s*.09,-3.06,-.15],[.045]*3,6,5,True)
        for i in range(2,9):
            for g in(-1,1):yield 'gold',uv(tube(np.array([q[i],q[i]+[s*.10*g,-.12+.03*g,0]]),np.array([.012,.004]),3),None,(.4,.9))
    yield turned([-1.10,-1.0,-.86,-.70,-.55,.10,.8,1.4,1.56,1.70,1.86,2.0,2.08],[.08,.16,.19,.12,.13,.15,.17,.13,.20,.21,.14,.08,.01],'handle',14)
    for y,r in((-.92,.215),(1.62,.235)):yield turned([y-.05,y-.03,y+.03,y+.05],[r-.05,r,r,r-.05],'gold',14)
    t=np.linspace(0,1,41);b=TAU*2.5*t;yield 'gold',uv(tube(np.stack([.178*sin(b),-.5+1.9*t,-.178*cos(b)],-1),.022,4),None,(.4,.95));yield from hung(2.0,2.50,.16,'stone','gold',0.,0.)
def lunapin():yield bead(0,0,.30,.09,'stone',-.02,True)
# ------------------------------------------------------------------ 9 · hoarfrost
def hoarfrost():
    n=18;top=lambda a:4.42+.30*cos(a*pi*n/2)**2;yield leaf('frost',n,1.80,top,-.040,.035,8);yield edge(lambda a:top(a)-.02,145,.034,'silver',-.088)
    for i,a in enumerate(np.linspace(-1,1,n//2+1)):
        a=float(np.clip(a,-.955,.955));tall=4.92+.14*(i%2);z=-.106+.014*(i%2)
        if 0<i<n//2:yield blade(a,[(.05,.04),(.5,.055),(.9,.035),(1.3,.065),(1.7,.035),(tall-.35,.018)],-.108,'silver')
        for k in range(3):
            r=.86+.36*k
            if 0<i<n//2:yield line(a,[(0,r-.12),(.075,r),(0,r+.12),(-.075,r),(0,r-.12)],.014,'silver',-.112,closed=True);yield bead(a,0,r,.034,'ice',-.075,True)
        for q in range(6):
            b=TAU*q/6;d=np.array([sin(b),cos(b)]);s=np.array([d[1],-d[0]]);yield line(a,[(0,tall),tuple(np.array([0,tall])+d*.36)],.018,'silver',z)
            for h,l in((.16,.10),(.26,.075)):
                for g in(-1,1):o=np.array([0,tall])+d*h;yield line(a,[tuple(o),tuple(o+(d*.8+s*g)*l)],.013,'silver',z)
            yield bead(a,d[0]*.40,tall+d[1]*.40,.030,'ice',-.075,True)
        yield bead(a,0,tall,.066,'ice',-.066,True)
    r=np.random.default_rng(9)
    for _ in range(40):a=r.uniform(-.95,.95);yield bead(a,0,r.uniform(2.0,4.2),r.uniform(.022,.040),'ice',-.050,True)
    yield from guards([(.05,.08),(.6,.12),(1.2,.09),(2.0,.12),(3.3,.08),(4.3,.10),(4.75,.03)],'silver')
def frosthold():
    yield from rivet('silver','ice')
    for i in range(3):yield 'ice',orb([0,.45+.24*i,.02],[.09+.02*(i==1)]*3,8,5,True)
    p=np.array([0,1.72,.02])
    for q in range(6):
        b=TAU*q/6;d=np.array([sin(b),cos(b),0]);s=np.array([d[1],-d[0],0]);yield 'silver',uv(tube(np.array([p,p+d*.52]),np.array([.034,.022]),5),None,(.4,.97))
        for h,l in((.22,.17),(.36,.12)):
            for g in(-1,1):yield 'silver',uv(tube(np.array([p+d*h,p+d*h+(d*.8+s*g)*l]),np.array([.022,.012]),4),None,(.4,.95))
        yield 'ice',orb(p+d*.56,[.05]*3,6,4,True)
    yield 'ice',orb(p,[.11,.11,.09],8,5,True);yield 'silver',uv(tube(np.array([[0,1.0,.02],[0,1.2,.02]]),.022,4),None,(.4,.95));yield from hung(2.20,2.60,.13,'ice','silver')
# ------------------------------------------------------------------ 10 · gilded lacquer
def lacquer():
    n=17;W=1.12/n
    for i in range(n):
        a=-1+(2*i+1)/n;z=-.030-.040*(i%2);t=np.linspace(0,1,13)[:,None];x=np.linspace(-1,1,5)[None];top=5.16;r=1.05+(top-1.05)*t;w=W*np.where(t<.06,.35+.65*t/.06,1.);cap=np.sqrt(np.clip(1-(np.clip((r-4.78)/.40,0,1))**2.2,.02,1));A=a+x*w*cap;yield sheet(A,r,z-.010*(1-x*x),'picture',np.clip((A+1.07)/2.14,.005,.995),(r-1.05)/(top-1.05)*.97+.015)
        for s in(-1,1):yield line(a,np.stack([(s*(w*cap)*r*FULL)[1:,0]*.985,r[1:,0]],-1),.018,'gold',z-.014)
        yield blade(a,[(.05,.05),(.5,.06),(.9,.08),(1.08,.10)],z-.012,'lacquer');yield spot(a,0,1.30,.070,'gold',z-.020,9);q=np.linspace(-1,1,7);yield line(a,np.stack([q*W*4.80*FULL*.94,5.02+.14*np.sqrt(1-q*q)*.9-.10],-1),.016,'gold',z-.014)
    A=np.linspace(-1,1,n*6+1)[None];k=np.array([[-1],[0],[1]]);yield sheet(A,4.62+.055*k,-.064-.030*cos(A*pi*n/2),'cord',.5+.45*k,.60+.22*cos(A*pi*n/2)-.1*k*k)
    yield from guards([(.05,.10),(.6,.15),(1.2,.16),(2.6,.19),(4.2,.21),(4.9,.17),(5.30,.05)],'lacquer')
    for s in(-1,1):
        for r in np.arange(1.2,4.9,.62):yield line(s,[(0,r-.24),(.095,r),(0,r+.24),(-.095,r),(0,r-.24)],.016,'gold',-.166,closed=True);yield bead(s,0,r,.045,'coral',-.166)
def lacquerhold():
    yield from rivet('gold','coral',.15);yield from looped('cord',.12,.80,.15);p=np.array([0,1.12,.02]);a=np.linspace(0,TAU,29)
    # A carved ring of coral, a knot and two tassels.
    yield 'coral',uv(tube(p+np.stack([.27*sin(a),-.27*cos(a),0*a],-1),.085+.012*cos(8*a),8,closed=True),None,(.35,.95));yield 'cord',orb([0,1.50,.02],[.12,.10,.10],8,6)
    for s in(-1,1):yield 'cord',uv(tube(np.array([[0,1.50,.02],[s*.10,1.62,.02],[s*.14,1.74,.02]]),.030,5),None,(.4,.9));yield from ((m,q) for m,q in tassel((s*.14,1.84,.02),.82,'cord','gold',8,.10))
# ================================================================== paint
def paint(kind,color='#ffffff',res=504,deep='#404040',lit='#ffffff',accent='#ffffff',petal='#ffffff'):
    name=kind[3:].replace('_vine','');y,x=np.mgrid[:res,:res]/res;rng,grain=grainy(res,820+sum(map(ord,name)));C,D,L,A,P=(rgb(q) for q in(color,deep,lit,accent,petal))
    def mix(img,col,m):return img+(col-img)*np.clip(m,0,1)[...,None]
    def out(img,al=255):return np.dstack((img,np.broadcast_to(np.asarray(al,float),x.shape))).clip(0,255).astype('uint8')
    if name=='wing':
        # A wing of glassy cells. y from the root to the tip.
        X=(x-.5)*2;img=ramp(np.clip(.42+.35*sin(5*y+2*X)*.5+.25*y+.04*grain,0,1),[deep,color,lit]);img=mix(img,P,.45*bell(X-.2*sin(7*y),.35)*(.5+.5*sin(9*y+1)))
        pts=np.stack([np.random.default_rng(3).uniform(-1.05,1.05,230),np.random.default_rng(4).uniform(0,1,230)*4.2],-1);b1=np.full(x.shape,9.);b2=b1.copy()
        for p in pts:d=np.hypot(X-p[0],(y*4.2-p[1])*.9);b2=np.minimum(b2,np.maximum(d,b1));b1=np.minimum(b1,d)
        cell=ease((.045-(b2-b1))/.03);main=np.zeros_like(x)
        for k in(-.72,-.42,-.10,.16,.52,.80):main=np.maximum(main,bell(X-k*(.55+.45*sin(pi*np.clip(y,0,1)))-.05*sin(6*y+k*4),.022))
        img=mix(img,L,.45*bell(b1-.05,.05));img=mix(img,A,np.maximum(.75*cell,main));st=ease((1-np.hypot((X+.78)/.13,(y-.80)/.055))/.2);return out(mix(img,A*.7,st))
    if name=='cranes':
        # Dusk over the sea. u: along the fan, y: from the inner edge to the outer one.
        u=x*3.2;sky=ramp(np.clip(y*1.05+.03*sin(4*u),0,1),['#4f7391',petal,color,'#c9b8a6']);img=mix(sky,P,.35*bell(y-.42,.10)*(.6+.4*sin(2*u+1)));d=np.hypot((u-1.62)*1.0,(y-.60)*1.15);img=mix(img,A,ease((.27-d)/.012));img=mix(img,A,.30*bell(d-.30,.06))
        for s in range(5):
            cy=.50+.10*s;cx=[.4,2.6,1.1,2.1,.2][s];m=sum(ease((1-np.hypot((u-cx-q*.22)/(.24-.03*abs(q)),(y-cy-.012*(q%2))/.022))/.3)*.8 for q in range(-2,3));img=mix(img,L,.70*m)
        # Rolling waves in rows, each with a crest of foam.
        for j in range(6):
            base=.36-.065*j;h=base+.028*sin(TAU*(1.6+.2*j)*u/1.6+1.7*j)+.012*sin(9*u+j);m=ease((h-y)/.006);img=mix(img,ramp(np.clip((h-y)*7,0,1),['#a7c5cf','#3f6f8c',deep]),m);img=mix(img,L,.95*bell(y-h,.0055));img=mix(img,L,.38*bell(((h-y)*60+1.4*sin(12*u+j*2))%1-.5,.13)*ease((h-y)/.01)*(y>h-.05))
        ink=rgb('#20222c')
        def white(img,X,Y_,p,w):return mix(mix(img,ink,.55*brush(X,Y_,p,np.asarray(w)+.022)),L,brush(X,Y_,p,w))
        for cx,cy,s,f in((.70,.68,.27,1),(2.42,.70,.27,-1),(1.20,.83,.15,1),(2.94,.56,.17,-1),(.20,.56,.16,1)):
            X=(u-cx)/s*f;Y_=(y-cy)/s*1.05
            for q,w in(([(-.20,-.05),(-.42,.42),(-.95,.80),(-1.35,.72)],[.10,.20,.13,.02]),([(.02,.0),(.18,.50),(.10,1.0),(-.22,1.25)],[.10,.20,.13,.02])):p=bent(q);img=white(img,X,Y_,p,np.interp(np.linspace(0,1,24),np.linspace(0,1,4),w));img=mix(img,ink,.35*sum(brush(X,Y_,p[10:]+[0,-.05*(k+1)],.008) for k in range(3)).clip(0,1));img=mix(img,ink,.85*brush(X,Y_,p[13:]+[.02,.03],np.linspace(.05,.03,11)))
            img=white(img,X,Y_,bent([(-.55,-.12),(-.1,-.06),(.30,.06)]),np.interp(np.linspace(0,1,24),[0,.5,1],[.05,.19,.07]));img=white(img,X,Y_,bent([(.28,.05),(.62,.10),(1.02,.02)]),np.linspace(.065,.045,24));img=mix(img,ink,.8*brush(X,Y_,bent([(.60,.08),(.85,.07),(1.0,.02)]),.028));img=mix(img,ink,brush(X,Y_,bent([(1.05,.02),(1.2,-.01),(1.34,-.04)]),np.linspace(.035,.008,24)));img=mix(img,A,brush(X,Y_,np.array([(1.0,.07),(1.08,.06)]),.040));img=mix(img,ink,.8*brush(X,Y_,bent([(-.5,-.12),(-.95,-.10),(-1.45,-.18)]),.018))
        return out(img*(1+.014*grain+.012*cos(TAU*100*x)*cos(TAU*100*y))[...,None])
    if name=='lozenge':
        s=x*16;v=y*5.;q=abs((s%1)-.5)+abs(((v+.0)%1)-.5);on=(q<.5)&True;q2=abs(((s+.5)%1)-.5)+abs(((v+.5)%1)-.5);on=q<.455;rim=bell(q-.415,.020);t=.5+.5*cos(TAU*(80*x+80*y));img=ramp(np.clip(.52+.20*(q<.2)*0+.10*t+.05*grain-.3*(q-.25),0,1),[deep,color,lit]);img=mix(img,A,rim);dot=np.hypot(((s+.5)%1-.5)/3.4,((v+.5)%1-.5)/1.)*1.;dd=np.hypot((s+.5)%1-.5,((v+.5)%1-.5));return out(mix(img,A,ease((.085-dd)/.03)),np.where(on|(dd<.075),255,0))
    if name=='mask':
        X=(x-.5)*2;Y_=(.5-y)*2;out_=np.interp(abs(X),[0,.15,.45,.75,.95,1],[.52,.62,.72,.82,.90,.70]);low=np.interp(abs(X),[0,.10,.28,.55,.85,1],[-.15,-.55,-.80,-.62,-.05,.35]);on=(Y_<out_)&(Y_>low)
        ex=(abs(X)-.46)/.27;ey=(Y_-.04-.22*(abs(X)-.46))/(.20*np.sqrt(np.clip(1-ex*ex,0.01,1))+.001);eye=(abs(ex)<1)&(abs(ey)<1);img=ramp(np.clip(.55+.22*Y_+.12*cos(3*X)+.03*grain,0,1),[deep,color,lit]);near=np.minimum(out_-Y_,Y_-low);img=mix(img,A,.95*bell(near-.055,.022));er=np.hypot(ex,(Y_-.04-.22*(abs(X)-.46))/.20);img=mix(img,A,.95*bell(er-1.16,.07))
        t=Thread(res,8.,4.,3)
        for s in(-1,1):t.scroll(4+s*.35,1.0,-pi/2+s*.9,1.7,s*.9,.055,5);t.scroll(4+s*2.6,.75,(0 if s>0 else pi)-s*.5,1.3,-s*.9,.055,4);t.scroll(4+s*1.0,3.0,pi/2-s*.8,1.0,s*.9,.05,3)
        t.flower(4,1.35,.34,.2,6);img=mix(img,A,.95*np.maximum(t.silver,t.rose*.6));img=mix(img,L,.8*t.light);return out(img,np.where(on&~eye,255,0))
    if name=='heart':
        # Gold work on velvet: a garland of roses that follows the heart.
        t=Thread(res,10.,10.,19);n=_nap(rng,res);img=ramp(np.clip(.46+.10*n+.16*(1-np.hypot(x-.42,y-.36)*1.6),0,1),[deep,color,lit]);b=np.linspace(0,TAU,17)[:-1]+.196;r=heartline(.70)(b);m=2.75
        cx,cy=5.,5.
        for i,(q,e) in enumerate(zip(b,r)):
            X=cx+e*sin(q)*1.80;Y_=cy+e*cos(q)*1.80;t.flower(X,Y_,.40 if i%2 else .28,.7*i);g=1 if sin(q)>0 else -1;t.scroll(X,Y_,pi/2-q+g*1.5,1.0,g*.8*(-1)**i,.05,4);t.scroll(X,Y_,pi/2-q-g*1.5,.8,-g*.8*(-1)**i,.045,3)
        for s in(-1,1):t.scroll(5+s*.75,5.2,pi/2-s*.7,1.35,-s*.95,.055,5);t.scroll(5+s*.7,4.8,-pi/2+s*.7,1.3,s*.9,.050,5);t.leaf(5+s*.8,5.0,(0 if s>0 else pi),.6)
        gold=np.clip(np.maximum(t.silver,t.light),0,1);img=img*(1-.45*np.clip(np.roll(np.maximum(gold,t.rose),(4,3),(0,1))-gold,0,1))[...,None];img=mix(img,P,.95*t.rose);img=mix(img,A,gold);return out(mix(img,L,.75*t.light))
    if name=='heartlace':
        t=Thread(res,2.,1.2,5);low=1.2*(.82+.13*abs(sin(pi*t.X/1.0))**.7);t.flower(1.,.72,.24,.2,6);t.flower(0,.72,.20,.2,6);t.flower(2,.72,.20,.2,6);t.leaf(.55,.70,1.2,.26);t.leaf(1.45,.70,1.9,.26);n=np.maximum(abs(cos(pi*(7*t.X+5*t.Y))),abs(cos(pi*(7*t.X-5*t.Y))))>.93;m=np.clip(np.maximum.reduce([t.silver,t.rose,bell(t.Y-low+.05,.03),bell(t.Y-.05,.04)]),0,1);on=(n|(m>.4))&(t.Y<low);return out(ramp(np.clip(.4+.55*m,0,1),[deep,color,lit]),np.where(on,255,0))
    if name=='dial':
        # An enamel dial that runs along the whole fan: minutes, hours and a scroll between the figures.
        img=ramp(np.clip(.66+.06*grain-.12*bell(y-.02,.08)+.08*sin(3*x+4*y),0,1),[deep,color,lit]);ink=A;k=x*60;img=mix(img,ink,.95*np.maximum(bell(y-.93,.006),bell(y-.86,.006)));img=mix(img,ink,.95*((abs((k+.5)%1-.5)<.10)&(y>.86)&(y<.93)));img=mix(img,ink,.95*((abs((k/5+.5)%1-.5)<.035)&(y>.83)&(y<.95)))
        num=['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII'];W=.0135
        def bar(x0,x1,w):
            nonlocal img;q=x0+(x1-x0)*(y-.60)/.18;img=mix(img,ink,ease((w-abs(x-q))/.0016)*((y>.60)&(y<.78)))
        for i,s in enumerate(num):
            wd={'I':.9,'V':1.7,'X':1.7};tot=sum(wd[q] for q in s)*.0082;x0=float(np.clip(i/12,.038,.962))-tot/2
            for q in s:
                w=wd[q]*.0082
                if q=='I':bar(x0+w/2,x0+w/2,.0026)
                elif q=='V':bar(x0+w/2,x0+w*.12,.0030);bar(x0+w/2,x0+w*.88,.0015)
                else:bar(x0+w*.10,x0+w*.90,.0015);bar(x0+w*.90,x0+w*.10,.0030)
                x0+=w
        img=mix(img,ink,.9*np.maximum(bell(y-.585,.004),bell(y-.795,.004)));t=Thread(res,24.,6.,8)
        for i in range(12):t.scroll(1+2*i,2.6,-.4,1.3,.9*(-1)**i,.050,4);t.scroll(1+2*i,2.6,pi-.4,1.3,.9*(-1)**i,.050,4);t.flower(1+2*i,2.55,.30,.3*i,6);t.dot(2*i,2.6,.10,'silver')
        return out(mix(img,P,.9*np.clip(np.maximum(t.silver,t.rose*.7),0,1)))
    if name=='face':
        X,Y_=(x-.5)*2,(y-.5)*2;d=np.hypot(X,Y_);a=np.arctan2(X,Y_);img=ramp(np.clip(.7-.15*d+.03*grain,0,1),[deep,color,lit]);h=(a/TAU*12+.5)%1-.5;m=(a/TAU*60+.5)%1-.5;img=mix(img,A,((abs(h)<.06)&(d>.62)&(d<.88)).astype(float));img=mix(img,A,((abs(m)<.10)&(d>.80)&(d<.88)).astype(float));return out(mix(img,P,.9*bell(d-.50,.02)))
    if name=='luna':
        # Both pairs of wings of a moth, seen from the front. x runs from -3.15 to 3.15, y from 5.48 down to -.52.
        X=abs(x-.5)*6.3;H=2.48+(y-.5)*6.;hx,hy=.17,2.72;d=np.hypot(X-hx,H-hy);a=np.arctan2(H-hy,X-hx);img=ramp(np.clip(.30+.17*d+.06*grain+.05*cos(70*a),0,1),[lit,color,color,deep]);vein=np.zeros_like(x)
        for k in np.linspace(-1.35,1.25,15):vein=np.maximum(vein,bell((a-k)*d,.020)*(d>.45))
        img=mix(img,D,.42*vein)
        for r,w,s in((2.10,.055,P),(2.45,.030,A)):img=mix(img,s,.75*bell(d-r-.10*sin(9*a),w)*(H>2.4))
        for r,w,s in((1.20,.05,P),(1.42,.028,A)):img=mix(img,s,.75*bell(d-r-.06*sin(11*a),w)*(H<2.5))
        for cx,cy,R in((1.42,3.92,.36),(1.12,2.02,.30)):e=np.hypot(X-cx,(H-cy)*.92);img=mix(img,A,ease((R-e)/.02));img=mix(img,L,ease((R*.78-e)/.02));img=mix(img,P,ease((R*.55-e)/.02))
        return out(mix(img,P,.55*ease((d-3.15)/.4)*(H>2.5)))
    if name=='frost':
        # Ice flowers on a window: ferns that branch from the inner edge.
        t=Thread(res,18.,6.4,61)
        def fern(u,v,b,l,w,depth):
            q=np.stack([u+l*cos(b)*np.linspace(0,1,6),v+l*sin(b)*np.linspace(0,1,6)],-1);t.stroke(q,[w,w*.3])
            if depth:
                for i in range(1,12):
                    k=i/12;p=(u+l*k*cos(b),v+l*k*sin(b))
                    for s in(-1,1):fern(*p,b+s*.95,l*.36*(1.05-k),w*.55,depth-1)
        for i in range(12):fern(.75+1.5*i,.10,pi/2+.10*(-1)**i,5.6 if i%2 else 4.2,.055,2)
        n=np.maximum(abs(cos(TAU*(24*x+9*y))),abs(cos(TAU*(24*x-9*y))))>.972;m=np.clip(np.maximum(t.silver,t.light),0,1);on=n|(m>.35)|(y>.965)|(y<.03);return out(ramp(np.clip(.35+.6*m+.05*grain,0,1),[deep,color,lit]),np.where(on,255,0))
    if name=='lacquer':
        # A landscape in gold on dark lacquer: hills, a pavilion, a bent pine and a moon.
        u=x*3.0;img=ramp(np.clip(.30+.12*bell(y-.5,.3)+.03*grain,0,1),[deep,color,color]);sp=(rng.random((res,res))>.994)*1.;sp=np.maximum(sp,np.roll(sp,1,0));img=mix(img,A,.55*sp);d=np.hypot(u-2.28,(y-.69)*1.35);img=mix(img,L,ease((.17-d)/.01)*.92);img=mix(img,A,.4*bell(d-.20,.02))
        for j,(b,am,f) in enumerate(((.52,.13,2.3),(.42,.12,3.1),(.30,.10,4.4))):
            h=b+am*abs(sin(f*u+1.3*j))**1.3+.02*sin(11*u+j);m=ease((h-y)/.005);img=mix(img,C*.75+D*.25,m);img=mix(img,A,.95*bell(y-h,.006));img=mix(img,A,.60*np.clip(1-(h-y)/.10,0,1)*m*(rng.random((res,res))<.30+.4*np.clip(1-(h-y)/.07,0,1)))
        w=y<.17;img=mix(img,D,ease((.17-y)/.01));img=mix(img,A,.8*bell((y*42+.6*sin(9*u)+.3*sin(23*u))%1-.5,.10)*w*(sin(5*u+20*y)>-.2))
        for cx,cy,s in((.95,.34,1.),):
            X=(u-cx)/s;Y_=(y-cy)/s
            for f,yy,ww in((0,0,.20),(1,.125,.145)):img=mix(img,A,((abs(X)<ww*.72)&(Y_>yy)&(Y_<yy+.075)).astype(float)*.35);[None for _ in()];roof=yy+.075+.05*np.clip(1-abs(X)/ww,0,1)**.8+.02*(abs(X)/ww)**3;img=mix(img,A,((abs(X)<ww)&(Y_>yy+.075)&(Y_<roof+.012)).astype(float));img=mix(img,A,(sum(abs(X-q*ww*.66)<.006 for q in(-1,-.33,.33,1))>0)*((Y_>yy)&(Y_<yy+.08))*1.)
            img=mix(img,A,((abs(X)<.006)&(Y_>.24)&(Y_<.30))*1.)
        q=bent([(.22,.12),(.30,.34),(.20,.52),(.42,.66),(.62,.70)]);img=mix(img,P,brush(u,y,q,np.linspace(.030,.010,24)));img=mix(img,A,.8*brush(u,y,q+[-.008,.006],.006))
        for cx,cy,r in((.62,.71,.15),(.42,.74,.13),(.22,.60,.14),(.36,.52,.12),(.08,.66,.10),(.78,.66,.09)):
            for k in range(3):e=np.hypot((u-cx-.04*(k-1))/r,(y-cy-.012*k)/(r*.33));an=np.arctan2(y-cy+r*.30,(u-cx-.04*(k-1)));fan=ease((.5+.5*cos(38*an+k)-.25)/.3);img=mix(img,D,.75*ease((1-e)/.06));img=mix(img,A,ease((1-e)/.06)*(.25+.75*fan)*(.65+.35*k/2))
        for cx,cy,l in((1.55,.86,.34),(2.75,.90,.24),(1.9,.60,.22),(1.25,.66,.18)):img=mix(img,A,.55*sum(ease((1-np.hypot((u-cx-q*l*.35)/(l*.5),(y-cy-.016*q)/.010))/.4) for q in(-1,0,1)).clip(0,1))
        for i in range(7):p=2.35+.10*(i%4)-.02*i;Q=.50+.035*i;img=mix(img,L,.9*np.maximum(brush(u,y,np.array([(p-.035,Q+.012),(p,Q)]),.004),brush(u,y,np.array([(p,Q),(p+.035,Q+.014)]),.004)))
        return out(mix(img,A,.95*np.maximum(bell(y-.975,.006),bell(y-.025,.006))))
    raise ValueError('Unknown paint '+kind)
def hung(y0,y1,r,mat,metal,x=0.,z=.02):
    """A drop on a fine wire. y0: where the wire begins."""
    yield metal,uv(tube(np.array([[x,y0,z],[x,(y0+y1)/2,z],[x,y1-r*1.1,z]]),.024,5),None,(.4,.95));yield metal,orb([x,y1-r*1.35,z],[r*.42]*3,7,5);yield drop([x,y1,z],r,mat)
def _nap(rng,res):
    n=rng.normal(0,1,(res,res))
    for _ in range(2):n=(n+np.roll(n,1,0)+np.roll(n,1,1)+np.roll(n,-1,0))/2
    return n/n.std()
# ================================================================== what the library reads
def zp(name,color,deep,lit_,accent='#000000',petal_='#000000'):return dict(kind='zp_'+name,color=color,deep=deep,lit=lit_,accent=accent,petal=petal_)
def flo(a,b,l,leaf_):return dict(kind='at_petal',color=a,deep=b,lit=l,accent=leaf_)
BRASS=c('#c08a45','#5e3c16','#f6d596',kind='at_plate')
FANS=dict(
 dragonfly=("Dragonfly Wing Fan",dragonfly,dragonflyhold,dict(wing=zp('wing','#a9d3cf','#5d8f98','#f2fbf4','#37565c','#c9b6dd'),vein=c('#3d6169','#1c3238','#86aeb2','#122226'),silver=SILVER,stone=gem('#2f8f8a','#0f4346','#c9fff2')),dict(wing='silk',vein='metal')),
 cranes=("Cranes over the Sea Fan",cranes,craneshold,dict(painting=zp('cranes','#e9c7a4','#234a63','#fff6e4','#c8452f','#e39a86'),lacquer=c('#5a1f1a','#2a0c0a','#a0564a','#1a0605'),gold=GOLD,sun=gem('#c8452f','#6a1a10','#ffd2c2'),cord=c('#b5402e','#661c12','#e2806c','#4a120b')),dict(painting='silk',lacquer='lacquer',cord='satin')),
 masquerade=("Masquerade Fan",masquerade,masqueradehold,dict(silk=c('#efe4cf','#b9a98a','#fffaf0','#9a8a6c'),lozenge=zp('lozenge_vine','#7a2140','#3c0c1d','#b75a78','#d8b566'),mask=zp('mask_vine','#2b2533','#100d15','#6d6480','#dcb968'),plume=dict(kind='at_feather_vine',color='#8a2a4b',deep='#46101f',lit='#d98aa2'),band=c('#7a2140','#3c0c1d','#b75a78','#2a0713'),ebony=c('#211b20','#0d0a0c','#5c5158','#070506'),gold=GOLD,pearl=PEARL),dict(silk='silk',plume='fur',band='satin',ebony='lacquer')),
 heart=("Velvet Heart Screen",heartpin,heart,dict(velvet=zp('heart','#8c1a2f','#430713','#cc5a68','#d9b766','#e9a9a6'),silk=c('#c9848a','#844a51','#eebfc0','#66363d'),lace=zp('heartlace_vine','#f4ead8','#c2b295','#ffffff'),ribbon=c('#a32a3e','#58101d','#dc7280','#3e0a14'),cord=c('#c49a55','#77572a','#eed39a','#59401d'),ebony=c('#2c1a18','#120908','#6e4a44','#0a0504'),gold=GOLD,stone=gem('#c0213c','#560a18','#ffc4cc'),pearl=PEARL),dict(velvet='velvet',silk='silk',lace='linen',ribbon='satin',cord='satin',ebony='lacquer')),
 clockwork=("Clockmaker's Fan",clockwork,clockhold,dict(dial=zp('dial','#efe6d1','#c4b491','#fffaf0','#2e2620','#9c6c3a'),face=zp('face','#f4eee0','#cabd9f','#ffffff','#2e2620','#b8863f'),brass=BRASS,steel=c('#8d97a3','#434b55','#dfe7ef',kind='at_plate'),ruby=gem('#b01f34','#4c0913','#ffc2ca')),dict(dial='silk',face='lacquer')),
 conservatory=("Conservatory Fern Fan",conservatory,conservatoryhold,dict(fern=flo('#5f8f57','#2f5130','#bfdca0','#4f7f4b'),frond=flo('#7fa86a','#48693d','#d7ebb4','#86ad62'),orchid=flo('#e2b3d6','#9a5c93','#fff0fb','#7fa86a'),lip=flo('#a32f74','#560f3a','#f0a3cf','#7fa86a'),stem=c('#6b5a34','#352b15','#a8955f','#221b0c'),gold=GOLD,dew=gem('#a9e0cf','#4f9a88','#ffffff')),dict(fern='silk',frond='silk',orchid='silk',lip='velvet',stem='lacquer')),
 ribbons=("Woven Ribbon Fan",ribbons,ribbonshold,dict(ribbona=c('#c4788d','#7d3f52','#f0b8c5','#5f2d3d'),ribbonb=c('#efe0c6','#b7a27d','#fffaee','#97835f'),ribbonc=c('#7f95b8','#46597a','#c0d0ea','#33435e'),lacebraid=c('#f4eada','#bfae90','#ffffff','#a19074'),ivory=c('#f0e4cc','#b8a27a','#fffaec','#95805a'),gold=GOLD,pearl=PEARL),dict(ribbona='satin',ribbonb='satin',ribbonc='satin',lacebraid='linen',ivory='lacquer')),
 luna=("Luna Moth Screen",lunapin,luna,dict(wing=zp('luna','#a9d59b','#5f9468','#f2f8d8','#7a3f63','#e8c46a'),edge=c('#7b4a6a','#3d2134','#b98aa8','#291422'),fur=c('#f1ead9','#bfb296','#ffffff','#a2957a'),handle=c('#5b7f5c','#2c4530','#a5c7a0','#1c3020'),gold=GOLD,pearl=PEARL,stone=gem('#8d5a86','#43213f','#f3d2ee')),dict(wing='silk',edge='satin',fur='fur',handle='lacquer')),
 hoarfrost=("Hoarfrost Fan",hoarfrost,frosthold,dict(frost=zp('frost_vine','#eaf4ff','#a9c8ea','#ffffff'),silver=SILVER,ice=gem('#dcecff','#86a8d6','#ffffff')),dict(frost='linen')),
 lacquer=("Gilded Lacquer Fan",lacquer,lacquerhold,dict(picture=zp('lacquer','#231614','#0c0606','#fbe6ae','#cfa24e','#6e3a1c'),lacquer=c('#2a1512','#110706','#70473d','#080303'),gold=GOLD,coral=c('#c2452f','#6b1c10','#ee9379','#4c1209'),cord=c('#b23a2c','#631a11','#e07c69','#47110a')),dict(picture='lacquer',lacquer='lacquer',coral='lacquer',cord='satin')))
STIFF=('heart','luna')
parts={k+'_fan':(v[1] if k in STIFF else (lambda f=v[1]:folding(f))) for k,v in FANS.items()}|{k+'_handle':v[2] for k,v in FANS.items()}
def recipes():return {k:dict(type='8-2',name=n,pieces=[dict(id='fan',kind='zephyrs',part=k+'_fan',bone='fan'),dict(id='handle',kind='zephyrs',part=k+'_handle',bone='handle')],materials=m,surfaces=s|{q:'metal' for q in('gold','silver','brass','steel') if q in m}) for k,(n,f,h,m,s) in FANS.items()}

"""Ten umbrellas of 3.0 and the finer work on the three before them. The panels and the frame of reference are those of umbrellas.py.
Everything sewn to a canopy is placed through seat(phi, s, shut), so the opened and the folded umbrella have the same points in the same order."""
import numpy as np
from numpy import sin,cos,pi
from .modern import TAU,unit,tube,uv,orb,normals,piece,cord_
from .atelier import ease,bell,ramp,grainy,cutout,flower,leaf
from .parasol import turned,bow
from .couturiere import Thread
from .materials import rgb
from .umbrellas import Umbrella,loop,c as cloth_
from .fans import brush
Y=np.array([0,1.,0])
class Canopy(Umbrella):
    """form: how the cloth runs from the crown to the rim. edge: how far the middle of a gore reaches past the ribs (more than 0) or stays behind (less)."""
    def __init__(self,N=10,R=9.,DEPTH=3.7,form='dome',edge=-.075,sag=.34,HUB=-17.,LONG=9.7,FAT=.62,STEPS=8,RINGS=14,PINCH=.50,DIP=.30,RUN=(-11.2,-7.4),point=False,round_=1.18):
        self.N,self.R,self.DEPTH,self.form,self.edge,self.sag,self.HUB,self.LONG,self.FAT,self.STEPS,self.RINGS,self.PINCH,self.DIP,self.RUN,self.point,self.round_=N,R,DEPTH,form,edge,sag,HUB,LONG,FAT,STEPS,RINGS,PINCH,DIP,RUN,point,round_
    def shape(self,phi,e,m):
        u=(phi*self.N/TAU)%1;w=(1-abs(2*u-1))**1.15 if self.point else m;k=1+self.edge*w*ease((e-.35)/.65);q=np.clip(e,0,2)
        if self.form=='dome':t=self.round_*q;r=sin(t)/sin(self.round_);h=(1-cos(t))/(1-cos(self.round_))
        elif self.form=='bell':r=q*(1.34-.34*q)*(1-.10*bell(q-.62,.20))+.06*ease((q-.8)/.2);h=.80*q**1.55+.20*q-.05*bell(q-1,.12)
        elif self.form=='cage':t=1.50*q;r=sin(np.minimum(t,1.57))/sin(1.50);h=(1-cos(t))/(1-cos(1.50))
        elif self.form=='sweep':r=q;h=.60*q**.60+.40*q**2.2-.10*bell(q-1,.16)
        else:r=q;h=.90*q+.10*q*q
        return self.R*r*k,self.HUB+self.DEPTH*(h+(k-1)*.9)+self.sag*m*sin(pi*np.clip(e,0,1))
    def seat(self,phi,s,shut,off=0.):
        """A place on the cloth with its directions: along the rim, down to the rim, and out of the cloth."""
        p=self.cloth(phi,s,shut);e=unit(self.cloth(phi+.01,s,shut)-self.cloth(phi-.01,s,shut));d=unit(self.cloth(phi,min(s+.01,1.),shut)-self.cloth(phi,s-.02,shut));o=unit(np.cross(e,d));w=p*[1,0,1]+(0 if shut else np.array([0,-6.,0]));o=o*np.sign(o@w);return p+o*off,e,d,o
    # -------------------------------------------------------------- cloth
    def layer(self,shut,mat,s0,s1,off,rows=9,repeat=None,v=(.02,.98),steps=None):
        """A second cloth over the first. repeat None: one picture for each gore, mirrored beside the next. Else repeats round the rim."""
        n=self.N*(steps or self.STEPS);phi=np.linspace(0,TAU,n+1);s=np.linspace(s0,s1,rows)[:,None];q=self.cloth(phi[None],s,shut,off);m=self.side(q,shut);k=np.linspace(*v,rows)[:,None]
        if repeat is None:
            for i in range(self.N):j=slice(i*n//self.N,(i+1)*n//self.N+1);w=np.linspace(.012,.988,q[:,j].shape[1]);yield mat,piece(q[:,j],m[:,j],w[None],k)
        else:w=abs((np.linspace(0,repeat*2,n+1)%2)-1)*.97+.015;yield mat,piece(q,m,w[None],k)
    def past(self,shut,wide,mat,repeat,off=.0,flare=.0,rows=4,v=(.02,.98),back=None,steps=10,wave=0.,waves=3):
        """Cloth that goes on beyond the rim: a flounce of lace, a valance or a fringe."""
        n=self.N*steps;phi=np.linspace(0,TAU,n+1);a=self.cloth(phi,1.,shut,off);d=unit(a-self.cloth(phi,.93,shut,off));out=unit(a*[1,0,1]);t=np.linspace(0,1,rows)[:,None,None];down=d*(1-.45*t)+Y*(.45*t)*(0 if shut else 1);f=(sin(phi*self.N*waves)*wave)[None,:,None]
        q=a[None]+wide*t*down+out[None]*(t*flare+t*f)*(.5 if shut else 1);m=self.side(q,shut);w=abs((np.linspace(0,repeat*2,n+1)%2)-1)*.97+.015;yield mat,piece(q,m,w[None],np.linspace(*v,rows)[:,None]);yield back or mat,piece(q-m*.025,-m,w[None],np.linspace(*v,rows)[:,None])
    def frill(self,shut,mat,at,wide,lift,P=5,edge=None,k0=.03,deep=.27,rows=4):
        """A gathered frill, sewn on at one edge."""
        n=self.N*P*5+1;phi=np.linspace(0,TAU,n)[None];k=np.linspace(0,1,rows)[:,None];w=sin(phi*self.N*P)+.35*sin(phi*self.N*3+1.3);g=wide/(self.LONG+.6);s=at+g*k;z=k0+lift*k**.8+deep*k*w*(wide/.8);b=self.cloth(phi,np.minimum(s,1),shut,np.where(k>0,z,k0));d=unit(self.cloth(phi,1.,shut)-self.cloth(phi,.93,shut));b=b+d*(np.maximum(0,s-1)*(self.LONG+.6))[...,None]
        m=self.side(b,shut);v=np.clip(.66+.24*w*k-.14*(1-k),.04,.97);x=np.linspace(.02,.98,n)[None];yield mat,piece(b,m,x,v);yield mat,piece(b-m*.03,-m,x,np.clip(v-.16,.03,.97))
        if edge:yield edge,uv(tube(b[-1]+m[-1]*.01,.028,3,closed=True),None,(.5,.95))
    # -------------------------------------------------------------- frame
    def bones(self,shut,metal,tip,joint='metal',over=1.03,r=.050,reach=.52):
        """Curved ribs with a small hinge on each stretcher, and the runner."""
        run=self.RUN[1 if shut else 0]
        for i in range(self.N):
            a=TAU*i/self.N;q=self.cloth(a,np.minimum(np.linspace(.03,over,13),1),shut,-.09);q[-1]+=unit(q[-1]-q[-3])*.26;yield metal,uv(tube(q,np.linspace(r*1.15,r*.85,13),5),None,(.40,.92));j=self.cloth(a,reach,shut,-.15);b=np.array([sin(a)*.27,run,-cos(a)*.27]);yield metal,uv(tube(np.linspace(b,j,3),r*.8,4),None,(.36,.88));yield joint,uv(orb(j,[.085]*3,6,4),None,(.45,.97));yield from tip(q[-1],unit(q[-1]-q[-3]),a)
        y=np.array([-.46,-.42,-.36,-.16,-.12,-.06,.06,.12,.46,.50,.60,.64]);yield turned(run+y,np.array([.17,.29,.31,.31,.24,.34,.34,.25,.25,.30,.30,.18]),joint)
    def finial(self,y,r,mat,sides=14):yield turned(np.asarray(y,float)+self.HUB,r,mat,sides)
def beads(q,r,mat,sides=6,rows=4,v=None):
    for k,p in enumerate(q):yield mat,orb(p,[r if np.isscalar(r) else r[k]]*3,sides,rows,True)
def droplet(p,r,mat):return mat,orb(p,[r*.62,r*1.25,r*.62],7,5,True)
def collar(y,r,mat,h=.10,n=14):return turned([y-h,y-h*.6,y+h*.6,y+h],[r-.08,r,r,r-.08],mat,n)
def shaft(U,mat,r=.16,y0=-1.9):y=np.linspace(y0,U.HUB-.08,9);return turned(y,0*y+r,mat,10)
def strand(a,b,sag,n):
    t=np.linspace(0,1,n)[:,None];return a+(b-a)*t+Y*(4*sag*t*(1-t))
def tassel(p,mat,cap,long=1.1,n=9,r=.040):
    yield cap,uv(orb(p,[.13,.15,.13],8,6),None,(.4,.95))
    for i in range(n):b=TAU*i/n;yield cord_(np.array([p+[.05*cos(b),.08,.05*sin(b)],p+[.12*cos(b),.52*long,.12*sin(b)],p+[.15*cos(b+.2),long,.15*sin(b+.2)]]),mat,r,4,(.4,.95))
def rosette(U,phi,s,shut,size,mat,core,seed=0,rings=((6,1.,.20),(5,.72,.55),(4,.42,1.0)),off=.05):
    """A flower sewn to the cloth: rings of cupped petals round a heart."""
    p,e,d,o=U.seat(phi,s,shut,off);t=np.linspace(0,1,5)[:,None];x=np.linspace(-1,1,5)[None]
    for k,(n,l,up) in enumerate(rings):
        for i in range(n):
            a=TAU*i/n+.5*k+seed;f=e*cos(a)+d*sin(a);g=np.cross(o,f);w=.62*l*size*sin(pi*(.10+.80*t))**.7*(1.15-.25*n/6);q=p+f*(l*size*t*(1-.42*up*t))[...,None]+g*(w*x)[...,None]+o*(size*(.10*k+.55*up*l*t**1.3+.12*(x*x)*t-.16*l*(t>.9)*(1-up)))[...,None];m=normals(q,False);m=m*np.sign((m*o).sum(-1,keepdims=True)+1e-9);u=.25+.22*x;v=.06+.90*t;yield mat,piece(q,m,u,v);yield mat,piece(q-m*.012,-m,u,np.clip(v-.18,.03,.97))
    yield core,orb(p+o*size*.22,[size*.13]*3,7,5,True)
def foliage(U,phi,s,shut,size,mat,turn,off=.03,fold=.35):
    """A leaf sewn beside a flower. The right half of a petal picture is its cloth."""
    p,e,d,o=U.seat(phi,s,shut,off);f=e*cos(turn)+d*sin(turn);g=np.cross(o,f);t=np.linspace(0,1,7)[:,None];x=np.linspace(-1,1,5)[None];w=.34*size*sin(pi*t**.75)**.85;q=p+f*(size*t)[...,None]+g*(w*x)[...,None]+o*(size*(.10*sin(pi*t)+fold*.3*abs(x)*w/size))[...,None];m=normals(q,False);m=m*np.sign((m*o).sum(-1,keepdims=True)+1e-9);yield mat,piece(q,m,.75+.22*x,.10+.82*t);yield mat,piece(q-m*.012,-m,.75+.22*x,np.clip(.02+.6*t,.03,.97))
def hook(mat,r=.27,wide=1.0,long=3.3,y0=-1.75,bend=1.12,sides=11,end=None):
    """A crook. Returns its line, so that work can sit on it."""
    t=np.linspace(0,1,31);b=pi*bend*np.clip((t-.52)/.48,0,1);q=np.stack([0*t,np.where(t<.52,y0+long*t/.52,y0+long+wide*sin(b)),np.where(t<.52,0,-wide*(1-cos(b)))],-1);R=np.interp(t,[0,.1,.5,.8,.95,1],[r*.85,r,r*1.05,r,r*.85,r*.62]) if end is None else np.interp(t,*end);return q,(mat,uv(tube(q,R,sides),None,(.35,.95)))
def swirl(p,r,mat,rings=3,wire=.03,turn=0.):
    """Rings of an armillary sphere."""
    a=np.linspace(0,TAU,25)
    for i in range(rings):
        b=pi*i/rings+turn;tilt=.35*i;e=np.array([cos(b),0,sin(b)]);f=np.array([-sin(b)*sin(tilt),cos(tilt),cos(b)*sin(tilt)]);yield cord_(p+(cos(a)[:,None]*e+sin(a)[:,None]*f)*r,mat,wire,5,(.4,.97),True)
def star(p,o,e,r,h,mat,points=5):
    """A small faceted star, thick in the middle."""
    d=np.cross(o,e);a=TAU*np.arange(2*points+1)/(2*points);k=np.where(np.arange(2*points+1)%2==0,r,r*.44);q=p+(sin(a)*k)[:,None]*e-(cos(a)*k)[:,None]*d
    for s in(1,-1):
        w=np.stack([np.broadcast_to(p+o*h*s,q.shape),q]);n=np.gradient(w[1],axis=0);f=np.cross(w[1]-w[0],n);f=unit(f+1e-9);f=f*np.sign((f*o*s).sum(-1,keepdims=True)+1e-9);yield mat,piece(w,np.stack([f,f]),np.linspace(0,1,len(a))[None],np.array([[.95],[.45]]))
def binding(U,mat,pin,at=.66,r=.86):yield from loop(U,at,mat,pin,r)
def pinned(metal,stone,size=1.):
    def pin(p):yield metal,uv(orb(p,[.24*size,.24*size,.08],12,6),None,(.4,.98));yield stone,orb(p+[0,0,-.07],[.14*size,.14*size,.09],10,6,True);yield from beads([p+[.24*size*cos(a),.24*size*sin(a),-.04] for a in np.linspace(0,TAU,9)[:-1]],.034,metal,5,3)
    return pin
def bowed(mat,size=.95):
    def pin(p):
        for _,m in bow(p+[0,0,-.02],(1,0,0),(0,1,0),(0,0,-1),size):yield mat,m
    return pin
def fold(phi,s,m):return .5
def shade(shut,hi=.36,open_=.46,mid=.12):return lambda phi,s,m:(open_+hi*m*.8 if not shut else open_-.10+(hi+.14)*m)+mid*bell(s-.55,.30)-.06*s
# ================================================================== 1 · a rose arbour
ROSE=Canopy(8,8.7,4.0,'dome',.115,.40,STEPS=10,FAT=.60,DIP=.75,round_=1.22)
def rosearbour(shut):
    U=ROSE;yield from U.surface(shut,'canopy','lining',shade(shut));yield from U.layer(shut,'sprigs',.30,.93,.030,8);yield from U.frill(shut,'frill',.965,.50,.10,5,'piping',.02,.16);yield U.rim(shut,'piping',.055,.965,.035)
    for i in range(U.N):
        a=TAU*i/U.N;yield 'piping',uv(tube(U.cloth(a,np.linspace(.06,.95,11),shut,.040),.038,4),None,(.45,.95))
        # A cluster over every rib, and single buds between them.
        for k,(b,s,z) in enumerate(((0,.875,.62),(.155,.905,.42),(-.155,.905,.42))):yield from rosette(U,a+b*TAU/U.N,s,shut,z,'petal','bead',.9*k+i,((6,1.,.20),(5,.72,.55),(4,.42,1.0)) if k==0 else ((5,1.,.28),(4,.60,.8)))
        for b,s,z,t in((.27,.915,.62,.15),(-.27,.915,.62,pi-.15),(.07,.775,.62,-1.15),(-.07,.775,.62,-1.99)):yield from foliage(U,a+b*TAU/U.N,s,shut,z,'petal',t)
        yield from rosette(U,a+.5*TAU/U.N,.945,shut,.30,'petal','bead',i,((5,1.,.35),(4,.60,.9)))
    for i in range(6):yield from rosette(U,TAU*(i+.25)/6,.055,shut,.42,'petal','bead',i,((5,1.,.25),(4,.6,.8)))
    yield from U.bones(shut,'metal',lambda p,d,a:beads([p+d*.06],.10,'bead',8,6))
def rosestick():
    U=ROSE;yield shaft(U,'shaft',.155);H=U.HUB;yield turned([H+.42,H+.36,H+.06,H-.06,H-.20,H-.42,H-.95],[.18,.34,.38,.44,.34,.17,.13],'metal')
    # The finial is a bud between three leaves.
    c=np.array([0,H-1.28,0]);yield 'petal',uv(orb(c,[.27,.42,.27],10,8),(.08,.42),(.25,.95))
    for i in range(4):
        a=TAU*i/4;t=np.linspace(0,1,7)[:,None];x=np.linspace(-1,1,5)[None];w=.17*sin(pi*(.12+.80*t));f=np.array([sin(a),0,-cos(a)]);g=np.array([cos(a),0,sin(a)]);q=np.array([0,H-.92,0])+f*(.10+.24*sin(pi*t*.62))[...,None]-Y*(.72*t)[...,None]+g*(w*x)[...,None];n=normals(q,False);n=n*np.sign((n*f).sum(-1,keepdims=True));yield 'petal',piece(q,n,.75+.22*x,.15+.75*t)
    # A handle of painted porcelain, waisted for the hand, with a rose on its foot.
    y=[-2.05,-1.95,-1.70,-1.35,-.80,-.10,.60,1.15,1.55,1.90,2.25,2.60,2.80,2.86];r=[.18,.27,.33,.29,.27,.31,.35,.32,.25,.30,.46,.42,.24,.01];yield turned(y,r,'porcelain',18)
    for h,w in((-2.02,.32),(-1.45,.34),(1.62,.33)):yield collar(h,w,'metal')
    for i in range(10):a=TAU*i/10;yield 'bead',orb([.355*sin(a),-1.45,-.355*cos(a)],[.045]*3,6,4,True)
    n=[(6,.62,.15),(5,.46,.55),(4,.26,1.)]
    for k,(m,l,up) in enumerate(n):
        for i in range(m):
            a=TAU*i/m+.5*k;f=np.array([sin(a),0,-cos(a)]);g=np.array([cos(a),0,sin(a)]);t=np.linspace(0,1,5)[:,None];x=np.linspace(-1,1,5)[None];q=np.array([0,2.72,0])+f*(l*t*(1-.4*up*t))[...,None]+g*(.55*l*sin(pi*(.1+.8*t))**.7*x)[...,None]+Y*(.08*k+.42*up*l*t**1.3+.05*x*x)[...,None];w=normals(q,False);w=w*np.sign((w*Y).sum(-1,keepdims=True)+1e-9);yield 'petal',piece(q,w,.25+.22*x,.06+.9*t);yield 'petal',piece(q-w*.012,-w,.25+.22*x,np.clip(.02+.6*t,.03,.97))
    yield 'bead',orb([0,2.98,0],[.09]*3,7,5,True)
    for _,m in bow(np.array([0,-2.45,-.24]),(1,0,0),(0,1,0),(0,0,-1),1.05):yield 'ribbon',m
# ================================================================== 2 · black Chantilly
CHANT=Canopy(10,9.1,3.5,'dome',-.085,.36,STEPS=8,FAT=.58)
def chantilly(shut):
    U=CHANT;yield from U.surface(shut,'canopy','lining',shade(shut,.30,.42));yield from U.layer(shut,'lace',.10,.985,.035,13);yield U.rim(shut,'cord',.045,.985,.045)
    yield from U.past(shut,1.55,'flounce',20,.02,.42,6,wave=.10);yield from U.past(shut,.80,'flounce',30,.05,.55,4,wave=.12)
    for i in range(U.N):
        a=TAU*i/U.N;yield 'cord',uv(tube(U.cloth(a,np.linspace(.05,.985,12),shut,.060),.034,4),None,(.45,.95));p,e,d,o=U.seat(a,.975,shut,.10)
        for s in(-1,1):
            for k in(0,1):b=np.array([p,p+e*s*(.24+.05*k)-d*(.20-.24*k)+o*.08,p+e*s*(.40+.04*k)+d*(.02+.20*k)+o*.04,p+e*s*.10+d*.05]);yield cord_(b,'ribbon',.050,5,(.35,.95))
        yield 'jet',orb(p+o*.07,[.12]*3,8,6,True)
    # Strings of jet between the ribs, longest in the middle.
    for i in range(U.N):
        for j in range(1,12):
            u=j/12;f=TAU*(i+u)/U.N;q,e,d,o=U.seat(f,.985,shut,.06);yield 'jet',orb(q+(d if shut else Y)*(.02+.34*sin(pi*u)),[.050]*3,5,4,True)
    def tip(p,d,a):yield 'metal',uv(orb(p,[.10]*3,7,5),None,(.4,.98));yield 'metal',uv(tube(np.array([p+[0,.06,0],p+[0,.30,0]]),.022,4),None,(.4,.9));yield droplet(p+[0,.56,0],.19,'jet')
    yield from U.bones(shut,'metal',tip)
def chantillystick():
    U=CHANT;yield shaft(U,'shaft',.150);H=U.HUB;yield turned([H+.44,H+.38,H+.10,H,H-.14,H-.30,H-.42,H-.56,H-1.05,H-1.12,H-1.24,H-1.32,H-1.70,H-1.72],[.17,.33,.40,.48,.40,.20,.27,.17,.12,.21,.21,.11,.05,.005],'metal')
    # Ebony, cut in eight long facets, over a ball of jet in a claw.
    y=np.linspace(-1.95,1.75,13)[:,None];a=np.linspace(0,TAU,41)[None];w=.27+.05*sin(pi*(y+1.95)/3.7);r=w*(.93+.07*abs(cos(4*a)));p=np.stack([r*sin(a),y+0*a,-r*cos(a)],-1);n=unit(p*[1,0,1]);yield 'handle',piece(p,n,a/TAU*.96+.02,.35+.55*abs(cos(4*a))**1.5+0*y)
    for h,b in((-1.98,.34),(-1.62,.36),(1.42,.35),(1.80,.36)):yield collar(h,b,'metal',.085)
    c=np.array([0,2.36,0]);yield 'jet',orb(c,[.47,.47,.47],14,10,True)
    for i in range(6):b=TAU*i/6;t=np.linspace(0,1,8);k=1.10*pi*t*.62;yield 'metal',uv(tube(np.stack([.50*sin(k+.45)*sin(b),1.86+.50*(1-cos(k+.2)),-.50*sin(k+.45)*cos(b)],-1),np.linspace(.075,.035,8),5),None,(.4,.97))
    yield from tassel(np.array([.34,-.98,-.10]),'ribbon','metal',1.35,10);k=np.linspace(0,1,9);yield 'ribbon',uv(tube(np.stack([.27+.07*k,-1.80+.82*k,-.05-.05*k],-1),.035,4),None,(.4,.9))
# ================================================================== 3 · swan down
SWAN=Canopy(10,8.6,3.9,'dome',-.06,.32,STEPS=8,FAT=.64,round_=1.30)
def plumes(U,shut,mat,at,size,count,lift,seed,back=False):
    """Feathers laid like tiles, all pointing to the rim."""
    r=np.random.default_rng(seed);t=np.linspace(0,1,7)[:,None];x=np.linspace(-1,1,5)[None]
    for i in range(count):
        p,e,d,o=U.seat(TAU*(i+r.uniform(-.2,.2))/count,at,shut,.05);z=size*r.uniform(.85,1.15);b=r.uniform(-.22,.22);f=d*cos(b)+e*sin(b);g=np.cross(o,f);h=lift*r.uniform(.8,1.2);w=.27*z*sin(pi*(.10+.84*t))**.6
        q=p+f*(z*t)[...,None]+g*(w*x)[...,None]+o*(h*sin(pi*.62*t)+.12*z*(1-x*x)*t*0+.05*z*abs(x))[...,None]+(0 if shut else Y*.18*z)*(t**2)[...,None];m=normals(q,False);m=m*np.sign((m*o).sum(-1,keepdims=True)+1e-9);u=.03+.92*abs(x);yield mat,piece(q,m,u,.03+.94*t);yield mat,piece(q-m*.012,-m,u,.03+.94*t)
def swan(shut):
    U=SWAN;yield from U.surface(shut,'canopy','lining',shade(shut,.30,.50));yield from U.layer(shut,'beading',.12,.84,.030,9)
    yield from plumes(U,shut,'feather',.93,1.55,64,.20,3);yield from plumes(U,shut,'feather',.85,1.35,56,.34,4);yield U.rim(shut,'cord',.055,.848,.13)
    for i in range(U.N):
        a=TAU*i/U.N;yield from beads(U.cloth(np.full(17,a),np.linspace(.10,.82,17),shut,.075),np.linspace(.040,.075,17),'pearl')
        for j in range(1,10):
            u=j/10;q,e,d,o=U.seat(TAU*(i+u)/U.N,.80,shut,.16);yield 'pearl',orb(q+(d if shut else d*.8+Y*.2)*(.50*sin(pi*u)),[.058]*3,6,4,True)
    yield from plumes(U,shut,'feather',.055,.95,12,.20,6)
    yield from U.bones(shut,'metal',lambda p,d,a:beads([p+d*.05],.115,'pearl',8,6))
def swanstick():
    U=SWAN;yield shaft(U,'shaft',.155);H=U.HUB;yield turned([H+.42,H+.36,H+.04,H-.10,H-.26,H-.46,H-.80,H-.92,H-1.02],[.17,.34,.42,.46,.34,.16,.13,.20,.14],'metal');yield 'pearl',orb([0,H-1.26,0],[.26]*3,12,9,True);yield turned([H-1.46,H-1.52,H-1.74,H-1.76],[.12,.12,.04,.005],'metal')
    # The handle is a swan's neck: up, over and down again to a small head.
    t=np.linspace(0,1,45);P=np.array([[0,-1.80,0],[0,-.70,.03],[0,.50,.06],[0,1.55,-.10],[0,2.35,-.62],[0,2.52,-1.25],[0,2.12,-1.74],[0,1.52,-1.70],[0,1.18,-1.52]]);k=np.linspace(0,1,len(P));from_=np.stack([np.interp(t,k,P[:,i]) for i in range(3)],-1)
    for _ in range(6):from_[1:-1]=(from_[:-2]+2*from_[1:-1]+from_[2:])/4
    r=np.interp(t,[0,.05,.30,.60,.82,.90,.96,1],[.24,.31,.30,.24,.185,.25,.25,.12]);yield 'handle',uv(tube(from_,r,12),None,(.42,.96));h=from_[-1];d=unit(from_[-1]-from_[-4]);yield 'beak',uv(tube(np.array([h-d*.02,h+d*.16,h+d*.36]),np.array([.13,.09,.02]),8,.75),None,(.35,.95));yield 'jet',orb(h-d*.03+[0,-.02,-.10],[.09,.05,.06],7,5,True)
    e=from_[-4]
    for s in(-1,1):yield 'jet',orb(e+[s*.225,0,-.02],[.035,.05,.05],6,5,True)
    for y,w in((-1.86,.33),(-1.55,.37)):yield collar(y,w,'metal',.08)
    # Folded wings lie along the grip.
    for s in(-1,1):
        for j in range(5):
            a=np.linspace(0,1,7)[:,None];x=np.linspace(-1,1,5)[None];w=.17*sin(pi*(.12+.8*a));ang=s*(.75+.23*j);R=.33+.035*(4-j)*0+.02*j;y=-1.38+.20*j+(1.45-.12*j)*a;b=ang+w*x/.32;q=np.stack([R*sin(b),y+0*x,-R*cos(b)+.05*ease((y+.7)/1.2)],-1);n=unit(q*[1,0,1]);yield 'feather',piece(q,n,.05+.85*abs(x),.05+.9*a)
    for _,m in bow(np.array([0,-2.35,-.24]),(1,0,0),(0,1,0),(0,0,-1),.95):yield 'ribbon',m
# ================================================================== 4 · two tiers of brocade
COURT=Canopy(8,8.9,3.7,'sweep',-.095,.30,HUB=-16.3,LONG=9.0,STEPS=10,FAT=.62)
UPPER=Canopy(8,4.9,2.1,'sweep',-.095,.18,HUB=-17.9,LONG=4.7,STEPS=6,RINGS=9,FAT=.50,RUN=(-16.4,-14.6))
def court(shut):
    U=COURT;V=UPPER;yield from U.surface(shut,'canopy','lining',shade(shut,.34,.40));yield from U.layer(shut,'brocade',.30,.80,.028,7);yield from V.surface(shut,'canopy','lining',shade(shut,.34,.46));yield from V.layer(shut,'brocade',.10,.74,.028,6)
    for W,s in((U,.82),(V,.76)):
        c=W.N*W.STEPS+1;phi=np.linspace(0,TAU,c)[None];q=W.cloth(phi,np.linspace(s,.985,4)[:,None],shut,.034);n=W.side(q,shut);w=abs((np.linspace(0,W.N*2,c)%2)-1)*.97+.015;yield 'border',piece(q,n,w[None],np.linspace(.03,.97,4)[:,None]);yield W.rim(shut,'cord',.050,s,.045);yield W.rim(shut,'cord',.070,1.,.02)
        yield from W.past(shut,.62 if W is U else .46,'fringe',30 if W is U else 18,.0,.04,3,steps=6)
        for i in range(W.N):a=TAU*i/W.N;yield 'cord',uv(tube(W.cloth(a,np.linspace(.05,.99,12),shut,.050),.044,4),None,(.45,.95));p,e,d,o=W.seat(a,s,shut,.10);yield 'metal',uv(orb(p,[.17]*3,8,6),None,(.4,.98));yield 'stone',orb(p+o*.10,[.11]*3,8,6,True)
    def tip(p,d,a):
        yield 'metal',uv(tube(np.array([p-d*.05,p+d*.20,p+d*.36-Y*.10,p+d*.40-Y*.30]),np.array([.075,.075,.055,.02]),6),None,(.4,.97));yield 'metal',uv(tube(np.array([p+[0,.02,0],p+[0,.28,0]]),.022,4),None,(.4,.9));yield from tassel(p+[0,.36,0],'fringe_silk','metal',.66,7,.034)
    yield from U.bones(shut,'metal',tip);yield from V.bones(shut,'metal',lambda p,d,a:beads([p+d*.04],.10,'stone',8,5),reach=.60)
def courtstick():
    U=COURT;yield shaft(UPPER,'shaft',.165);H=UPPER.HUB;yield turned([H+.42,H+.36,H+.08,H-.06,H-.22,H-.40,H-.52,H-.66,H-.95,H-1.02,H-1.10,H-1.30,H-1.55,H-1.57],[.18,.34,.42,.52,.42,.20,.30,.18,.13,.22,.22,.12,.05,.005],'metal',16);yield turned([U.HUB+.36,U.HUB+.30,U.HUB+.05,U.HUB-.05,U.HUB-.16],[.18,.36,.42,.36,.18],'metal')
    y=[-2.1,-2.0,-1.75,-1.5,-1.38,-1.1,-.60,.10,.70,1.10,1.25,1.45,1.70,1.95,2.20,2.50,2.70,2.78];r=[.18,.30,.38,.30,.24,.28,.31,.33,.31,.27,.24,.34,.40,.30,.26,.40,.30,.01];yield turned(y,r,'handle',18)
    for h,w in((-1.42,.30),(1.20,.30),(2.08,.32)):yield collar(h,w,'metal',.07)
    # Gilt ribbons climb the grip.
    for s in(0,pi):t=np.linspace(0,1,41);a=s+TAU*1.6*t;R=.345-.02*cos(TAU*t);yield 'metal',uv(tube(np.stack([R*sin(a),-1.25+2.35*t,-R*cos(a)],-1),.035,5),None,(.45,.97))
    for i in range(8):a=TAU*i/8;yield 'stone',orb([.385*sin(a),1.70,-.385*cos(a)],[.062]*3,7,5,True)
    yield 'metal',uv(orb([0,2.88,0],[.22,.16,.22],10,6),None,(.4,.98));yield 'stone',orb([0,3.10,0],[.17,.20,.17],10,8,True)
# ================================================================== 5 · a walking umbrella
WALK=Canopy(8,9.0,4.3,'dome',-.055,.24,HUB=-17.2,LONG=9.9,STEPS=9,FAT=.52,PINCH=.38,DIP=.18,round_=1.25)
def walk(shut):
    U=WALK;yield from U.surface(shut,'canopy','lining',shade(shut,.30,.44));yield from U.layer(shut,'check',.72,.94,.022,4,24);yield U.rim(shut,'piping',.050,.72,.03);yield U.rim(shut,'piping',.050,.94,.03);yield U.rim(shut,'piping',.060,1.,.01)
    for i in range(U.N):a=TAU*i/U.N;yield 'piping',uv(tube(U.cloth(a,np.linspace(.05,.99,12),shut,.030),.032,4),None,(.45,.95))
    # Stitches beside every seam.
    for i in range(U.N):
        for g in(-.018,.018):
            for s in np.linspace(.14,.96,26):p,e,d,o=U.seat(TAU*(i/U.N+g/ max(s,.2)*.8),s,shut,.022);yield 'thread',cord_(np.array([p-d*.055,p+d*.055]),'thread',.013,3)[1]
    # A round cap of leather over the crown.
    a=np.linspace(0,TAU,33)[None];s=np.linspace(.02,.15,4)[:,None];q=U.cloth(a,s,shut,.035);yield 'leather',piece(q,U.side(q,shut),.2+.6*(a/TAU),.35+2.*s);yield U.rim(shut,'leather',.035,.15,.035,4)
    def tip(p,d,a):yield 'metal',uv(tube(np.array([p-d*.16,p-d*.02,p+d*.10,p+d*.18]),np.array([.075,.085,.085,.03]),7),None,(.4,.98));yield 'metal',uv(orb(p+d*.20,[.075]*3,6,4),None,(.5,.98))
    yield from U.bones(shut,'metal',tip)
def walkstick():
    U=WALK;yield shaft(U,'shaft',.165);H=U.HUB;yield turned([H+.44,H+.38,H+.10,H-.04,H-.30,H-.42,H-1.70,H-1.78,H-2.05,H-2.12],[.18,.36,.42,.40,.24,.17,.13,.16,.12,.005],'metal');q,m=hook('handle',.285,1.02,3.45,-1.85,1.15);yield m
    # Knuckles of the cane, a silver collar and a cap on the end.
    for i in(4,9,14,19,23,27):t=unit(q[min(i+1,30)]-q[i-1]);yield 'handle',uv(tube(np.array([q[i]-t*.10,q[i]-t*.03,q[i]+t*.03,q[i]+t*.10]),np.array([.28,.325,.325,.28]),11),None,(.30,.85))
    for h in(-2.0,-1.72):yield collar(h,.355,'metal',.07)
    yield turned([-1.96,-1.88,-1.78],[.31,.33,.31],'metal');e=unit(q[-1]-q[-2]);yield 'metal',uv(tube(np.array([q[-1]-e*.34,q[-1]-e*.30,q[-1]+e*.04,q[-1]+e*.10]),np.array([.20,.235,.225,.08]),11),None,(.4,.98))
    # A strap with a small buckle.
    t=np.linspace(0,1,15);p=np.stack([.30+.20*sin(pi*t),-1.55+1.9*t,-.06+0*t],-1);yield 'leather',uv(tube(p,.055,6,.45),None,(.35,.85));yield 'metal',uv(tube(np.array([[.46,-.72,-.12],[.58,-.72,-.12],[.60,-.70,-.12],[.60,-.48,-.12],[.58,-.46,-.12],[.46,-.46,-.12],[.44,-.48,-.12],[.44,-.70,-.12],[.46,-.72,-.12]]),.028,5,closed=True),None,(.4,.97))
# ================================================================== 6 · butterfly wings
FLY=Canopy(8,8.8,3.6,'dome',.14,.46,STEPS=12,FAT=.56,DIP=.85,round_=1.10)
def papillon(shut):
    U=FLY;yield from U.surface(shut,'canopy','lining',shade(shut,.30,.46));yield from U.layer(shut,'wing',.12,.995,.026,12);yield U.rim(shut,'binding',.065,1.,.012)
    for i in range(U.N):
        a=TAU*i/U.N;yield 'binding',uv(tube(U.cloth(a,np.linspace(.05,.99,12),shut,.045),.040,4),None,(.45,.95));yield from beads(U.cloth(a+np.linspace(.10,.90,17)*TAU/U.N,.955,shut,.05),.045,'crystal',5,3)
        # A butterfly of silk and wire rests on every second rib.
        if i%2==0:yield from butterfly(U,a+.02,.70,shut,1.05,i)
    for k in range(3):yield from butterfly(U,TAU*(k/3+.06),.16,shut,.62,k)
    def tip(p,d,a):yield from beads([p+d*.04],.10,'crystal',8,6);yield droplet(p+[0,.30,0],.16,'crystal')
    yield from U.bones(shut,'metal',tip)
WING=(np.array([[.05,-.12],[.22,-.62],[.70,-1.02],[1.06,-.92],[1.0,-.45],[.55,-.08]]),np.array([[.06,.02],[.52,.04],[.86,.30],[.80,.66],[.52,.90],[.22,.52]]))
def butterfly(U,phi,s,shut,size,seed=0):
    p,e,d,o=U.seat(phi,s,shut,.10);b=.4*sin(3*seed+1);e,d=e*cos(b)+d*sin(b),d*cos(b)-e*sin(b);z=size*.62
    for w in WING:
        n=len(w);t=np.linspace(0,1,17);i=np.floor(t*n).astype(int)%n;f=(t*n%1)[:,None];A,B,C,D=(w[(i+k)%n] for k in(-1,0,1,2));q=.5*((2*B)+(C-A)*f+(2*A-5*B+4*C-D)*f*f+(3*B-A-3*C+D)*f**3);m=w[0]
        for g in(-1,1):
            r=np.array([0,.55,1.])[:,None,None];h=(m+(q-m)*r)*[g,1]*z;x=h[...,:1]*e*cos(.55)+h[...,1:]*d+o*(abs(h[...,:1])*sin(.55)*1.1+.02);N=normals(x,False);N=N*np.sign((N*o).sum(-1,keepdims=True)+1e-9);u=.5+.40*(q[:,0]-.5);v=.5+.42*q[:,1];uu=np.stack([.5+.40*(m[0]+(q[:,0]-m[0])*k-.5) for k in(0,.55,1)]);vv=np.stack([.5+.42*(m[1]+(q[:,1]-m[1])*k) for k in(0,.55,1)]);yield 'wings',piece(p+x,N,uu,vv);yield 'wings',piece(p+x-N*.015,-N,uu,vv);yield 'metal',uv(tube(p+x[-1],.020,4,closed=True),None,(.5,.97))
    yield 'metal',uv(tube(p+np.array([[0,-.50],[0,-.1],[0,.62]])@np.stack([e,d])*z+o*.06,np.array([.05,.075,.03])*size,6),None,(.4,.97));yield 'crystal',orb(p+d*(-.55*z)+o*.07,[.065*size]*3,6,5,True)
    for g in(-1,1):yield 'metal',uv(tube(p+np.array([[0,-.6],[g*.14,-.92],[g*.34,-1.12]])@np.stack([e,d])*z+o*.09,.013,3),None,(.5,.95))
def papillonstick():
    U=FLY;yield shaft(U,'shaft',.150);H=U.HUB;yield turned([H+.42,H+.36,H+.04,H-.08,H-.24,H-.44,H-1.0,H-1.10,H-1.20],[.17,.33,.40,.46,.32,.16,.12,.19,.12],'metal');yield 'crystal',orb([0,H-1.48,0],[.21,.32,.21],8,6,True);yield turned([H-1.74,H-1.80,H-1.98,H-2.0],[.10,.10,.03,.005],'metal')
    y=[-2.0,-1.9,-1.7,-1.3,-.6,.1,.8,1.4,1.7,1.80];r=[.17,.28,.32,.27,.28,.32,.33,.28,.24,.18];yield turned(y,r,'handle',16)
    for h,w in((-1.96,.33),(-1.52,.35),(1.62,.33)):yield collar(h,w,'metal',.08)
    # The foot is an open ring of two wings with a crystal between them.
    a=np.linspace(0,TAU,41);k=.62*(1+.22*abs(sin(a))**1.5);yield 'metal',uv(tube(np.stack([k*sin(a)*.95,2.52-.72*cos(a),0*a],-1),.085,8,closed=True),None,(.4,.98))
    for g in(-1,1):t=np.linspace(0,1,15);yield 'metal',uv(tube(np.stack([g*.50*sin(pi*t)**.8,1.85+1.32*t,0*t],-1),.045,6),None,(.45,.97));yield 'crystal',orb([g*.30,2.86,0],[.075]*3,7,5,True)
    yield 'crystal',orb([0,2.45,0],[.17,.24,.12],8,6,True)
    for _,m in bow(np.array([0,-2.40,-.23]),(1,0,0),(0,1,0),(0,0,-1),.92):yield 'ribbon',m
# ================================================================== 7 · the night sky
SKY=Canopy(12,9.0,3.8,'dome',-.07,.26,STEPS=6,FAT=.50,round_=1.24)
def sky(shut):
    U=SKY;yield from U.surface(shut,'canopy','lining',shade(shut,.26,.48));yield from U.layer(shut,'stars',.08,.90,.028,10,3,steps=6)
    c=U.N*6+1;phi=np.linspace(0,TAU,c)[None];q=U.cloth(phi,np.linspace(.90,.985,3)[:,None],shut,.034);w=abs((np.linspace(0,U.N*2,c)%2)-1)*.97+.015;yield 'zodiac',piece(q,U.side(q,shut),w[None],np.linspace(.04,.96,3)[:,None]);yield U.rim(shut,'cord',.045,.90,.045);yield U.rim(shut,'cord',.060,1.,.015)
    r=np.random.default_rng(12)
    for i in range(U.N):
        a=TAU*i/U.N;yield 'cord',uv(tube(U.cloth(a,np.linspace(.05,.89,10),shut,.036),.026,4),None,(.45,.95))
        for _ in range(3):p,e,d,o=U.seat(a+r.uniform(.15,.85)*TAU/U.N,r.uniform(.25,.85),shut,.05);yield 'crystal',orb(p,[r.uniform(.035,.06)]*3,6,4,True)
        p,e,d,o=U.seat(a+.5*TAU/U.N,1.,shut,.02);D=d if shut else Y;yield 'cord',cord_(np.array([p,p+D*(.36+.30*(i%2))]),'cord',.018,3)[1];yield from star(p+D*(.60+.30*(i%2)),unit(p*[1,0,1]),unit(np.cross(D,unit(p*[1,0,1]))),.25,.07,'metal')
    yield from U.bones(shut,'metal',lambda p,d,a:beads([p+d*.05],.10,'crystal',8,6))
def skystick():
    U=SKY;yield shaft(U,'shaft',.155);H=U.HUB;yield turned([H+.44,H+.38,H+.06,H-.06,H-.20,H-.40,H-.90,H-1.0],[.17,.34,.42,.48,.34,.17,.13,.20],'metal');s=np.array([0,H-1.62,0]);yield from swirl(s,.54,'metal',4,.034);yield 'crystal',orb(s,[.22]*3,12,9,True);yield 'metal',uv(tube(np.array([s+Y*.60,s-Y*.62,s-Y*.95]),np.array([.045,.045,.012]),6),None,(.4,.97))
    y=[-2.0,-1.9,-1.65,-1.2,-.5,.2,.9,1.35,1.55,1.62];r=[.17,.29,.33,.27,.28,.32,.32,.27,.24,.18];yield turned(y,r,'handle',16)
    for h,w in((-1.94,.34),(-1.48,.34),(1.50,.33)):yield collar(h,w,'metal',.08)
    # A crescent moon holds a star.
    a=np.linspace(-2.35,2.35,33);k=np.interp(np.linspace(-1,1,33),[-1,0,1],[.02,.215,.02]);k=.02+.20*cos(np.linspace(-1,1,33)*pi/2)**.9;yield 'metal',uv(tube(np.stack([.66*sin(a),2.32+.66*cos(a),0*a],-1),k,9,.80),None,(.4,.98));yield from star(np.array([0,2.12,0]),np.array([0,0,1.]),np.array([1.,0,0]),.30,.10,'metal');yield 'crystal',orb([0,2.12,-.10],[.07]*3,6,4,True);yield 'metal',cord_(np.array([[0,1.62,0],[0,1.86,0]]),'metal',.03,5)[1]
    for i in range(9):b=TAU*i/9;yield 'crystal',orb([.33*sin(b),-.10+.62*cos(3*b),-.33*cos(b)],[.045]*3,6,4,True)
    yield from tassel(np.array([.36,-.95,-.08]),'ribbon','metal',1.25,10);k=np.linspace(0,1,9);yield 'ribbon',uv(tube(np.stack([.27+.09*k,-1.74+.80*k,-.05-.03*k],-1),.034,4),None,(.4,.9))
# ================================================================== 8 · a birdcage of net
CAGE=Canopy(8,7.3,6.6,'cage',-.045,.10,HUB=-18.0,LONG=10.2,STEPS=9,FAT=.56,RINGS=17,RUN=(-11.8,-7.6))
def cage(shut):
    U=CAGE;c=U.N*U.STEPS+1;phi=np.linspace(0,TAU,c)[None]
    # Solid silk at the crown and at the hem, a wide window of net between them.
    for s0,s1,n in((.03,.30,6),(.76,1.,6)):s=np.linspace(s0,s1,n)[:,None];p=U.cloth(phi,s,shut);m=U.side(p,shut);w=U.swag(phi*U.N/TAU);v=np.clip(shade(shut,.30,.48)(phi,s,w),.03,.97);yield 'canopy',piece(p,m,phi/TAU*.96+.02,v);yield 'lining',piece(p-m*.05,-m,phi/TAU*.96+.02,np.clip(.36+.16*w+0*s,.03,.97))
    yield from U.layer(shut,'net',.28,.78,.0,12);yield from U.layer(shut,'hem',.77,.985,.03,5,16)
    for s in(.30,.76):yield U.rim(shut,'ribbon',.060,s,.03);yield U.rim(shut,'piping',.028,s-.012,.06);yield U.rim(shut,'piping',.028,s+.012,.06)
    yield from U.past(shut,.55,'edging',24,.01,.06,3);yield U.rim(shut,'piping',.050,1.,.012)
    for i in range(U.N):
        a=TAU*i/U.N;yield 'ribbon',uv(tube(U.cloth(a,np.linspace(.05,.99,16),shut,.035),.050,5,.6),None,(.45,.95));p,e,d,o=U.seat(a,.765,shut,.06)
        for _,m in bow(p+o*.03,e,d,o,.88):yield 'ribbon',m
        yield 'pearl',orb(p+o*.16,[.10]*3,8,6,True)
    yield from U.bones(shut,'metal',lambda p,d,a:beads([p+d*.04],.11,'pearl',8,6))
def cagestick():
    U=CAGE;yield shaft(U,'shaft',.150);H=U.HUB;yield turned([H+.42,H+.36,H+.04,H-.08,H-.24,H-.42,H-.56,H-.66],[.17,.34,.42,.46,.32,.17,.14,.22],'metal')
    # The ring at the top of a cage.
    a=np.linspace(0,TAU,29);yield 'metal',uv(tube(np.stack([.36*sin(a),H-1.08+.36*cos(a),0*a],-1),.065,7,closed=True),None,(.4,.98));yield 'pearl',orb([0,H-1.52,0],[.12]*3,8,6,True)
    y=[-2.0,-1.9,-1.62,-1.36,-1.2,-.5,.3,1.0,1.18,1.4,1.62,1.72];r=[.17,.29,.35,.29,.25,.28,.30,.27,.24,.33,.27,.18];yield turned(y,r,'handle',16)
    for h,w in((-1.94,.34),(-1.30,.33),(1.08,.32)):yield collar(h,w,'metal',.07)
    # Below the grip hangs a small cage with a bird.
    c0=np.array([0,2.38,0])
    for i in range(10):b=TAU*i/10;t=np.linspace(0,1,11);R=.50*sin(pi*(.04+.60*t))**.75;yield 'metal',uv(tube(np.stack([R*sin(b),1.74+1.22*t,-R*cos(b)],-1),.022,4),None,(.4,.95))
    for y,R in((2.20,.50),(2.96,.475)):b=np.linspace(0,TAU,29);yield 'metal',uv(tube(np.stack([R*sin(b),0*b+y,-R*cos(b)],-1),.034,5,closed=True),None,(.4,.97))
    yield turned([2.94,2.98,3.04,3.06],[.49,.50,.34,.005],'metal',16);yield 'bird',uv(orb(c0+[0,.18,0],[.15,.16,.24],10,7),None,(.35,.95));yield 'bird',uv(orb(c0+[0,.0,-.17],[.115]*3,8,6),None,(.45,.95));yield 'metal',uv(tube(np.array([c0+[0,.01,-.27],c0+[0,.03,-.38]]),np.array([.04,.008]),5),None,(.5,.95));yield 'bird',uv(tube(np.array([c0+[0,.16,.18],c0+[0,.10,.42]]),np.array([.09,.05]),6,.4),None,(.3,.8))
# ================================================================== 9 · tiers of ruffles
FLUFF=Canopy(10,8.5,3.9,'dome',-.04,.26,STEPS=6,FAT=.52,round_=1.28)
def petit(shut):
    U=FLUFF;yield from U.surface(shut,'canopy','lining',shade(shut,.26,.50))
    for k,(s,w,z) in enumerate(((.93,.98,.16),(.79,.96,.26),(.65,.90,.28),(.51,.84,.28),(.37,.78,.26),(.23,.72,.24))):yield from U.frill(shut,'frill' if k%2==0 else 'ruffle',s,w,z,4 if k<3 else 3,'edging',.03,.20,4)
    yield U.rim(shut,'ribbon',.070,.225,.05)
    for i in range(U.N):
        if i%2==0:
            p,e,d,o=U.seat(TAU*(i+.5)/U.N,.925,shut,.30)
            for _,m in bow(p,e,d,o,1.0):yield 'ribbon',m
            yield 'pearl',orb(p+o*.15,[.11]*3,8,6,True)
        yield from beads(U.cloth(TAU*(i+np.linspace(0,1,5)[:-1])/U.N,.215,shut,.12),.060,'pearl')
    yield from U.bones(shut,'metal',lambda p,d,a:beads([p+d*.05],.11,'pearl',8,6))
def petitstick():
    U=FLUFF;yield shaft(U,'shaft',.155);H=U.HUB;yield turned([H+.42,H+.36,H+.04,H-.08,H-.24,H-.42],[.17,.34,.42,.46,.32,.17],'metal')
    # The finial is a swirl of cream with a pearl on top.
    y=np.linspace(0,1,49);a=TAU*4*y;yield 'handle',uv(tube(np.stack([(.27*(1-y)+.02)*sin(a),H-.42-1.05*y,-(.27*(1-y)+.02)*cos(a)],-1),.150*(1-.65*y),7),None,(.45,.97));yield 'pearl',orb([0,H-1.58,0],[.13]*3,8,6,True)
    # Twisted like barley sugar, down to a wide ring with a ribbon.
    y=np.linspace(-1.75,1.55,49)[:,None];a=np.linspace(0,TAU,25)[None];r=.265+.055*cos(3*(a-2.6*y))+.02*sin(pi*(y+1.75)/3.3);p=np.stack([r*sin(a),y+0*a,-r*cos(a)],-1);yield 'handle',piece(p,normals(p,True)*np.sign((normals(p,True)*(p*[1,0,1])).sum()),a/TAU*.96+.02,.42+.45*cos(3*(a-2.6*y))**2)
    for h,w in((-1.92,.34),(-1.72,.36),(1.60,.35)):yield collar(h,w,'metal',.08)
    a=np.linspace(0,TAU,33);yield 'handle',uv(tube(np.stack([.62*sin(a),2.36+.62*cos(a),0*a],-1),.125,9,closed=True),None,(.42,.96))
    for i in range(12):b=TAU*(i+.5)/12;yield 'pearl',orb([.62*sin(b),2.36+.62*cos(b),-.13],[.050]*3,6,4,True)
    for _,m in bow(np.array([0,-2.42,-.24]),(1,0,0),(0,1,0),(0,0,-1),1.10):yield 'ribbon',m
# ================================================================== 10 · maple leaves
MAPLE=Canopy(9,9.1,3.3,'sweep',.17,.20,HUB=-17.1,LONG=9.6,STEPS=8,FAT=.58,DIP=1.0,point=True)
LOBES=np.array([[0,-1.0],[.13,-.66],[.36,-.74],[.33,-.42],[.80,-.52],[.66,-.24],[.96,-.06],[.52,.10],[.46,.36],[.10,.24]])
def maple(U,phi,s,shut,size,mat,turn,off=.05):
    """A maple leaf with raised veins, slightly curled."""
    p,e,d,o=U.seat(phi,s,shut,off);f=e*cos(turn)+d*sin(turn);g=np.cross(o,f);q=np.concatenate([LOBES,LOBES[::-1]*[-1,1]]);q=np.r_[q,q[:1]]*size;c0=np.array([0,-.10])*size;r=np.array([.02,.5,1.])[:,None,None];h=c0+(q-c0)*r;x=p+h[...,:1]*g+h[...,1:]*f*-1+o*(.10*size*(np.hypot(h[...,:1],h[...,1:])/size)**2+.02);n=normals(x,False);n=n*np.sign((n*o).sum(-1,keepdims=True)+1e-9);u=np.linspace(.03,.97,len(q))[None];v=np.array([[.25],[.62],[.92]]);yield mat,piece(x,n,u,v);yield mat,piece(x-n*.012,-n,u,v*.7)
    for k in((0,-.92),(.72,-.46),(-.72,-.46),(.84,-.05),(-.84,-.05)):w=np.array([[0,.24],[k[0]*.5,.10+(k[1]-.10)*.5],[k[0],k[1]]])*size*.94;yield 'cord',uv(tube(p+w[:,:1]*g-w[:,1:]*f+o*(.045+.10*size*(np.hypot(*w.T)/size)**2)[:,None],np.array([.020,.014,.006]),3),None,(.5,.95))
    yield 'cord',uv(tube(p+np.array([[0,.24],[.05,.55],[.02,.80]])[:,:1]*size*g-np.array([[0,.24],[.05,.55],[.02,.80]])[:,1:]*size*f+o*.04,.016,3),None,(.5,.95))
def autumn(shut):
    U=MAPLE;yield from U.surface(shut,'canopy','lining',shade(shut,.28,.46));yield from U.layer(shut,'veins',.10,.99,.022,10);yield U.rim(shut,'cord',.055,1.,.015)
    r=np.random.default_rng(31)
    for i in range(U.N):
        a=TAU*i/U.N;yield 'cord',uv(tube(U.cloth(a,np.linspace(.05,.99,12),shut,.035),.036,4),None,(.45,.95))
        for k,(b,s,z) in enumerate(((.5,.84,1.05),(.18,.70,.72),(.80,.62,.62),(.45,.50,.50))):yield from maple(U,a+(b+r.uniform(-.05,.05))*TAU/U.N,s+r.uniform(-.03,.03),shut,z,'leafa' if (i+k)%2 else 'leafb',r.uniform(.9,2.3))
        p,e,d,o=U.seat(a+.5*TAU/U.N,1.,shut,.02);D=d if shut else Y;yield 'berry',orb(p+D*.16,[.10]*3,7,5,True);yield 'berry',orb(p+D*.34+e*.05,[.075]*3,7,5,True)
    for k in range(5):yield from maple(U,TAU*k/5+.3,.10,shut,.62,'leafb' if k%2 else 'leafa',pi/2+.2*sin(k*3))
    yield from U.bones(shut,'metal',lambda p,d,a:beads([p+d*.04],.105,'berry',8,6))
def autumnstick():
    U=MAPLE;yield shaft(U,'shaft',.165);H=U.HUB;yield turned([H+.42,H+.36,H+.04,H-.10,H-.26,H-.44],[.18,.35,.43,.46,.30,.17],'metal')
    # An acorn on top.
    yield 'shaft',uv(orb([0,H-1.02,0],[.25,.40,.25],11,9),None,(.40,.97));yield turned([H-.42,H-.50,H-.72,H-.90,H-.92],[.14,.26,.33,.30,.22],'handle',14)
    # A gnarled branch, bent for the hand, with leaves growing at its end.
    t=np.linspace(0,1,41);q=np.stack([.05*sin(9*t)+.03*sin(21*t),-1.85+4.15*t+.0*t,.06*sin(7*t+1)-.95*ease((t-.62)/.38)**1.4],-1);R=.27+.03*sin(17*t)+.022*sin(41*t+1)-.09*ease((t-.8)/.2);yield 'handle',uv(tube(q,R,11),None,(.30,.92))
    for k,(i,s) in enumerate(((9,1),(17,-1),(27,1),(33,-1))):b=q[i];n=np.array([s*.9,.0,-.35]);yield 'handle',uv(tube(np.array([b+n*.16,b+n*.30,b+n*.40-Y*.08]),np.array([.13,.10,.05]),7),None,(.30,.92))
    for h,w in((-1.96,.35),(-1.72,.36)):yield collar(h,w,'metal',.08)
    class At:
        def __init__(s,p,e,d,o):s.f=(p,e,d,o)
        def seat(s,phi,at,shut,off):p,e,d,o=s.f;return p+o*off,e,d,o
    for p,n,z,m in((q[-2]+[.10,0,-.12],(.5,-.1,-.85),.62,'leafa'),(q[-5]+[-.16,.10,-.05],(-.9,.2,-.3),.50,'leafb'),(q[-3]+[0,.16,.0],(.1,.9,-.4),.46,'leafb')):
        o=unit(np.array(n));e=unit(np.cross(o,[0,.3,1.]));yield from maple(At(np.asarray(p),e,np.cross(o,e),o),0,0,0,z,m,1.2,.03)
    for k in range(4):yield 'berry',orb(q[-1]+[.12*sin(2*k),.06+.09*k,-.04*k],[.085]*3,7,5,True)
def tieof(U,mat,pin,at=.66,r=.86):return lambda:binding(U,mat,pin,at,r)
# ================================================================== paint
class Gore(Thread):
    """Needlework in the true shape of one gore: narrow at the crown, wide at the rim. Middle x = 0, y = way from the crown."""
    def __init__(s,res,W=7.,L=10.,s0=.1,s1=1.,seed=1):
        super().__init__(res,1.,1.,seed);y,x=np.mgrid[:res,:res]/res;k=s0+(s1-s0)*y;s.X=(x-.5)*W*k;s.Y=k*L;s.px=max(W,L*(s1-s0))/res*1.05
    def box(s,x0,y0,x1,y1):
        m=(s.X>=x0)&(s.X<=x1)&(s.Y>=y0)&(s.Y<=y1);r=np.where(m.any(1))[0];q=np.where(m.any(0))[0];return (slice(r[0],r[-1]+1),slice(q[0],q[-1]+1)) if len(r) and len(q) else None
def paint(kind,color='#ffffff',res=504,deep='#404040',lit='#ffffff',accent='#ffffff',petal='#ffffff'):
    name=kind[3:].replace('_vine','');y,x=np.mgrid[:res,:res]/res;rng,grain=grainy(res,700+sum(map(ord,name)));c,D,L,A,P=(rgb(q) for q in(color,deep,lit,accent,petal))
    def mix(img,col,m):return img+(col-img)*np.clip(m,0,1)[...,None]
    def out(img,al=255):return np.dstack((img,np.broadcast_to(np.asarray(al,float),x.shape))).clip(0,255).astype('uint8')
    def raised(img,m,col,hi):e=np.roll(m,(2,2),(0,1))-np.roll(m,(-2,-2),(0,1));img=img*(1-.34*np.clip(np.roll(m,(3,2),(0,1))-m,0,1))[...,None];img=mix(img,col,m);return mix(img,hi,np.clip(-e,0,1)*m*.8)
    def net(X,Y,k,t=.93):return np.maximum.reduce([abs(cos(pi*k*X)),abs(cos(pi*k*(X*.5+Y*.866))),abs(cos(pi*k*(X*.5-Y*.866)))])>t
    def worked(t,m):
        # Petals of close cloth, a paler cord round them and a shadow where the cord lies on the net.
        w=np.clip(np.maximum(t.silver,m-.95*(t.rose>.5)),0,1);img=ramp(np.clip(.40+.05*grain,0,1),[deep,color,lit]);img=mix(img,c*.78+D*.22,.9*(t.rose>.5)*(1-w));return mix(raised(img,w,c*.62+L*.38,L),L,.55*t.light)
    if name=='sprigs':
        t=Gore(res,6.8,9.6,.30,.93,3)
        for u,v,r,b in((0,7.6,.62,.2),(-1.35,6.5,.44,.9),(1.35,6.5,.44,.1),(0,5.3,.46,.5),(-.75,4.3,.30,.2),(.75,4.3,.30,.8),(0,3.4,.26,.1),(-1.9,8.0,.34,.3),(1.9,8.0,.34,.6)):
            t.flower(u,v,r,b,5)
            for k in range(3):t.leaf(u+.8*r*cos(b+2.1*k+.5),v+.8*r*sin(b+2.1*k+.5),b+2.1*k+.5,.95*r)
        for s in(-1,1):t.scroll(s*.2,7.2,-pi/2+s*.8,2.2,s*.8,.045,5);t.scroll(s*.2,5.0,-pi/2+s*.7,1.7,s*.9,.040,4);t.scroll(s*1.4,6.2,-pi/2-s*.2,1.5,-s*.9,.036,4)
        for _ in range(26):v=t.rng.uniform(3.2,8.7);t.dot(t.rng.uniform(-.34,.34)*v,v,.045,'light')
        return cutout(t,color,petal,lit)
    if name=='chant':
        # Lace for one gore: a bouquet at the rim, medallions up to the crown, all on fine net.
        t=Gore(res,5.8,9.8,.10,.985,5)
        for u,v,r,b in((0,8.2,.78,.1),(-1.25,8.65,.52,.5),(1.25,8.65,.52,.9),(-1.0,7.15,.42,.2),(1.0,7.15,.42,.7),(-2.2,8.9,.42,.3),(2.2,8.9,.42,.8),(0,5.6,.50,.4),(0,3.9,.36,.2),(0,2.6,.25,.1)):t.flower(u,v,r,b,6);t.flower(u,v,r*.5,b+.4,5)
        for s in(-1,1):
            t.scroll(s*.5,7.7,-pi/2+s*.55,2.9,s*.55,.060,7);t.scroll(s*1.7,8.2,-pi/2+s*.15,2.2,-s*.8,.050,5);t.scroll(s*.3,5.2,-pi/2+s*.6,1.6,s*1.0,.045,4);t.scroll(s*.25,3.6,-pi/2+s*.5,1.1,s*1.0,.036,3)
            for k in range(8):t.leaf(s*(.25+.23*k),9.25-.05*abs(k-4),-pi/2+s*.6,.34)
        X,V=t.X,t.Y;m=np.clip(np.maximum.reduce([t.silver,.9*(t.rose>.5),bell(V-9.50,.045),bell(V-9.30,.025)]),0,1);on=net(X,V,4.6,.93)|(m>.40)
        return out(worked(t,m),np.where(on,255,0))
    if name in('flounce','edging'):
        # Lace by the yard: one scallop to a repeat for the edging, two for the flounce.
        w,h=(4.6,3.1) if name=='flounce' else (1.6,1.3);t=Thread(res,w,h,9);n=2 if name=='flounce' else 1;u=t.X/w*n;low=h*(.80+.155*abs(sin(pi*u))**.7)
        for k in range(n+1):
            a=(k+.5)*w/n;r=h*.20;t.flower(a,h*.62,r,.3*k,6);t.flower(a,h*.62,r*.5,.7*k,5)
            for s in(-1,1):
                if name=='flounce':t.scroll(a+s*.3,h*.50,-pi/2+s*.8,1.3,s*.9,.05,5);t.leaf(a+s*.45,h*.78,s*.4+pi/2,.42);t.flower(a+s*w/n/2,h*.40,.26,.2)
                else:t.leaf(a+s*.24,h*.48,-pi/2+s*.7,.34)
        m=np.clip(np.maximum.reduce([t.silver,.9*(t.rose>.5),bell(t.Y-low+.05,.045),bell(t.Y-low+.18*h/3,.022),bell(t.Y-.07,.05),.8*bell(t.Y-.24,.025)]),0,1);on=(net(t.X,t.Y,5. if name=='flounce' else 7.,.93)|(m>.40))&(t.Y<low+.02)
        return out(worked(t,m),np.where(on,255,0))
    if name=='beading':
        # Strings of small pearls in lozenges with a drop in each.
        t=Gore(res,5.4,9.6,.12,.84,7)
        for j in range(9):
            v=1.4+.85*j
            for i in range(-3,4):
                u=(i+.5*(j%2))*.85
                if abs(u)>.29*v:continue
                for s in(-1,1):
                    for k in range(5):t.dot(u+s*.425*k/5,v+.85*k/5,.050,'silver');t.dot(u+s*.425*k/5-.012,v+.85*k/5-.014,.026,'light')
                t.crystal(u,v+.85,.085);t.leaf(u,v+1.02,pi/2,.30)
        return cutout(t,color,petal,lit)
    if name=='brocade':
        # A pomegranate between two bent leaves, one above the other.
        t=Gore(res,7.0,9.4,.30,.80,11)
        for v,r in((6.4,1.0),(4.4,.68),(3.1,.42)):
            for k in range(9):a=-pi/2+(k-4)*.33;t.stroke([[.0,v+.55*r],[.55*r*cos(a),v+.2*r+.5*r*sin(a)],[r*cos(a),v+r*sin(a)*1.05]],[.05*r,.13*r,.05*r],'rose' if k%2 else 'silver')
            t.stroke([[-.30*r,v+.1*r],[0,v-.35*r],[.30*r,v+.1*r],[0,v+.55*r],[-.30*r,v+.1*r]],[.05*r]*5)
            for q in range(6):t.crystal(.14*r*cos(q*1.05),v+.08*r+.17*r*sin(q*1.05),.05*r)
            for s in(-1,1):
                t.stroke([[s*.1*r,v+1.0*r],[s*.95*r,v+.75*r],[s*1.45*r,v-.05*r],[s*1.15*r,v-.75*r]],[.05*r,.16*r,.14*r,.03*r]);t.scroll(s*1.1*r,v+.7*r,s*.2+(0 if s>0 else pi),1.1*r,-s*1.1,.05*r,4);t.leaf(s*.3*r,v+1.05*r,pi/2-s*.7,.55*r)
        return cutout(t,color,petal,lit)
    if name=='border':
        t=Thread(res,6.,1.7,13);t.scroll(5.7,.55,2.75,2.7,.85,.075,7);t.scroll(5.6,1.25,3.45,2.4,-.95,.065,6);t.flower(3.0,.86,.42,.2,6);t.scroll(2.7,.7,3.0,1.8,-.9,.060,5);t.flower(.25,.86,.48,.5,8);t.flower(5.9,.86,.40,.1,8)
        for i in range(24):t.dot(.125+.25*i,.16,.055,'light');t.dot(.125+.25*i,1.54,.055,'light')
        m=np.clip(np.maximum.reduce([t.silver,.95*(t.rose>.5),t.light,bell(y-.03,.018),bell(y-.97,.018)]),0,1);return out(raised(ramp(np.clip(.5+.12*grain+.10*cos(TAU*90*y),0,1),[deep,color,color]),m,A+(P-A)*(t.rose*(1-t.silver))[...,None],L))
    if name=='fringe':
        n=14;u=(x*n)%1-.5;i=np.floor(x*n);tw=.5+.5*sin(TAU*(y*9+u*1.2));w=np.interp(y,[0,.12,.16,.22,.9,1],[.5,.5,.24,.40,.36,.30]);end=.93+.05*sin(i*2.4);on=(abs(u)<w)&(y<end);img=ramp(np.clip(.30+.50*sqrt_(1-(u/.5)**2)+.22*tw-.35*bell(y-.17,.03),0,1),[deep,color,lit]);return out(img,np.where(on,255,0))
    if name=='check':
        # Fine wool check with one bright line.
        u,v=x*2%1,y;t=.5+.5*cos(TAU*(90*x+90*y));f=lambda q:.55*((q>.12)&(q<.40))+.55*((q>.60)&(q<.88));img=c*np.ones((res,res,1));img=mix(img,D,f(u)*.9);img=mix(img,D,f(v)*.75);img=mix(img,A,(bell(u-.50,.025)+bell(v-.50,.030))*(.5+.4*t));img=mix(img,L,.6*(bell(u-.26,.018)+bell(v-.26,.022)));return out(img*(.93+.10*t+.03*grain)[...,None])
    if name=='wing':
        # The veins of a wing over one gore. They leave the cells open; pale spots stand in the dark margin.
        t=Gore(res,7.4,9.5,.12,.995,17)
        for k in range(-3,4):e=[k*.98,9.45];t.stroke([[0,1.1],[k*.18,3.4],[k*.46,6.0],e],[.09,.085,.085,.16])
        for k in range(-3,3):t.stroke([[k*.40,5.5-.25*abs(k+.5)],[(k+.5)*.42,5.05-.25*abs(k+.5)],[(k+1)*.40,5.5-.25*abs(k+.5)]],[.08,.10,.08]);t.stroke([[k*.92,8.75],[(k+.5)*.86,7.75+.2*(k%2)],[(k+1)*.92,8.75]],[.16,.12,.16])
        dark=t.silver;edge=ease((t.Y-8.55)/.35);m=np.maximum(dark,edge);dots=np.zeros_like(x)
        for k in range(-3,3):
            for dv,r in((8.95,.15),(9.27,.10)):q=np.hypot(t.X-(k+.5)*.96,(t.Y-dv)*1.1);dots=np.maximum(dots,ease((r-q)/.05))
        img=ramp(np.clip(.45+.12*grain+.25*sin(24*t.X+3*t.Y)*.3,0,1),[deep,color,color]);img=mix(img,P,dots);img=mix(img,L,.45*t.light);return out(img,np.where(m>.42,255,0))
    if name=='wings':
        X=(x-.5)/.40+.5;Q=(y-.5)/.42;d=np.hypot(X-.05,Q*1.05);a=np.arctan2(Q,X);r=d/np.where(Q<0,1.30,1.05);vein=np.zeros_like(x)
        for k in range(9):b=-1.35+k*.31;vein=np.maximum(vein,bell(sin(a-b)*d,.022)*(d>.08))
        img=ramp(np.clip(1.15-r*1.05+.05*grain,0,1),[color,petal,lit]);mar=ease((r-.70+.05*cos(9*a))/.06);img=mix(img,D,np.maximum(.85*vein,mar));sp=ease((.075-np.hypot((a*2.6)%1-.5,(r-.86)*3.0)*.35)/.03);img=mix(img,L,sp*mar);eye=np.hypot(X-.55,Q-.42);img=mix(img,A,ease((.17-eye)/.03));img=mix(img,D,ease((.09-eye)/.02));img=mix(img,L,ease((.035-np.hypot(X-.52,Q-.39))/.01));return out(img*(1+.05*sin(60*a))[...,None])
    if name=='stars':
        # Figures of stars joined by thin gold lines, with dust between them.
        t=Thread(res,18.,8.,41);F=[[(1.2,2.0),(2.4,2.7),(3.6,2.2),(4.6,3.2),(5.8,3.0),(6.4,4.2),(4.9,4.8),(4.6,3.2)],[(8.2,5.6),(9.0,4.6),(10.2,4.9),(11.2,4.0),(12.4,4.3)],[(10.2,4.9),(10.6,6.1),(11.8,6.6)],[(13.8,2.0),(14.9,2.9),(16.4,2.4),(16.9,3.7),(15.4,4.3),(14.9,2.9)],[(1.4,6.2),(2.6,5.6),(3.4,6.6),(4.9,6.4)],[(14.0,6.4),(15.4,5.8),(16.9,6.6)],[(8.0,1.8),(9.4,1.3),(10.8,2.2)]]
        for f in F:
            for a_,b_ in zip(f[:-1],f[1:]):t.stroke([a_,b_],[.035,.035])
            for i,p in enumerate(f):
                r=.26 if i%3==0 else .17
                for k in range(4):b=k*pi/2+.2;t.stroke([p,[p[0]+r*1.6*cos(b),p[1]+r*1.6*sin(b)]],[.09,.01]);b+=pi/4;t.stroke([p,[p[0]+r*.8*cos(b),p[1]+r*.8*sin(b)]],[.07,.01])
                t.dot(*p,r*.42,'light')
        for _ in range(330):u=t.rng.uniform(.2,17.8);v=t.rng.normal(4+1.6*sin(u*.7),1.1);t.dot(u,v,t.rng.uniform(.022,.055),'light' if t.rng.random()<.6 else 'silver')
        return cutout(t,color,petal,lit)
    if name=='zodiac':
        # The phases of the moon between two lines of beads.
        t=Thread(res,8.,1.3,5);img=ramp(np.clip(.5+.10*grain+.08*cos(TAU*80*(x+y)),0,1),[deep,color,color]);m=np.zeros_like(x)
        for i in range(8):
            u=.5+i;q=np.hypot(t.X-u,t.Y-.65);k=cos(pi*i/7);full=q<.33;edge=np.sqrt(np.clip(.33**2-(t.Y-.65)**2,0,None));lit_=full&((t.X-u)>edge*k);m=np.maximum(m,np.where(lit_,.95,0));m=np.maximum(m,bell(q-.345,.022))
            for s in(-1,1):t.crystal(i,.65+s*.17,.045)
            t.crystal(i,.65,.075)
        for i in range(48):t.dot((i+.5)/6,.10,.038,'light');t.dot((i+.5)/6,1.20,.038,'light')
        m=np.clip(np.maximum.reduce([m,t.silver,t.light]),0,1);return out(raised(img,m,A,L))
    if name=='net':
        t=Gore(res,5.6,11.,.28,.78,23)
        for j in range(6):
            v=3.7+.85*j
            for i in range(-2,3):
                u=(i+.5*(j%2))*1.05
                if abs(u)<.22*v:t.flower(u,v,.16,.3*i+j,5)
        m=np.clip(np.maximum(t.silver,.9*(t.rose>.5)),0,1);on=net(t.X,t.Y,3.6,.945)|(m>.4);return out(mix(ramp(np.clip(.5+.06*grain,0,1),[deep,color,lit]),L,.6*m),np.where(on,255,0))
    if name=='hem':
        # Garlands of small roses tied up with bows.
        t=Thread(res,3.2,2.5,29);q=np.linspace(0,1,9);t.stroke([[3.2*k,.55+.95*sin(pi*k)] for k in q],[.05]*9)
        for i,k in enumerate(q):t.flower(3.2*k,.55+.95*sin(pi*k),.26 if i%2 else .20,.4*i);t.leaf(3.2*k,.60+.95*sin(pi*k),pi/2+.8*(-1)**i,.36);t.leaf(3.2*k,.50+.95*sin(pi*k),-pi/2+.8*(-1)**i,.30)
        t.flower(1.6,.72,.30,.2,8)
        for s in(-1,1):t.scroll(1.6+.3*s,.7,s*.2+(0 if s>0 else pi),.8,s*1.1,.04,4)
        for i in range(12):t.crystal((i+.5)*3.2/12,2.22,.055)
        return cutout(t,color,petal,lit)
    if name=='veins':
        # A leaf: midrib and side veins with their small branches.
        t=Gore(res,6.6,9.6,.10,.99,37)
        t.stroke([[0,.9],[0,3.5],[0,6.5],[0,9.55]],[.05,.075,.085,.05])
        for j in range(9):
            v=7.7-.80*j
            for s in(-1,1):
                l=.29*(v+1.2);t.stroke([[0,v],[s*l*.35,v+.62],[s*l*.72,v+1.30],[s*l,v+1.62]],[.055,.045,.032,.012])
                for k in(.30,.52,.74):b=[s*l*k,v+1.72*k];t.stroke([b,[b[0]+s*.06,b[1]+.34],[b[0]+s*.16,b[1]+.62]],[.028,.020,.008]);t.stroke([b,[b[0]+s*.26,b[1]+.06],[b[0]+s*.46,b[1]+.20]],[.024,.016,.006])
        return cutout(t,color,petal,lit)
    raise ValueError('Unknown paint '+kind)
def sqrt_(a):return np.sqrt(np.clip(a,0,None))
# ================================================================== what the library reads
parts={}
for k_,f_,s_,U_,m_,p_,a_,r_ in(
 ('rosearbour',rosearbour,rosestick,ROSE,'ribbon',bowed('ribbon'),.66,.84),('chantilly',chantilly,chantillystick,CHANT,'ribbon',pinned('metal','jet'),.60,.84),('swan',swan,swanstick,SWAN,'ribbon',pinned('metal','pearl'),.60,.90),
 ('court',court,courtstick,COURT,'border',pinned('metal','stone',1.15),.55,.88),('walk',walk,walkstick,WALK,'leather',pinned('metal','metal',.9),.62,.74),('papillon',papillon,papillonstick,FLY,'binding',pinned('metal','crystal'),.52,.84),
 ('sky',sky,skystick,SKY,'zodiac',pinned('metal','crystal'),.60,.72),('cage',cage,cagestick,CAGE,'ribbon',bowed('ribbon',.9),.66,.80),('petit',petit,petitstick,FLUFF,'ribbon',bowed('ribbon',1.),.62,1.02),('autumn',autumn,autumnstick,MAPLE,'cord',pinned('metal','berry'),.62,.82)):
    parts[k_+'_stick']=s_;parts[k_+'_open']=(lambda f:lambda:f(0))(f_);parts[k_+'_closed']=(lambda f:lambda:f(1))(f_);parts[k_+'_tie']=tieof(U_,m_,p_,a_,r_)
def recipes():
    c=cloth_
    def p(kind,color,deep,lit,**k):return dict(kind='cp_'+kind,color=color,deep=deep,lit=lit,**k)
    def gem(a,b,l):return dict(kind='at_gem',color=a,deep=b,lit=l)
    def met(a='#c2a05a',b='#725525',l='#f0dba2'):return c(a,b,l,kind='at_plate')
    def flo(a,b,l,leaf):return dict(kind='at_petal',color=a,deep=b,lit=l,accent=leaf)
    S='satin';K='silk'
    T=dict(
     rosearbour=("Rose Arbour Parasol",dict(canopy=c('#f3e4dc','#c9a99e','#fffaf5','#ad8c82'),lining=c('#dfb3b4','#a87b80','#f7dcda','#8c6268'),sprigs=p('sprigs_vine','#7f9468','#47573a','#dfe7c4',petal='#cf7f8a'),frill=c('#ecc7c4','#b98a8b','#fdeae6','#9b6f72'),piping=c('#a9b58d','#6b774f','#dce5c6','#525d3b'),petal=flo('#d9737f','#8e2f40','#f8cfd0','#6f8a55'),bead=dict(kind='pearl',color='#f7efe2'),shaft=c('#efe7da','#b7a893','#fffdf7','#9b8c78'),porcelain=c('#f7f1ea','#c6b8ac','#ffffff','#ab9d92'),metal=met('#cda76a','#7d5c2f','#f6e2b5'),ribbon=c('#cd8089','#8c454f','#f0bcc0','#6f323c')),dict(canopy=K,lining=K,frill=K,piping=S,shaft='lacquer',porcelain='lacquer',ribbon=S,metal='metal')),
     chantilly=("Black Chantilly Parasol",dict(canopy=c('#c9b3a4','#8d7567','#ecdccf','#735d51'),lining=c('#b7958a','#7c5d55','#dfc3b8','#634841'),lace=p('chant_vine','#17151a','#050506','#5d5966'),flounce=p('flounce_vine','#17151a','#050506','#5d5966'),cord=c('#1e1b21','#09080a','#5c5763','#040405'),jet=gem('#1b1a22','#050508','#a8a9c0'),ribbon=c('#211d25','#0a090b','#655f6e','#050406'),shaft=c('#1d1718','#0a0707','#5e4f4e','#050303'),handle=c('#241a1a','#0c0808','#7b6361','#060404'),metal=met('#b9b4aa','#67625a','#f6f3ec')),dict(canopy=K,lining=K,cord=S,ribbon=S,shaft='lacquer',handle='lacquer',metal='metal')),
     swan=("Swan Lake Parasol",dict(canopy=c('#eef2f7','#b1bccb','#ffffff','#96a2b3'),lining=c('#c9d6e6','#8c9db4','#eef5fc','#73849c'),beading=p('beading_vine','#e6e2da','#a29d95','#ffffff',petal='#cfd9e8'),feather=dict(kind='at_feather_vine',color='#fafaf7',deep='#b9c0c9',lit='#ffffff'),cord=c('#dfe5ec','#a3aebb','#ffffff','#8894a3'),pearl=dict(kind='pearl',color='#f4f1ec'),shaft=c('#e9edf1','#a8b1bc','#ffffff','#8e98a5'),handle=c('#f8f8f5','#bcc3cb','#ffffff','#a1a9b3'),beak=c('#d9a24c','#8c5f20','#f7d99c','#6d4815'),jet=gem('#23222a','#08080b','#b9bbd0'),metal=met('#c3c7cd','#737a84','#ffffff'),ribbon=c('#bccde2','#7e93ae','#e9f2fb','#677c97')),dict(canopy=K,lining=K,cord=S,shaft='lacquer',handle='lacquer',beak='lacquer',ribbon=S,metal='metal')),
     court=("Two-Tier Court Umbrella",dict(canopy=c('#5a1f2b','#2c0b13','#93434f','#1c060b'),lining=c('#8d6a45','#54391f','#c6a477','#3e2914'),brocade=p('brocade_vine','#c9a45c','#7c5c2a','#f7e3ab',petal='#a05a3c'),border=p('border','#3b111b','#1b060b','#f6e2ab',accent='#c39b52',petal='#e4c788'),fringe=p('fringe_vine','#c8a259','#74551f','#f5dfa4'),fringe_silk=c('#c8a259','#7a5a24','#f3dc9f','#5b4217'),cord=c('#c9a65f','#7f6230','#f1dca9','#614920'),stone=gem('#8c1f35','#360711','#f7a9b4'),shaft=c('#43201a','#1f0c09','#86503f','#130705'),handle=c('#4a221b','#210d0a','#905849','#150705'),metal=met()),dict(canopy=S,lining=K,border=S,fringe_silk=S,cord=S,shaft='lacquer',handle='lacquer',metal='metal')),
     walk=("Malacca Walking Umbrella",dict(canopy=c('#2f4038','#141e19','#61786d','#0c130f'),lining=c('#8b8168','#544c39','#bfb498','#3f3829'),check=p('check','#54685c','#24332b','#c9c6a8',accent='#b58545'),piping=c('#a67a45','#654521','#d8b27d','#4b3216'),thread=c('#c8a672','#83643a','#efd9ae','#664c29'),leather=dict(kind='at_leather',color='#7a4c2b',deep='#3f2412',lit='#c48f63'),shaft=c('#3a2519','#1a0f09','#7b5a43','#100805'),handle=c('#a86f38','#5f3715','#e1ad6f','#46270d'),metal=met('#c4beb0','#6f6a5e','#faf7ee')),dict(canopy=K,lining=K,check='linen',piping=S,thread=S,leather='lacquer',shaft='lacquer',handle='lacquer',metal='metal')),
     papillon=("Papillon Parasol",dict(canopy=c('#e2935a','#a4552a','#fbd3a4','#7f3d1c'),lining=c('#f0c79b','#bb8a5b','#ffe9cd','#9b6e43'),wing=p('wing_vine','#2b1a1c','#120a0b','#8d6a5b',petal='#fbeeda'),binding=c('#2f1d1f','#130b0c','#775557','#0b0606'),wings=p('wings','#c4572f','#2a1719','#fdf1da',accent='#5a86b8',petal='#f0a658'),crystal=gem('#f1b06a','#a55a22','#fff3da'),shaft=c('#38221f','#180d0b','#7d5a52','#0f0706'),handle=c('#4b2c24','#22110d','#916556','#160a07'),metal=met('#cfa65c','#7e5b28','#f8e2ad'),ribbon=c('#c9683a','#83391b','#f1ae80','#672a12')),dict(canopy=K,lining=K,binding=S,wings=S,shaft='lacquer',handle='lacquer',ribbon=S,metal='metal')),
     sky=("Celestial Atlas Umbrella",dict(canopy=c('#1f2b52','#0b1128','#566aa6','#070a1a'),lining=c('#6d7bb0','#3a4577','#a9b6e0','#2a335c'),stars=p('stars_vine','#d6b873','#8a6c33','#fff6da',petal='#e9d6a4'),zodiac=p('zodiac','#141b38','#070a18','#fff3cf',accent='#d8b970'),cord=c('#c7a55e','#7c6030','#efdaa8','#5f4820'),crystal=gem('#dbe6ff','#7a92cf','#ffffff'),shaft=c('#1c2138','#0a0c18','#5b6489','#06070f'),handle=c('#232a49','#0d1020','#6b769f','#080a15'),metal=met(),ribbon=c('#33437a','#161f42','#7587c0','#0e142d')),dict(canopy=K,lining=K,zodiac=S,cord=S,shaft='lacquer',handle='lacquer',ribbon=S,metal='metal')),
     cage=("Birdcage Dome Parasol",dict(canopy=c('#d3dccb','#98a68c','#f2f7ec','#7e8c73'),lining=c('#eae4d2','#b7ad95','#fdfaf0','#9b917a'),net=p('net_vine','#f1efe4','#bdb9a8','#ffffff'),hem=p('hem_vine','#6f8661','#42533a','#eef2dc',petal='#cf8f8a'),edging=p('edging_vine','#f6f3e8','#c5bfad','#ffffff'),ribbon=c('#8fa783','#566b4c','#c9dabd','#425539'),piping=c('#f0ecdc','#b9b29c','#fffdf4','#9e9781'),pearl=dict(kind='pearl',color='#f5f0e4'),bird=c('#6f97b8','#3b5c78','#bfdcf0','#2b4559'),shaft=c('#e6e2d2','#a8a28d','#fdfbf1','#8d8773'),handle=c('#dfe5d6','#9fab92','#fafdf5','#86937a'),metal=met('#c9ad72','#7d6335','#f5e5ba')),dict(canopy=K,lining=K,ribbon=S,piping=S,bird=S,shaft='lacquer',handle='lacquer',metal='metal')),
     petit=("Sugar Ruffle Parasol",dict(canopy=c('#f0d4de','#c096a6','#fff1f5','#a47b8c'),lining=c('#e2bccb','#ad8293','#f8e2ea','#926a7b'),frill=c('#f7e2ea','#c8a2b1','#fffafc','#ac8696'),ruffle=c('#e9bccd','#b28094','#fae1ea','#96687c'),edging=c('#fdf6f3','#d2c1bc','#ffffff','#b8a6a1'),ribbon=c('#cf86a3','#8f4c68','#f2bfd1','#743a53'),pearl=dict(kind='pearl',color='#fbf3f0'),shaft=c('#fbf3ee','#cbbab2','#ffffff','#b19f97'),handle=c('#f8dfe6','#c69daa','#fffafb','#ab8290'),metal=met('#d9b48d','#8f6a48','#fbe7cf')),dict(canopy=K,lining=K,frill=K,ruffle=K,edging=S,ribbon=S,shaft='lacquer',handle='lacquer',metal='metal')),
     autumn=("Maple Bough Umbrella",dict(canopy=c('#b5622f','#6c3212','#e8a266','#50230b'),lining=c('#d9a45b','#97692c','#f5d69c','#7a5220'),veins=p('veins_vine','#8a3f1b','#53210b','#e9b477',petal='#c9803e'),cord=c('#6b3a1d','#3a1c0b','#a87046','#291206'),leafa=c('#b8321f','#661408','#ea8659','#490c04'),leafb=c('#d58a2b','#8a5010','#f8cf7c','#693a09'),berry=gem('#9c1f1d','#430807','#ffaa93'),shaft=c('#5b3a22','#2e1b0d','#997152','#1f1107'),handle=c('#6d472a','#372010','#ab8260','#261509'),metal=met('#a9824a','#5c4221','#e3c48c')),dict(canopy=K,lining=K,cord=S,leafa=S,leafb=S,shaft='lacquer',handle='lacquer',metal='metal')))
    return {k:dict(type='8-4',name=n,pieces=[dict(id=q,kind='canopies',part=k+'_'+q,bone='umbrella') for q in('stick','open','closed','tie')],materials=m,surfaces=s) for k,(n,m,s) in T.items()}

"""Twelve handbags of 3.0. Each is an asset of its own with the pieces body, handle, charm and strap; Purse.java knows their sizes and how they are carried.
The space is that of handbags.py: origin in the middle of the upper edge, x across, y down, the front looks to -z. Houses, prints and emblems are invented."""
import numpy as np
from numpy import sin,cos,pi
from .core import Mesh,join,orb,tube,unit
from .materials import rgb
from .atelier import grainy,ramp,ease,bell,uv,TAU
from .couturiere import Thread
from .modern import piece,cord_
from .handbags import _band,Panel,gusset,piping,stitches,ring,disc,plate,arcbar,axes,rounded,chainstrap,Flap,FRONT,normal,lines,pages,quilted,strips,LENGTH
BACK=(np.array([-1.,0,0]),np.array([0,1.,0]),np.array([0,0,1.]))
# ================================================================== paint
def _twin(v):return np.minimum(v%1,1-v%1)
def paint(kind,color='#ffffff',res=504,deep='#404040',lit='#ffffff',accent='#ffffff',petal='#ffffff',style=''):
    name=kind[3:].replace('_vine','');y,x=np.mgrid[:res,:res]/res;rng,grain=grainy(res,5200+sum(map(ord,name+style)));c,D,L,A,P=(rgb(q) for q in(color,deep,lit,accent,petal))
    def out(img,al=255):return np.dstack((img,np.broadcast_to(np.asarray(al,float),x.shape))).clip(0,255).astype('uint8')
    def mix(img,col,m):return img+(col-img)*np.clip(m,0,1)[...,None]
    if name in('chevron','diagonal'):
        # Padded channels with a seam in every hollow. chevron: one V across the whole picture, four channels high.
        s=4*y-3*(1-abs(2*x-1)) if name=='chevron' else 4*x+4*y;d=_twin(s);puff=abs(sin(pi*s))**.60;light=.70+.34*puff+.10*bell((s%1)-.36,.16);hollow=np.exp(-(d/.045)**2)
        if style=='velvet':
            # The nap shines where the channel turns away from the eye.
            n=_band(res,rng,60,110);m=_band(res,rng,5,14);img=c*(light*(.86+.05*n+.07*m))[...,None];img=mix(img,L,.62*bell((s%1)-.20,.10)+.34*bell((s%1)-.86,.07)+.10*np.clip(m,0,2))
        else:
            n=_band(res,rng,62,96);cr=np.exp(-(n/.30)**2);img=c*(light*(1.03-.09*cr)+.012*grain)[...,None];img=mix(img,L,(.42 if style=='gloss' else .20)*bell((s%1)-.34,.085)*(1-.3*cr))
        img=img*(1-.46*hollow)[...,None];run=x*(34 if name=='chevron' else 22);on=np.exp(-(d/.018)**2)*ease(np.clip((.38-abs(run%1-.5))/.1,0,1));return out(mix(img,P,.70*on))
    if name=='croc':
        # One hide: broad plates down the middle (x = 0), small round scales towards the sides.
        X=(x+.5)%1-.5;Rr=15;yy=y*Rr+.10*sin(TAU*X*2)+.06*sin(TAU*(3*X+y));best=np.full((res,res),9.);two=best.copy();who=np.zeros((res,res));k=0;E=np.array([0,.085,.175,.235,.285,.33,.372,.41,.446,.48,.515])
        for j in range(Rr):
            half=j%2
            for sg in(-1,1):
                ed=E+rng.uniform(-.010,.010,len(E));ed[0]=0 if half==0 else -.045
                if half==0:ed=ed+np.r_[0,np.full(len(E)-1,.030)*np.linspace(1,.3,len(E)-1)]
                for a,b in zip(ed[:-1],ed[1:]):
                    cx=sg*(a+b)/2;w=(b-a)/2;cy=j+.5+rng.uniform(-.10,.10);dx=abs(X-cx)/w;dy=abs((yy-cy+Rr/2)%Rr-Rr/2)/rng.uniform(.46,.52);p=3.4 if a<.17 else 2.5
                    if half and a<0 and sg>0:continue
                    if half and a<0:dx=abs(X)/(ed[1]);
                    q=(dx**p+dy**p)**(1/p);m=q<best;two=np.where(m,best,np.minimum(two,q));who=np.where(m,k,who);best=np.minimum(best,q);k+=1
        gap=np.clip((two-best)/.42,0,1)*np.clip((1.22-best)/.22,0,1);dome=ease(gap)**.8;tone=rng.uniform(.86,1.10,k)[who.astype(int)];w=_band(res,rng,10,26);cr=_band(res,rng,60,110)
        img=ramp(np.clip(.06+.62*dome*tone+.045*w+.02*cr,0,1),[deep,color,color,lit]);g=np.roll(dome,(4,3),(0,1))-np.roll(dome,(-4,-3),(0,1));img=mix(img,L,np.clip(-g,0,1)*.50+.10*np.clip(w-.9,0,1)*dome);img=img*(1-.34*np.clip(g,0,1))[...,None];return out(img)
    if name=='pebble':
        n=_band(res,rng,46,80);m=_band(res,rng,24,44);cr=np.exp(-(n/.32)**2)*.8+np.exp(-(m/.18)**2)*.4;img=c*(1.03-.15*cr+.05*np.roll(cr,(2,2),(0,1))+.012*grain)[...,None];return out(mix(img,L,.12*np.clip(n-.9,0,1)))
    if name=='denim':
        # Indigo twill with a woven garden: tendrils that end in buds.
        tw=.5+.5*cos(TAU*(63*x+63*y));sl=_band(res,rng,40,90);img=mix(c*(.88+.05*sl)[...,None]*np.ones((res,res,1)),L,.20*tw+.06*np.clip(sl,0,2));t=Thread(res,12.,12.,77)
        for i in range(3):
            for j in range(3):
                u,v=2+4*i+2*(j%2),2+4*j;s=1 if (i+j)%2 else -1;t.flower(u%12,v,.78,.3*i+j,6);t.flower(u%12,v,.36,.5*j,5)
                for k in range(4):b=k*pi/2+.5*s;t.scroll((u+.8*cos(b))%12,(v+.8*sin(b))%12,b,2.3,s*.85,.16,4)
        for sx in(-12,0,12):pass
        m=np.clip(np.maximum(t.silver,.55*t.rose*(.5+.5*cos(TAU*(63*x-63*y)))),0,1);edge=np.clip(m-np.minimum(np.roll(m,(2,1),(0,1)),np.roll(m,(-2,-1),(0,1))),0,1);weave=.5+.5*cos(TAU*(63*x-63*y));img=mix(img,A*(.86+.16*weave)[...,None],.90*m);return out(img*(1-.28*edge)[...,None])
    if name=='canvas':
        # Coated canvas: acorns and oak leaves in a lattice.
        g=_band(res,rng,70,120);cross=.5+.25*cos(TAU*84*x)+.25*cos(TAU*84*y);img=c*(.95+.05*cross+.025*g)[...,None];pat=np.zeros_like(x);hi=np.zeros_like(x)
        for j in range(6):
            for i in range(4):
                cx=(i+.5*(j%2)+.25)/4;cy=(j+.5)/6;dx=((x-cx+.5)%1-.5)*12;dy=((y-cy+.5)%1-.5)*12
                if (i+j)%2:
                    nut=np.hypot(dx/.42,(dy-.12)/.62)<1;cap=(np.hypot(dx/.52,(dy+.36)/.30)<1)&(dy<-.16);stem=(abs(dx-.05)<.055)&(dy<-.60)&(dy>-.92);pat=np.maximum(pat,(nut&(dy>-.10)|cap|stem)*1.);hi=np.maximum(hi,nut*bell(dx+.16,.07)*(dy>0)*(dy<.5)+cap*(cos(26*dx)*cos(26*dy)>.5)*.8)
                else:
                    a=.7*(1 if j%4<2 else -1);u=dx*cos(a)+dy*sin(a);v=-dx*sin(a)+dy*cos(a);w=.36*np.sqrt(np.clip(1-(v/.86)**2,0,1))*(.72+.28*cos(v*13));pat=np.maximum(pat,((abs(u)<w)|((abs(u)<.045)&(v>.7)&(v<1.12)))*1.);hi=np.maximum(hi,(abs(u)<.03)*(abs(v)<.8)+bell((v+abs(u)*.8)*3.2%1-.5,.10)*(abs(u)<w)*.8)
        lat=np.maximum(bell(_twin(2*x*2+3*y*1.),.016),bell(_twin(2*x*2-3*y*1.),.016));return out(mix(mix(mix(img,A,.55*lat*(1-pat)),A,.92*pat),D,.72*np.clip(hi,0,1)*pat))
    if name=='rope':
        s=(x*10+y*1.6)%1;return out(ramp(np.clip(.15+.9*np.sqrt(np.clip(1-(2*s-1)**2,0,1))*np.clip(1.2-1.1*abs(2*y-1)**2,.2,1),0,1),[deep,color,lit]))
    raise ValueError('Unknown paint '+kind)
# ================================================================== construction
def tri(x,w):return abs(np.asarray(x,float))/w
def chevrons(f,W,x0,x1,y0,y1,mat,h,puff,hint,oy=0.,fade=None,n=6):
    """One V across the bag, point down. W: half the width of the picture."""
    ty=4*h
    def g(x,y):
        s=(y-oy)/h-3*(1-abs(x)/W);d=puff*abs(sin(pi*s))**.60
        if fade:d=d*fade(x,y)
        return f(x,y)+normal(f,x,y,hint)*d[...,None]
    return pages(g,np.unique(np.r_[lines(x0,0,W/12,0.),lines(0,x1,W/12,0.)]),lines(y0,y1,h/n,oy),mat,2*W,ty,-W,oy,hint)
def channels(f,x0,x1,y0,y1,mat,w,h,puff,hint,oy=0.,fade=None,n=7):
    def g(x,y):
        d=puff*abs(sin(pi*(x/w+(y-oy)/h)))**.60
        if fade:d=d*fade(x,y)
        return f(x,y)+normal(f,x,y,hint)*d[...,None]
    return pages(g,lines(x0,x1,w/n,0.),lines(y0,y1,h/n,oy),mat,4*w,4*h,0.,oy,hint)
def tiled(f,x0,x1,y0,y1,mat,t,hint,n=8,ox=0.,oy=0.):return pages(f,lines(x0,x1,min(t/n,.42),ox),lines(y0,y1,min(t/n,.42),oy),mat,t,t,ox,oy,hint) if abs(t/.42%1)<1e-6 else pages(f,lines(x0,x1,t/max(n,round(t/.40)),ox),lines(y0,y1,t/max(n,round(t/.40)),oy),mat,t,t,ox,oy,hint)
def plain(f,x0,x1,y0,y1,mat,hint,v=.58,cols=25,rows=17,dv=.12):
    """Smooth leather with a soft broad light."""
    x,y=np.meshgrid(np.linspace(x0,x1,cols),np.linspace(y0,y1,rows));p=f(x,y);n=normal(f,x,y,hint);a=np.linspace(-1,1,cols)[None];b=np.linspace(-1,1,rows)[:,None];return mat,piece(p,n,np.linspace(.47,.53,cols)[None],np.clip(v+dv*(np.exp(-((a+.35)/.5)**2)-.45)-dv*.7*b,.04,.97))
def fader(P,k=.26):return lambda x,y:np.clip(P.edge(np.clip(x,-P.wide(y),P.wide(y)),y)/k,0,1)**.6
def flapfade(L,k=.24):return lambda x,s:np.clip(L.edge(np.clip(x,-L.wide(s),L.wide(s)),s)/k,0,1)**.6
def lid(W,D0,mat,y=.10):x=np.linspace(-W+.02,W-.02,3);return mat,piece(np.stack([np.stack([x,0*x+y,0*x-D0+.03],-1),np.stack([x,0*x+y,0*x+D0-.03],-1)]),np.array([0,-1.,0]),np.linspace(.1,.9,3)[None],np.full((2,1),.18))
def inset(P,off,y0,n=61):
    """The line at a distance inside the outline, on the surface."""
    q,m=P.outline(n,y0,off);return P(q[:,0],q[:,1])
def sewn(P,off,y0,thread,lift=.02,**k):p=inset(P,off,y0);n=np.array([0,0,P.side*1.]);return stitches(p+n*lift,n,thread,**k)
def bezel(c,ax,w,h,r,wire,mat,sides=7,prong=None,squash=.8):
    """An open frame with round corners, as for a buckle."""
    e,d,o=ax;q=rounded(w,h,r,6);q=np.r_[q,q[:1]];p=np.asarray(c)+q[:,:1]*e+q[:,1:]*d;yield mat,uv(tube(p,wire,sides,squash,closed=True),None,(.36,.97))
    if prong is not None:yield mat,uv(tube(np.asarray(c)+np.array([[-w*1.02,0],[-w*.3,0],[w*.5,0],[w*1.08,0]])[:,:1]*e*prong[0]+np.array([[-w*1.02,0],[-w*.3,0],[w*.5,0],[w*1.08,0]])[:,:1]*0+np.array([.02,.075,.07,.045])[:,None]*o if prong[1]==0 else np.asarray(c)+np.linspace(-h*1.02,h*1.08,4)[:,None]*d+np.array([.02,.075,.07,.045])[:,None]*o,wire*.62,6),None,(.4,.97))
def feet(P,mat,x,z,r=.11):
    for a in(-x,x):
        for b in(-z,z):yield mat,orb([a,P.H+.05,b],[r,r*.7,r],10,5)
def eyelets(L,W,D0,metal,dark,x=None):
    x=W-.62 if x is None else x
    for s in(-1,1):
        X,S=np.array([s*x]),np.array([L.top-D0*.42]);e=L(X,S)[0];o=normal(L,X,S,L.hint)[0];A=axes(o,(0,0,1.));yield from ring(e+o*.03,A,.175,.052,metal);yield from disc(e+o*.022,A,.15,dark,.12,12)
def sidering(x,y,metal,cloth,z=0.):
    """A loop of leather and a ring at each side, where a strap is clipped on."""
    for s in(-1,1):yield cloth,uv(tube(np.array([[s*(x-.24),y+.42,z],[s*(x-.10),y+.16,z],[s*(x-.02),y+.02,z],[s*(x-.10),y-.06,z],[s*(x-.24),y+.06,z]]),.085,7,.45),None,(.4,.9));yield from ring([s*x,y-.06,z],(np.array([1.,0,0]),np.array([0,1.,0]),np.array([0,0,1.])),.155,.042,metal,16);yield metal,orb([s*(x-.15),y+.30,z-.08],[.05]*3,6,4)
def leatherstrap(mat,edge,wide=.20,thread=None,thick=.045):
    """A flat strap with turned edges and a row of stitches on either side."""
    m=193;y=np.linspace(0,LENGTH,m);x=np.linspace(-1,1,5)
    for g in(1,-1):
        p=np.stack(np.broadcast_arrays(x[:,None]*wide,y[None],g*thick*(1-.5*x[:,None]**4)),-1);n=unit(np.stack(np.broadcast_arrays(.35*x[:,None]**3,0*y[None],g*1.),-1));v=np.clip(.62-.16*x[:,None]**2+.05*sin(1.7*y)[None]-(g<0)*.10,.05,.95)
        for k in range(0,m-1,48):yield mat,piece(p[:,k:k+49],n[:,k:k+49],np.linspace(.01,.99,p[:,k:k+49].shape[1])[None],v[:,k:k+49])
    for s in(-1,1):yield edge,uv(tube(np.stack([0*y+s*wide,y,0*y],1),.042,5),None,(.4,.9))
    if thread:
        for s in(-1,1):yield from stitches(np.stack([0*y+s*wide*.70,y,0*y+thick*.95],1),(0,0,1.),thread,.13,.085,.014,.006,.85)
def chain(metal,link=.50,wide=.185,wire=.060,sides=6,seg=12,x=0.,flat=True):
    """A curb chain without leather. The links lie flat and lock into one another."""
    n=int(LENGTH/link);a=np.linspace(0,TAU,seg+1);b=np.linspace(0,TAU,sides+1);R=link*.74;out=[]
    for i in range(n):
        y=(i+.5)*link;s=(1 if i%2 else -1) if not flat else 1;k=.72;u=np.array([cos(k),0,s*sin(k)]);w=np.array([-s*sin(k),0,cos(k)]);t=np.array([0,1.,0]);r=(np.sign(cos(a))*abs(cos(a))**.8)[:,None]*t*R+sin(a)[:,None]*u*wide;d=unit(cos(a)[:,None]*t*wide+sin(a)[:,None]*u*R);N=cos(b)[:,None,None]*d[None]+sin(b)[:,None,None]*w;out.append(piece(np.array([x,y,0])+r[None]+wire*N,N,np.linspace(0,1,seg+1)[None],np.linspace(.42,.97,sides+1)[:,None]))
    yield metal,join(out)
def rolled(mat,thread,xs,foot,top,z,r=.145,shape=.60,patch=None,rings=None,P=None):
    """A handle of rolled leather over the bag. xs: half the distance of its feet, foot: how far they reach down, top: height above the edge."""
    t=np.linspace(0,1,41);x=cos(pi*(1-t));q=np.stack([np.sign(x)*abs(x)**.70*xs,-top*sin(pi*t)**shape,z*(1-.45*sin(pi*t))],1)
    if foot>0:a=np.stack([np.full(6,-xs),np.linspace(foot,.06,6),np.linspace(z*1.06,z,6)],1);q=np.concatenate([a,q[1:-1],a[::-1]*[-1,1,1]])
    k=np.linspace(0,1,len(q));R=np.interp(k,[0,.10,.18,.82,.90,1],[.62*r,.9*r,r,r,.9*r,.62*r]);yield mat,uv(tube(q,R,10),None,(.32,.93));T=unit(np.gradient(q,axis=0));o=unit(np.cross(T,[0,0,1.]));o*=np.where((o*(q-[0,0,q[len(q)//2,2]])).sum(1)>0,-1,1)[:,None]
    if thread:yield from stitches((q+o*R[:,None])[4:-4],o[4:-4],thread,.10,.06,.013,.006,.85)
def ovalpatch(P,x,y,w,h,mat,thread,rivet=None):
    c=P(np.array([x]),np.array([y]))[0];A=(np.array([1.,0,0]),np.array([0,1.,0]),np.array([0,0,P.side*1.]));a=np.linspace(0,TAU,25)[:-1];d=np.stack([w*cos(a),h*sin(a)],1);yield from plate(c+A[2]*.01,A,d,.05,mat,.92,.62)
    if thread:q=np.r_[d,d[:1]]*.78;yield from stitches(c+q[:,:1]*A[0]+q[:,1:]*A[1]+A[2]*.062,A[2],thread,.075,.05,.012,.004,.85)
    if rivet:yield rivet,orb(c+A[2]*.06,[.055,.055,.035],8,5)
def zipper(q,up,metal,tape,pull=None,each=.085):
    """Teeth along a line, the tape on both sides and a slider."""
    q=np.asarray(q,float);L=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()];s=np.arange(each,L[-1]-each,each);p=np.stack([np.interp(s,L,q[:,i]) for i in range(3)],-1);one=orb([0,0,0],[.034,.026,.062],5,3);M=[]
    for i,c in enumerate(p):v=one.vertices.copy();v[:,:3]+=c+[0,0,.026*(1 if i%2 else -1)];M.append(Mesh(v,one.faces))
    yield metal,join(M);w=np.array([-.24,-.08,0,.08,.24])[:,None];P=q[None]+np.stack(np.broadcast_arrays(0*w,.03+0*w,w),-1);yield tape,piece(P,np.broadcast_to(up,P.shape),np.linspace(.02,.98,len(q))[None],np.array([.42,.52,.30,.52,.42])[:,None])
    if pull is not None:
        c=np.array([np.interp(pull*L[-1],L,q[:,i]) for i in range(3)]);yield metal,orb(c+[0,-.05,0],[.13,.07,.10],8,5);yield from ring(c+[.02,.05,-.15],axes((0,-.2,-1.)),.085,.026,metal,12);yield metal,uv(tube(c+np.array([[.02,.13,-.17],[.03,.36,-.26],[.03,.62,-.30]]),np.array([.055,.075,.06]),7,.45),None,(.4,.97))
def flapped(P,B,L,body,flap,gus,edge,metal,thread,D0,pleat=.28,dark='dark',lin='lining'):
    """What all bags with a flap have: gusset, piping, the rim of the flap, its seam, the lid and the eyelets."""
    out=[];out+=gusset(P,gus,.50,pleat);out+=piping(P,edge,.052);out+=piping(B,edge,.052);q=L.rim();p=L(q[:,0],q[:,1]);o=normal(L,q[:,0],q[:,1],L.hint);out.append(cord_(p-o*.03,edge,.055,6,(.40,.90)))
    if thread:k=q.copy();k[:,0]=np.clip(k[:,0],-(L.wide_-.17),L.wide_-.17);k[:,1]=np.minimum(k[:,1],L.end-.17-np.maximum(0,abs(k[:,0])-(L.wide_-.47))**2*1.3);g=L(k[:,0],k[:,1]);m=normal(L,k[:,0],k[:,1],L.hint);out+=stitches(g+m*.075,m,thread)
    x=np.linspace(-L.wide_+.02,L.wide_-.02,33);out.append(cord_(L(x,0*x+.02)+[0,0,.02],edge,.075,7,(.42,.92)));out.append(lid(P.W0,D0,lin));out+=eyelets(L,P.W,D0,metal,dark);return out
def tongue(P,w,y0,y1,mat,edge,thread,lift=.21,uvs=None):
    """The round tab under a flap that carries the clasp. Returns its pieces and the middle of its lower end."""
    T=Panel(w,w,y1,0,0,w*.92,.09,0,-1,y0);f=lambda x,y:np.stack([T(x,y)[...,0],T(x,y)[...,1],T(x,y)[...,2]+P(T(x,y)[...,0]*.6,np.clip(T(x,y)[...,1],0,P.H-.05))[...,2]-lift],-1);out=[];X=np.linspace(-w,w,13);Y=np.linspace(y0,y1,13);x,y=np.meshgrid(X,Y);k=np.linspace(-1,1,13)
    out.append((mat,piece(f(x,y),normal(f,x,y,(0,0,-1.)),(.5+x*.12) if uvs else np.linspace(.02,.98,13)[None],(.2+(y-y0)*.12) if uvs else np.clip(.60-.06*k[None]-.05*k[:,None],0,1))));q,m=T.outline();p=f(q[:,0],q[:,1]);out.append(cord_(p+[0,0,.02],edge,.045,6,(.42,.92)))
    if thread:out+=stitches(f(q[:,0]-m[:,0]*.115,q[:,1]-m[:,1]*.115),(0,0,-1.),thread,.08,.045,.018)
    return out,f
def quartet(w=1):return [(sx,sy) for sx in(-1,1) for sy in(-1,1)]
def leafshape(l,w,n=9):t=np.linspace(0,1,n);h=w*sin(pi*t**.8);return np.concatenate([np.stack([h,-l*t],1),np.stack([-h,-l*t],1)[::-1][1:-1]])
def turned2(q,a):c,s=cos(a),sin(a);q=np.asarray(q,float);return np.stack([q[:,0]*c-q[:,1]*s,q[:,0]*s+q[:,1]*c],1)
# ================================================================== emblems
def polestar(c,z,metal,stone):
    """A star with eight rays inside a slim ring."""
    c=np.asarray(c,float);a=np.linspace(0,TAU,17)[:-1];r=np.where(np.arange(16)%2==1,.27,np.where(np.arange(16)%4==0,1.22,.72));yield from ring(c+[0,0,-.03],FRONT,.92*z,.055*z,metal,28);yield from plate(c+[0,0,-.02],FRONT,np.stack([sin(a)*r,-cos(a)*r],1)*z,.11,metal,.30,.80);yield stone,orb(c+[0,0,-.15],[.17*z]*3,8,5,True)
def acorn(c,z,metal):
    c=np.asarray(c,float);a=np.linspace(0,TAU,21)[:-1];yield metal,orb(c+[0,.20*z,-.05],[.36*z,.50*z,.13],10,8);yield metal,orb(c+[0,-.18*z,-.07],[.46*z,.25*z,.16],10,6);yield from arcbar(c,FRONT,np.array([[0,-.4],[.05,-.66],[.18,-.84]])*z,.055*z,metal,1.,6,.05)
    for s in(-1,1):q=turned2(leafshape(1.05,.27),s*1.15)+[s*.16,-.36];yield from plate(c,FRONT,q*z,.055,metal,.55,.80)
def lyre(c,z,metal,stone):
    c=np.asarray(c,float);t=np.linspace(0,1,17)
    for s in(-1,1):q=np.stack([s*(.12+.62*sin(pi*(.12+.80*t))-.20*t),.62-1.50*t],1);q=np.r_[q,[[s*.52,-1.10],[s*.66,-.98]]];yield from arcbar(c,FRONT,q*z,np.linspace(.12,.06,len(q))*z,metal,.8,7,.07)
    yield from arcbar(c,FRONT,np.array([[-.44,-.62],[0,-.56],[.44,-.62]])*z,.06*z,metal,1.,6,.09);yield from plate(c,FRONT,np.stack([.30*cos(np.linspace(0,TAU,17)[:-1]),.70+.17*sin(np.linspace(0,TAU,17)[:-1])],1)*z,.09,metal,.7)
    for k in(-.16,0,.16):yield from arcbar(c,FRONT,np.array([[k,-.58],[k,.62]])*z,.018*z,metal,1.,4,.09)
    yield stone,orb(c+[0,.70*z,-.12],[.09*z]*3,7,5,True)
def rays(c,z,metal,n=12):
    c=np.asarray(c,float);a=np.linspace(0,TAU,2*n+1)[:-1];r=np.where(np.arange(2*n)%2==0,1.,.70);yield from plate(c,FRONT,np.stack([cos(a)*r,sin(a)*r],1)*z,.055,metal,.72,.62);yield from plate(c+[0,0,-.055],FRONT,np.stack([cos(a),sin(a)],1)*z*.50,.04,metal,.8,.86);yield from plate(c+[0,0,-.09],FRONT,rounded(.13*z,.52*z,.12*z,4),.09,metal,.75,.9)
def sprig(c,z,metal,stone):
    """Three stems of lavender tied together in an oval."""
    c=np.asarray(c,float);a=np.linspace(0,TAU,29);yield metal,uv(tube(c+np.stack([.86*cos(a),1.02*sin(a),0*a-.8*.05],1)*[z,z,1],.065*z,6,closed=True),None,(.4,.97))
    for s in(-1,0,1):
        q=np.stack([s*(.02+.42*np.linspace(0,1,7)**1.3),.80-1.42*np.linspace(0,1,7)],1);yield from arcbar(c,FRONT,q*z,.030*z,metal,1.,5,.06)
        for i in range(4):
            p=q[3]+(q[6]-q[3])*(i/3.);yield from ((stone,orb(c+[(p[0]+g*.07)*z,p[1]*z,-.09],[.065*z]*3,6,4,True)) for g in(-1,1))
    yield from arcbar(c,FRONT,np.array([[-.20,.38],[0,.34],[.20,.38]])*z,.055*z,metal,1.,6,.09)
def owl(c,z,metal,stone,k=1.):
    c=np.asarray(c,float);a=np.linspace(0,TAU,33)[:-1];b=np.stack([.62*cos(a),.80*sin(a)+.12],1);b[:,1]=np.where((sin(a)<-.55)&(abs(cos(a))>.35),b[:,1]-.20,b[:,1]);yield from plate(c,FRONT,b*z,.07,metal,.84,.70)
    for s in(-1,1):yield from ring(c+[s*.25*z,-.22*z,-.085],FRONT,.20*z,.04*z,metal,14);yield stone,orb(c+[s*.25*z,-.22*z,-.09],[.12*z]*3,7,5,True);yield from arcbar(c,FRONT,np.array([[s*.60,.0],[s*.52,.45],[s*.24,.80]])*z,np.array([.05,.09,.03])*z,metal,.8,6,.08)
    yield from plate(c+[0,0,-.07],FRONT,np.array([[-.08,-.10],[.08,-.10],[0,.12]])*z,.05,metal,.5)
    for i in range(3):yield from arcbar(c,FRONT,np.array([[-.26+.03*i,.22+.17*i],[-.13,.30+.17*i],[0,.22+.17*i],[.13,.30+.17*i],[.26-.03*i,.22+.17*i]])*z,.022*z,metal,1.,4,.08)
def helm(c,z,metal,rope):
    """A ship's wheel in a ring of twisted rope."""
    c=np.asarray(c,float);a=np.linspace(0,TAU,97)
    for k in(0,pi):yield rope,uv(tube(c+np.stack([(1.+.055*cos(18*a+k))*cos(a)*z,(1.+.055*cos(18*a+k))*sin(a)*z,-.05+.055*z*sin(18*a+k)],1),.066*z,5,closed=True),None,(.35,.97))
    yield from ring(c+[0,0,-.05],FRONT,.58*z,.07*z,metal,24)
    for i in range(8):b=TAU*i/8+pi/8;d=np.array([cos(b),sin(b)]);yield from arcbar(c,FRONT,np.stack([d*.10,d*.50,d*.62,d*.80])*z,np.array([.035,.045,.07,.045])*z,metal,1.,6,.05)
    yield from disc(c+[0,0,-.09],FRONT,.17*z,metal,.7,14,.05)
def crossed(c,z,metal,stone):
    """Three lozenges linked like the leaves of a screen, a pearl in the middle one."""
    c=np.asarray(c,float)
    for n,x in enumerate((-.62,.62,0)):
        q=np.array([[x-.50,0],[x,-.78 if n==2 else -.60],[x+.50,0],[x,.78 if n==2 else .60],[x-.50,0]]);q=np.concatenate([np.linspace(q[k],q[k+1],6,endpoint=False) for k in range(4)]+[q[4:]]);yield from arcbar(c,FRONT,q*z,.062*z,metal,1.,6,.07+.035*(n==2))
    yield stone,orb(c+[0,0,-.12],[.15*z]*3,9,6,True)
    for x in(-.62,.62):yield metal,orb(c+[x*z,0,-.08],[.07*z]*3,7,5)
def rosewheel(c,z,metal):
    """A rose of curved petals: the turning lock of the palace."""
    c=np.asarray(c,float);a=np.linspace(0,TAU,41)[:-1];yield from plate(c,FRONT,np.stack([(.93+.09*cos(5*a))*cos(a),(.93+.09*cos(5*a))*sin(a)],1)*z,.05,metal,.88,.58)
    for k,(r,w,n) in enumerate(((.62,.13,5),(.36,.10,4))):
        for i in range(n):b=TAU*i/n+.6*k+np.linspace(-.72,.72,9)*(5/n);R=r+.12*np.linspace(0,1,9);yield from arcbar(c,FRONT,np.stack([R*cos(b),R*sin(b)],1)*z,np.interp(np.linspace(0,1,9),[0,.5,1],[.03,w,.03])*z,metal,.7,6,.06+.03*k)
    yield metal,orb(c+[0,0,-.12],[.16*z]*3,8,6)
def compass(c,z,metal,stone):
    c=np.asarray(c,float);yield from disc(c+[0,0,-.02],FRONT,.92*z,metal,.38,28,.02);yield from ring(c+[0,0,-.03],FRONT,.95*z,.07*z,metal,28)
    for i in range(16):b=TAU*i/16;yield metal,orb(c+[.78*z*cos(b),.78*z*sin(b),-.055],[.035*z]*3,5,3)
    for i in range(4):b=TAU*i/4;l=.70 if i%2==0 else .48;q=turned2(np.array([[0,-l],[.13,0],[-.13,0]]),b);yield from plate(c+[0,0,-.035],FRONT,q*z,.05,metal,.35,.85)
    yield stone,orb(c+[0,0,-.10],[.11*z]*3,7,5,True)
def seal(c,z,metal,wax):
    """A drop of wax with a feather pressed into it."""
    c=np.asarray(c,float);a=np.linspace(0,TAU,37)[:-1];r=1+.055*sin(3*a+.5)+.045*sin(5*a);yield from plate(c,FRONT,np.stack([r*cos(a),r*sin(a)],1)*z,.085,wax,.84,.52);yield from ring(c+[0,0,-.085],FRONT,.70*z,.045*z,metal,26);t=np.linspace(0,1,11);q=np.stack([-.34+.62*t,.50-1.0*t+.10*sin(pi*t)],1);yield from arcbar(c,FRONT,q*z,.030*z,metal,1.,5,.11);d=unit(q[-1]-q[0]);n=np.array([-d[1],d[0]])
    for i in range(3,11):
        for s in(-1,1):l=.24*sin(pi*(.15+.80*(i-3)/8));yield from arcbar(c,FRONT,np.stack([q[i],q[i]+n*s*l*.6-d*.02,q[i]+n*s*l-d*.16])*z*1.,np.array([.035,.045,.012])*z,metal,.8,4,.11)
# ================================================================== 1 · velvet chevron
def vauclair():
    W,H,D0,D,low=2.85,3.35,.54,.80,2.0;P=Panel(W*.985,W,H,D0,D,.46,.20,.13);B=Panel(W*.985,W,H,D0,D,.46,.20,.08,1);L=Flap(P,low,.10,W+.045,.52);h=.56;out=[];oy=.0
    out+=chevrons(P,W+.1,-W,W,low-.8,H,'velvet',h,.095,(0,0,-1.),oy,fader(P));out+=chevrons(B,W+.1,-W,W,.1,H,'velvet',h,.085,(0,0,1.),oy,fader(B));out+=chevrons(L,W+.1,-L.wide_,L.wide_,0,L.end,'velvet',h,.095,L.hint,L.end-3*h,flapfade(L));out+=flapped(P,B,L,None,None,'side','edge','gold','thread',D0)
    t,f=tongue(P,.62,low-.3,low+.72,'side','edge','thread');out+=t;c=f(np.array([0.]),np.array([low+.18]))[0];out+=polestar(c+[0,0,-.02],.50,'gold','stone');return out
# ================================================================== 2 · a crescent of printed canvas
class Moon:
    """A soft half moon. x: across, k: from the upper to the lower edge."""
    W=2.95
    def __init__(s,side):s.side=side
    def top(s,x):q=abs(x)/s.W;return .82-.92*q**2.0
    def low(s,x):q=np.clip(abs(x)/s.W,0,1);return 3.45-2.75*np.clip((q-.46)/.54,0,1)**2.7-.08*q
    def __call__(s,x,k):
        x,k=np.broadcast_arrays(np.asarray(x,float),np.asarray(k,float));x=np.clip(x,-s.W,s.W);k=np.clip(k,0,1);q=abs(x)/s.W;a=s.top(x);b=np.maximum(s.low(x),a+.02);y=a+(b-a)*k;z=(.10*np.sqrt(np.clip(1-q**5,0,1))+.78*sin(pi*np.clip(k*.62+.02,0,1))**.75*np.sqrt(np.clip(1-q**5,0,1))*np.clip((1-k)/.10,0,1)**.42)+.16*np.clip((k-.72)/.28,0,1)*np.sqrt(np.clip(1-q**5,0,1));return np.stack([x,y,s.side*z],-1)
def lunette():
    F,B=Moon(-1),Moon(1);out=[]
    for S,n in((F,(0,0,-1.)),(B,(0,0,1.))):
        f=lambda x,y,S=S:S(x,y/3.6);out+=pages(f,lines(-S.W,S.W,.30,0.),lines(0,3.6,.30,0.),'canvas',2.4,2.4,0.,0.,n)
        # Leather wraps both ends and runs along the lower edge.
        for s in(-1,1):
            x=np.linspace(2.02,S.W,7)[None]*s;k=np.linspace(0,1,13)[:,None];xx=x-s*.30*np.clip(sin(pi*k),0,1)*(1-np.linspace(0,1,7)[None]);p=S(xx,k)+np.array(n)*.035;m=normal(S,np.broadcast_to(xx,p.shape[:2]),np.broadcast_to(k,p.shape[:2]),n);out.append(('leather',piece(p,m,np.linspace(.02,.98,7)[None],np.clip(.62-.18*abs(2*k-1)+0*x,.05,.95))));out.append(cord_(p[:,0],'edge',.032,5,(.45,.9)));out+=stitches(p[:,1]*.6+p[:,0]*.4+np.array(n)*.02,n,'thread',.10,.06,.016,.006,.85)
    x=np.linspace(-F.W,F.W,49);l=np.stack([x,F.low(x)+.02,0*x],1);t=np.linspace(0,1,6)[1:,None];l=np.concatenate([(l[0]+(np.array([-F.W-.02,-.05,0])-l[0])*t)[::-1],l,l[-1]+(np.array([F.W+.02,-.05,0])-l[-1])*t]);out.append(('leather',uv(tube(l,np.interp(np.linspace(0,1,len(l)),[0,.12,.88,1],[.10,.175,.175,.10]),9,1.0),None,(.34,.92))));a=F(x,0*x);b=B(x,0*x);top=(a+b)/2;out+=zipper(top[2:-2]+[0,-.03,0],np.array([0,-1.,0]),'gold','leather',.14)
    for q in(a,b):out.append(cord_(q,'leather',.070,7,(.40,.92)))
    for s in(-1,1):e=np.array([s*F.W,.02,0]);out.append(('leather',uv(tube(np.array([e+[-s*.10,.40,0],e+[s*.02,.08,0],e+[s*.03,-.18,0]]),np.array([.20,.17,.12]),9,.62),None,(.35,.92))));out+=ring(e+[s*.03,-.28,0],(np.array([1.,0,0]),np.array([0,1.,0]),np.array([0,0,1.])),.165,.045,'gold',16)
    out+=acorn(F(np.array([0.]),np.array([.46]))[0]+[0,0,-.03],.42,'gold');return out
def lunette_charm():
    """A leather tag on a small chain at her right."""
    o=np.array([-2.72,.20,-.22]);out=[]
    for i in range(5):out+=ring(o+[-.02*i,.10+.13*i,-.02],(np.array([cos(i*1.5),0,sin(i*1.5)]),np.array([0,1.,0]),np.array([-sin(i*1.5),0,cos(i*1.5)])),.075,.020,'gold',10,5)
    c=o+[-.10,1.22,-.03];q=rounded(.30,.50,.09,4);q[:,1]+=0;d=np.where(q[:,1]<-.3,.72,1.);q=q*np.stack([d,0*d+1],1);out+=plate(c,FRONT,q,.045,'leather',.93,.62);out+=plate(c,BACK,q,.03,'leather',.93,.55);k=np.r_[q,q[:1]]*.84;out+=stitches(c+np.c_[k,np.full(len(k),-.055)],(0,0,-1.),'thread',.08,.05,.012,.004,.85);out+=acorn(c+[0,.06,-.045],.20,'gold');out+=ring(c+[0,-.40,-.03],FRONT,.055,.02,'gold',10);return out
# ================================================================== 3 · woven denim with a belt
def marlowe():
    P=Panel(2.45,3.0,3.15,.42,.98,.40,.24,.20);B=Panel(2.45,3.0,3.15,.42,.98,.40,.24,.14,1);out=[]
    # The cloth sags in soft folds from the upper corners.
    def soft(S,n):
        def f(x,y):p=S(x,y);u=x/S.half(y);return p+np.array([0,0,S.side*1.])*(.075*sin(5.2*abs(u)+2.6*y/S.H)*sin(pi*np.clip(y/S.H,0,1))*np.clip((1-abs(u))/.15,0,1))[...,None]
        return f
    for S,n in((P,(0,0,-1.)),(B,(0,0,1.))):
        f=soft(S,n);out+=tiled(f,-S.W,S.W,.0,S.H,'denim',3.0,n,12)
        for y in(.20,.30):x=np.linspace(-S.half(y)+.1,S.half(y)-.1,31);out+=stitches(f(x,0*x+y)+np.array(n)*.02,n,'thread',.12,.07,.018,.006,.85)
        out+=stitches(np.stack([f(np.array([a]),np.array([b]))[0] for a,b in zip(*(lambda q:(q[:,0],q[:,1]))(S.outline(61,.35,.14)[0]))])+np.array(n)*.02,n,'thread',.12,.07,.018,.006,.85)
    out+=gusset(P,'denimdark',.52,.26);out+=piping(P,'denimdark',.062);out+=piping(B,'denimdark',.062);x=np.linspace(-P.W0,P.W0,41)
    top=np.stack([x,.02+.07*cos(pi*x/P.W0/1.0)*0+0*x,0*x],1);out+=zipper(top[1:-1],np.array([0,-1.,0]),'gold','denimdark',.90)
    for z in(-1,1):p=np.stack([x,0*x-.01,z*(P.D0-.05)+0*x],1);out.append(cord_(p,'denimdark',.075,7,(.4,.9)))
    # A short belt comes over the top from behind and closes in a big buckle.
    f=soft(P,None);y=np.linspace(-.10,2.35,23)[:,None];u=np.linspace(-1,1,7)[None];w=.46-.05*ease((y-1.9)/.45);w=np.where(y>2.05,w*np.sqrt(np.clip(1-((y-2.05)/.32)**2*.75,.05,1)),w);xx=u*w;yy=np.clip(y,0,None)+0*u;q=f(xx,yy);q[...,2]-=.10+.02*(1-u*u);q[...,1]=np.where(y<0,-.06,q[...,1]);out.append(('denimdark',piece(q,normal(f,xx,yy,(0,0,-1.)),np.linspace(.02,.98,7)[None],np.clip(.58-.08*u*u+.10*sin(3*y),.05,.95))))
    e=np.concatenate([q[:,0],q[-1,1:-1],q[::-1,-1]]);out.append(cord_(e,'denimdark',.045,6,(.4,.9)));m=q.copy();
    for s in(1,-2):out+=stitches(m[:,s]*1.+[0,0,-.02],(0,0,-1.),'thread',.11,.06,.018,.006,.85)
    c=f(np.array([0.]),np.array([1.42]))[0]+[0,0,-.27];out+=bezel(c,FRONT,.66,.58,.15,.080,'gold',8,(0,1),.8);out.append(('gold',uv(tube(c+np.array([[0,-.56,-.03],[0,-.2,-.10],[0,.25,-.09],[0,.64,-.05]]),np.array([.05,.052,.05,.03]),7),None,(.4,.97))))
    for k in(.78,1.05,1.95):r=f(np.array([0.]),np.array([k]))[0]+[0,0,-.13];out+=ring(r,FRONT,.085,.028,'gold',12);out+=disc(r+[0,0,.0],FRONT,.07,'dark',.12,10)
    for s in(-1,1):e=np.array([s*(P.W0-.06),.0,0]);out.append(('denimdark',uv(tube(np.array([e+[0,.42,0],e+[s*.05,.10,0],e+[s*.06,-.10,0]]),.13,8,.5),None,(.4,.9))));out+=ring(e+[s*.07,-.20,0],(np.array([1.,0,0]),np.array([0,1.,0]),np.array([0,0,1.])),.15,.042,'gold',16)
    return out
def marlowe_handle():
    """A braided handle on two clips."""
    t=np.linspace(0,1,61);x=2.42*np.sign(cos(pi*(1-t)))*abs(cos(pi*(1-t)))**.86;q=np.stack([x,-.52-2.05*sin(pi*t)**.72,0*t],1);T=unit(np.gradient(q,axis=0));o=unit(np.cross(T,[0,0,1.]));out=[]
    for k in range(3):b=TAU*(9*t+k/3);out.append(('denimdark',uv(tube(q+.058*cos(b)[:,None]*o+.058*sin(b)[:,None]*np.array([0,0,1.]),.072,6),None,(.32,.95))))
    for s in(-1,1):e=q[-1] if s>0 else q[0];out.append(('gold',uv(tube(np.array([e+[0,-.16,0],e+[0,.05,0],e+[0,.12,0]]),np.array([.155,.155,.09]),9),None,(.4,.97))));a=np.linspace(0,TAU,17);out.append(('gold',uv(tube(e+np.stack([.085*sin(a),.26+.15*cos(a),0*a],1),.034,6,closed=True),None,(.4,.97))))
    return out
def marlowe_charm():
    """A drop of coral enamel and a small bell on a bead chain."""
    o=np.array([-2.42,.10,-.30]);out=[('gold',orb(o+[-.03*sin(i*.5),.10*i,-.02],[.036]*3,5,4)) for i in range(9)];a=np.linspace(0,TAU,25)[:-1];q=np.stack([.24*sin(a)*(1-.35*np.clip(-cos(a),0,1)),-.40*cos(a)*np.where(cos(a)>0,1.,.70)],1)*[1,-1];q[:,1]*=-1;c=o+[-.02,1.18,-.03];out+=plate(c,FRONT,q,.06,'gold',.90,.7);out+=plate(c+[0,0,-.045],FRONT,q*.80,.035,'coral',.85,.7);out+=plate(c,BACK,q,.03,'gold',.9,.6);out.append(('gold',orb(o+[.12,.98,-.10],[.10,.12,.10],8,6)));out.append(('gold',orb(o+[.12,1.09,-.10],[.135,.030,.135],9,4)));return out
# ================================================================== 4 · patent baguette
def serenade():
    P=Panel(2.55,3.0,2.65,.40,.78,.62,.26,.16);B=Panel(2.55,3.0,2.65,.40,.78,.62,.26,.12,1);dip=lambda x:.42*(1-(abs(x)/2.55)**2.2);out=[]
    for S,n in((P,(0,0,-1.)),(B,(0,0,1.))):
        f=lambda x,k,S=S:S(x,dip(np.clip(x,-2.5,2.5))+(S.H-dip(np.clip(x,-2.5,2.5)))*k);x,k=np.meshgrid(np.linspace(-S.W,S.W,41),np.linspace(0,1,21));p=f(x,k);u=x/S.W;v=.50+.30*bell(k-.30+.10*u,.12)+.16*bell(k-.80+.05*sin(4*u),.06)-.16*k+.06*sin(7*u+3*k);out.append(('patent',piece(p,normal(f,x,k,n),np.linspace(.46,.54,41)[None],np.clip(v,.05,.97))))
        q=f(np.linspace(-2.5,2.5,41),np.full(41,.0));out.append(cord_(q,'edge',.062,6,(.42,.95)));out+=stitches(f(np.linspace(-2.42,2.42,41),np.full(41,.055))+np.array(n)*.015,n,'thread',.10,.06,.015,.006,.85)
        # A sewn yoke at each corner.
        for s in(-1,1):a=np.linspace(0,1,13);g=f(s*(2.45-.95*a),.05+.62*a**1.6*0+.55*(1-a)**1.4);out.append(cord_(g+np.array(n)*.01,'edge',.030,5,(.45,.92)))
    out+=gusset(P,'patentside',.55,.20);out+=piping(P,'edge',.055);out+=piping(B,'edge',.055);x=np.linspace(-2.45,2.45,33);out+=zipper(np.stack([x,dip(x)+.07,0*x],1),np.array([0,-1.,0]),'gold','lining',.88)
    # The tab: over the top, down the front, with the lyre on its end.
    y=np.linspace(0,1,25)[:,None];u=np.linspace(-1,1,9)[None];s=y*2.6;yy=np.where(s<.9,.36-.10*sin(pi*s/.9),.36+(s-.9));z=np.where(s<.9,-.95*cos(pi*s/.9)*-1*.46,0);zz=np.where(s<.9,.50*cos(pi*s/.9),-1.);w=.48*np.where(y>.86,np.sqrt(np.clip(1-((y-.86)/.14)**2*.86,.03,1)),1.);xx=u*w;F=P(xx,np.clip(yy,0,P.H))[...,2]-.12;p=np.stack(np.broadcast_arrays(xx,yy,np.where(s<.9,zz,F)),-1);n=normal2(p,(0,-.6,-.8));out.append(('patent',piece(p,n,np.linspace(.02,.98,9)[None],np.clip(.55+.28*bell(u+.35,.20)+.10*bell(y-.36,.05)-.10*y,.05,.97))));e=np.concatenate([p[:,0],p[-1,1:-1],p[::-1,-1]]);out.append(cord_(e,'edge',.042,6,(.42,.95)));out+=stitches(p[:,1]+n[:,1]*.012,n[:,1],'thread',.09,.05,.014,.004,.85);out+=stitches(p[:,-2]+n[:,-2]*.012,n[:,-2],'thread',.09,.05,.014,.004,.85)
    c=np.array([0,1.62,float(P(np.array([0.]),np.array([1.62]))[0,2])-.17]);out+=lyre(c,.60,'gold','stone');out+=sidering(2.62,.10,'gold','patentside');return out
def normal2(p,hint):
    n=np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0));n=unit(n+1e-12);h=np.asarray(hint,float);return n*np.where((n*h).sum(-1,keepdims=True)<0,-1,1)
def serenade_charm():
    o=np.array([0,2.12,-1.08]);out=[]
    for i in range(3):out+=ring(o+[0,.06+.10*i,0],(np.array([cos(i*1.5),0,sin(i*1.5)]),np.array([0,1.,0]),np.array([-sin(i*1.5),0,cos(i*1.5)])),.055,.017,'gold',10,5)
    out.append(('stone',orb(o+[0,.50,0],[.10,.15,.10],8,6,True)));out.append(('gold',orb(o+[0,.35,0],[.07,.035,.07],8,4)));return out
# ================================================================== 5, 10, 11 · bags with a stiff body
def palace(front,side,belt,flapmat,edge,thread,P,B,low,lock,tile=None,ends=(.50,2.38),y0=1.22,slots=(1.18,.66),notch=True,feetmat='gold'):
    """Front, back and gusset, a flap that is cut out round the handles, and a belt in two halves that meet at a lock."""
    out=[]
    for S,n in((P,(0,0,-1.)),(B,(0,0,1.))):
        if tile:out+=tiled(S,-S.W,S.W,.04,S.H,front,tile,n,8)
        else:out.append(plain(S,-S.W,S.W,.04,S.H,front,n,.58,33,25))
        out+=sewn(S,.15,.2,thread)
    out+=gusset(P,side,.55,.42);out+=piping(P,edge,.060);out+=piping(B,edge,.060);out.append(lid(P.W0,P.D0,'lining',.12))
    L=Flap(P,low,.080,P.W0+.03,.10,.32,.28);a,b=slots;W0=P.W0+.03
    def sheet(x0,x1,s1):return tiled(L,x0,x1,0,s1,flapmat,tile,L.hint,8) if tile else [plain(L,x0,x1,0,s1,flapmat,L.hint,.60,13,27)]
    for x0,x1 in((-W0,-a),(-b,b),(a,W0)):
        out+=sheet(x0,x1,L.end);v=np.linspace(x0,x1,13);out.append(cord_(L(v,np.full(13,L.end)),edge,.042,5,(.45,.92)));m=L(v,np.full(13,L.end-.13));out+=stitches(m+[0,0,-.012],(0,0,-1.),thread,.10,.06,.014,.004,.85)
    cut=L.top+P.D0+.22
    for x0,x1 in((-a,-b),(b,a)):
        out+=sheet(x0,x1,cut);v=np.linspace(cut,L.end,9);out+=[cord_(L(np.full(9,k),v),edge,.034,5,(.45,.9)) for k in(x0,x1)]
        for k,g in((x0,-1),(x1,1)):out+=stitches(L(np.full(9,k+g*.12),v)+[0,0,-.012],(0,0,-1.),thread,.10,.06,.013,.004,.85)
    for s in(-1,1):v=np.linspace(0,L.end,22);out.append(cord_(L(np.full(22,s*W0),v),edge,.042,5,(.45,.92)))
    z=lambda x,y,o=0.:P(np.asarray(x,float),np.asarray(y,float))[...,2]-.11-o
    for s in(-1,1):
        k=np.linspace(0,1,19);u=s*(ends[1]-k*(ends[1]-ends[0]));h=np.linspace(-1,1,5)[:,None]*.165;q=np.stack(np.broadcast_arrays(u[None],y0+h,z(np.broadcast_to(u,(5,19)),np.broadcast_to(y0+h,(5,19)),.03+.020*(1-(h/.165)**2))),-1);out.append((belt,piece(q,np.array([0,0,-1.]),k[None],np.clip(.68-.10*h/.165+.06*sin(5*k)[None],0,1))));out.append(cord_(np.concatenate([q[0],q[1:-1,-1],q[-1,::-1],q[1:-1,0][::-1]]),edge,.028,5,(.4,.9),True))
        for g in(1,3):out+=stitches(q[g]*1.+[0,(g-2)*.02,-.012],(0,0,-1.),thread,.085,.055,.013,.004,.85)
        # A loop, two studs and a stitched keeper on each half.
        c=np.array([s*2.02,y0,float(z(np.array(s*2.02),np.array(y0),.03))]);out+=plate(c,FRONT,rounded(.075,.235,.03,3),.085,belt,.8,.7)
        for d in(.88,1.62):c=np.array([s*d,y0,float(z(np.array(s*d),np.array(y0),.055))]);out+=ring(c+[0,0,-.01],FRONT,.060,.020,'gold',12);out.append(('gold',orb(c,[.034,.034,.03],7,4)))
    c=np.array([0,y0,float(z(np.array(0.),np.array(y0),.02))]);out+=lock(c);out+=feet(P,feetmat,P.W-.48,P.D*.68,.13);return out
def lockbase(c,w,h):yield from plate(c,FRONT,rounded(w,h,.06,4),.055,'gold',.90,.58);yield from (('gold',orb(np.asarray(c)+[x*(w-.07),y*(h-.07),-.058],[.022]*3,5,3)) for x,y in quartet())
PALT=Panel(2.55,2.95,4.45,.60,1.28,.24,.13,.05);PALTB=Panel(2.55,2.95,4.45,.60,1.28,.24,.13,.05,1)
def palatine():return palace('croc','leather','leather','croc','edge','thread',PALT,PALTB,.96,lambda c:[*lockbase(c,.40,.25),*rays(c+np.array([0,0,-.055]),.24,'gold')],5.95)
def twohandles(P,B,mat,thread,xs,foot,top,patch):
    out=[]
    for S in(P,B):
        z=float(S(np.array([xs]),np.array([.5]))[0,2])+S.side*.15;out+=rolled(mat,thread,xs,foot,top,z,.155)
        for g in(-1,1):out+=patch(S,g*xs)
    return out
def pointed(S,x,mat,thread):
    c=S(np.array([x]),np.array([1.32]))[0]+[0,0,S.side*.035];A=(np.array([1.,0,0]),np.array([0,1.,0]),np.array([0,0,S.side*1.]));t=np.linspace(0,pi,13);d=np.r_[[[-.10,-.62],[.10,-.62]],np.stack([.30*sin(t/1.)*0+.30*cos(t),.10+.52*sin(t)],1)];yield from plate(c,A,d,.045,mat,.93,.62);k=np.r_[d,d[:1]]*.80;L=np.concatenate([np.linspace(k[i],k[i+1],3)[:-1] for i in range(len(k)-1)]);yield from stitches(c+L[:,:1]*A[0]+L[:,1:]*A[1]+A[2]*.045,A[2],thread,.075,.05,.012,.004,.85)
def palatine_handle():return twohandles(PALT,PALTB,'leather','thread',.93,1.02,2.70,lambda S,x:pointed(S,x,'leather','thread'))
def fob(o,mat,thread,mark,key=True):
    """A cord with a padlock and a stitched bell for the keys."""
    out=[];O=np.array([0,0,-1.]);out.append(cord_(o+np.array([[.17,-.02,.10],[0,-.06,-.17],[-.17,-.02,.05],[0,.03,.17],[.17,-.02,.10]]),mat,.042,6,(.4,.9)));out.append(cord_(o+np.array([[.02,0,-.17],[.10,.40,-.24],[.12,.95,-.30],[.12,1.42,-.34]]),mat,.045,6,(.4,.92)));out.append(cord_(o+np.array([[-.02,0,-.17],[-.16,.30,-.24],[-.26,.62,-.28]]),mat,.045,6,(.4,.92)))
    t=-.24;e=np.array([cos(t),sin(t),0]);d=np.array([-sin(t),cos(t),0]);L=(e,d,O);c=o+np.array([-.33,1.12,-.24]);out+=plate(c,L,rounded(.29,.27,.05,4),.15,'gold',.93,.62);out+=plate(c+[0,0,.02],(-e,d,-O),rounded(.29,.27,.05,4),.03,'gold',.93,.5);a=np.linspace(0,pi,13);q=np.concatenate([[[.18,-.24]],np.stack([.18*cos(a),-.40-.18*sin(a)],1),[[-.18,-.24]]]);out+=arcbar(c+np.array([0,0,-.07]),L,q,.045,'gold',1.,7);out+=mark(c+O*.155)
    for k in(-.20,.20):out+=arcbar(c,L,np.array([[-.28,k],[0,k],[.28,k]]),.012,'gold',1.,4,.152)
    H=1.05;w=lambda y:.16+.27*ease(y/H*1.10);r=np.linspace(0,1,9)[:,None];x=np.linspace(-1,1,9)[None];y=r*H;b=o+np.array([.13,1.38,-.33])
    for g in(-1,1):p=b+np.stack(np.broadcast_arrays(x*w(y),y+.13*(1-x*x)*(r>.99),g*(.045+.06*(1-x*x)*np.clip(r*3,0,1))-.13*y),-1);out.append((mat,piece(p,unit(np.stack(np.broadcast_arrays(.5*x,0*x,g*1.),-1)),(x+1)/2*.96+.02,np.clip(.60+.12*(1-x*x)-.10*r,0,1))))
    k=np.concatenate([np.stack([-w(r[:,0]*H),r[:,0]*H,-.13*r[:,0]*H],1),np.stack([np.linspace(-1,1,9)*w(H),H+.13*(1-np.linspace(-1,1,9)**2),0*np.linspace(-1,1,9)-.13*H],1)[1:-1],np.stack([w(r[:,0]*H),r[:,0]*H,-.13*r[:,0]*H],1)[::-1]]);out.append(cord_(b+k,mat,.040,6,(.35,.85)));out+=stitches(b+k*[.78,.94,1]+[0,.02,-.085],(0,0,-1.),thread,.08,.05,.012,.004,.85);return out
def tiny(f):return lambda c:f(c)
def palatine_charm():return fob(np.array([-.93,.36,-.90]),'leather','thread',lambda c:rays(c,.15,'gold',8))
# ================================================================== 6 · lavender quilting
def violaine():
    W,H,D0,D,low=2.95,3.55,.55,.80,2.12;P=Panel(W*.985,W,H,D0,D,.38,.20,.12);B=Panel(W*.985,W,H,D0,D,.38,.20,.08,1);L=Flap(P,low,.10,W+.045,.40);w,h=.74,.82;out=[]
    out+=quilted(P,-W,W,low-.85,H,'quilt',w,h,.105,(0,0,-1.),6,0.,low-(L.end%h),fader(P));out+=quilted(B,-W,W,.12,H,'quilt',w,h,.095,(0,0,1.),6,0.,0.,fader(B));out+=quilted(L,-L.wide_,L.wide_,0,L.end,'quilt',w,h,.105,L.hint,6,0.,0.,flapfade(L));out+=flapped(P,B,L,None,None,'leather','leather','gold','thread',D0)
    # The second flap shows below the first one, and a slip pocket curves over the back.
    x=np.linspace(-W*.94,W*.94,41);k=np.linspace(0,1,5)[:,None];y=low+.02+k*(.30+.10*cos(pi*x/W/1.0))[None];f=lambda a,b:P(a,b)+np.array([0,0,-.15]);p=f(np.broadcast_to(x,y.shape),y);out.append(('leather',piece(p,normal(f,np.broadcast_to(x,y.shape),y,(0,0,-1.)),np.linspace(.01,.99,41)[None],np.clip(.58-.12*k+0*x,0,1))));out.append(cord_(p[-1],'leather',.040,6,(.42,.92)));out+=stitches(p[-2]+[0,.02,-.012],(0,0,-1.),'thread',.10,.06,.014,.004,.85)
    y=.95+.45*(1-(x/W/.94)**2);q=B(x,y)+[0,0,.10];out.append(cord_(q,'leather',.060,6,(.42,.92)));out+=stitches(B(x,y+.14)+[0,0,.10],(0,0,1.),'thread',.10,.06,.014,.004,.85)
    t,f=tongue(P,.60,low-.3,low+.64,'leather','leather','thread');out+=t;c=f(np.array([0.]),np.array([low+.16]))[0];out+=sprig(c+[0,0,-.02],.47,'gold','stone');return out
# ================================================================== 7 · an open tote
def noctelle():
    P=Panel(3.05,2.80,4.15,.98,1.10,.30,.16,.05);B=Panel(3.05,2.80,4.15,.98,1.10,.30,.16,.05,1);w,h=.70,.70;out=[]
    for S,n in((P,(0,0,-1.)),(B,(0,0,1.))):
        out+=quilted(S,-3.05,3.05,.42,S.H,'quilt',w,h,.075,n,6,0.,0.,lambda x,y,S=S:fader(S)(x,y)*np.clip((y-.42)/.2,0,1)**.6);f=lambda x,y,S=S:S(x,y)+np.array([0,0,S.side*.02]);out.append(plain(f,-3.05,3.05,.0,.46,'leather',n,.60,25,4));x=np.linspace(-3.0,3.0,33);out+=stitches(f(x,0*x+.40)+np.array(n)*.012,n,'thread',.11,.07,.015,.004,.85);out+=stitches(f(x,0*x+.10)+np.array(n)*.012,n,'thread',.11,.07,.015,.004,.85)
    out+=gusset(P,'leather',.52,.34);out+=piping(P,'leather',.062);out+=piping(B,'leather',.062)
    # Inside: lined walls, a floor half way down and a zipped pocket in the middle, so nobody looks through it.
    for S,g in((P,1.),(B,-1.)):
        x,y=np.meshgrid(np.linspace(-2.92,2.92,9),np.linspace(.0,1.9,6));p=S(x,y);p[...,2]=S.side*(abs(S(x,y)[...,2])-.09);out.append(('lining',piece(p,np.array([0,0,-S.side*1.]),np.linspace(0,1,9)[None],np.clip(.62-.36*y/1.9,.05,1))));x=np.linspace(-3.03,3.03,33);q=S(x,0*x+.0);q[:,2]=S.side*(abs(q[:,2])-.04);out.append(cord_(q,'leather',.075,7,(.42,.94)))
    x=np.linspace(-2.45,2.45,5);out.append(('lining',piece(np.stack([np.stack([x,0*x+1.9,0*x-.98],-1),np.stack([x,0*x+1.9,0*x+.98],-1)]),np.array([0,-1.,0]),np.linspace(.1,.9,5)[None],np.full((2,1),.20))))
    for s in(-1,1):y=np.linspace(0,1.9,6);out.append(('lining',piece(np.stack([np.stack([0*y+s*2.86+s*0,y,0*y-.95],-1),np.stack([0*y+s*2.40,y,0*y],-1),np.stack([0*y+s*2.86,y,0*y+.95],-1)]),np.array([-s*1.,0,0]),np.linspace(.1,.9,6)[None],np.array([[.4],[.5],[.4]]))))
    x=np.linspace(-2.6,2.6,25)
    for g in(-1,1):p=np.stack([np.stack([x,0*x+y,0*x+g*.10],-1) for y in(.42,1.2,1.9)]);out.append(('lining',piece(p,np.array([0,0,g*1.]),np.linspace(0,1,25)[None],np.array([[.62],[.48],[.25]]))))
    out+=zipper(np.stack([x,0*x+.40,0*x],1),np.array([0,-1.,0]),'gold','lining',.12)
    # A large owl is worked into the quilting, a small one of metal hangs beside it.
    c=np.array([0,2.36,float(P(np.array([0.]),np.array([2.36]))[0,2])-.125]);a=np.linspace(0,TAU,49);k=1.18
    b=np.stack([.80*cos(a),1.02*sin(a)+.10],1);b[:,1]-=.26*bell(sin(a)+.80,.16)*(abs(cos(a))>.3);out.append(cord_(c+np.c_[b*k,0*a],'leather',.052,6,(.45,.96),True));out.append(cord_(c+np.c_[b*k*.90,0*a],'leather',.034,5,(.45,.96),True))
    for s in(-1,1):
        for r in(.31,.18):out.append(cord_(c+np.stack([s*.35*k+r*k*cos(a[::3]),-.26*k+r*k*sin(a[::3]),0*a[::3]],1),'leather',.045,6,(.45,.96),True))
        t=np.linspace(0,1,11);out.append(cord_(c+np.stack([s*(.72-.34*t**2)*k,(-.02+1.0*t)*k,0*t],1),'leather',.048,6,(.45,.96)))
    out.append(cord_(c+np.array([[-.10,-.12,0],[0,.12,-.02],[.10,-.12,0]])*[k,k,1],'leather',.050,6,(.45,.96)))
    for i in range(3):t=np.linspace(-1,1,13);out.append(cord_(c+np.stack([t*(.34-.05*i)*k,(.32+.20*i+.05*abs(sin(2*pi*t)))*k,0*t],1),'leather',.034,5,(.45,.96)))
    for S in(P,B):
        for s in(-1,1):e=S(np.array([s*1.62]),np.array([.24]))[0]+[0,0,S.side*.06];out+=ring(e,(np.array([1.,0,0]),np.array([0,1.,0]),np.array([0,0,S.side*1.])),.21,.055,'gold',20);out+=disc(e+[0,0,S.side*-.02],(np.array([1.,0,0]),np.array([0,1.,0]),np.array([0,0,S.side*1.])),.18,'dark',.12,14)
    out+=feet(P,'gold',2.30,.70,.12);return out
def linkline(q,metal,leather,link=.36):
    """A chain with leather drawn through it along any line."""
    q=np.asarray(q,float);L=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()];n=int(L[-1]/link);a=np.linspace(0,TAU,11)
    for i in range(n):
        s=(i+.5)*link;p,b=(np.array([np.interp(v,L,q[:,k]) for k in range(3)]) for v in(s,s+.05));t=unit(b-p);u=unit(np.cross(t,[0,0,1.]));w=np.cross(t,u);g=.62*(1 if i%2 else -1);u=u*cos(g)+w*sin(g);yield cord_(p+cos(a)[:,None]*t*link*.70+sin(a)[:,None]*u*.13,metal,.034,5,(.4,.97),True)
    yield leather,uv(tube(q,.062,6),None,(.4,.9))
def noctelle_handle():
    out=[]
    for g in(-1,1):
        z=g*1.04
        for s in(-1,1):t=np.linspace(0,1,13);q=np.stack([s*(1.62-.52*t),.05-1.75*t,z*(1-.30*t)],1);out+=linkline(q,'gold','leather');e=q[-1];out.append(('gold',uv(tube(np.array([e+[s*.02,.10,0],e+[0,-.02,0],e+[-s*.02,-.14,0]]),np.array([.09,.13,.13]),8),None,(.4,.97))))
        t=np.linspace(0,1,31);x=-1.09*cos(pi*t);q=np.stack([np.sign(x)*abs(x)**.8*1.02,-1.78-.92*sin(pi*t)**.8,0*t+z*.70*(1-.1*sin(pi*t))],1);out.append(('leather',uv(tube(q,np.interp(t,[0,.08,.92,1],[.10,.15,.15,.10]),9,.8),None,(.34,.93))));T=unit(np.gradient(q,axis=0));o=np.broadcast_to(np.array([0,0,g*1.]),q.shape);out+=stitches(q+o*.135,o,'thread',.10,.06,.014,.004,.85)
    return out
def noctelle_charm():
    o=np.array([-1.62,.24,-1.10]);out=[]
    for i in range(5):out+=ring(o+[0,.16+.12*i,-.05],(np.array([cos(i*1.5),0,sin(i*1.5)]),np.array([0,1.,0]),np.array([-sin(i*1.5),0,cos(i*1.5)])),.070,.020,'gold',10,5)
    out+=owl(o+[0,1.18,-.08],.42,'gold','stone');return out
# ================================================================== 8 · by the sea
def belrive():
    W,H,D0,D,low=2.55,3.45,.62,.86,2.02;P=Panel(W*.97,W,H,D0,D,.40,.18,.10);B=Panel(W*.97,W,H,D0,D,.40,.18,.08,1);L=Flap(P,low,.10,W+.03,.46);out=[];w,h=.78,.78
    out+=channels(P,-W,W,low-.8,H,'quilt',w,h,.080,(0,0,-1.),low-L.end%h,fader(P));out+=channels(B,-W,W,.1,H,'quilt',w,h,.075,(0,0,1.),0.,fader(B));out+=channels(L,-L.wide_,L.wide_,0,L.end,'quilt',w,h,.080,L.hint,0.,flapfade(L))
    out+=gusset(P,'navy',.52,.24);q=L.rim();p=L(q[:,0],q[:,1]);o=normal(L,q[:,0],q[:,1],L.hint);out.append(cord_(p-o*.02,'navy',.090,7,(.40,.92)));out+=piping(P,'navy',.085);out+=piping(B,'navy',.085);k=q.copy();k[:,0]=np.clip(k[:,0],-(L.wide_-.19),L.wide_-.19);k[:,1]=np.minimum(k[:,1],L.end-.19-np.maximum(0,abs(k[:,0])-(L.wide_-.5))**2*1.3);g=L(k[:,0],k[:,1]);m=normal(L,k[:,0],k[:,1],L.hint);out+=stitches(g+m*.075,m,'thread');x=np.linspace(-L.wide_+.02,L.wide_-.02,33);out.append(cord_(L(x,0*x+.02)+[0,0,.02],'navy',.085,7,(.42,.92)));out.append(lid(W*.97,D0,'lining'))
    t,f=tongue(P,.66,low-.3,low+.74,'cream','navy','thread');out+=t;c=f(np.array([0.]),np.array([low+.14]))[0];out+=helm(c+[0,0,-.03],.50,'gold','gold');out+=sidering(W+.10,.18,'gold','navy');return out
def tophandle(mat,edge,thread,xs,top,z=0.,w=.24,y0=-.10,metal='gold'):
    """A broad flat handle on the lid, each end under a small cast plate."""
    out=[];t=np.linspace(0,1,33);x=xs*np.sign(cos(pi*(1-t)))*abs(cos(pi*(1-t)))**.62;q=np.stack([x,y0-.06-top*sin(pi*t)**.62,0*t+z],1);T=unit(np.gradient(q,axis=0));o=unit(np.cross([0,0,1.],T));o*=np.where((o*(q-[0,y0,z])).sum(1)>0,1,-1)[:,None];k=np.linspace(-1,1,7);W=np.interp(t,[0,.14,.5,.86,1],[.72*w,.95*w,w,.95*w,.72*w])
    for g in(1,-1):p=q[None]+(k[:,None]*W[None])[...,None]*np.array([0,0,1.])+g*(.055+.045*(1-k*k))[:,None,None]*o[None];n=unit(g*o[None]+.5*k[:,None,None]**3*np.array([0,0,1.]));out.append((mat,piece(p,n,np.linspace(.01,.99,33)[None],np.clip(.62-.12*k[:,None]**2+.20*sin(pi*t)[None]*(g>0)-.12*(g<0),.05,.95))))
    for g in(-1,1):out.append(cord_(q+np.stack([0*t,0*t,g*W],1),edge,.055,6,(.42,.92)));out+=stitches(q+np.stack([0*t,0*t,g*W*.72],1)+o*.085,o,thread,.09,.055,.014,.004,.85)
    for s in(-1,1):e=np.array([s*(xs+.02),y0-.05,z]);A=(np.array([1.,0,0]),np.array([0,0,1.]),np.array([0,-1.,0]));out+=plate(e+[s*.16,.03,0],A,rounded(.30,w*.86,.10,4),.07,mat,.9,.62);out+=[(metal,orb(e+[s*.30,-.05,a*w*.45],[.05,.035,.05],7,4)) for a in(-1,1)]
    return out
def belrive_handle():return tophandle('navy','navy','cream',.92,1.10)
# ================================================================== 9 · a folding screen
def paravent():
    W,H,low=2.65,3.55,2.05;P=Panel(W*.985,W,H,.98,1.12,.16,.12,.03);B=Panel(W*.985,W,H,.98,1.12,.16,.12,.03,1);L=Flap(P,low,.09,W+.03,.12,.60,.22);out=[]
    out.append(plain(P,-W,W,low-.7,H,'leather',(0,0,-1.),.56));out.append(plain(B,-W,W,.08,H,'leather',(0,0,1.),.58))
    # The flap ends in a wide point.
    X=np.linspace(-1,1,33);cut=lambda x:L.end-.62*abs(x)**1.0;k=np.linspace(0,1,33)[:,None];xx=np.broadcast_to(X[None]*L.wide_,(33,33));ss=k*cut(X)[None];p=L(xx,ss);n=normal(L,xx,ss,L.hint);u=X[None];out.append(('leather',piece(p,n,np.linspace(.47,.53,33)[None],np.clip(.62+.14*(np.exp(-((u+.35)/.5)**2)-.45)-.16*(k-.5)+.18*bell(k-.42,.05),.05,.97))));e=np.concatenate([p[:,0],p[-1,1:-1],p[::-1,-1]]);out.append(cord_(e,'edge',.060,6,(.42,.94)));s=cut(X*.94)-.15;out+=stitches(L(X*L.wide_*.94,s)+[0,0,-.015],(0,0,-1.),'thread',.10,.06,.015,.004,.85)
    # Three folds on either side: the sides open like a screen.
    y=np.linspace(.10,H,15)[:,None]
    for s in(-1,1):
        z=np.linspace(-1.08,1.08,13);d=np.array([0,.26,.52,.26,0,.30,.56,.30,0,.26,.52,.26,0])*1.;d=d[None]*(1-.55*(y/H)**2);p=np.stack(np.broadcast_arrays(s*(P.half(y)-.02-d),y,z[None]),-1);n=normal2(p,(s*1.,0,0));out.append(('leather',piece(p,n,np.linspace(.02,.98,15)[:,None],np.clip(.64-.62*d-.05*y/H,.05,.95))))
        for i in(4,8):out.append(cord_(p[:,i],'edge',.055,6,(.42,.94)))
        for i in(2,6,10):out.append(cord_(p[:,i]+[s*.01,0,0],'dark',.030,5,(.3,.7)))
    for S in(P,B):out+=piping(S,'edge',.060);out+=sewn(S,.16,.5,'thread')
    x=np.linspace(-W+.04,W-.04,9);z=np.linspace(-1.04,1.04,13);yb=H-.02-.18*np.array([0,.5,1,.5,0,.5,1,.5,0,.5,1,.5,0]);p=np.stack(np.broadcast_arrays(x[None],yb[:,None],z[:,None]),-1);out.append(('leather',piece(p,normal2(p,(0,1.,0)),np.linspace(.02,.98,9)[None],.42+0*p[...,0])));out.append(lid(W,.98,'lining'))
    c=L(np.array([0.]),np.array([L.end-.72]))[0]+[0,0,-.03];out+=crossed(c,.72,'gold','pearl');out+=sidering(W+.12,.26,'gold','leather');return out
def paravent_handle():return tophandle('leather','edge','thread',.98,1.18,0.,.25)
# ================================================================== 10 · two colours
DUET=Panel(2.50,2.98,4.30,.58,1.24,.30,.14,.06);DUETB=Panel(2.50,2.98,4.30,.58,1.24,.30,.14,.06,1)
def rosepalais():
    out=palace('rose','cream','cream','rose','cream','thread',DUET,DUETB,1.0,lambda c:[*lockbase(c,.42,.27),*rosewheel(c+np.array([0,0,-.055]),.27,'gold')])
    # Cream leather wraps the lower corners.
    for S in(DUET,DUETB):
        n=np.array([0,0,S.side*1.])
        for s in(-1,1):
            f=lambda a,b,S=S,s=s:S(s*(S.W-1.25*(1-a)*(1-b)**0),S.H-1.25*b)+n*.03;a=np.linspace(0,1,13);r=np.linspace(0,1,9)[:,None];th=a*pi/2;x=s*(S.W-1.22*r*cos(th)[None]);y=S.H-1.22*r*sin(th)[None];g=lambda x,y,S=S:S(x,y)+n*.032;p=g(x,y);out.append(('cream',piece(p,normal(g,np.broadcast_to(x,p.shape[:2]),np.broadcast_to(y,p.shape[:2]),n),np.linspace(.47,.53,13)[None],np.clip(.66-.10*r+0*x,0,1))));out.append(cord_(p[-1],'cream',.034,5,(.45,.92)));out+=stitches(p[-2]+n*.012,n,'thread',.10,.06,.014,.004,.85)
    return out
def rosepalais_handle():return twohandles(DUET,DUETB,'cream','thread',.92,1.02,2.55,lambda S,x:ovalpatch(S,x,1.18,.26,.46,'cream','thread','gold'))
def rosepalais_charm():return fob(np.array([-.92,.36,-.88]),'cream','thread',lambda c:rosewheel(c,.17,'gold'))
# ================================================================== 11 · an officer's bag
ADM=Panel(2.72,3.02,4.05,.66,1.16,.20,.13,.05);ADMB=Panel(2.72,3.02,4.05,.66,1.16,.20,.13,.05,1)
def amirale():
    out=palace('navy','navy','navy','navy','edge','thread',ADM,ADMB,1.42,lambda c:[*lockbase(c,.38,.33),*compass(c+np.array([0,0,-.055]),.28,'gold','stone')],2.6,(.46,2.46),1.60,(1.32,.84))
    # A pocket with its own small flap and two rows of buttons, as on a uniform.
    f=lambda x,y:ADM(x,y)+np.array([0,0,-.10]);x,y=np.meshgrid(np.linspace(-1.75,1.75,21),np.linspace(2.10,3.70,13));out+=tiled(f,-1.75,1.75,2.10,3.72,'navy',2.6,(0,0,-1.),8);q=np.array([[-1.75,2.1],[-1.75,3.72],[1.75,3.72],[1.75,2.1],[-1.75,2.1]]);l=np.concatenate([np.linspace(q[i],q[i+1],13)[:-1] for i in range(4)]);e=f(l[:,0],l[:,1]);out.append(cord_(np.r_[e,e[:1]]+[0,0,.05],'edge',.060,6,(.42,.92)));k=l*[.93,1]+[0,0];k[:,1]=2.91+(k[:,1]-2.91)*.86;out+=stitches(f(k[:,0],k[:,1])+[0,0,-.012],(0,0,-1.),'thread',.10,.06,.014,.004,.85)
    g=lambda x,y:ADM(x,y)+np.array([0,0,-.17]);u=np.linspace(-1,1,25)[None];r=np.linspace(0,1,7)[:,None];yy=2.04+r*(.55+.16*(1-abs(u)));xx=np.broadcast_to(u*1.82,yy.shape);p=g(xx,yy);out.append(('smooth',piece(p,normal(g,xx,yy,(0,0,-1.)),np.linspace(.02,.98,25)[None],np.clip(.64-.10*r+0*u,0,1))));out.append(cord_(np.concatenate([p[:,0],p[-1,1:-1],p[::-1,-1]]),'edge',.045,6,(.42,.92)))
    for s in(-1,1):
        for y in(2.98,3.38):c=f(np.array([s*1.30]),np.array([y]))[0];out+=disc(c+[0,0,-.03],FRONT,.13,'gold',.72,16,.05);out+=ring(c+[0,0,-.03],FRONT,.13,.024,'gold',16)
    c=g(np.array([0.]),np.array([2.56]))[0];out+=disc(c+[0,0,-.02],FRONT,.12,'gold',.72,16,.05);out+=sidering(ADM.W0+.13,.34,'gold','smooth');return out
def amirale_handle():return twohandles(ADM,ADMB,'smooth','thread',1.08,1.02,2.30,lambda S,x:ovalpatch(S,x,1.20,.22,.40,'smooth','thread','gold'))
def amirale_charm():return fob(np.array([-1.08,.36,-.96]),'smooth','thread',lambda c:compass(c,.17,'gold','stone'))
# ================================================================== 12 · a sealed letter
def cachet():
    W,H,D0,D,low=3.05,3.25,.50,.72,2.30;P=Panel(W*.985,W,H,D0,D,.30,.20,.11);B=Panel(W*.985,W,H,D0,D,.30,.20,.08,1);L=Flap(P,low,.10,W+.045,.20);h=.50;out=[]
    out+=chevrons(P,W+.1,-W,W,.9,H,'quilt',h,.105,(0,0,-1.),.0,fader(P));out+=chevrons(B,W+.1,-W,W,.1,H,'quilt',h,.095,(0,0,1.),0.,fader(B));cut=lambda x:L.end-1.42*np.clip(abs(x)/L.wide_,0,1);X=np.unique(np.r_[lines(-L.wide_,0,(W+.1)/12,0.),lines(0,L.wide_,(W+.1)/12,0.)])
    # The flap ends in a point that follows the seams of the quilting.
    oy=L.end%h;hint=L.hint
    def g(x,s):d=.105*abs(sin(pi*((s-oy)/h-3*(1-abs(x)/(W+.1)))))**.60*np.clip((cut(x)-s)/.22,0,1)**.6*np.clip((L.wide_-abs(x))/.22,0,1)**.6;return L(x,s)+normal(L,x,s,hint)*d[...,None]
    ty=4*h;S=lines(0,L.end,h/6,oy)
    for j in range(-1,int(L.end/ty)+2):
        a,b=oy+j*ty,oy+(j+1)*ty;k=np.linspace(0,1,25)[:,None];x=X[None];lo=np.minimum(np.maximum(a,0),cut(x));hi=np.minimum(b,cut(x))
        if (hi-lo).max()<1e-6:continue
        s=lo+(hi-lo)*k;xx=np.broadcast_to(x,s.shape);p=g(xx,s);n=normal(g,xx,s,hint);out.append(('quilt',piece(p,n,np.clip((xx+W+.1)/(2*W+.2),.004,.996),np.clip((s-a)/ty,.004,.996))))
    v=np.linspace(0,cut(L.wide_),13);x=np.linspace(-1,1,33)*L.wide_;e=np.concatenate([L(np.full(13,-L.wide_),v),L(x,cut(x))[1:-1],L(np.full(13,L.wide_),v)[::-1]]);out.append(cord_(e,'leather',.060,6,(.42,.92)));x=x*.93;out+=stitches(L(x,cut(x)-.20)+normal(L,x,cut(x)-.20,hint)*.09,normal(L,x,cut(x)-.20,hint),'thread');x=np.linspace(-L.wide_+.02,L.wide_-.02,33);out.append(cord_(L(x,0*x+.02)+[0,0,.02],'leather',.075,7,(.42,.92)))
    out+=gusset(P,'leather',.50,.24);out+=piping(P,'leather',.052);out+=piping(B,'leather',.052);out.append(lid(W*.985,D0,'lining'));out+=eyelets(L,W,D0,'gold','dark');c=L(np.array([0.]),np.array([L.end-.44]))[0]+[0,0,-.06];out+=seal(c,.52,'gold','wax');return out
def twochains(metal):
    out=[]
    for s in(-1,1):out+=list(chain(metal,.30,.105,.036,5,9,s*.17,True))
    return [(metal,join([m for _,m in out]))]
# ================================================================== what the library reads
BAGS=dict(
 vauclair=dict(body=vauclair,strap=lambda:chain('gold',.52,.20,.066)),lunette=dict(body=lunette,charm=lunette_charm,strap=lambda:chain('gold',.40,.15,.048)),marlowe=dict(body=marlowe,handle=marlowe_handle,charm=marlowe_charm,strap=lambda:leatherstrap('denimdark','denimdark',.19,'thread')),
 serenade=dict(body=serenade,charm=serenade_charm,strap=lambda:leatherstrap('patentside','edge',.15,'thread',.060)),palatine=dict(body=palatine,handle=palatine_handle,charm=palatine_charm),violaine=dict(body=violaine,strap=lambda:chainstrap('gold','leather',.46,.158,.038,.104)),
 noctelle=dict(body=noctelle,handle=noctelle_handle,charm=noctelle_charm),belrive=dict(body=belrive,handle=belrive_handle,strap=lambda:leatherstrap('navy','navy',.21,'cream')),paravent=dict(body=paravent,handle=paravent_handle,strap=lambda:chainstrap('gold','leather',.50,.185,.046,.128)),
 rosepalais=dict(body=rosepalais,handle=rosepalais_handle,charm=rosepalais_charm),amirale=dict(body=amirale,handle=amirale_handle,charm=amirale_charm,strap=lambda:leatherstrap('smooth','edge',.20,'thread')),cachet=dict(body=cachet,strap=lambda:twochains('gold')))
parts={b+'_'+p:f for b,d in BAGS.items() for p,f in d.items()}
def recipes():
    def c(a,b,l,s=None,kind='at_cloth'):return dict(kind=kind,color=a,deep=b,lit=l,**(dict(shadow=s) if s else {}))
    def p(kind,a,b,l,**k):return dict(kind='bg_'+kind,color=a,deep=b,lit=l,**k)
    def m(a='#cda45a',b='#6b4a1c',l='#ffedbb'):return c(a,b,l,kind='at_plate')
    def gem(a,b,l):return dict(kind='at_gem',color=a,deep=b,lit=l)
    dark=c('#221f22','#0c0b0d','#4d4a52','#050506');G='metal';Q='lacquer';S='satin'
    T=dict(
     vauclair=("The Polestar Velvet",dict(velvet=p('chevron','#1f2a78','#0b0f38','#7d8fe6',petal='#33409c',style='velvet'),side=c('#28347f','#10163f','#5c6bc4','#0a0e2a'),edge=c('#1b2360','#0a0d2b','#5361b4','#060820'),thread=c('#5a68c0','#2b3678','#a8b3f2','#1c2455'),lining=c('#8a7ab0','#4a3e6e','#c2b5e0','#33294f'),dark=dark,gold=m(),stone=gem('#cfe0ff','#6f8fd8','#ffffff')),dict(velvet='velvet',side=S,edge=S,thread=S,lining='silk',dark=Q,gold=G)),
     lunette=("The Acorn Crescent",dict(canvas=p('canvas','#6d5138','#3a2817','#a98a66',accent='#b7986d'),leather=c('#7a4a2b','#3f2312','#b98258','#2b170b'),edge=c('#5a341d','#2e190c','#94653f','#1e1007'),thread=c('#d9b98a','#94744a','#f7e3c0','#6f5633'),gold=m()),dict(canvas='linen',leather=Q,edge=Q,thread=S,gold=G)),
     marlowe=("The Harbour Denim",dict(denim=p('denim','#33506f','#17283c','#7d9cba',accent='#c5cdbd'),denimdark=c('#2a435f','#13212f','#627f9d','#0c1621'),thread=c('#d3a15a','#8c6430','#f4d49c','#664821'),coral=gem('#d8553f','#7a1f14','#ffd0c2'),dark=dark,gold=m()),dict(denim='linen',denimdark='linen',thread=S,dark=Q,gold=G)),
     serenade=("The Lyre Baguette",dict(patent=c('#6b1420','#28050b','#e58a94','#160205'),patentside=c('#5c111c','#240409','#c06872','#140204'),edge=c('#4a0d17','#1d0307','#a45660','#100103'),thread=c('#93303c','#4c121b','#d47d86','#360a11'),lining=c('#b99a7c','#745b43','#e6cfb6','#574330'),gold=m(),stone=gem('#c22a40','#4d0713','#ffc0c8')),dict(patent=Q,patentside=Q,edge=Q,thread=S,lining='silk',gold=G)),
     palatine=("The Palatine Croco",dict(croc=p('croc','#c01569','#4f0428','#ff9ccb'),leather=c('#b8145f','#5a062e','#f277ad','#3b031d'),edge=c('#8f0d48','#430421','#d5588f','#2c0215'),thread=c('#e67eb2','#9a3a69','#ffcbe2','#74264c'),lining=c('#d99ab8','#91567a','#f7d2e3','#6d3d59'),gold=m()),dict(croc=Q,leather=Q,edge=Q,thread=S,lining='silk',gold=G)),
     violaine=("The Lavender Matelassé",dict(quilt=dict(kind='hb_quilt',style='pebble',color='#bdbfec',deep='#7f80b4',lit='#f6f5ff',petal='#d3d4f6'),leather=c('#b9bbe9','#7a7cb0','#ecedff','#5e6090'),thread=c('#cdd2f3','#8d93c2','#f6f7ff','#6d73a0'),lining=c('#8f7fb4','#544672','#c5b8e2','#3d3256'),dark=dark,gold=m('#c9b076','#6b5727','#fff3cb'),stone=gem('#9a78d6','#452c7c','#eadcff')),dict(quilt=Q,leather=Q,thread=S,lining='silk',dark=Q,gold=G)),
     noctelle=("The Night Owl Tote",dict(quilt=dict(kind='hb_quilt',style='pebble',color='#252329',deep='#0b0a0d',lit='#8f8c99',petal='#3c3942'),leather=c('#28262c','#0d0c10','#77747f','#070608'),thread=c('#4a4751','#1f1d24','#85818f','#131217'),lining=c('#7a2436','#3d0d18','#b85a6c','#29070f'),dark=dark,gold=m('#d6bd86','#7a6331','#fff6d8'),stone=gem('#f0b43c','#84530d','#fff0bf')),dict(quilt=Q,leather=Q,thread=S,lining='silk',dark=Q,gold=G)),
     belrive=("The Regatta",dict(quilt=p('diagonal','#efe8d6','#b8ab8c','#ffffff',petal='#cfc3a5'),cream=c('#efe7d4','#b6a887','#fffcf3','#97896a'),navy=c('#1f3157','#0c1529','#5b75ab','#070d1b'),thread=c('#c9b98f','#8a7a52','#f3e8c8','#685b3a'),lining=c('#6f8fb5','#3d5776','#adc7e3','#2a3e57'),gold=m('#b98f45','#5e4015','#f3d796')),dict(quilt=Q,cream=Q,navy=Q,thread=S,lining='silk',gold=G)),
     paravent=("The Folding Screen",dict(leather=c('#d9a3a6','#956468','#fbdcdb','#754a4e'),edge=c('#241d20','#0d0a0c','#6a5c62','#070506'),thread=c('#f0c8c8','#b07f82','#ffeceb','#8c6164'),lining=c('#b57a4c','#6e4526','#e4b189','#503018'),dark=c('#7f5054','#452a2d','#b18084','#2f1b1d'),gold=m(),pearl=dict(kind='pearl',color='#f8f0ea')),dict(leather=Q,edge=Q,thread=S,lining='silk',dark=Q,gold=G)),
     rosepalais=("The Rose Palace Duet",dict(rose=c('#efaeb4','#b5727a','#ffe3e3','#925861'),cream=c('#f0e6cd','#b7a880','#fffbee','#978962'),thread=c('#dccdab','#9d8d66','#fbf2da','#7b6d4a'),lining=c('#d98f98','#935660','#f8cbd0','#6e3d46'),gold=m()),dict(rose=Q,cream=Q,thread=S,lining='silk',gold=G)),
     amirale=("The Admiral",dict(navy=p('pebble','#23304f','#0d1424','#6f83b4'),smooth=c('#24324f','#0e1524','#6377a3','#080d18'),edge=c('#1a2540','#0a101e','#52648d','#060a14'),thread=c('#7f90b8','#43527a','#c3cfec','#2f3b5b'),lining=c('#a3763f','#5e3f1b','#dcb47b','#432c10'),gold=m('#b48a48','#5c3f18','#f2d698'),stone=gem('#d6e6ff','#7996d6','#ffffff')),dict(navy=Q,smooth=Q,edge=Q,thread=S,lining='silk',gold=G)),
     cachet=("The Sealed Letter",dict(quilt=p('chevron','#571a27','#22070d','#bd6a78',petal='#7c3442',style='gloss'),leather=c('#5a1b28','#24080e','#a9545f','#160408'),thread=c('#8a3b49','#451721','#c87a86','#2e0d14'),wax=c('#a3182a','#480610','#ee7580','#2d0309'),lining=c('#c7a987','#80664a','#efd9c0','#5f4a33'),dark=dark,gold=m()),dict(quilt=Q,leather=Q,thread=S,wax=Q,lining='silk',dark=Q,gold=G)))
    return {k:dict(type='8-3',name=n,pieces=[dict(id=q,kind='purses',part=k+'_'+q,bone='handbag') for q in BAGS[k]],materials=M,surfaces=s) for k,(n,M,s) in T.items()}

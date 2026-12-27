"""Umbrellas. They belong to no outfit. The grip is the origin and the tip points up, so the mod only has to turn them.
An umbrella has the panels stick, open, closed and tie. open and closed are the same meshes in two places: point for point the mod folds one into the other."""
from .tailor import *
from .modern import lit,cord_
N=10;R=9.0;DEPTH=3.6;HUB=-17.0;THETA=1.18;LONG=9.7
def cloth(phi,s,shut,off=0):
    """A place on the cloth. phi: round the shaft, s: from the crown to the edge, shut: 0 or 1, off: above the cloth."""
    phi,s,off=np.broadcast_arrays(np.asarray(phi,float),np.asarray(s,float),np.asarray(off,float));u=phi*N/TAU;m=sin(pi*(u%1))**.8
    if shut:
        # Folded down along the shaft. The cloth between two ribs makes one flap, and all flaps are laid round it the same way.
        full=ease(s/.30)*(1-.55*bell(s-.66,.10))*(1+.35*ease((s-.76)/.24));r=.30+.10*s+m*(.62*full+.05*off);a=phi+m*(.95-.25*s);return np.stack([(r+off*.62)*sin(a),HUB+.10+LONG*s+.30*m*s,-(r+off*.62)*cos(a)],-1)
    e=s*(1-.075*m*ease((s-.35)/.65));t=THETA*e;k=R/sin(THETA);r=k*sin(t);h=DEPTH*(1-cos(t))/(1-cos(THETA))+.42*m*sin(pi*np.clip(e,0,1)**.8)*.8;n=np.stack([sin(t)*.62*sin(phi),-cos(t*.9),-sin(t)*.62*cos(phi)],-1);n=unit(n)
    return np.stack([r*sin(phi),HUB+h+0*phi,-r*cos(phi)],-1)+n*off[...,None]
def both(p,mat,v,shut,gap=.05,under=None,u=(.02,.98)):
    """Cloth with two sides."""
    n=normals(p,True);c=p-np.stack([0*p[...,0],p[...,1],0*p[...,2]],-1);up=c+np.array([0,-3.,0]) if not shut else c;n=n*np.sign((n*up).sum());w=np.linspace(u[0],u[1],p.shape[1])[None]
    from .modern import piece
    yield mat,piece(p,n,w,v);yield mat,piece(p-n*gap,-n,w,np.clip(np.asarray(v)*.0+(.40 if under is None else under),0,1))
def canopy(shut):
    c=N*8+1;phi=np.linspace(0,TAU,c)[None];s=np.linspace(.035,1,13)[:,None];m=sin(pi*((phi*N/TAU)%1));p=cloth(phi,s,shut)
    yield from both(p,'canopy',np.clip((.52+.30*m if not shut else .40+.46*m)-.06*s,.03,.97),shut,under=np.clip(.34+.16*m,0,1))
    # A narrow hem of lace lies on the cloth above the frill.
    q=cloth(phi,np.linspace(.86,.985,3)[:,None],shut,.035);yield from laced(q,shut,9)
    for at,wide,lift in((1.0,.80,.10),(.80,.62,.22),(.58,.50,.20)):yield from frill(at,wide,lift,shut)
def laced(q,shut,repeat):
    from .modern import piece
    n=normals(q,True);c=q*[1,0,1]+(0 if shut else np.array([0,-3.,0]));n=n*np.sign((n*c).sum());w=abs((np.linspace(0,repeat*2,q.shape[1])%2)-1)*.97+.015;yield 'lace',piece(q,n,w[None],np.linspace(.08,.92,len(q))[:,None])
def frill(at,wide,lift,shut):
    """A gathered frill. Its upper edge is sewn to the cloth, the lower one stands out in deep waves."""
    from .modern import piece
    P=6;c=N*P*5+1;phi=np.linspace(0,TAU,c)[None];k=np.linspace(0,1,3)[:,None];w=sin(phi*N*P)+.35*sin(phi*N*3+1.3);g=wide/(LONG+.6);s=at+(g*k*1.02 if at>=1 else g*k);z=.03+lift*k**.8+.27*k*w*(wide/.8)
    base=cloth(phi,np.minimum(s,1),shut,np.where(k>0,z,.03));over=np.maximum(0,s-1)
    if at>=1:
        # Past the edge it goes on in the direction of the cloth.
        d=unit(cloth(phi,1.,shut)-cloth(phi,.93,shut));base=base+d*(over*(LONG+.6))[...,None]
    n=normals(base,True);o=base*[1,0,1]+(0 if shut else np.array([0,-3.,0]));n=n*np.sign((n*o).sum());v=np.clip(.66+.24*w*k-.14*(1-k),.04,.97);x=np.linspace(.02,.98,c)[None]
    yield 'frill',piece(base,n,x,v);yield 'frill',piece(base-n*.035,-n,x,np.clip(v-.16,.03,.97))
def frame(shut):
    """Ten curved ribs, ten stretchers and the runner that slides on the shaft."""
    run=-7.6 if shut else -11.4
    for i in range(N):
        a=TAU*i/N;s=np.linspace(.03,1.035,11);q=cloth(a,np.minimum(s,1),shut,-.10)
        q[-1]+=unit(q[-1]-q[-3])*.30;yield 'metal',uv(tube(q,.052,4),None,(.45,.95));j=cloth(a,.50,shut,-.16);e=np.array([sin(a),0,-cos(a)]);b=e*.27+[0,run,0];yield 'metal',uv(tube(np.linspace(b,j,3),.042,4),None,(.40,.92))
        # A small bead covers every end.
        yield 'metal',uv(orb(q[-1],[.10,.10,.10],6,4),None,(.5,.98))
    y=np.array([-.42,-.36,-.10,0,.10,.55,.62]);r=np.array([.20,.30,.30,.24,.30,.27,.20]);yield turned(run+y,r,'metal')
def turned(y,r,mat,n=14,v=(.35,.95)):
    """Work from the lathe round the shaft."""
    from .modern import piece
    a=np.linspace(0,TAU,n+1)[None];y=np.asarray(y,float)[:,None];r=np.asarray(r,float)[:,None];p=np.stack([r*sin(a),y+0*a,-r*cos(a)],-1);n_=normals(p,True);n_=n_*np.sign((n_*(p*[1,0,1])).sum());return mat,piece(p,n_,a/TAU*.96+.02,v[0]+(v[1]-v[0])*(.5+.5*cos(a-.6)))
def stick():
    """The shaft of pale wood, with a turned handle below and a tip of metal above."""
    y=np.linspace(-1.95,HUB-.10,9);yield turned(y,0*y+.165,'wood',10)
    y=[-2.05,-1.98,-1.80,-1.62,-1.20,-.60,.10,.80,1.35,1.72,1.95,2.20,2.55,2.82,2.98,3.02];r=[.16,.25,.30,.24,.27,.33,.37,.34,.27,.22,.27,.42,.47,.36,.16,.01];yield turned(y,r,'wood',16)
    for at in(-2.02,-1.70,1.80):yield turned([at-.09,at-.05,at+.05,at+.09],[.20,.32,.32,.20],'metal',14)
    y=[HUB+.42,HUB+.36,HUB+.02,HUB-.10,HUB-.24,HUB-.42,HUB-1.0,HUB-1.22,HUB-1.36,HUB-1.52,HUB-1.62,HUB-1.64];r=[.17,.34,.40,.52,.40,.20,.13,.12,.21,.21,.10,.01];yield turned(y,r,'metal',14)
    # A silk bow at the collar of the handle.
    c=np.array([0,-2.45,-.24]);yield from bow(c,(1,0,0),(0,1,0),(0,0,-1),1.02)
def bow(c,e,d,o,z):
    e,d,o=(np.asarray(q,float) for q in(e,d,o));from_=lambda x,y,w:c+e*x*z+d*y*z+o*w*z
    from .modern import piece
    for s in(-1,1):
        t=np.linspace(0,1,13)[:,None];w=np.linspace(-1,1,5)[None];a=TAU*t;x=s*(.06+.52*(1-cos(a))/2);y=w*(.10+.17*sin(pi*t))-.07*(1-cos(a))/2;h=.05+.15*sin(a)+.03*w*w;p=np.stack([from_(*q) for q in zip(np.broadcast_to(x,(13,5)).ravel(),y.ravel(),np.broadcast_to(h,(13,5)).ravel())]).reshape(13,5,3);n=normals(p,False)
        yield 'ribbon',piece(p,n,np.linspace(.03,.97,5)[None],np.clip(.55+.30*sin(a),.05,.97));yield 'ribbon',piece(p-n*.02,-n,np.linspace(.03,.97,5)[None],np.clip(.42+.25*sin(a),.05,.97))
        t=np.linspace(0,1,9)[:,None];x=s*(.05+.30*t**.8)+w*(.09+.05*t);y=.05+1.35*t+.10*s*t-.10*abs(w)*(t>.99);h=.06+.05*sin(6*t+s);p=np.stack([from_(*q) for q in zip(x.ravel(),np.broadcast_to(y,(9,5)).ravel(),np.broadcast_to(h,(9,5)).ravel())]).reshape(9,5,3);n=normals(p,False);n=n*np.sign((n*o).sum())
        yield 'ribbon',piece(p,n,np.linspace(.03,.97,5)[None],np.clip(.62-.16*sin(5*t),.05,.97));yield 'ribbon',piece(p-n*.02,-n,np.linspace(.03,.97,5)[None],np.clip(.42+0*t,.05,.97))
    yield 'ribbon',uv(orb(from_(0,0,.08),[.12*z,.14*z,.11*z],10,6),None,(.40,.85))
def tie():
    """The ribbon that holds the folded cloth."""
    y=HUB+.10+LONG*.66;a=np.linspace(0,TAU,25)[None];k=np.linspace(-1,1,3)[:,None];r=.86+.02*(1-k*k);p=np.stack([r*sin(a),y+.17*k+0*a,-r*cos(a)],-1);n=unit(p*[1,0,1]);from .modern import piece
    yield 'ribbon',piece(p,n,a/TAU*.96+.02,np.clip(.66-.12*k*k,0,1));yield 'ribbon',piece(p-n*.03,-n,a/TAU*.96+.02,.4+0*k)
    yield from bow(np.array([0,y,-.88]),(1,0,0),(0,1,0),(0,0,-1),.95)
def opened():yield from canopy(0);yield from frame(0)
def closed():yield from canopy(1);yield from frame(1)
parts=dict(stick=stick,open=opened,closed=closed,tie=tie)
parts=shared(parts,dict(wood='handle'))

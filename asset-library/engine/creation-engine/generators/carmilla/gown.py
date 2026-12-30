"""The gown. Its lines are few and long: a crescent that rises from the breast over the shoulder, a collar parted behind like a folded wing, and one mantle of
near black velvet that opens from the hip over crimson satin and runs out into the train."""
import numpy as np
from numpy import sin,cos,pi
from ..core import Mesh,join,unit,TAU
from . import measures as M
from .form import ease,bell,curve,table,sheet,rod,ball,trunk,arm,short,normals,ARM
from .cloth import fold,polish,facet
from .hair import drop
from .needle import strip
def neck(a):
    """Height of the upper edge of the bodice: a narrow cut to the breast bone, high at the shoulders, straight behind."""
    a=abs((np.asarray(a,float)+pi)%TAU-pi);return np.interp(a,[0,.10,.30,.55,.82,1.1,1.5,2.0,2.5,pi],[3.05,2.72,2.00,1.42,.96,.76,.70,.70,.82,.92])
def waist(a):
    """Its lower edge: a long point in front, short over the hips, a small point behind."""
    a=abs((np.asarray(a,float)+pi)%TAU-pi);return 6.75+2.85*np.exp(-(a/.42)**1.6)+1.1*np.exp(-((pi-a)/.40)**1.7)
def under_bodice(a,y,off):
    """The bodice lies on the body, and below the waist on the skirt."""
    p=trunk(a,np.minimum(y,8.3),off);q=skirt_at(a,y,off*.6);k=ease((y-7.0)/1.2)[...,None] if np.ndim(y) else ease((y-7.)/1.2);return p*(1-k)+q*k
SEAMS=[(.30,.20),(.86,.62),(1.62,1.62),(2.45,2.62)]    # direction of the seams at the breast and at the waist
def panel(a0,a1,mat,off=.10,cols=22,rows=52,base=.5):
    """One panel between two seams. a0, a1: their directions above and below."""
    k=np.linspace(0,1,cols)[None];t=np.linspace(0,1,rows)[:,None]
    a=0
    for _ in range(3):
        y0=neck(a if np.ndim(a) else a0[0]+(a1[0]-a0[0])*k);y1=waist(a[-1:] if np.ndim(a) else a0[1]+(a1[1]-a0[1])*k);y=y0+(y1-y0)*t;f=ease((y-2.6)/3.6);a=(a0[0]*(1-f)+a0[1]*f)*(1-k)+(a1[0]*(1-f)+a1[1]*f)*k
    round_=.045*np.sqrt(np.clip(1-(2*k-1)**2,0,1));p=under_bodice(a,y,off+round_);return mat,sheet(p,np.clip(base+.13*sin(pi*k)-.06+0*t+.05*bell(y-3.2,.9),.05,.95),toward=(0,5,0)),p
def bodice():
    pieces=[];cords=[];s=SEAMS
    pieces.append(panel((-s[0][0],-s[0][1]),s[0],'crimson',base=.50))
    for g in(-1,1):
        m=lambda q:(g*q[0],g*q[1]);pieces.append(panel(m(s[0]),m(s[1]),'velvet',base=.58));pieces.append(panel(m(s[1]),m(s[2]),'velvet',base=.52));pieces.append(panel(m(s[2]),m(s[3]),'velvet',base=.50));pieces.append(panel(m(s[3]),(g*pi,g*pi),'velvet',base=.50))
        n=lambda p:unit(p*[1,0,1]);p=pieces[-4][2];cords.append(rod(p[:,0]+n(p[:,0])*.03,.040,6));p=pieces[-3][2];cords.append(rod(p[:,0]+n(p[:,0])*.01,.024,5))
    for mat,m,_ in pieces:yield mat,m
    p=pieces[0][2];n=normals(p);n=n if n[20,10,2]<0 else -n;yield 'stomacher',sheet((p+n*.025)[1:-1,1:-1],np.linspace(0,1,50)[:,None],np.linspace(0,1,20)[None],n=n[1:-1,1:-1])
    a=np.linspace(-pi,pi,161);p=under_bodice(a[None],neck(a)[None],.13)[0];cords.append(rod(p,.050,6,closed=True));p=under_bodice(a[None],waist(a)[None],.15)[0];cords.append(rod(p,.060,6,closed=True));yield 'gold',polish(join(cords))
    # A lining that closes the edge towards the skin.
    t=np.linspace(0,1,4)[:,None];p=under_bodice(a[None],neck(a)[None]+.5*t,.11-.08*np.minimum(1,t*3));yield 'lining',sheet(p[::1],.35,n=-unit(p*[1,0,1]))
def girdle():
    """A narrow girdle low on the hips. From its clasp a fine chain of blades and garnets runs down the front of the skirt."""
    out=[];g=[];a=np.linspace(-pi,pi,121);y=7.25+1.95*np.exp(-(a/.50)**2)+.35*bell(abs(a)-pi,.6)
    for d,r in((0,.065),(.22,.035)):out.append(rod(skirt_at(a[None],(y+d)[None],.44)[0],r,6,closed=True))
    c=skirt_at(np.array([[0.]]),np.array([[9.65]]),.46)[0,0];k=np.linspace(-2.5,2.5,28);out.append(rod(c+np.stack([.42*sin(k),-.36*cos(k),.02*k*k],1),.075*np.sqrt(np.clip(1-(k/2.6)**2,.04,1))*1.5,8));g.append(drop(c+[0,.02,-.04],.17,.27))
    y=c[1]+.42
    for i,L in enumerate((.70,.80,.90,1.0,1.15)):
        q=skirt_at(np.zeros((1,8)),np.linspace(y,y+L,8)[None],.34)[0];out.append(rod(q,[.012,.055,.012],6,.5,up=(0,0,-1.)));e=skirt_at(np.array([[0.]]),np.array([[y+L+.14]]),.36)[0,0];g.append(drop(e,.075,.12));y+=L+.28
    yield 'gold',polish(join(out));yield 'garnet',facet(join(g))
def gorget():
    """Ceremonial gold: a slim crescent that lies on the collar bones, with narrow rays of unequal length and one drop in the cut of the bodice."""
    out=[];g=[];a=np.linspace(-1.35,1.35,91);y=.62+.78*np.exp(-(a/.62)**2);p=trunk(a[None],y[None],.07)[0]
    for d,r in((0,.055),(.13,.026)):out.append(rod(trunk(a[None],(y+d)[None],.07)[0],r,6))
    for i in range(-9,10):
        t=i*.112;y0=.62+.78*np.exp(-(t/.62)**2)+.15;L=.62*np.exp(-(t/.52)**2)+.20+(.14 if i%2==0 else 0);q=trunk(np.full((1,8),t*(1.0)),np.linspace(y0,y0+L,8)[None],.085)[0];out.append(rod(q,[.020,.050,.008] if i%2 else [.026,.066,.010],6,.5,up=unit(np.array([sin(t),-.3,-cos(t)]))))
        if i%2==0 and abs(i)<8:g.append(ball(trunk(np.array([[t]]),np.array([[y0+.03]]),.13)[0,0],.055,9,6))
    c=trunk(np.array([[0.]]),np.array([[2.45]]),.11)[0,0];out.append(rod(curve([trunk(np.array([[0.]]),np.array([[1.9]]),.1)[0,0],c+[0,-.18,0]],5),.018,5));g.append(drop(c+[0,.05,0],.115,.20));yield 'gold',polish(join(out));yield 'garnet',facet(join(g))

# ---------------------------------------------------------------- shoulders and collar
def blade(I,O,rise,mat,lining,cols=57,rows=15,base=.5,thick=.05,curl=.0,edge=.045,ribs=()):
    """A curved shell between an inner and an outer line, lined, with a fine gold rim. rise: how high it is vaulted between them."""
    I,O=(curve(x,cols) for x in(I,O));k=np.linspace(0,1,rows)[:,None,None];up=np.array([0,-1.,0]);span=np.linalg.norm(O-I,axis=1)[None,:,None];p=I[None]*(1-k)+O[None]*k+up*np.sin(pi*k*.92)*rise*span+up*curl*span*k**3;n=normals(p,toward=None);n=n if n[rows//2,cols//2]@up>0 else -n
    v=np.clip(base+.18*(n@unit(np.array([.0,-1.,-.45])))+.10*k[...,0]**3,.05,.95);yield mat,sheet(p,v,n=n);yield lining,sheet(p-n*thick*2,np.clip(.42-.18*(1-k[...,0]),.05,.9),n=-n);rim=[rod(p[-1]-n[-1]*thick,edge,7)]
    for j in ribs:rim.append(rod(p[1:,int(j*(cols-1))]+n[1:,int(j*(cols-1))]*.01,[.030,.022,.034],5))
    yield 'gold',polish(join(rim))
def mirrored(f):
    for n,m in f:
        yield n,m;v=m.vertices.copy();v[:,0]*=-1;v[:,5]*=-1;yield n,Mesh(v,m.faces[:,::-1])
def shoulders():
    """One long crescent of velvet that leaves the breast, passes over the shoulder with a lifted edge and ends between the shoulder blades. A second fold of
    the same cloth lies under it and falls into the sleeve, so the shoulder belongs to the gown."""
    def one():
        yield from blade([(.95,2.55,-2.12),(1.75,1.45,-1.42),(2.35,.80,-.55),(2.45,.62,.25),(2.15,.80,1.05),(1.25,1.65,1.75),(.45,2.9,1.78)],[(1.02,2.78,-2.20),(2.75,2.05,-2.05),(4.35,.85,-1.15),(5.05,-.15,.35),(4.30,.50,1.80),(2.45,1.85,2.35),(.50,3.2,1.90)],.17,'velvet','crimson',base=.46,curl=.09,edge=.038)
        yield from blade([(1.35,2.75,-2.0),(2.25,1.75,-1.35),(2.70,1.20,-.45),(2.75,1.10,.30),(2.40,1.30,1.10),(1.45,2.35,1.70)],[(1.45,3.25,-2.12),(2.95,3.35,-1.85),(3.95,3.05,-.95),(4.35,2.65,.35),(3.85,3.15,1.50),(1.60,3.25,1.92)],.20,'velvet','lining',base=.38,curl=-.10,edge=.026)
    yield from mirrored(one())
def collar():
    """High at the sides, low in front and parted behind, where the hair falls through."""
    def one():
        n=61;s=np.linspace(0,1,n);I=curve([(1.18,1.55,-1.25),(1.72,1.05,-.80),(1.98,.72,.0),(1.72,.72,.85),(1.05,.95,1.42),(.62,1.12,1.58)],n);T=curve([(1.24,1.50,-1.32),(2.80,.52,-1.60),(4.30,-.75,-.85),(5.00,-2.45,.55),(4.85,-4.30,2.0),(4.25,-5.95,3.15),(3.15,-4.25,3.75),(2.05,-2.55,3.62),(1.10,-1.15,3.05)],n)
        k=np.linspace(0,1,23)[:,None,None];mid=(I+T)/2-np.stack([.10*(T-I)[:,0],0*s,.10*(T-I)[:,2]],1)*1.6;p=I[None]*(1-k)**2+2*k*(1-k)*mid[None]+T[None]*k*k;wave=.045*np.sin(pi*k[...,0])*np.cos(TAU*7*s)[None];nn=normals(p);nn=nn if (nn[12,30]@unit(np.array([1.,0,.6])))>0 else -nn;p=p+nn*wave[...,None]
        inner=p-nn*.05;K=k[...,0];yield 'night',sheet(p+nn*.05,np.clip(.46+.10*np.cos(TAU*7*s)[None]+.16*K,.05,.9),n=nn);yield 'border',join(strip(inner[::-1],-nn[::-1],(3,46),[.5,1.0,1.35,1.2,.8],14,5,4,.03,.10));yield 'lining',sheet(inner,np.clip(.20+.12*np.cos(TAU*7*s+pi)[None]+.50*K**1.4,.05,.95),n=-nn);e=[rod(np.concatenate([p[2:,0],p[-1,1:-1],p[::-1,-1]]),.042,7)]
        for c in (.30,.52,.74):j=int(c*(n-1));e.append(rod(p[1:,j]-nn[1:,j]*.045,[.030,.020,.012],6))
        yield 'gold',polish(join(e))
    yield from mirrored(one())

# ---------------------------------------------------------------- skirts and train
STAND=[(6.3,1.70,1.26,1.20,.02),(7.0,1.80,1.30,1.32,.06),(8.0,2.18,1.44,1.70,.10),(9.2,2.66,1.58,2.10,.12),(10.6,2.92,1.76,2.32,.12),(12.5,3.02,2.00,2.50,.12),(15.,3.18,2.40,2.85,.12),(18.,3.62,3.00,3.65,.12),(21.,4.75,4.00,5.40,.12),(23.3,6.20,5.15,7.30,.12),(24.,6.7,5.6,8.0,.12)]
def skirt_at(a,y,off=0.):
    a,y=np.broadcast_arrays(np.asarray(a,float),np.asarray(y,float));w,f,b,m=table(STAND,y);s,c=sin(a),cos(a);x=(w+off)*np.sign(s)*abs(s)**.94;z=-(np.where(c>0,f,b)+off)*np.sign(c)*abs(c)**.94+m;return np.stack([x,y+0.,z],-1)
LENGTH=M.pixels(8.)             # eight blocks behind her heels
def outline(a,grow=0.):
    """Where the cloth of each direction ends on the floor. In front that is the hem, behind it is the long leaf of the train."""
    q=abs(((np.asarray(a,float)+pi)%TAU)-pi)/pi;s=np.sign(sin(a));L=LENGTH+grow
    x=np.interp(q,[0,.18,.34,.48],[0,3.6,6.35,7.9]);far=curve(np.array([(0,0,-6.35),(.17,3.7,-5.6),(.32,6.6,-3.1),(.45,8.6,1.2),(.55,10.8,8.5),(.64,13.4,L*.22),(.73,15.2,L*.40),(.81,14.0,L*.60),(.885,10.4,L*.785),(.945,5.8,L*.92),(.975,3.0,L*.975),(1.,0.,L)]),900);o=np.maximum.accumulate(far[:,0]);x=np.interp(q,o,far[:,1])+grow*.55*ease((q-.42)/.2)*(1-ease((q-.86)/.14));z=np.interp(q,o,far[:,2]);return np.stack([s*x,23.85+0*q,z],-1)
def flutes(a,t,count,seed=0.):
    """Folds of unequal width that start at the hip and never cross. Round crests, narrow valleys."""
    ph=count*a+1.1*sin(3*a+seed)+.7*sin(7*a+1.7*seed)+.35*sin(5*a+2+3*t)*t;f=(.5+.5*cos(ph))**.75;return f*(.72+.28*sin(2.3*a+seed*2+1.))
def cloth_of(a,rows,count,off,grow=0.,seed=0.,depth=1.,top=6.35,lift=0.,waves=1.):
    """A skirt from the waist to its end on the floor, as rows by columns."""
    a=np.asarray(a,float);E=outline(a,grow);S=lambda y:skirt_at(a,np.full(a.shape,y));P=[S(y) for y in(top,7.6,9.2,11.,13.5,16.5,19.5,21.8)];foot=S(23.3);d=E-foot;L=np.linalg.norm(d*[1,0,1],axis=1,keepdims=True);g=np.clip(1.6/np.maximum(L,1.6),0,.45);A=foot+d*g*.55;A[:,1]=23.35;B=foot+d*g*1.2;B[:,1]=23.80;P+=[A,B]
    for k in(.30,.48,.66,.83,1.):q=foot+d*np.maximum(k,g*1.2+.02*k);q[:,1]=23.86;P.append(q)
    P=np.array(P);C=np.array([curve(P[:,i],260) for i in range(len(a))]);l=np.concatenate([np.zeros((len(a),1)),np.linalg.norm(np.diff(C,axis=1),axis=2).cumsum(1)],1)
    # Half of the rows stand, half lie, whatever the length of the cloth.
    down=np.array([np.interp(23.0,C[i,:,1].clip(None,23.0)+np.arange(260)*1e-6,l[i]) for i in range(len(a))])[:,None];r=np.linspace(0,1,rows)[None];h=.46;s=np.where(r<h,down*(r/h),down+(l[:,-1:]-down)*((r-h)/(1-h)).clip(0,1)**1.12);p=np.array([[np.interp(s[i],l[i],C[i,:,k]) for k in range(3)] for i in range(len(a))]).transpose(2,0,1)
    n=n_of(p);run=np.maximum(0,(s-down)).T;tall=p[...,1];lying=ease((tall-22.8)/.9);far=run/np.maximum(1,run.max());amp=depth*(.02+.50*ease((tall-9.)/13.))*(1-.0*lying)*(1+.55*bell(run-3.5,5.)*lying)*(1-.42*far)*(1-.55*bell(1-r.T,.03));f=flutes(a[None],far,count,seed);x,z=p[...,0],p[...,2]
    ripple=waves*lying*np.clip(run/5,0,1)*(1-.5*far)*(.22*(.5+.5*sin(.33*z+.21*x+1.5*sin(.17*x+seed)))+.12*(.5+.5*sin(.71*z-.33*x+2)));up=np.array([0,-1.,0]);n=unit(n*(1-lying[...,None])+up*lying[...,None]);q=p+n*(amp*f+ripple+.02+(off-.02)*ease((tall-6.5)/1.4)+lying*lift)[...,None];return q,n
def split(q):
    """Too long for one panel of the format: cut across, sharing one row."""
    return q
def crimson_skirt():
    a=np.linspace(-pi,pi,289);q,n=cloth_of(a,104,30,.02,3.4,.6,1.,waves=.35);v=fold(q,.46,1.05,True,4);yield 'crimson',sheet(q,v,u=np.linspace(0,1,289)[None]*12%1*0+np.tile(np.linspace(0,1,13)[:-1],25)[:289][None],closed=True);yield 'lining',hem(q,closed=True)
    c=q[-1]+[0,-.03,0];yield 'lining',rod(c,.075,6,closed=True)
def hem(q,closed=False):
    """The turned edge gives the cloth a thickness."""
    a=q[-1];b=q[-3];p=np.stack([a,a+[0,.10,0],b+[0,.16,0]]);return sheet(p,.3,n=np.broadcast_to([0,1.,0],p.shape))
def mantle():
    """Near black velvet. It parts below the point of the bodice, turns its crimson lining outwards along both edges and lies over the satin to the end of the train."""
    m=257;k=np.linspace(-1,1,m)
    # The opening widens downwards, so every row starts at a direction of its own.
    q0,n0=cloth_of(pi+k*(pi-.30),104,30,.30,0.,.6,1.,lift=.42);a=pi+k*(pi-.30);y=q0[...,1]
    q,n=q0,n0;v=fold(q,.40,.95,False,4);u=np.tile(np.linspace(0,1,13)[:-1],25)[:m][None];yield 'velvet',sheet(q,v,u=u,toward=None,n=n_of(q));yield 'lining',hem(q)
    # Embroidery: a border all round the hem that grows broader towards the train, and the device in the middle of the train.
    N=n_of(q);yield 'border',join(strip(q[::-1],N[::-1],(2,m-3),[1.5,1.6,2.6,3.6,4.0,3.6,2.6,1.6,1.5],46,7,4,.07,.16));yield 'emblem',device(q,N)
    rim=np.concatenate([q[4:,0],q[-1,1:-1],q[::-1,-1][:-4]]);yield 'gold',polish(rod(rim+n_edge(rim)*.02,.085,6))
    for s,c in((1,0),(-1,-1)):
        # The turned back edge: a long narrow leaf of crimson.
        e=q[6:88,c];w=(q[6:88,8 if c==0 else -9]-e);t=np.linspace(0,1,82)[:,None];wide=np.sin(pi*np.clip(t*.92+.04,0,1))**.7;g=np.linspace(0,1,9)[None,:,None];o=n_of(q)[6:88,c][:,None];l=np.linalg.norm(w,axis=1,keepdims=True);p=e[:,None]+(w/np.maximum(l,.2)*np.minimum(1.35,l*1.2)*wide)[:,None]*g+o*(.17+.28*np.sin(pi*g*.85)*wide[:,None]);yield 'crimson',sheet(p,np.clip(.50+.24*np.sin(pi*g[...,0]*.9)+0*t,.05,.95),n=n_like(p,o));yield 'gold',polish(rod(p[:,-1],.035,5));j=np.linspace(0,1,82);yield 'border',join([sheet((p+n_like(p,o)*.035)[7+i*9:7+i*9+10,1:8],np.linspace(.04,.96,7)[None],np.linspace(0,1,10)[:,None],n=n_like(p,o)[7+i*9:7+i*9+10,1:8]) for i in range(8)])
def device(q,N,z0=44.,z1=78.,half=9.5):
    """A square of the train, taken from the velvet itself."""
    c=q.shape[1]//2;out=[];zs=np.linspace(z0,z1,41);xs=np.linspace(-half,half,33);P=np.zeros((41,33,3));K=P.copy()
    # Rows of the cloth run outwards: look for each place by its height and side among the columns near the middle.
    J=np.arange(c-70,c+71);Z=q[:,J,2];X=q[:,J,0];lie=q[:,J,1]>22.
    for a,z in enumerate(zs):
        i=[np.interp(z,np.where(lie[:,k],Z[:,k],-1e3+np.arange(len(Z))),np.arange(len(Z)),right=np.nan) for k in range(len(J))];i=np.array(i);ok=~np.isnan(i);i=np.where(ok,i,0);r=np.minimum(i.astype(int),len(Z)-2);f=(i-r)[:,None];p=q[r,J]*(1-f)+q[r+1,J]*f;n=N[r,J]*(1-f)+N[r+1,J]*f;p,n=p[ok],n[ok];s=np.argsort(p[:,0]);P[a]=np.stack([np.interp(xs,p[s,0],p[s,b]) for b in range(3)],1);K[a]=np.stack([np.interp(xs,p[s,0],n[s,b]) for b in range(3)],1)
    K=unit(K);return sheet(P+K*.08,np.linspace(0,1,41)[:,None],np.linspace(0,1,33)[None],n=K)
def n_of(q):
    n=normals(q);i=len(q)//5;j=q.shape[1]//2;return n if (n[i,j]@(q[i,j]*[1,0,1]))>0 else -n
def n_like(p,o):n=normals(p);return n if (n*o).sum()>=0 else -n
def n_edge(q):return np.broadcast_to([0,-1.,0],q.shape)

# ---------------------------------------------------------------- sleeves
def sleeve(side):
    """A close sleeve of crimson satin that ends in a point on the back of the hand."""
    y=np.linspace(.56,11.15,64)[:,None];a=np.linspace(0,TAU,33)[None];r=table(ARM,y)[0]+.075+.02*sin(y*9+2*sin(a))*bell(y-6.6,1.1);f=ease((y-7)/3.6);yy=short(y)+0*a;p=np.stack([side*(M.AXIS+r*(1-.16*f)*sin(a)),yy,-r*(1+.10*f)*cos(a)],-1);n=unit(p-np.stack([0*yy+side*M.AXIS,yy,0*yy],-1));yield 'crimson',sheet(p,np.clip(.48+.16*np.cos(a-.5)+.10*sin(y*9)*bell(y-6.6,1.2),.05,.95),n=n,closed=True)
    t=np.linspace(0,1,14)[:,None];w=np.linspace(-1,1,11)[None];Y=11.0+1.35*t;z=w*(.36*(1-t)+.02*t)*(1+.12*np.sin(pi*t))-.02;x=.325-.02*t+.055*np.sqrt(np.clip(1-w*w,0,1))*(1-.3*t)+.045;p=np.stack([side*(M.AXIS+x),short(Y)+0*w,z+0*t],-1);yield 'crimson',sheet(p,.52,n=unit(np.stack([side*np.ones_like(z),0*z,z*1.2],-1)));o=np.array([side*.02,0,0]);yield 'gold',polish(join([rod(np.concatenate([p[:,0],p[::-1,-1][1:]])+o,.026,5)]))
def wing(side):
    """The open outer sleeve: velvet that leaves the arm above the elbow and hangs in one long point behind the hand."""
    a=np.linspace(0,TAU,61)[None];t=np.linspace(0,1,44)[:,None];back=((1-cos(a-.25*side*0))/2);low=6.9+12.*back**1.25;y=1.0+(low-1.0)*t;grow=ease((y-3.2)/7.);w=.76+.74*grow;d=.76+1.09*grow;f=.13*grow*cos(9*a+1.2*sin(2*a));zmid=1.05*grow+.55*ease((y-10)/8);tip=1-.72*ease((y-10.5)/8.6);x=side*(M.AXIS+.12*grow+(w*tip+f)*sin(a));z=zmid-(d*(.45+.55*tip)+f)*cos(a);p=np.stack([x,y,z],-1);n=unit(p-np.stack([0*x+side*(M.AXIS+.12*grow),y,zmid+0*x],-1)*1.);nn=normals(p,True);nn=np.where((nn*n).sum(-1,keepdims=True)>0,nn,-nn);yield 'velvet',sheet(p,fold(p,.44,1.3,True,3),n=nn,closed=True);yield 'crimson',sheet(p-nn*.05,np.clip(.40+.35*t,.05,.95),n=-nn,closed=True);yield 'gold',polish(join([rod(p[-1],.045,6,closed=True)]))
def everything():
    for f in(bodice,girdle,gorget,shoulders,collar,crimson_skirt,mantle):yield from f()

"""Workroom of the 3.1 collection: textiles of its own, real trousers, and the parts that several of the seventeen outfits share."""
import numpy as np
from numpy import sin,cos,pi
from .modern import *
from .tailor import recolor,lean,button_,shared
from .atelier import onhead
from .finish import onbody

# ---------------------------------------------------------------- textiles
def textile(kind,color='#ffffff',res=504,deep='#404040',lit='#ffffff',shadow=None,accent='#ffffff',petal='#ffffff',count=6,seed=0,stops=(),style=''):
    """Textures are drawn here from numbers alone. Kinds that end in _vine are cutouts."""
    y,x=np.mgrid[:res,:res]/res;X=x*TAU;Y=y*TAU;c=rgb(color);d=rgb(deep);l=rgb(lit);rng,grain=grainy(res,2100+seed+sum(map(ord,kind)))
    def out(img,alpha=255):return np.dstack((np.broadcast_to(img,x.shape+(3,)),np.broadcast_to(np.asarray(alpha,float),x.shape))).clip(0,255).astype('uint8')
    soft=rng.normal(0,1,(res,res));soft=sum(np.roll(soft,q,(0,1)) for q in((0,0),(1,0),(0,1),(1,1),(2,1),(1,2)))/2.45
    if kind in('sn_hound','sn_tartan'):
        # Twill of warp and weft. Four dark and four light threads each make the broken check, longer setts a tartan.
        N=count*8;u,v=((x+y)*N,(x-y)*N) if style=='bias' else (x*N,y*N);i,j=np.floor(u).astype(int),np.floor(v).astype(int);over=((i-j)%4)<2
        if kind=='sn_hound':tone=lambda k:np.where((k%8<4)[...,None],d,c)
        else:
            def tone(k):
                f=(k%N)/N;t=np.broadcast_to(c,k.shape+(3,)).copy()
                for a,e,q in((.06,.30,d),(.13,.17,rgb(petal)),(.20,.23,c),(.44,.50,rgb(petal)),(.50,.52,d),(.62,.65,rgb(accent)),(.76,.90,d),(.81,.85,rgb(petal))):t[(f>=a)&(f<e)]=q
                return t
        across=np.where(over,u-i,v-j);along=np.where(over,v-j,u-i);bump=np.clip(1-(abs(across-.5)*2)**2.6,0,1)**.5;img=np.where(over[...,None],tone(i),tone(j))
        return out(img*(.74+.26*bump+.06*sin(TAU*(across+2*along))*bump)[...,None]*(1+.045*soft)[...,None])
    if kind=='sn_felt':
        # Dense milled wool: only the light of the fold, without threads that would be drawn into streaks.
        from .needle import levels
        return out(levels(np.clip(y,0,1),color,deep,lit,shadow))
    if kind=='sn_stitch':
        # A pale tape with one row of dark hand stitches along each edge.
        img=c*(.93+.05*cos(TAU*60*x)*cos(TAU*20*y)+.02*soft)[...,None]
        for r in(.24,.76):m=bell(y-r,.050)*ease((.33-abs((x*count)%1-.5))/.05);img=img*(1-.35*np.roll(m,(7,3),(0,1)))[...,None];img=img+(d-img)*np.clip(m*1.3,0,1)[...,None]
        return out(img)
    if kind=='sn_ombre':
        # Dyed in one length: x is the way down the cloth, y the light of the fold.
        s=np.array([rgb(q) for q in stops]);k=np.linspace(0,1,len(s));b=np.stack([np.interp(x,k,s[:,i]) for i in range(3)],-1);v=np.interp(y,[0,.2,.52,.82,1],[.42,.66,1.,1.14,1.24])[...,None]
        return out(np.minimum(255,b*v+np.clip(y-.7,0,1)[...,None]*52)*(1+.010*grain+.01*sin(5*X+2*Y))[...,None])
    if kind=='sn_fringe_vine':
        # Cut silk or feather fringe. y runs from the braid to the ends.
        n=56;k=x*n;i=np.floor(k).astype(int)%n;h=rng.uniform(0,1,(3,n));bend=(.55*sin(TAU*(y*1.1+h[0][i]))*y)*.8;s=abs(k-np.floor(k)-.5-bend*.5);reach=.80+.19*h[1][i];on=(y<.10)|((s<.40*(1-.55*y))&(y<reach));v=np.clip(.30+.45*h[2][i]+.35*bell(s,.16)-.18*y,0,1);return out(ramp(v,[deep,color,lit]),np.where(on,255,0))
    if kind=='sn_petal_vine':
        # One long lace petal: a net, a corded sprig up its middle and a scalloped rim. y runs from the root to the tip.
        t=(y-.02)/.96;w=.47*np.sqrt(np.clip(1-((t-.66)/.36)**2,0,1))*(t>.66)+(.20+.27*ease(t/.66))*(t<=.66)*(t>=0);s=x-.5;edge=w+.022*abs(sin(26*(t+abs(s))))-.02;net=np.maximum(bell((17*x+17*y)%1-.5,.13),bell((17*x-17*y)%1-.5,.13));q=Thread(res,6.,10.,33+seed)
        q.stroke([[3,-.2],[3,3.5],[3,8.4]],[.10,.09,.05])
        for a in range(6):
            for z in(-1,1):q.scroll(3,1.0+1.25*a,pi/2-z*.85,1.55+.09*a,-z*.95,.085,3);q.leaf(3+z*.35,1.5+1.25*a,pi/2-z*.9,.72)
        for z in(-1,1):q.flower(3+z*1.15,7.55,.50,.2);q.flower(3+z*1.55,5.3,.36,.6)
        q.flower(3,8.55,.62,.3);w0=np.maximum.reduce([q.silver,.95*(q.rose>.5),q.light]);cord=bell(abs(s)-edge+.035,.017)*(t<.98)+bell(abs(s)-edge+.085,.008);m=np.clip(np.maximum(w0,cord),0,1);inside=(abs(s)<edge)&(t<1.)
        img=c*(.86+.03*grain)[...,None];img=img+(d-img)*(.55*np.roll(m,(4,3),(0,1))*(1-m))[...,None];img=img+(l-img)*(m*.9)[...,None];return out(img,np.where(inside&((m>.36)|(net>.42)),255,0))
    if kind=='sn_ring_vine':
        # Cutwork of interlaced rings. y=1 is the free edge: every ring ends there in a scallop, with a coin in its middle.
        W=4.;u=x*W;v=y*2.2;m=np.zeros_like(x);z=np.zeros_like(x);fill=np.zeros_like(x)
        for a in range(-1,6):
            for b,off in((1.14,0.),(.30,.5)):
                r=np.hypot(u-a-off,(v-b));over=.5+.5*np.sign(sin(np.arctan2(v-b,u-a-off)*2+a*pi))
                for R,wd in((.98,.075),(.76,.045)):q=bell(r-R,wd);z=np.where(q>m,.45+.45*q+.12*over,z);m=np.maximum(m,q)
                star=.40+.13*cos(6*np.arctan2(v-b,u-a-off));q=bell(r-star,.05);z=np.where(q>m,.4+.5*q,z);m=np.maximum(m,q);coin_=r<.25;fill=np.maximum(fill,coin_);z=np.where(coin_,.35+.55*bell(r-.18,.05)+.35*bell(r,.07),z)
                for k in range(6):q=bell((((np.arctan2(v-b,u-a-off)/TAU*6+.5*k)%1)-.5)*r*1.05,.03)*(r>.25)*(r<.76)*(k==0);z=np.where(q>m,.35+.4*q,z);m=np.maximum(m,q)
        keep=np.zeros_like(x)
        for a in range(-1,6):keep=np.maximum(keep,np.hypot(u-a,v-1.14)<1.055)
        band_=v<.22;on=((m>.42)|(fill>0))&((keep>0)|(v<1.14))|band_;img=ramp(np.clip(np.where(band_,.55+.35*bell(v-.11,.05),z),0,1),[deep,color,lit]);return out(img*(1+.03*grain)[...,None],np.where(on,255,0))
    if kind=='sn_arch_vine':
        # An arcade in raised metal thread: columns with capitals, pointed arches, a rose window in each and a gallery above.
        W,H=8.,8.;t=Thread(res,W,H,51+seed)
        for k in range(-1,5):
            a=2.*k
            for dx in(-.16,0,.16):t.stroke([[a+dx,3.2],[a+dx,7.55]],[.050,.050])
            for h,w in((3.05,.34),(7.62,.36),(7.80,.44)):t.stroke([[a-w,h],[a+w,h]],[.07,.07])
            for q,wd in((0,.075),(.20,.045)):
                p=np.linspace(0,1,13)
                for z in(-1,1):t.stroke(np.c_[a+1+z*(1-q)*(1-p**1.0)*np.sqrt(np.clip(1-.25*p*p,0,1)),3.0-(1.75-q)*np.sin(p*pi/2)],[wd]*3)
            t.flower(a+1,2.55,.42,.0,6);t.dot(a+1,2.55,.13,'light')
            for z in(-1,1):t.stroke([[a+1+z*.06,7.55],[a+1+z*.06,4.6],[a+1+z*.34,3.85],[a+1+z*.62,3.4]],[.045,.05,.045,.03]);t.scroll(a+1+z*.22,5.4,-pi/2+z*.55,1.1,z*1.4,.055,3)
            t.dot(a+1,1.0,.10,'light');t.scroll(a+.12,1.0,-.9,.8,1.2,.05,1);t.scroll(a-.12,1.0,pi+.9,.8,-1.2,.05,1);t.stroke([[a,.42],[a+.5,.24],[a+1,.42],[a+1.5,.24],[a+2,.42]],[.05]*5)
        m=np.clip(np.maximum.reduce([t.silver,.95*(t.rose>.4),bell(y*H-.10,.09),bell(y*H-7.92,.08)]),0,1);from .needle import relief
        return relief(m,m>.40,out,color,deep,lit,t.light,grain)
    if kind=='sn_crystal_vine':
        # Swirls of small set stones, thickest at the start of each curl.
        t=Thread(res,12.,12.,61+seed)
        for i in range(3):
            for j in range(3):
                u=2+4*i+(j%2)*1.3;v=2+4*j;b=1.1*i+2.0*j
                for z in(-1,1):t.scroll(u,v,b+z*.5,3.2,z*1.25,.12,4)
                t.flower(u,v,.55,b,6)
        w=np.clip(np.maximum(t.silver,.95*(t.rose>.4)),0,1);a=(x*64)%1-.5;b=(y*64)%1-.5;r=np.hypot(a,b);spark=(np.floor(x*64)*7+np.floor(y*64)*13)%5==0;v=np.clip(.35+.6*bell(r,.26)+.35*spark*bell(r,.2),0,1);return out(ramp(v,[deep,color,lit]),np.where((w>.34)&(r<.52),255,0))
    if kind=='sn_scarf_vine':
        # Frayed dark lace: a loose net with worn holes, small flowers and a ragged lower edge at y=1.
        net=np.maximum(bell((20*x+15*y)%1-.5,.15),bell((20*x-15*y)%1-.5,.15));t=Thread(res,12.,10.,71+seed)
        for k in range(4):
            for j in range(3):t.flower(1.5+3*k+1.5*(j%2),1.4+3.1*j,.75,.4*k+j,5);t.scroll(1.5+3*k,2.3+3.0*j,.6*k+j,2.6,1.1*(-1)**k,.08,5)
        w=np.clip(np.maximum(t.silver,.95*(t.rose>.45)),0,1);k=np.floor(x*40);h=np.modf(sin(k*91.7+3)*4375.5)[0]%1;low=.90+.09*h-.06*bell((x*3)%1-.5,.2);img=ramp(np.clip(.30+.55*w+.10*grain,0,1),[deep,color,lit]);return out(img,np.where(((net>.40)|(w>.38))&(y<low),255,0))
    if kind=='sn_crushed':
        # Taffeta that was crumpled and never pressed: flat facets that meet in sharp creases. y is the light.
        P=rng.uniform(0,1,(90,2));T=rng.uniform(-1,1,90);D=np.full((2,)+x.shape,9.);I=np.zeros(x.shape,int)
        for n,(a,b) in enumerate(P):
            q=np.hypot((x-a+.5)%1-.5,((y-b+.5)%1-.5)*.8);near=q<D[0];D[1]=np.where(near,D[0],np.minimum(D[1],q));I=np.where(near,n,I);D[0]=np.where(near,q,D[0])
        crease=bell(D[1]-D[0],.012);v=np.clip(y+.10*T[I]+.16*crease,0,1);from .needle import levels
        return out(levels(v,color,deep,lit,shadow)*(1+.018*grain)[...,None])
    if kind=='sn_crumple':
        # The same crumpled silk as a cloth of true size, lit by its own folds.
        P=rng.uniform(0,1,(46,2));S=rng.uniform(0,TAU,46);D=np.full((3,)+x.shape,9.);I=np.zeros(x.shape,int);xx=x+.012*sin(3*Y+1)+.008*sin(7*Y);yy=y+.012*sin(4*X)
        for n,(a,b) in enumerate(P):
            dx=(xx-a+.5)%1-.5;dy=(yy-b+.5)%1-.5;q=np.hypot(dx,dy);near=q<D[0];D[1]=np.where(near,D[0],np.minimum(D[1],q));I=np.where(near,n,I);D[2]=np.where(near,(dx*cos(S[n])+dy*sin(S[n])),D[2]);D[0]=np.where(near,q,D[0])
        e=D[1]-D[0];v=np.clip(.50+3.1*D[2]+.13*bell(e-.010,.010)-.22*bell(e,.006)+.035*soft,0,1);from .needle import levels
        return out(levels(v,color,deep,lit,shadow)*(1+.016*grain)[...,None])
    raise ValueError('Unknown cloth '+kind)

# ---------------------------------------------------------------- trousers
class Trousers:
    """Two legs of cloth on one pelvis. rows: height, reach outwards, front, back. Above the crotch each half ends at the middle seams, below it every leg is closed round."""
    CROTCH=12.45
    def __init__(self,rows,mid=((12.45,0.),(13.4,1.05),(15.0,1.85),(18.,2.15),(23.8,2.45)),inner=.04,crease=.13):
        self.t=smooth(rows,140);self.mid=smooth([(8.,0.,0.),*[(a,b,0.) for a,b in mid]],160);self.inner=inner;self.crease=crease;self.top=rows[0][0]
    def at(self,side,phi,y,off=0):
        """phi: 0 in front on the crease, a quarter of the way outside, half behind, then back along the inside."""
        phi,y,off=np.broadcast_arrays(np.asarray(phi,float),np.asarray(y,float),np.asarray(off,float));o,f,b=[np.interp(y,self.t[:,0],self.t[:,i]) for i in(1,2,3)];m=np.where(y<self.CROTCH,0,np.interp(y,self.mid[:,0],self.mid[:,1]));s,c=sin(phi),cos(phi);e=np.where(s>=0,.72+.20*ease((y-9.2)/3.2),.40+.52*ease((y-12.6)/2.6));E=lambda q:np.sign(q)*np.maximum(abs(q),1e-9)**e
        low=np.minimum(self.inner,m);x=m+np.where(s>=0,(o-m+off)*E(s),(m-low+.35*np.minimum(off,m))*E(s));w=(phi+pi)%TAU-pi;k=ease((y-13.4)/2.4);press=self.crease*k*(bell(w,.10)+bell(abs(w)-pi,.10))
        return np.stack([side*x,y,-(np.where(c>0,f,b)+off+press)*E(c)],-1)
    def under(self,phi):
        """Both legs meet in one seam that runs from front to back."""
        return self.CROTCH+0*phi
    def sheets(self,side,hem,off=0,top=None,cols=(41,25),rows=(45,29)):
        """The outside with its half of the pelvis, and the inside of one leg."""
        h=lambda p:hem(p) if callable(hem) else hem+0*p;o=lambda p,y:off(p,y) if callable(off) else off;p=np.linspace(0,pi,cols[0])[None];k=np.linspace(0,1,rows[0])[:,None];a=self.top if top is None else top;y=a+(h(p)-a)*k;P=self.at(side,p,y,o(p,y));q=np.linspace(pi,TAU,cols[1])[None];k=np.linspace(0,1,rows[1])[:,None];u=self.under(q);y=u+(h(q)-u)*k;return P,self.at(side,q,y,o(q,y))
    def normal(self,side,p):
        """Away from the middle of the leg, or of the body above it."""
        n=normals(p,False);y=p[...,1];c=np.stack([side*np.interp(y,self.mid[:,0],self.mid[:,1]),y,0*y],-1);return n*np.where((n*(p-c)*[1,0,1]).sum(-1).mean()>0,1,-1)
def trouserleg(T,side,mat,lining,hem,scale=None,off=0,v=.56,edge=None,start=(0,0)):
    """One leg: cloth, its inside at the hem, the turned edge and the seams at side and inner leg."""
    P,Q=T.sheets(side,hem,off)
    for p in(P,Q):
        n=T.normal(side,p)
        if scale:yield from cloth(p,mat,scale,n=n,start=start)
        else:yield lit(p,mat,v(p) if callable(v) else v,n=n)
        # The lining is seen from below and when she sits.
        r=[*range(len(p)//3,len(p)-1,2),len(p)-1];q=(p-n*np.linspace(.12,.05,len(p))[:,None,None])[r];yield lit(q,lining,.40,n=-n[r])
        yield cord_(p[-1]-n[-1]*.05,edge or lining,.055,5,(.25,.6))
    m=P.shape[1]//2;n=T.normal(side,P);yield cord_(P[4:,m]+n[4:,m]*.004,edge or lining,.018,3,(.2,.45))

def split(m,d):
    """Cut a mesh along d=0, where d is a value per vertex. Returns the part with d>0 and the other."""
    out=[]
    for z in(1,-1):
        V=[];F=[]
        for f in m.faces:
            g=[i for k,i in enumerate(f) if i!=f[k-1]];e=[z*d[i] for i in g]
            if min(e)>=0:q=[m.vertices[i] for i in g]
            elif max(e)<=0:continue
            else:
                q=[]
                for k in range(len(g)):
                    a,b=g[k-1],g[k];x,y=e[k-1],e[k]
                    if x*y<0:t=x/(x-y);w=m.vertices[a]*(1-t)+m.vertices[b]*t;w[5:]/=max(1e-6,np.linalg.norm(w[5:]));q.append(w)
                    if y>=0:q.append(m.vertices[b])
            n=len(V);V+=q
            for k in range(1,len(q)-1,2):F.append([n,n+k,n+k+1,n+min(k+2,len(q)-1)])
        out.append(Mesh(np.array(V),np.array(F)) if F else None)
    return out

# ---------------------------------------------------------------- tailoring
def revers(P,side,edge,mat,widths,scale=None,off=.10,roll=.16,rows=9,n=64,stand=.0,trim=None,lining=None,neck=.60,v=.60,start=(0,0),width=.0,tape=None):
    """Lapel and collar in one turned length: it leaves the front edge, folds back over the chest, passes the shoulder and lies round the neck behind.
    edge: (height, turn) of the front edge from the break point upwards. widths: (way 0..1, width, direction) - direction 0 is outwards, 1 upwards, -1 down."""
    e=np.array(edge,float);way=path(np.c_[np.r_[e[:,1],.17,.27,.38,.5],np.r_[e[:,0],neck,neck-.05,neck-.02,neck]],n);s=np.r_[0,np.hypot(np.diff(way[:,0])*22,np.diff(way[:,1])).cumsum()];s/=s[-1];W=np.array(widths,float);w=np.interp(s,W[:,0],W[:,1]);g=np.interp(s,W[:,0],W[:,2]);k=np.linspace(0,1,rows)[:,None]
    turn=way[None,:,0]+w*k*cos(g*pi/2)/21.;y=way[None,:,1]-w*k*sin(g*pi/2);lift=off+roll*sin(pi*np.minimum(1,k*1.15+.08))**.8*np.minimum(1,w/.8)+.03;p=P.at(side*turn,np.maximum(y,-.05),lift);n_=outwards(p)
    if scale:yield from cloth(p,mat,scale,n=n_,start=start)
    else:yield lit(p,mat,v+.12*sin(pi*k)-.06*k,n=n_)
    yield lit(p-n_*.06,lining or mat,.34,n=-n_)
    rim=np.concatenate([p[-1],p[::-1,-1][1:]]);revers.p=p;revers.n=n_
    if tape:
        t=np.stack([p[-1]*(1-a)+p[-1-max(1,int(round((rows-1)*.24)))]*a+n_[-1]*(.035+.03*sin(pi*a)) for a in np.linspace(0,1,4)]);L=np.linalg.norm(np.diff(p[-1],axis=0),axis=1).sum();yield from trim_(t,tape,3.2,n_[-1])
    if trim:yield cord_(p[-1]+n_[-1]*.01,trim,.045,5);yield cord_(p[0]+n_[0]*.0,trim,.035,4)
def trim_(p,mat,width,n,v=(.03,.97)):
    """A repeating tape over rows of points, whole repeats only."""
    p=np.asarray(p,float);n=np.broadcast_to(n,p.shape);a=np.r_[0,np.linalg.norm(np.diff(p,axis=1),axis=2).mean(0).cumsum()];m=max(1,round(a[-1]/width));cut=sorted({int(np.argmin(abs(a-a[-1]*i/m))) for i in range(m+1)});V=np.linspace(*v,len(p))[:,None]
    for i,j in zip(cut,cut[1:]):yield mat,piece(p[:,i:j+1],n[:,i:j+1],((a[i:j+1]-a[i])/(a[j]-a[i]))[None],V)
def armtape(side,y0,y1,off,mat,repeat=3.2,n=41,tilt=None):
    """A tape round the sleeve."""
    a=np.linspace(0,TAU,n)[None]-pi/2;k=np.linspace(0,1,4)[:,None];p=armat(side,a,y0+(y1-y0)*k+(tilt(a) if tilt else 0),off+.03*sin(pi*k));yield from trim_(p,mat,repeat,outwards(p,True,(5.95*side,0)))
def swirl(cover,deg,y,size,mat,seed=0,off=.10,s=1,r=.055,arms=3):
    """A cast scroll with a stone in its eye, sewn on the skirt."""
    c,e,d,o=cover.on(deg,y,off,3)
    for i in range(arms):b=seed+TAU*i/arms;yield from curl(c,(e*s,d,o),(0,0),b,size*2.2,2.6,r,mat,18,4,.05)

# ================================================================ parts of gowns
from .atelier import Gown,shift,twosided,flower,leaf,curl,ribbon,drop,plume,cuff,cloth_cuff,ROSE,DAISY,BUD
from .tailor import Cover,corset,panels,edging,boning,capped,onarm,patterned,hemlace,laceswag,lacetier,flounced,pleated,fur,furring,pelt,rosette,scatter,garland,trail,soften,bigbow,tails,festoon,lowknot,edgecord,highneck,yoke,gloves,Hat,Bonnet,braid,waved
def onbod(turn,y,off):
    """The torso, and below the waist the point that lies on the skirt."""
    turn,y,off=np.broadcast_arrays(np.asarray(turn,float),np.asarray(y,float),np.asarray(off,float));p=onbody(turn.ravel(),np.minimum(y,9.9).ravel(),(off+.30*np.clip((y-9.2)/.8,0,1)).ravel()).reshape(turn.shape+(3,));low=np.maximum(0,y-9.9);p[...,1]+=low;p[...,2]-=.35*low;return p
def away(p,closed=False,axis=(0,0)):
    n=normals(p,closed);c=np.array([axis[0],0,axis[1]]);return n*(1 if (n*(p*[1,0,1]-c)).sum()>0 else -1)
class Layers:
    """The sheets of one skirt in their order. Every new one rests on those below."""
    def __init__(self,G,grand):self.G=G;self.grand=grand;self.c=Cover(G,grand);self.s={}
    def add(self,k,p):self.c.add(p);self.s[k]=p;return p
    def over(self,p,gap=.12,r=2,ease_=0.):
        """Lift a sheet above what lies there. ease_: share of its fall over which it rises, so its top stays at the waist."""
        up=np.maximum(0,self.c.at(p,r)+gap-self.G.land(p,self.grand))
        if ease_:up=up*np.linspace(0,1,len(p))[:,None]**ease_
        return shift(p,up)
    def base(self,k='base',count=20,depth=.34,lift=.22,seed=3,cols=197,rows=17,hem=23.55,top=9.7):p,_=self.G.fall(-181,181,top,hem,count,depth,lift,cols,rows,seed,self.grand,(.004,.004),.10,.70,.05,rise=.7);return self.add(k,p)
    def robe(self,k,lo,hi,count=14,depth=.75,lift=.45,seed=5,cols=177,rows=21,hem=23.5,top=9.7,gap=.30,ends=(.05,.05),belly=.30,uneven=.6,ease_=.45,rise=.8,keep=.22):p,_=self.G.fall(lo,hi,top,hem,count,depth,lift,cols,rows,seed,self.grand,ends,belly,uneven,keep,rise=rise);return self.add(k,self.over(p,gap,3,ease_))
    def panel(self,k,lo,hi,gap=.12,y0=9.85,y1=23.5,rows=23,cols=11,r=2,add=True):
        """A smooth length of cloth on top of the folds. lo, hi: degrees by share fallen."""
        t=np.linspace(0,1,rows)[:,None];s=np.linspace(0,1,cols)[None];L=lo(t) if callable(lo) else lo;H=hi(t) if callable(hi) else hi;p=self.c.rest(self.G.surface((L+(H-L)*s)/360,y0+(y1-y0)*t,.10,self.grand),gap,r);return self.add(k,p) if add else p
    def swag(self,k,lo,hi,line,hips,top=9.65,lift=.65,deep=.75,cols=73,rows=17,seed=4,gap=.16,belly=.6,tuck=.7,rest=.85,ends=(.05,.05),fine=.08,ease_=.6):p,_=self.G.swag(lo,hi,top,line,hips,lift,deep,cols,rows,seed,self.grand,belly,ends,fine,tuck=tuck,rest=rest);return self.add(k,soften(self.over(p,gap,3,ease_),1))
    def on(self,deg,y,off=.1):return self.c.on(deg,y,off)
    def cowl(self,k,lo,hi,top,line,count=6,depth=.42,lift=.35,cols=65,rows=None,seed=4,gap=.14,belly=.35,hang=.30,add=True,swell=1.,ends=.10):
        """Cloth caught at both sides that falls in deep round folds, one below the other. top, line: (degrees, height) of its edges."""
        rows=rows or int(count*8)+1;rng=np.random.default_rng(seed);z=rng.uniform(0,TAU,6);s=np.linspace(0,1,cols)[None];t=np.linspace(0,1,rows)[:,None];a=lo+(hi-lo)*s
        def edge(l):L=np.array(l,float);q=path(np.c_[L,0*L[:,:1]],160);return np.interp(a[0],q[:,0],q[:,1])[None]
        y0=edge(top);y1=edge(line);u=2*s-1;side=1-abs(u)**(1/ends*.6+2);w=t+.022*sin(5*u+z[0])*sin(pi*t)+.018*sin(9*u+z[1]+4*t)*sin(pi*t);ph=TAU*count*w+.5*sin(3.1*TAU*t+z[2]);f=pleat(ph)*(.78+.22*sin(2.3*TAU*t+z[3]))
        pin=.32+.68*(1-abs(u)**3);off=.08+lift*ease(np.minimum(1,t/.18))+belly*sin(pi*t**.85)*(1-u*u)*swell+depth*(f+.55)*pin*ease(np.minimum(1,t/.06));y=y0+(y1-y0)*t+hang*depth*(np.roll(f,-1,0)*.5+f*.5+.4)*pin*sin(pi*np.clip(t*1.02,0,1))**.5
        off=.05+(off-.05)*side*(1-.55*ease(np.clip((t-.88)/.12,0,1)));a,y,off=np.broadcast_arrays(a,y,off);p=self.over(self.G.surface(a/360,y,off,self.grand),gap,3,.6);return self.add(k,p) if add else p
    def pouf(self,k,waist,hem,line,count=12,depth=.55,lift=.55,belly=1.0,rows=23,cols=None,seed=4,gap=.14,top=9.65,tuck=.85,rest=.9,add=True,power=1.,ends=(.03,.03)):
        """Cloth laid in pleats at the waist that fan out over the hip and turn under in a soft puff. waist, hem: degrees at which it starts and ends there. line: (degrees, height) of the lower edge."""
        cols=cols or int(count*8)+1;z=np.random.default_rng(seed).uniform(0,TAU,6);s=np.linspace(0,1,cols)[None];t=np.linspace(0,1,rows)[:,None];A=waist[0]+(waist[1]-waist[0])*s**power;B=hem[0]+(hem[1]-hem[0])*s;a=A+(B-A)*ease(np.minimum(1,t/.75))
        L=np.array(line,float);q=path(np.c_[L,0*L[:,:1]],160);o=np.argsort(q[:,0]);y1=np.interp(B[0],q[o,0],q[o,1])[None];y0=np.interp(A[0],*np.array(top,float).T)[None] if np.ndim(top) else top
        ph=TAU*count*s+1.1*sin(TAU*2*s+z[0])+.55*sin(TAU*5*s+z[1])+.35*t*sin(TAU*3*s+z[2]);f=pleat(ph)*(.80+.25*sin(TAU*4*s+z[3]));f2=pleat(2*ph+z[4]);side=ease(np.minimum(1,s/ends[0]))*ease(np.minimum(1,(1-s)/ends[1]))
        off=.08+lift*ease(np.minimum(1,t/.30))+belly*sin(pi*t**.9)+depth*(f+.4)*(.34+.9*t*(1-.42*t))*np.minimum(1,t/.05)+.16*depth*f2*(1-t)**1.5*np.minimum(1,t/.05);off=off+(np.minimum(off,rest+.35*depth*f)-off)*tuck*ease(np.clip((t-.62)/.38,0,1))
        y=y0+(y1-y0)*(1-(1-t)**1.12);a,y,off=np.broadcast_arrays(a,y,off);p=self.over(self.G.surface(a/360,y,.05+np.maximum(0,off-.05)*(.15+.85*side),self.grand),gap,3,.6);p=p if hem[1]>hem[0] else p[:,::-1];return self.add(k,p) if add else p
def slit(a,b,power=.85):
    """Open front of a robe: half the opening at the waist and at the hem, in degrees."""
    lo=lambda t:a+(b-a)*t**power;return lo,lambda t:360-lo(t)
def across(p,width,n=4,off=.04,edge=0,bulge=.03):
    """Rows along one side edge of a sheet, reaching inwards by a width in pixels. Returns them with their outward directions, the edge first."""
    q=p if edge==0 else p[:,::-1];N=away(p);N=N if edge==0 else N[:,::-1];L=np.concatenate([np.zeros((len(q),1)),np.linalg.norm(np.diff(q,axis=1),axis=2).cumsum(1)],1);W=np.broadcast_to(width(np.linspace(0,1,len(q))) if callable(width) else width,(len(q),));z=np.linspace(0,1,n)
    I=lambda a:np.array([[[np.interp(W[i]*k,L[i],a[i,:,d]) for d in range(3)] for i in range(len(q))] for k in z]);m=unit(I(N));return I(q)+m*(off+bulge*sin(pi*z))[:,None,None],m
def along_hem(p,width,n=4,off=.05,bulge=.03,rise=0.):
    """The same along the lower edge, the hem first. rise: how far above the hem it starts."""
    N=away(p);L=np.concatenate([np.zeros((1,p.shape[1])),np.linalg.norm(np.diff(p,axis=0),axis=2).cumsum(0)]);D=L[-1];W=np.broadcast_to(width(np.linspace(0,1,p.shape[1])) if callable(width) else width,(p.shape[1],));W=np.minimum(W,.8*D);z=np.linspace(0,1,n)
    I=lambda a:np.array([[[np.interp(D[j]-rise-W[j]*k,L[:,j],a[:,j,d]) for d in range(3)] for j in range(p.shape[1])] for k in z]);m=unit(I(N));return I(p)+m*(off+bulge*sin(pi*z))[:,None,None],m
def bandon(q,m,mat,level=.62,cords=None,r=.045,ends=True):
    """A plain band over such rows, corded at both edges."""
    k=np.linspace(0,1,len(q))[:,None];yield lit(q,mat,level+.12*sin(pi*k),n=m)
    if cords:
        for i in(0,-1):yield cord_(q[i]+m[i]*.02,cords,r,5)
def tape(q,m,mat,width,v=(.03,.97),cords=None,r=.04):
    yield from trim_(q,mat,width,m,v)
    if cords:
        for i in(0,-1):yield cord_(q[i]+m[i]*.02,cords,r,5)
def places(q,n,a=.02,b=.98):
    """Even places on a line of points."""
    q=np.asarray(q,float);L=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()];s=np.linspace(a,b,n)*L[-1];return np.stack([np.interp(s,L,q[:,i]) for i in range(3)],-1)
def edgeline(p,m,inset,edge=0):
    q,n=across(p,inset,2,0,edge,0);return q[1],n[1]
def cluster(c,e,o,size,metal='metal',pearl='pearl',stone=None,s=1):
    """A clasp: two gilt leaves and a bunch of small pearls."""
    e=unit(np.asarray(e,float)-o*(np.asarray(e,float)@o));d=np.cross(o,e)
    for a,z in((.5,1.),(-.55,.95),(2.6,.8)):yield leaf(c-o*.02,(e*cos(a)+d*sin(a))*s,o,size*1.25*z,metal,.42)
    for x,y,r in((0,0,.27),(.40,.20,.21),(.30,-.30,.20),(-.32,.26,.19),(-.36,-.18,.17)):yield pearl,orb(c+(e*x*s+d*y)*size+o*(.10+r*.4)*size,[r*size]*3,7,5,True)
    if stone:yield stone,orb(c+o*.32*size,[.18*size]*3,7,5,True)
def balloon(side,mat,rows,count=9,depth=.16,seed=0,crush=.0,n=73,base=.52,lining=None,inner=.45,droop=.0,scale=None,power=1.):
    """A full sleeve. rows: (height, how far it stands off, how deep its folds are). It stays flat towards the body and hangs a little."""
    R=np.array(rows,float);y=np.linspace(R[0,0],R[-1,0],max(17,int(3.1*(R[-1,0]-R[0,0]))))[:,None];o=path(np.c_[R[:,0],R[:,1],0*R[:,0]],200);o=np.interp(y,o[:,0],o[:,1]);d=np.interp(y,R[:,0],R[:,2]);a=np.linspace(0,TAU,n)[None]-pi/2;z=np.random.default_rng(seed+(side<0)*77).uniform(0,TAU,9);w=a+pi/2
    f=pleat(count*w+.55*sin(2*w+z[0])+.35*sin(3*w+z[1])+.10*y*sin(w+z[2]))*(.75+.3*sin(3*w+z[3]));c=crush*(sin(2.3*y+3*sin(2*w+z[4])+z[5])*sin(3*w+z[6])+.6*sin(4.1*y+2*sin(3*w+z[7])))*np.minimum(1,o)
    near=1-(1-inner)*(.5-.5*sin(a))**1.2;q=(o+c)*near+depth*d*f*(.5+.5*near);p=armat(side,a,y+droop*o*(.55+.45*sin(a))*sin(pi*(y-y[0])/(y[-1]-y[0])),q);ax=(5.95*side,0);n_=outwards(p,True,ax)
    if scale:yield from cloth(p,mat,scale,n=n_,closed=True,axis=ax)
    else:yield lit(p,mat,np.clip(base+.26*f*d/max(.01,d.max())+.55*c+.05*cos(a-.6),.05,.95),closed=True,axis=ax)
    if lining:
        q=(p-n_*.08);yield lit(q[-4:],lining,.34,n=-n_[-4:]);yield cord_(p[-1]-n_[-1]*.03,mat,.06,5,closed=True)
    balloon.p=p;balloon.n=n_
def mantle(side,mat,lining,line,low,out=(.5,1.6),width=(1.1,1.9),count=2.5,depth=.22,seed=0,edge=None,scale=None,rows=25,cols=25,at=.62,lscale=None):
    """A long sleeve that hangs open from the shoulder beside the skirt. line: (height, reach outwards, distance behind) of its middle. The cloth is dark outside and shows its lining in front."""
    L=np.array(line,float);t=np.linspace(0,1,rows);q=path(np.stack([L[:,1],L[:,0],L[:,2]],1),121);h=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()];h/=h[-1];c=np.stack([np.interp(t,h,q[:,i]) for i in range(3)],-1);u=np.linspace(-1,1,cols)[None];w=np.interp(t,np.linspace(0,1,len(width)),width)[:,None];z=np.random.default_rng(seed).uniform(0,TAU,4)
    tip=low*(abs(u)**1.5);f=pleat(TAU*count*u/2+z[0]+.5*sin(2*u+z[1]));fall=np.minimum(1,1.4*t)[:,None]
    a=1.25*u;R=.62*w;x=c[:,None,0]+R*cos(a)*.55-.25*R;zc=c[:,None,2]-w*sin(a)*1.05;y=c[:,None,1]-tip*t[:,None]**3;p=np.stack([x+depth*f*fall*cos(a),y+0*x,zc-depth*f*fall*sin(a)*.6],-1);p[...,0]*=side;n=normals(p,False);n=n*(1 if (n*[side,0,0]).sum()>0 else -1)
    if scale:yield from cloth(p,mat,scale,n=n)
    else:yield lit(p,mat,.50+.26*f*fall,n=n)
    if lscale:yield from cloth(p-n*.07,lining,lscale,n=-n)
    else:yield lit(p-n*.07,lining,.56-.24*f*fall,n=-n)
    if edge:yield cord_(np.concatenate([p[:,0],p[-1,1:-1],p[::-1,-1]])-np.concatenate([n[:,0],n[-1,1:-1],n[::-1,-1]])*.03,edge,.06,5)
    mantle.p=p;mantle.n=n
def slim(side,mat,y1=9.7,off=.14,lining=None,scale=None,cap=.12,level=.52,crease=.035,n=37,y0=1.2):
    """A close sleeve with the round of the shoulder."""
    if cap:yield from capped(side,mat,cap,level)
    y=np.r_[y0,y0+.35,y0+.7,np.linspace(y0+1.3,y1,17)];yield from sleeve_(side,y,off,mat,scale,lining or mat,level,crease,n=n,cap=None)
def petal(root,tip,out,side_,width,mat,bow=.5,cup=.25,rows=13,cols=7,level=.62,vines=(.02,.98)):
    """One long leaf of cloth or lace from root to tip, bowed along out."""
    root,tip,out,side_=[np.asarray(q,float) for q in(root,tip,out,side_)];t=np.linspace(0,1,rows)[:,None];u=np.linspace(-1,1,cols)[None];p=root+(tip-root)*t[...,None]+out*(bow*sin(pi*t)*(1-.0*u)+cup*u*u*(.3+.7*t))[...,None]+side_*(u*width*.5)[...,None];n=normals(p,False)
    for s in(1,-1):yield mat,piece(p+n*.012*s,n*s,.02+.96*(u+1)/2,vines[0]+(vines[1]-vines[0])*t)
def pearlstring(q,r=.10,mat='pearl',gap=2.05,closed=False):
    q=path(np.asarray(q,float),161) if len(q)<60 else np.asarray(q,float);L=np.linalg.norm(np.diff(q,axis=0),axis=1).sum();n=max(2,int(L/(gap*r)));yield mat,Mesh(*_many([orb(c,[r]*3,7,5,True) for c in places(q,n,0,1-(1/n if closed else 0))]))
def _many(ms):
    v=[];f=[];k=0
    for m in ms:v.append(m.vertices);f.append(m.faces+k);k+=len(m.vertices)
    return np.concatenate(v),np.concatenate(f)
def merged(parts):
    """Pieces of one cloth as one mesh."""
    d={}
    for n,m in parts:
        # Every piece keeps its own winding only if it agrees with its normals. Cast jewels are mirrored orbs.
        v=m.vertices[m.faces];c=np.cross(v[:,2,:3]-v[:,0,:3],v[:,3,:3]-v[:,1,:3]);m=m if (c*v[...,5:].sum(1)).sum()>=0 else Mesh(m.vertices,m.faces[:,::-1]);d.setdefault(n,[]).append(m)
    for n,ms in d.items():yield n,ms[0] if len(ms)==1 else Mesh(*_many(ms))
def neckline_(c,side=0.,back=0.,dip=.3,wide=.20,heart=0.):
    """Height of the upper edge of a bodice. c: in front, side: change at the arms, back: change behind, dip: a hollow in the middle, heart: a sweetheart point."""
    def f(turn):a=TAU*np.asarray(turn,float);s=sin(a);fr=(cos(a)>0);return c+dip*bell(s,wide)*fr-heart*bell(abs(s)-.42,.24)*fr+side*bell(abs(s)-.9,.30)+back*ease((.1-cos(a))/1.1)
    return f
def stays(neck,mat,point=.9,trim=None,bones=None,shade_=.52,seams_=((.050,.020),(.108,.056),(.172,.122)),r=.030,low=9.5):
    yield from corset(neck,mat,point,shaded=panels(shade_),low=low)
    if trim:yield from edging(neck,trim,.075)
    if bones:yield from boning(neck,bones,seams_=seams_,r=r)
def laced(neck,cord,y1=9.3,eyelet='metal',n=9,half=.030):
    """Lacing down the middle of the back."""
    h=np.linspace(float(neck(.5))+.25,y1,n)
    for i,(a,b) in enumerate(zip(h,h[1:])):
        for s in(-1,1):t=np.linspace(-1,1,7);yield cord_(onbod(.5+s*half*t,a+(b-a)*(t+1)/2,.19+.05*(1-t*t)),cord,.036,4)
    for a in h:
        for s in(-1,1):yield eyelet,orb(onbod(.5+s*half,a,.17),[.075]*3,6,4)
def buttoned(neck,mat,y1=9.2,n=12,r=.10):
    for y in np.linspace(float(neck(.5))+.3,y1,n):yield mat,orb(onbod(.5,y,.20),[r,r,r*.7],7,5,True)
def teardrop(c,o,l,r):
    e,d,_=frame(o,(.45,-.6,.66));t=np.linspace(0,1,11)[:,None];a=np.linspace(0,TAU,9)[None];w=r*np.maximum(0,sin(pi*t**1.7))**.8+.012;return c+o*(l*t)[...,None]+e*(w*cos(a))[...,None]+d*(w*sin(a))[...,None]
def truesize(parts,p,mat,scale,slant=0):
    """Lays a woven or crumpled texture on a lined sheet at its true size, instead of the light of the fold.
    slant turns an irregular texture, so that its mirror lines never fall on the middle of the back."""
    tri=lambda x:abs((x%2)-1)*.985+.0075;c=p.shape[1]
    for name,m in parts:
        if name==mat and len(m.vertices)%c==0:
            r=len(m.vertices)//c;a=np.concatenate([np.zeros((len(p),1)),np.linalg.norm(np.diff(p,axis=1),axis=2).cumsum(1)],1);a=a-a[:,c//2:c//2+1];h=np.concatenate([np.zeros((1,c)),np.linalg.norm(np.diff(p,axis=0),axis=2).cumsum(0)]);i=np.minimum(np.arange(r),len(p)-1);x,y=a[i],h[i];m.vertices[:,3]=tri((x+slant*(y+3.1))/scale).ravel();m.vertices[:,4]=tri((y-slant*x)/scale).ravel()
        yield name,m
def girdled(parts,mat,count):
    """Runs the stripes or figures of a cloth round the body, a whole number of times."""
    for name,m in parts:
        if name==mat:a=np.arctan2(m.vertices[:,0],-m.vertices[:,2])/TAU;m.vertices[:,3]=abs(((a*count)%2)-1)*.985+.0075
        yield name,m
def ruching(neck,mat,phase,low=9.5,point=.9,off=.135,depth=.055,lo=-.5,hi=.5,rows=33,cols=121,base=.52,top=0.,seed=0,back=None):
    """Cloth gathered over a fitted body. phase(turn, share fallen): the folds."""
    t=np.linspace(lo,hi,cols)[None];k=np.linspace(0,1,rows)[:,None];y0=neck(t)+top;l=(low(t) if callable(low) else low)+point*bell(TAU*t,.32);y=y0+(l-y0)*k;f=pleat(phase(t,k));p=onbod(t,y,off+depth*f*np.minimum(1,4*k+.3)*np.minimum(1,4*(1-k)+.3));yield lit(p,mat,np.clip(base+.27*f+.06*cos(TAU*2*t),.04,.96),n=away(p));ruching.p=p
def longglove(side,mat,y0=5.2,off=.12,ruch=.07,count=15,seed=0,edge=None):
    """A long glove pushed together in many small creases."""
    y=np.linspace(y0,9.75,67)[:,None];a=np.linspace(0,TAU,33)[None]-pi/2;z=np.random.default_rng(seed+(side<0)*9).uniform(0,TAU,4);f=pleat(TAU*count*(y-y0)/4.5+2.2*sin(a+z[0]+.7*y)+1.5*sin(2*a+z[1]-1.3*y)+.8*sin(3*a+2.1*y+z[2]))*(.70+.45*sin(2*a+3.3*y+z[3]))*np.minimum(1,(9.9-y)*2)*np.minimum(1,(y-y0)*3+.15);p=armat(side,a,y+.05*f,off+.05+ruch*(f+.4));yield lit(p,mat,np.clip(.50+.30*f+.08*cos(a),.05,.95),closed=True,axis=(5.95*side,0));yield cord_(p[0],edge or mat,.07,6,closed=True)
    for n_,m in gloves(side,9.55,mat,False):yield n_,m
def choker(mat,y0=-.02,y1=.52,off=.10,edge=None,n=73):
    a=np.linspace(0,1,n)[None];k=np.linspace(0,1,5)[:,None];p=onbody(a+0*k,y0+(y1-y0)*k,off+.04*sin(pi*k));yield lit(p,mat,.52+.12*sin(pi*k)+.05*cos(TAU*a),n=away(p,True),closed=True)
    if edge:
        for i in(0,-1):yield cord_(p[i],edge,.04,5,closed=True)
    choker.p=p
def throat(turn,y,off=.15):
    """Point and outward direction on neck and upper chest."""
    c=onbody(np.array(float(turn)),np.array(float(y)),np.array(off));o=unit(onbody(np.array(float(turn)),np.array(float(y)),np.array(off+.5))-c);r=unit(c*[1,0,1]);return c,unit(r*.85+np.array([0,-.5,0])) if y<1.25 else unit(o*[1,.35,1]+r*.35)
def strap(neck,s,t,mat,r=.055,wide=None,tb=.40,off=.15):
    """A strap from the front edge over the shoulder to the back."""
    a=np.array([t,t*.98+.01,.135,.18,.25,.32,(tb+.36)/2,tb]);y=np.array([float(neck(s*t)),1.7,.95,.62,.52,.66,1.1,float(neck(s*tb))]);q=path(np.c_[a,y],33);p=onbody(s*q[:,0],q[:,1],off);
    if wide is None:yield cord_(p,mat,r,6);return p
    u=np.linspace(-1,1,5);d=unit(np.gradient(p,axis=0));n=unit(onbody(s*q[:,0],q[:,1],off+.4)-p);e=np.cross(n,d);g=np.stack([p+e*(wide*z)+n*(.05*(1-z*z)) for z in u]);yield lit(g,mat,.55+.15*(1-u[:,None]**2),n=np.broadcast_to(n,g.shape))
def bertha(shape,mat,count=0,scallop=.0,lap=9,k0=0.,lo=-.5,hi=.5,cols=145,rows=13,lining=None,v=None,lift=0.):
    """A broad collar that lies over chest and shoulders. shape: rows of (width, depth, height at the side, height in front, height behind)."""
    P=np.array(shape,float);t=np.linspace(lo,hi,cols)[None];k=np.linspace(k0,1,rows)[:,None];g=np.linspace(0,1,len(P));I=lambda i:np.interp(k,g,P[:,i]);a=TAU*t;s=abs(sin(a))**1.6;f=(cos(a)>0);y=I(2)*s+(I(3)*f+I(4)*(1-f))*(1-s)
    r=1+0*t;z=(np.linspace(0,lap,cols)[None]%1)*2-1;y=y+scallop*np.maximum(0,1-z*z)**.6*k**3;fold=pleat(TAU*count*t) if count else 0*t;w=I(0)+.10*fold*k;d=I(1)+.10*fold*k;p=np.stack([w*np.sign(sin(a))*abs(sin(a))**.80,y+0*a-lift,-d*np.sign(cos(a))*abs(cos(a))**.80],-1);n=away(p);n=n*np.sign(n[...,1].mean()*-1+1e-9) if abs(n[...,1].mean())>.5 else n
    yield lit(p,mat,(.60+.24*fold*k if v is None else v),n=n);yield lit(p-n*.06,lining or mat,.40,n=-n);bertha.p=p;bertha.n=n
def beadrow(q,r,mat,n=None,gap=2.1):yield from pearlstring(q,r,mat,gap)
def frilled(q,out,mat,width,count,depth=.12,rows=4,level=.56,back=None,lift=(0,0,0)):
    """A gathered edge sewn along a line. out: the way it stands off."""
    q=np.asarray(q,float);L=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()];m=int(count*8)+1;s=np.linspace(0,L[-1],m);c=np.stack([np.interp(s,L,q[:,i]) for i in range(3)],-1);o=np.asarray(out,float);o=np.broadcast_to(o,q.shape);o=unit(np.stack([np.interp(s,L,o[:,i]) for i in range(3)],-1));d=unit(np.gradient(c,axis=0));e=np.cross(d,o);f=pleat(TAU*count*s/L[-1]+.8*sin(s*1.7));k=np.linspace(0,1,rows)[:,None];p=c[None]+o[None]*(width*k*(1+.08*f))[...,None]+e[None]*(depth*k*f)[...,None]+np.asarray(lift,float)*(k**2)[...,None];yield from twosided(p,mat,np.clip(level+.26*f*k-.10*(1-k),.05,.95),.03,back)
def stems(c,count,mat,y0=10.2,y1=23.0,r=.032,seed=0,lo=-180,hi=180,leafy=True,off=.09,skip=None):
    """Loose embroidery: thin stalks that wander down a skirt, with curls and little leaves."""
    g=np.random.default_rng(seed);out=[]
    for i in range(count):
        d=lo+(hi-lo)*(i+.5)/count+g.uniform(-4,4);a=y0+g.uniform(0,2.2);b=g.uniform(.55*(y1-a)+a,y1);h=np.linspace(0,1,15);z=g.uniform(0,TAU,3);w=d+(3.2*sin(5*h+z[0])+1.8*sin(11*h+z[1]))*np.minimum(1,4*h+.2);w=w if not skip else w+0
        q=np.array([c.on(float(x),float(y),off,2)[0] for x,y in zip(w,a+(b-a)*h)]);out.append((mat,tube(path(q,37),r,4)))
        for j in range(1,14):
            if j%2==0 and not leafy:continue
            x,e,dn,o=c.on(float(w[j]),float(a+(b-a)*h[j]),off+.02,2);s_=1 if (i+j)%2 else -1;v=g.uniform(-.2,.9);out+=list(curl(x,(e*s_,dn,o),(0,0),v,g.uniform(.7,1.5),g.uniform(2.2,3.4),r*1.1,mat,11,4,.05))
            if leafy:m=-s_*e*cos(v)+dn*sin(v);out.append(leaf(x,m,o,g.uniform(.35,.62),mat,.42))
    yield from merged(out)
def fringes(at,rows,mat,length,scale=3.2,lift=.16,off=.05,seed=0,step=5.,under=None,flare=.5):
    """Rows of short cut feathers or threads that overlap down a dress. at(turn,y,off): the surface. rows: (height, [(from, to) in degrees]) from below upwards."""
    g=np.random.default_rng(seed);out=[]
    for y,segs in rows:
        for lo,hi in segs:
            n=max(4,int((hi-lo)/step)+1);a=np.linspace(lo,hi,n);j=g.uniform(-.12,.12,n);l=length*g.uniform(.82,1.18,n);k=np.array([0,.45,1.])[:,None];o=off+lift*np.array([0,1.,flare+1])[:,None]*(1+.5*g.uniform(-1,1,n))[None];p=at(a[None]/360,y+j[None]+l[None]*k,o);out+=list(trim_(p,mat,scale,away(p)))
    yield from merged(out)
def swirls(at,places_,mat,gem_,r=.05,stones=True,off=.13):
    """Scrolls of cut stones sewn on. places_: (degrees, height, angle, length, turn)."""
    out=[]
    for d,y,a,l,t in places_:
        c=at(np.array(d/360),np.array(float(y)),np.array(off));e=unit(at(np.array(d/360+.006),np.array(float(y)),np.array(off))-c);dn=unit(at(np.array(d/360),np.array(y+.15),np.array(off))-c);o=np.cross(e,dn);o=o*(1 if o@(c*[1,0,1])>0 else -1);n=max(6,int(l/.125));b=a+t*np.linspace(0,1,n)**1.6;st=l/(n-1);x=np.r_[0,(st*cos(b))[:-1].cumsum()];h=np.r_[0,(st*sin(b))[:-1].cumsum()]
        W=max(1e-3,np.linalg.norm(at(np.array(d/360+.006),np.array(float(y)),np.array(off))-c)/.006);q=at(d/360+x/W,y+h,off)
        for i,p in enumerate(q):z=r*(1.75-.8*i/n)*(1.3 if i%3==0 else 1.);out.append((gem_ if i%3==0 else mat,orb(p,[z,z,z],6,4,True)))
    yield from merged(out)
def fronts(edge,top,low,mat,off=.20,cols=101,rows=31,scale=None,lining=None,level=None,closed_=False):
    """A bodice that opens in front. edge(y): turn of its open edge. top, low: heights by turn. Returns its points as fronts.p."""
    s=np.linspace(0,1,cols)[None];k=np.linspace(0,1,rows)[:,None];y=k*0+s*0+3.
    for _ in range(5):a=edge(y);t=a+(1-2*a)*s;y=top(t)+(low(t)-top(t))*k
    p=onbod(t,y,off);n=away(p)
    if scale:yield from cloth(p,mat,scale,start=(.5,0),n=n)
    else:yield lit(p,mat,(level(t,y) if level else .52+.10*cos(TAU*2*t)),n=n)
    if lining:yield lit((p-n*.09)[:, ::2],lining,.40,n=-n[:, ::2])
    fronts.p=p;fronts.n=n
def tuck(q,m,mat,count,depth=.1,base=.5):
    """Small upright gathers across a band of points."""
    s=np.linspace(0,1,q.shape[1])[None];f=pleat(TAU*count*s);yield lit(q+m*(depth*f)[...,None],mat,np.clip(base+.28*f,.05,.95),n=m)
def hoops(r=.62,wire=.10,mat='gold',y=-1.35):
    a=np.linspace(0,TAU,29)
    for s in(-1,1):yield mat,uv(tube(np.stack([0*a+s*4.46,y+r+r*cos(a+pi),-1.9+r*sin(a)],1),wire,7,closed=True),None,(.35,.98))
CAPE=[[[.35,.57,-2.32],[1.41,.44,-1.99],[2.14,.39,-1.47],[2.51,.29,-.82],[2.55,.29,0],[2.48,.31,.83],[2.06,.4,1.54],[1.28,.53,2.05],[0,.57,2.32]],
 [[.49,1.19,-2.91],[1.91,.84,-2.59],[3.86,.34,-1.94],[4.76,.16,-1.31],[4.98,.11,0],[4.62,.27,1.18],[3.81,.51,1.76],[2.04,.89,2.31],[0,1.15,2.49]],
 [[.67,2.26,-3.39],[2.29,1.83,-3.04],[4.42,.86,-2.44],[6.21,.43,-1.75],[7.01,.19,0],[6.32,.49,1.68],[4.34,1.1,2.25],[2.31,1.64,2.66],[0,2.02,2.81]]]
def capeshape(rows,cols=49,down=33,first=0,lift=.0,folds=0,depth=.12):
    """Half a cape from the front edge over the shoulder to the middle of the back. rows: guides below those of the shoulders, nine points each."""
    R=np.array(CAPE[first:]+rows,float);g=np.array([path(r,cols) for r in R]);L=np.r_[0,np.linalg.norm(np.diff(g,axis=0),axis=2).mean(1).cumsum()];k=np.linspace(0,L[-1],down);p=np.stack([np.stack([_mono(k,L,g[:,j,a]) for a in range(3)],-1) for j in range(cols)],1);u=np.linspace(0,1,cols)[None];t=np.linspace(0,1,down)[:,None];n=away(p);n=n*np.where((n*(p-[0,8,0])).sum(-1,keepdims=True)>0,1,-1)
    return p+n*(lift+depth*pleat(TAU*folds*u+.8*t)*t**.9*np.minimum(1,8*np.minimum(u,1-u+.02)))[...,None] if folds or lift else p
def _mono(x,X,Y):
    d=np.diff(Y)/np.diff(X);m=np.r_[d[0],np.where(d[:-1]*d[1:]>0,2*d[:-1]*d[1:]/(d[:-1]+d[1:]+1e-12),0),d[-1]];i=np.clip(np.searchsorted(X,x)-1,0,len(X)-2);h=X[i+1]-X[i];s=(x-X[i])/h;return Y[i]*(1+2*s)*(1-s)**2+h*m[i]*s*(1-s)**2+Y[i+1]*s*s*(3-2*s)+h*m[i+1]*s*s*(s-1)
def outof(p):
    """Directions away from the middle of the body, the shoulders included."""
    n=normals(p,False);return n*(1 if (n*(p-[0,9,0])).sum()>0 else -1)
def motif(on,d0,y0,plan,mat,r=.05,dots=None,scale=1.,mirror=True,n=16):
    """A symmetrical ornament of cast scrolls. plan: (x, y, angle, length, turn) in pixels from its middle, for one half. on(degrees, height, off): point and directions."""
    out=[];c0=on(d0,y0,.1)[0];R=max(2.,np.hypot(c0[0],c0[2]))
    for x,y,a,l,t in plan:
        for s in((1,-1) if mirror else (1,)):
            c,e,dn,o=on(d0+np.degrees(s*x*scale/R),y0+y*scale,.09);out+=list(curl(c,(e*s,dn,o),(0,0),a,l*scale,t,r,mat,n,4,.03))
            if dots:out.append((dots,orb(c+o*.05,[r*2.1]*3,6,4,True)))
    yield from merged(out)
def strung(q,r=.09,mat='pearl',gap=2.05,sides=5,closed=False):
    """A long string of beads as one turned cord. Far lighter than single pearls, and the same to the eye from a step away."""
    q=np.asarray(q,float);q=path(q,161) if len(q)<60 else q;L=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()];n=max(3,int(L[-1]/(gap*r)));s=np.linspace(0,L[-1],n*3+(0 if closed else 1),endpoint=not closed);p=np.stack([np.interp(s,L,q[:,i]) for i in range(3)],-1);k=np.arange(len(p))%3;m=tube(p,r*np.where(k==0,.34,1.),sides,closed=closed);v=m.vertices.copy();v[:,3]=np.clip(v[:,3],.02,.98);yield mat,Mesh(v,m.faces)
def heads(rim,off=.0):return rim
def edgelace(p,width,mat,scale,hem=True,sides=True,cord=None,off=.045,width2=None,ends=(0,1)):
    """Lace laid along the open edges and the lower edge of a sheet. Its points lie on the cloth and turn inwards."""
    if hem:q,m=along_hem(p,width2 or width,5,off,.02);yield from trim_(q,mat,scale,m)
    if sides:
        for e in ends:
            q,m=across(p,width,5,off+.02,e,.02);yield from trim_(q,mat,scale,m)
            if cord:yield cord_(q[0]+m[0]*.02,cord,.06,5)
    if hem and cord:q,m=along_hem(p,.05,2,off);yield cord_(q[0]+m[0]*.02,cord,.06,5)
def furedge(p,r,mat='fur',tuft='tuft',hem=True,seed=0,step=.55,lift=.35,start=0,sides=(0,-1)):
    """Fur rolls along the open edges and the lower edge of a sheet."""
    n=away(p);R=np.asarray(r,float);w=np.interp(np.linspace(0,1,len(p)-start),np.linspace(0,1,R.size),R.ravel())[:,None];low=float(w[-1,0])
    for j in sides:q=p[start:,j]+n[start:,j]*w*lift;yield from fur(q,r,mat,tuft,seed+abs(j),8,out=n[start:,j],flat=.75,step=step,reach=.50)
    if hem:q=p[-1]+n[-1]*low*lift*.5-[0,low*.55,0];yield from fur(q,low*1.1,mat,tuft,seed+5,8,out=unit(n[-1]*[1,.2,1]),flat=.8,step=step*1.15,reach=.50)
def blossom_motif(on,d0,y0,size,petal,leaf_,core,seed=0,leaves=5):
    """An embroidered flower with leaves that curl out from under it."""
    c,e,dn,o=on(d0,y0,.07);g=np.random.default_rng(seed);b=g.uniform(0,TAU);out=[]
    for i in range(leaves):a=b+TAU*i/leaves+g.uniform(-.25,.25);v=e*cos(a)+dn*sin(a);out.append(leaf(c+v*size*.45-o*.03,v,o,size*g.uniform(.9,1.35),leaf_,.32))
    out+=list(flower(c,o,size,((6,1.,.97,.46,.05),(5,.62,.80,.44,.0)),petal,core,b,seed,3,3,3));return merged(out)
from .atelier import jewel as _jewel
from .modern import chandelier as _chandelier
def jewel(*a,**k):
    """A set stone whose faces all look outwards."""
    return list(merged(_jewel(*a,**k)))
def chandelier(*a,**k):return merged(list(_chandelier(*a,**k)))

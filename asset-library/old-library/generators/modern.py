"""Shared workroom of the 2.1 collection: tailored suits, fitted gowns and bridal wear.

Earlier outfits hang from one wide skirt. Here the cloth lies on the figure, so everything starts from two close surfaces:
Sheath for hips and legs and Profile for jackets. Cloth with a weave keeps its true size through cloth(), which cuts a sheet at whole repeats."""
import numpy as np
from numpy import sin,cos,pi
from .tailor import *
from .accused import spread,form,FORM
from .empress import raised,skin as bare_skin,face as portrait_
from .finish import onbody,level,facing,backseams,buttonrow,boxpleat
from .figure import smooth,arch
from .needle import levels,rgbhex

# ---------------------------------------------------------------- textiles
def textile(kind,color='#ffffff',res=504,deep='#404040',lit='#ffffff',shadow=None,accent='#ffffff',petal='#ffffff',style='',seed=0,count=26):
    y,x=np.mgrid[:res,:res]/res;X=x*TAU;Y=y*TAU;c=rgb(color);rng,grain=grainy(res,1310+seed+sum(map(ord,kind+style)))
    def out(img,alpha=255):return np.dstack((img,np.broadcast_to(np.asarray(alpha,float),x.shape))).clip(0,255).astype('uint8')
    def wobble(k,a):
        f=rng.uniform(0,TAU,(6,2));return a*sum(sin(X*(k+i)+Y*(3-i)*(-1)**i+f[i,0])*cos(Y*(k-i)+f[i,1]) for i in range(3))
    if kind=='md_tweed':
        # Real yarns: warp and weft cross over and under, each with its own thickness and color. The picture repeats without a seam.
        N=count;u=x*N+wobble(5,.13);v=y*N+wobble(4,.13);i=np.floor(u).astype(int)%N;j=np.floor(v).astype(int)%N;fu=u-np.floor(u);fv=v-np.floor(v)
        over=((i+j)%2==0) if style!='basket' else ((i//2+j//2)%2==0);thick=rng.uniform(.78,1.12,(2,N));slub=rng.uniform(0,1,(N,N));across=np.where(over,fu,fv);along=np.where(over,fv,fu)
        w=np.where(over,thick[0][i],thick[1][j])*(.92+.16*slub[j,i]);bump=np.clip(1-(abs(across-.5)*2/np.minimum(1.,w))**2.4,0,1)**.5;twist=.5+.5*sin(TAU*(across*1.1+along*2.2));light=.56+.32*bump*(.55+.45*sin(pi*along))+.12*twist*bump
        a,b,d,e=rgb(color),rgb(deep),rgb(accent),rgb(petal)
        if style=='check':
            # White columns between blue ones, with rungs. A rose thread runs beside each.
            wi=i%6;we=j%4;warp=np.where((wi<3)[...,None],a,np.where((wi==4)[...,None],e,d));weft=np.where((we<2)[...,None],a,d);tone=np.where(over[...,None],warp,weft)
            # The blue is spun from two tones, the rose only glints between them, and the ground closes up, so the check reads as cloth and not as tiles.
            blue=(wi>=3)&(we>=1);pale=d*.52+a*.48;tone=np.where(blue[...,None],np.where((slub[j,i]>.56)[...,None],d,d*.78+a*.22),np.where(((wi>=3)|(we>=1)&(wi==1))[...,None],pale*.45+a*.55,a));tone=np.where((blue&(wi==5)&(slub[(j*3+1)%N,i]>.80))[...,None],e*.6+d*.4,tone);tone=np.where((slub[j,i]>.90)[...,None],rgb(lit),tone);b=b*.55+a*.45
        else:
            pick=slub[(j*7+3)%N,(i*5+1)%N];tone=np.where((pick>.92)[...,None],d*.6+a*.4,np.where((pick<.16)[...,None],e,np.where((pick>.62)[...,None],a*.955+b*.045,a)))
        img=b*(1-np.clip(light*1.35,0,1))[...,None]*.9+tone*np.clip(light*1.12+.08,0,1.12)[...,None]
        # Loose loops and a few glints of lurex.
        fuzz=np.clip(rng.normal(0,1,(res,res)),-2.5,2.5);fuzz=(fuzz+np.roll(fuzz,1,0)+np.roll(fuzz,1,1)+np.roll(fuzz,2,0))/4;spark=(slub[j,i]>.93)*bell(across-.45,.16)*(twist>.55)
        loops=rng.normal(0,1,(res,res));loops=sum(np.roll(loops,q,(0,1)) for q in ((0,0),(1,0),(0,1),(1,1),(2,1),(1,2),(2,2)))/2.6;return out(img*(1+.055*fuzz+.045*loops)[...,None]+(rgb(lit)-img)*(.85*spark)[...,None])
    if kind=='md_twill':
        # Wool and silk gabardine. y is the light level of the fold.
        t=.5+.5*cos(TAU*(70*x+70*y));return out(levels(y,color,deep,lit,shadow)*(1+.035*(t-.5)+.018*grain+.012*sin(9*X+2*Y))[...,None])
    if kind=='md_knit':
        N=count;u=(x*N)%1;row=y*N*1.35;s=abs(u-.5)*2;v=(row+.55*s)%1;rib=.5+.5*cos(TAU*x*N/2);bump=np.clip(1-(abs(v-.5)*2)**2,0,1)**.6*(1-.55*bell(s-1,.22)-.35*bell(s,.10))
        return out(rgb(deep)*(1-np.clip(.35+.75*bump,0,1))[...,None]+c*np.clip(.35+.75*bump,0,1)[...,None]*(1+.05*(rib-.5)+.02*grain)[...,None])
    if kind=='md_eyelet_vine':
        # Openwork: leaves of small holes between solid ribs. One repeat holds two leaves across and two down.
        u=(x*2)%1-.5;v=(y*2+.5*np.floor(x*2))%1-.5;hole=np.zeros_like(x)
        for a in (-1,1):
            for k in range(6):
                t=k/5;cx=a*(.05+.27*sin(pi*(.12+.80*t)));cy=-.40+.80*t;d=np.hypot((u-cx)*1.25,(v-cy)*1.6);hole=np.maximum(hole,d<.062)
        for k in range(5):hole=np.maximum(hole,np.hypot(u*1.7,(v+.24-.12*k)*1.5)<.042)
        for a in (-.5,.5):
            for k in range(8):hole=np.maximum(hole,np.hypot((u-a)*1.8,((v+.5-k/8)%1-.0)*1.5)<.045)
        near=np.maximum.reduce([np.roll(hole,q,(0,1)) for q in ((3,0),(-3,0),(0,3),(0,-3),(2,2),(-2,-2))]);rib=.5+.5*cos(TAU*54*y);img=c*(.93+.06*rib+.03*grain)[...,None];img=img+(rgb(lit)-img)*(.75*near*(1-hole))[...,None];img=img+(rgb(deep)-img)*(.55*np.roll(near,(4,2),(0,1))*(1-near))[...,None]
        return out(img,np.where(hole>.5,0,255))
    if kind=='md_chain':
        # A flat metal chain with a cord drawn through it. x runs along, eight links to a repeat.
        u=(x*8)%1-.5;v=(y-.5)*1.12;r=np.hypot(u*1.05-v*.30,v*1.18);ring=bell(r-.36,.085);r2=np.hypot((abs(u)-.5)*1.3+v*.35*np.sign(u),v*1.5);link=bell(r2-.24,.09);cordy=np.clip(1-(v/.17)**2,0,1)**.5*(.55+.45*cos(TAU*(x*16+v*1.2)))
        base=rgb(accent)*(.62+.42*cordy)[...,None]+rgb(deep)*(.10*(1-cordy))[...,None];m=np.clip(ring+.9*link,0,1);tone=ramp(np.clip(.46+.52*(m*(.6+.4*cos(TAU*u+.9-2*v)))+.18*bell(v+.22,.12),0,1),[deep,color,color,lit]);return out(base+(tone-base)*ease((m-.30)/.25)[...,None])
    if kind=='md_bead':
        # Close beadwork. columns: scrolls and bars that run down. allover: baroque leaves in pearls and crystal. vine: diagonal strings.
        t=Thread(res,12.,12.,21+seed);ground=c*(1+.03*cos(TAU*70*(x+y))+.02*grain)[...,None]
        if style=='columns':
            for k in range(4):
                u=1.5+3*k
                for j in range(4):
                    v=1.5+3*j;f=1 if (j+k)%2 else -1
                    for e in (-1,1):t.scroll(u,v+1.2,-pi/2+.35*e,2.3,1.15*e,.075,5);t.scroll(u,v-.9,pi/2-.45*e,1.4,-1.2*e,.06,4)
                    t.flower(u,v,.44,.3*j);t.dot(u,v+1.5,.13,'light');t.dot(u,v-1.42,.10,'light')
                for j in range(48):t.dot((u+1.5)%12,.125+j*.25,.075,'light' if j%2 else 'silver')
        elif style=='allover':
            for k in range(4):
                for j in range(4):
                    u=1.5+3*k+1.5*(j%2);v=1.5+3*j;b=.9*k+1.7*j
                    for q in range(5):t.leaf(u%12,v,b+TAU*q/5,1.15 if (k+j)%2 else .95)
                    t.dot(u%12,v,.24,'light')
                    for q in range(6):t.dot((u+1.28*cos(b+q*TAU/6+.4))%12,(v+1.28*sin(b+q*TAU/6+.4))%12,.12 if q%2 else .08,'light')
                    t.scroll((u+.6)%12,v+.5,b,1.5,1.1,.06,4)
        else:
            for k in range(10):
                for j in range(60):t.dot((1.2*k+j*.2)%12,(j*.2)%12,.07 if j%3 else .11,'light' if j%3==0 else 'silver')
        w=np.maximum.reduce([t.silver,.95*(t.rose>.5),t.light]);edge_=np.clip(w-np.minimum.reduce([np.roll(w,q,(0,1)) for q in ((2,1),(-1,-2))]),0,1);bead=.5+.5*cos(TAU*62*x)*cos(TAU*62*y)
        img=ground-ground*(.34*np.roll(w,(4,3),(0,1))*(1-w))[...,None];thread=rgb(accent)*(.78+.30*bead)[...,None];img=img+(thread-img)*np.clip(w*1.2,0,1)[...,None];img=img*(1-.28*edge_)[...,None];img=img+(rgb(lit)-img)*np.clip(.9*(t.light>.5)*(.4+.6*bead)+.5*w*(bead>.86),0,1)[...,None]
        return out(img)
    if kind=='md_flora':
        # Garden of velvet and beads for the column gown. Large blossoms, foliage and gold stems, seamless in both directions.
        img=c*(1+.035*cos(TAU*60*(x+y))+.02*grain)[...,None];rng2=np.random.default_rng(40+seed);tones=[rgb(q) for q in (deep,accent,petal,lit)]
        def paste(cx,cy,rad,ang,tone,kind_):
            nonlocal img
            dx=((x-cx+.5)%1-.5);dy=((y-cy+.5)%1-.5);box=np.hypot(dx,dy)<rad*1.35
            if not box.any():return
            X0,Y0=dx[box],dy[box];ux=X0*cos(ang)+Y0*sin(ang);uy=-X0*sin(ang)+Y0*cos(ang);r=np.hypot(ux,uy)/rad;a=np.arctan2(uy,ux)
            if kind_=='bloom':
                rim=.80+.18*abs(cos(2.5*a))+.03*sin(9*a);on=r<rim;light=.52+.42*ease(r/rim)*(.7+.3*cos(5*a))-.40*bell(r-rim*.55,.06)-.35*bell(sin(2.5*a),.10)*(r>.25);center=r<.20;col=tone*light[:,None];col=np.where((r>rim-.07)[:,None],tone*1.25+22,col);col=np.where(center[:,None],np.array([222,184,112])*(.6+.5*(sin(60*ux/rad)*sin(60*uy/rad)>0))[:,None],col)
            else:
                w=.34*np.sqrt(np.clip(1-(ux/rad)**2,0,1))*(1-.35*ux/rad);on=abs(uy/rad)<w;vein=bell(uy/rad,.035);col=tone*(.62+.34*(uy/rad>0)+.10*cos(26*ux/rad+14*abs(uy)/rad))[:,None];col=col+(np.array([226,196,140])-col)*(.75*vein)[:,None]
            sh=np.roll;part=img[box];part=np.where(on[:,None],col,part);img[box]=part
        t=Thread(res,12.,12.,63+seed)
        for i in range(9):b=rng2.uniform(0,TAU);t.scroll(rng2.uniform(0,12),rng2.uniform(0,12),b,4.2,.55*(-1)**i,.07,6)
        gold=np.clip(np.maximum(t.silver,t.light),0,1);img=img+(np.array([206,170,104])*(.8+.3*cos(TAU*80*x))[...,None]-img)*(gold*.95)[...,None]
        P=[(.17,.20,.150,0,0,'b'),(.66,.12,.125,.6,1,'b'),(.42,.47,.165,.3,2,'b'),(.88,.44,.115,.9,0,'b'),(.13,.70,.130,.2,1,'b'),(.63,.78,.155,.5,0,'b'),(.37,.93,.100,.1,2,'b'),(.90,.86,.095,.4,3,'b'),(.33,.22,.070,0,3,'b'),(.80,.62,.075,0,1,'b')]
        for i in range(30):paste(rng2.random(),rng2.random(),rng2.uniform(.05,.085),rng2.uniform(0,TAU),np.array([[66,104,104],[96,112,84],[58,78,92],[122,92,70]][i%4],float),'leaf')
        for cx,cy,rad,ang,k,_ in P:
            for q in range(5):paste(cx+rad*1.10*cos(ang+q*1.257),cy+rad*1.10*sin(ang+q*1.257),rad*.52,ang+q*1.257,np.array([[70,108,106],[104,118,88]][q%2],float),'leaf')
            paste(cx,cy,rad,ang,tones[k],'bloom')
        dots=np.zeros_like(x)
        for i in range(120):cx,cy=rng2.random(2);dots=np.maximum(dots,np.hypot((x-cx+.5)%1-.5,(y-cy+.5)%1-.5)<.0065)
        return out(np.where(dots[...,None]>0,np.array([246,232,206]),img))
    if kind=='md_net_vine':
        # Fine net with crystals at its crossings.
        a=(12*x+12*y)%1-.5;b=(12*x-12*y)%1-.5;net=np.maximum(bell(a,.075),bell(b,.075));stone=np.hypot(a,b)<.20;img=ramp(np.clip(.45+.5*cos(TAU*(a*1.4+b)),0,1),[deep,color,lit]);return out(img,np.where((net>.45)|stone,255,0))
    if kind=='md_lace_vine':
        # All-over lace, seamless both ways: corded blossoms and leaves on a fine net. style beaded adds pearls and crystal along the cords.
        net=np.maximum(bell((22*x+22*y)%1-.5,.11),bell((22*x-22*y)%1-.5,.11));solid=np.zeros_like(x);light=np.zeros_like(x);bead=np.zeros_like(x);rng2=np.random.default_rng(70+seed)
        spots=[((i+.5*(j%2)+rng2.uniform(-.10,.10))/3,(j+.5+rng2.uniform(-.08,.08))/4,rng2.uniform(.112,.140) if (i+j)%2 else rng2.uniform(.078,.096),rng2.uniform(0,TAU)) for j in range(4) for i in range(3)]
        for u,v,R,b in spots:
            dx=(x-u+.5)%1-.5;dy=(y-v+.5)%1-.5;d=np.hypot(dx,dy)/R;a=np.arctan2(dy,dx)+b;rim=.76+.24*abs(cos(2.5*a));on=d<rim;solid=np.maximum(solid,on);light=np.where(on,.50+.50*bell(d-rim+.06,.05)+.35*bell(sin(2.5*a),.12)*(d>.25)+.45*bell(d-.22,.06)+.14*cos(TAU*9*d),light);bead=np.maximum(bead,on*bell(d,.10)+bell(d-rim-.06,.03)*(cos(18*a)>.2))
            for k in range(3):
                q=b+2.1*k+.6;cx=1.42*cos(q-b);cy=1.42*sin(q-b);ux=(dx/R-cx)*cos(q)+(dy/R-cy)*sin(q);uy=-(dx/R-cx)*sin(q)+(dy/R-cy)*cos(q);w=.24*np.sqrt(np.clip(1-(ux/.55)**2,0,1));leaf_=abs(uy)<w;light=np.where(leaf_&(solid<.5),.48+.5*bell(abs(uy)-w+.03,.04)+.5*bell(uy,.03),light);solid=np.maximum(solid,leaf_)
        on=solid>.5;img=ramp(np.clip(np.where(on,light,.62),0,1),[deep,color,lit])
        if style=='beaded':b_=np.clip(bead,0,1)[...,None];img=img*(1-b_)+rgb(accent)*b_;on=on|(bead>.5)
        return out(img*(1+.03*grain)[...,None],np.where(on|(net>.52),255,0))
    if kind=='md_satin':
        # Heavy duchess satin: a broad bright crest and a deep valley. y is the light level.
        k=[0,.16,.40,.62,.80,.92,1.];s=rgb(shadow) if shadow else rgb(deep)*.72;l=rgb(lit);d=rgb(deep);q=np.array([s,d,d+(c-d)*.75,c,c+(l-c)*.55,l,np.minimum(255,l*1.02+4)]);img=np.stack([np.interp(y,k,q[:,i]) for i in range(3)],-1);return out(img*(1+.014*sin(4*X+3*Y)+.009*sin(13*X-2*Y+1)+.010*grain)[...,None])
    raise ValueError('Unknown cloth '+kind)

# ---------------------------------------------------------------- cloth at its true size
def piece(p,n,u,v):
    """A grid with its own normals and texture places."""
    h,w=p.shape[:2];n=np.array(np.broadcast_to(n,p.shape),float);flat=np.linalg.norm(n,axis=-1)<1e-6
    if flat.any():n[flat]=unit(n[~flat].mean(0)) if (~flat).any() else [0,0,-1.]
    m=np.concatenate([p,np.broadcast_to(u,(h,w))[...,None],np.broadcast_to(v,(h,w))[...,None],unit(n)],-1).reshape(-1,8);a=np.arange(h*w).reshape(h,w)[:-1,:-1].ravel();q=np.stack((a,a+w,a+w+1,a+1),1)
    f=m[q][:,:,:3];g=np.cross(f[:,2]-f[:,0],f[:,3]-f[:,1]);
    if (g*m[q][:,:,5:].sum(1)).sum()<0:q=q[:,::-1]
    # Quads that collapse at a point or an edge are left away.
    area=np.linalg.norm(g,axis=1);return Mesh(m,q[area>2e-9])
def half(*a):
    """Every second row and column, with the last ones kept. For linings."""
    def f(x):i,j=[np.unique(np.r_[np.arange(0,m,2),m-1]) for m in x.shape[:2]];return x[np.ix_(i,j)]
    r=[f(np.asarray(x)) for x in a];return r if len(r)>1 else r[0]
def beneath(p,n,gap=.12,least=.09):
    """A lining at half the detail, and its outward normals. Where its wide meshes would bridge a hollow of the cloth it lies deeper."""
    R,C=p.shape[:2];i,j=[np.unique(np.r_[np.arange(0,m,2),m-1]) for m in (R,C)];q=p[np.ix_(i,j)];m=n[np.ix_(i,j)];e=np.array(np.broadcast_to(gap if np.isscalar(gap) else gap[np.ix_(i,j)],(len(i),len(j))),float);N=n
    def full(a):
        a=np.stack([[np.interp(np.arange(C),j,r) for r in a[...,k]] for k in range(a.shape[2])],-1)
        return np.stack([np.stack([np.interp(np.arange(R),i,a[:,c,k]) for c in range(C)],1) for k in range(a.shape[2])],-1)
    for _ in range(5):
        d=((full(q-m*e[...,None])-p)*N).sum(-1)+least
        for a in range(len(i)):
            for b in range(len(j)):w=d[i[max(a-1,0)]:i[min(a+1,len(i)-1)]+1,j[max(b-1,0)]:j[min(b+1,len(j)-1)]+1].max();e[a,b]=min(.9,e[a,b]+max(0,w)*1.05)
    return q-m*e[...,None],m
def outwards(p,closed=False,axis=(0,0)):
    n=normals(p,closed);d=(n*(p-[axis[0],0,axis[1]])*[1,0,1]).sum();return n if d>0 else -n
def cloth(p,mat,scale=3.2,start=(0,0),closed=False,n=None,back=None,gap=.05,axis=(0,0)):
    """Lays a repeating weave on a sheet of points. scale: pixels for one repeat. The sheet is cut wherever a repeat ends."""
    p=np.asarray(p,float);n=outwards(p,closed,axis) if n is None else n;sx,sy=np.broadcast_to(scale,2)
    U=np.r_[0,np.linalg.norm(np.diff(p,axis=1),axis=2).mean(0).cumsum()]/sx+start[0];V=np.r_[0,np.linalg.norm(np.diff(p,axis=0),axis=2).mean(1).cumsum()]/sy+start[1]
    if closed:
        # The weave meets itself behind: a whole number of repeats goes round.
        k=max(1,round((U[-1]-U[0])));U=U[0]+(U-U[0])*k/(U[-1]-U[0])
    def cuts(A):
        A=np.maximum.accumulate(A+np.arange(len(A))*1e-7);w=np.arange(np.ceil(A[0]+.02),np.floor(A[-1]-.02)+1);keep=np.ones(len(A),bool)
        for z in w:i=np.argmin(abs(A-z));keep[i]&=not(0<i<len(A)-1 and abs(A[i]-z)<.012)
        return A,np.unique(np.r_[A[keep],w])
    U0,U1=cuts(U);V0,V1=cuts(V)
    def res(q):
        i=np.clip(np.searchsorted(U0,U1,'right')-1,0,len(U0)-2);f=((U1-U0[i])/(U0[i+1]-U0[i]))[None,:,None];q=q[:,i]*(1-f)+q[:,i+1]*f
        i=np.clip(np.searchsorted(V0,V1,'right')-1,0,len(V0)-2);f=((V1-V0[i])/(V0[i+1]-V0[i]))[:,None,None];return q[i]*(1-f)+q[i+1]*f
    P,Nn=res(p),res(n)
    def spans(A):
        b=np.unique(np.r_[A[0],np.arange(np.ceil(A[0]+1e-3),np.floor(A[-1]-1e-3)+1),A[-1]]);return [(np.where((A>=a-1e-4)&(A<=e+1e-4))[0],np.floor(a+1e-3)) for a,e in zip(b[:-1],b[1:])]
    for i,a in spans(U1):
        for j,b in spans(V1):
            if len(i)<2 or len(j)<2:continue
            s=np.ix_(j,i);yield mat,piece(P[s],Nn[s],np.clip(U1[i]-a,.005,.995)[None],np.clip(V1[j]-b,.005,.995)[:,None])
    if back:
        m=piece(p-n*gap,-n,np.linspace(0,1,p.shape[1])[None],np.full((len(p),1),.46));yield back,m
def lit(p,mat,v,closed=False,axis=(0,0),n=None,u=None):
    """A sheet whose texture gives the light of a fold. v: that light, 0 to 1."""
    p=np.asarray(p,float);n=outwards(p,closed,axis) if n is None else n;return mat,piece(p,n,np.linspace(.01,.99,p.shape[1])[None] if u is None else u,np.clip(np.broadcast_to(v,p.shape[:2]),.03,.97))
def both(p,mat,v=.56,back=None,gap=.035,closed=False,axis=(0,0),n=None):
    """Thin cloth seen from both sides."""
    p=np.asarray(p,float);n=outwards(p,closed,axis) if n is None else n;yield lit(p+n*gap/2,mat,v,n=n);yield lit(p-n*gap/2,back or mat,np.asarray(v)*.92,n=-n)
def cord_(q,mat,r=.05,sides=5,v=(.45,.92),closed=False):return mat,uv(tube(np.asarray(q,float),r,sides,closed=closed),None,v)

# ---------------------------------------------------------------- surfaces
class Sheath:
    """Cloth over hips and legs. rows: height, half width, front, back. sharp: 1 is an ellipse, .72 the section of the bodice."""
    def __init__(self,rows,sharp=.92,tail=None,mid=None):
        self.t=smooth(rows,160);self.sharp=sharp;self.tail=tail;self.hem=rows[-1][0];self.top=rows[0][0]
    def at(self,turn,y,off=0):
        turn,y,off=np.broadcast_arrays(np.asarray(turn,float),np.asarray(y,float),np.asarray(off,float));a=spread(turn);w,f,b=[np.interp(y,self.t[:,0],self.t[:,i]) for i in (1,2,3)];e=.72+(self.sharp-.72)*ease((y-9.2)/3.2);s,c=sin(a),cos(a)
        p=np.stack([(w+off)*np.sign(s)*abs(s)**e,y,-(np.where(c>0,f,b)+off)*np.sign(c)*abs(c)**e],-1)
        if self.tail is not None:p=p+self.tail(turn,y)
        return p
    def grid(self,top,hem,off=0,lo=0,hi=1,cols=97,rows=31,power=1.):
        """Points from the line top to the line hem. Both are heights or functions of the turn."""
        t=np.linspace(lo,hi,cols);a=top(t) if callable(top) else np.full(cols,float(top));b=hem(t) if callable(hem) else np.full(cols,float(hem));k=np.linspace(0,1,rows)[:,None]**power;y=a[None]+(b-a)[None]*k
        o=off(t[None]+0*y,y) if callable(off) else off;return self.at(t[None]+0*y,y,o)
    def place(self,deg,y,off=.1):return place(self.at,deg,y,off)
def place(at,deg,y,off=.1):
    """Point, left, down and outward on any surface."""
    t=deg/360;f=lambda a,h:at(np.array(a),np.array(h),np.array(off));c=f(t,y);e=unit(f(t+.005,y)-f(t-.005,y));d=f(t,y+.12)-f(t,y-.12);d=unit(d-e*(e@d));o=np.cross(e,d);return c,e,d,(o if o@(c*[1,0,1])>0 else -o)
HIPS=[(9.0,3.34,2.29,2.29),(9.8,3.52,2.36,2.50),(10.8,3.84,2.42,2.78),(11.9,4.02,2.44,2.90),(13.0,4.00,2.38,2.78),(14.2,3.84,2.24,2.46),(15.4,3.62,2.06,2.12),(16.6,3.46,1.90,1.90)]
class Profile:
    """A jacket that hangs from the shoulders. rows: height, half width, half depth below the bust."""
    def __init__(self,rows,over=.24):
        top=[r for r in FORM.tolist() if r[0]<2.5];self.t=np.array(top+[list(r) for r in rows],float);self.over=over
    def at(self,turn,y,off=0):
        turn,y,off=np.broadcast_arrays(np.asarray(turn,float),np.asarray(y,float),np.asarray(off,float));a=spread(turn);w,d=[np.interp(y,self.t[:,0],self.t[:,i]) for i in (1,2)];s,c=sin(a),cos(a);o=off+self.over
        return raised(np.stack([(w+o)*np.sign(s)*abs(s)**.72,y,-(d+o)*np.sign(c)*abs(c)**.72],-1),y)
    def place(self,deg,y,off=.1):return place(self.at,deg,y,off)
def neckline(back=.15,side=.42,front=1.0,open_=.06):
    """Height of a round neck by turn."""
    def f(t):
        t=abs(((np.asarray(t,float)+.5)%1)-.5);return np.interp(t,[0,open_,.10,.17,.25,.36,.5],[front+.12,front,front*.80,side+.10,side,(side+back)/2,back])
    return f

# ---------------------------------------------------------------- jacket
class Jacket:
    """Two fronts and a back in one shell with a lining. front: (height, turn) of the open edge on both sides. neck: height by turn."""
    def __init__(self,P,front,neck,hem,cols=121,rows=27,left=None):
        self.P=P;self.front=np.array(front,float);self.left=np.array(left if left is not None else front,float);self.neck=neck;self.hem=hem if callable(hem) else (lambda t:np.full_like(np.asarray(t,float),hem));s=np.linspace(0,1,cols)[None];k=np.linspace(0,1,rows)[:,None]
        # Rows follow the neck above and the hem below. Columns follow the open edges.
        y=k*0+s*0
        for _ in range(4):a=self.lo(y);b=1-self.hi(y);t=a+(b-a)*s;y=self.neck(t)+(self.hem(t)-self.neck(t))*k**.92
        self.t=t;self.y=y;self.p=P.at(t,y,0)
    def lo(self,y):return np.interp(y,self.left[:,0],self.left[:,1])
    def hi(self,y):return np.interp(y,self.front[:,0],self.front[:,1])
    def shell(self,mat,lining,scale=3.2,level_=None):
        if level_ is None:yield from cloth(self.p,mat,scale,start=(.5,0))
        else:yield lit(self.p,mat,level_(self.t,self.y))
        # The lining lies under the cloth, not only behind it: the shoulders are almost level. Up there it has as many rows as the cloth, so no coarse fold cuts through.
        n=outwards(self.p);r=np.r_[np.arange(0,9),np.arange(10,len(self.p)-1,2),len(self.p)-1];c=np.r_[np.arange(0,self.p.shape[1]-1,2),self.p.shape[1]-1];q=(self.p-n*.13)[np.ix_(r,c)];yield lit(q,lining,.50+.06*cos(TAU*6*self.t[np.ix_(r,c)]),n=-n[np.ix_(r,c)])
        for e in (self.rim()):yield cord_(e-unit(e*[1,0,1])*.065,lining,.060,5,(.22,.50))
    def rim(self,off=0,inset=0):
        """The two open edges, the neck and the hem as lines."""
        a=self.P.at(self.t,self.y,off);return [a[:,0],a[:,-1],a[0],a[-1]]
    def border(self,mat,width,off=.05,bump=.05,repeat=3.2,lines=('front','neck','hem'),v=(.04,.96),scale=None,base=.6,inner=None):
        """A band along the edges, inside of them, slightly raised."""
        def band_(turn,y,way,sign):
            k=np.linspace(0,1,5)[:,None];o=off+bump*sin(pi*k);t=turn[None]+way[0]*k;h=y[None]+way[1]*k;p=self.P.at(t,h,o);m=dict(p=p);return p
        out=[];n=61
        if 'front' in lines:
            for side in (0,-1):
                y=np.linspace(self.y[0,side],self.y[-1,side],n);t=(self.lo(y) if side==0 else 1-self.hi(y));w=width/ (TAU*3.6)*(1 if side==0 else -1);out.append(band_(t,y,(w,0),side))
        # Where the bands meet, the upright ones run through and the others end against them.
        inset=lambda r:np.linspace(self.t[r,0]+w0,self.t[r,-1]-w0,len(self.t[r]));w0=width/(TAU*3.6) if 'front' in lines else 0
        if 'neck' in lines:t=inset(0);out.append(band_(t,self.neck(t),(0,width),0))
        if 'hem' in lines:t=inset(-1);out.append(band_(t,self.hem(t),(0,-width),0))
        for p in out:
            if scale:yield from cloth(p,mat,scale)
            elif repeat:
                a=facing(p);turned=(a.vertices[:4,5:]*grid(p).vertices[:4,5:]).sum()<0;yield from strip(p,mat,repeat,reverse=turned,v=v)
            else:yield lit(p,mat,base+.20*sin(pi*np.linspace(0,1,5))[:,None])
            if inner:
                for r in (0,-1):yield cord_(p[r]+unit(p[r]*[1,0,1])*.015,inner,.035,4)
                if abs(p[0,0,1]-p[0,-1,1])>3:
                    for c in (0,-1):yield cord_(p[:,c]+unit(p[:,c]*[1,0,1])*.015,inner,.035,4)
def armat(side,a,y,off):
    """A place on the sleeve. a: 0 in front, a quarter on the outer side."""
    a,y,off=np.broadcast_arrays(np.asarray(a,float),np.asarray(y,float),np.asarray(off,float));r=[np.interp(np.minimum(y,11.98),ARM[:,0],ARM[:,i])+off for i in (1,2)];return np.stack([side*(5.95+r[0]*around(sin(a))),y,-r[1]*around(cos(a))],-1)
def sleeve_(side,rows,off,mat,scale=None,lining=None,base=.55,crease=.03,n=33,cap=.24):
    """A set-in sleeve with creases at the elbow. scale: size of a weave, or none for a cloth with painted light."""
    y=np.asarray(rows,float)[:,None];a=np.linspace(0,TAU,n)[None]-pi/2;o=(off(y) if callable(off) else off)+crease*sin(6.2*y+.9*sin(a))*bell(y-5.7,.9)+crease*.5*sin(9*y+1.4*cos(a))*bell(y-4.6,.7);p=armat(side,a,y,o);ax=(5.95*side,0)
    # A weave starts under the crown of the shoulder, whose cap carries its own piece: round a point the threads would run together in a star.
    i=int(np.searchsorted(y[:,0],1.55)) if scale and cap is not None else 0
    if scale:yield from cloth(p[i:],mat,scale,closed=True,axis=ax)
    else:yield lit(p,mat,base+.12*cos(a-.7)+.10*bell(y-5.7,.8)*sin(6.2*y+1.2*cos(a)),True,ax)
    if cap is not None:
        from .empress import shoulder
        for _,m in shoulder(side):
            v=m.vertices.copy();v[:,:3]+=v[:,5:]*cap
            if scale:
                # Laid over the crown from its middle outwards, so warp and weft keep their width.
                v[:,:3]+=v[:,5:]*.012;r_=np.broadcast_to(scale,2);tri=lambda q:abs((q%2)-1)*.985+.0075;d=v[:,[0,2]]-[5.95*side,0];r=np.hypot(d[:,0],d[:,1]);s_=(r+np.maximum(0,v[:,1]-.62)*.92)/np.maximum(r,1e-4);v[:,3]=tri(d[:,1]*s_/r_[0]+.5);v[:,4]=tri(d[:,0]*s_/r_[1]+.5);f=m.faces[(v[m.faces,1].min(1)<1.95)];yield mat,Mesh(v,f);continue
            else:v[:,3]=.5;v[:,4]=np.clip(base-.10*v[:,6]+.05,.05,.95)
            yield mat,Mesh(v,m.faces)
    if lining:
        # The inside of the cuff, as far as one can look into it.
        h=y[-1,0]-np.linspace(0,1.1,5)[:,None];q=armat(side,a,h,np.minimum(o[-1:],o[-1:])-.10);yield lit(q,lining,.40,n=-outwards(q,True,ax));e=p[-1];yield cord_(e-unit((e-[5.95*side,0,0])*[1,0,1])*.05,mat if not scale else lining,.050,5,(.22,.50),closed=True)
def cuffband(side,y0,y1,off,mat,repeat=3.,v=(.04,.96),base=.6,n=33,bump=.05,scale=None,start=0):
    a=np.linspace(0,TAU,n)[None]-pi/2;k=np.linspace(0,1,5)[:,None];p=armat(side,a,y0+(y1-y0)*k,off+bump*sin(pi*k));ax=(5.95*side,0)
    if scale:yield from cloth(p,mat,scale,closed=True,axis=ax)
    elif repeat:
        c=np.linalg.norm(np.diff(p[2],axis=0),axis=1).sum();g=grid(p);turned=(g.vertices[:,5:]*(p-[5.95*side,0,0]).reshape(-1,3)*[1,0,1]).sum()<0;yield from strip(p,mat,c/max(1,round(c/repeat))*1.002,reverse=turned,v=v)
    else:yield lit(p,mat,base+.2*sin(pi*k),axis=ax)
def pocket(at,deg,y,w,h,mat,scale=None,flap_=None,trim=None,button=None,off=.05,tilt=0,base=.56,stud=.20,trimrepeat=2.6,body=True):
    """A patch pocket with a turned edge. at: a surface. w in degrees to each side, h in pixels. flap_: height of the flap."""
    def sheet(x0,x1,y0,y1,o,r=6,c=11):
        k=np.linspace(x0,x1,c)[None];t=np.linspace(0,1,r)[:,None];e=np.minimum(1,np.minimum(np.minimum(k-x0,x1-k)/(x1-x0)*7,np.minimum(t,1-t)*7));return at((deg+k*w)/360,y0+(y1-y0)*t+tilt*k,o*(.25+.75*np.sqrt(np.clip(e,0,1))))
    def lay(p,m):
        if scale:yield from cloth(p,m,scale)
        else:yield lit(p,m,base+.10*np.linspace(1,0,len(p))[:,None])
    if body:p=sheet(-1,1,y,y+h,off+.07);yield from lay(p,mat);rim=np.concatenate([p[:,0],p[-1,1:-1],p[::-1,-1]]);yield cord_(rim,mat if not scale else (trim or mat),.03,4)
    if flap_:
        p=sheet(-1.04,1.04,y-.05,y+flap_,off+.17);yield from lay(p,mat);rim=np.concatenate([p[:,0],p[-1,1:-1],p[::-1,-1]])
        if trim:yield cord_(rim+unit(rim*[1,0,1])*.03,trim,.06,5)
    if button:c,e,d,o=place(at,deg,y+(flap_ or h)*.68,off+.26);yield from button_(c,(e,d,o),stud,button)
def capbutton(c,ax,r,mat,rim=None):yield from button_(c,ax,r,mat,rim)

# ---------------------------------------------------------------- chains and jewels
def links(q,mat='metal',size=.16,wide=.62,wire=.036,pitch=1.45,normal=None,seg=8):
    """A chain of real links along a line. Every second link stands upright."""
    q=np.asarray(q,float);L=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()];n=max(2,int(L[-1]/(size*pitch)));s=(np.arange(n)+.5)/n*L[-1];at=lambda w:np.stack([np.interp(w,L,q[:,i]) for i in range(3)],-1);c=at(s);t=unit(at(np.minimum(s+.05,L[-1]))-at(np.maximum(s-.05,0)));o=unit(c*[1,0,1]) if normal is None else np.broadcast_to(np.asarray(normal,float),c.shape);o=unit(o-t*(o*t).sum(-1,keepdims=True)+1e-9);e=np.cross(t,o)
    a=np.linspace(0,TAU,seg+1);b=np.linspace(0,TAU,5);out=[]
    for i in range(n):
        u,w=(e[i],o[i]) if i%2 else (unit(o[i]*.8+e[i]*.6),unit(e[i]*.8-o[i]*.6));r=cos(a)[:,None]*t[i]*size+sin(a)[:,None]*u*size*wide;d=unit(cos(a)[:,None]*t[i]*wide+sin(a)[:,None]*u);p=c[i]+r[None]+wire*(cos(b)[:,None,None]*d[None]+sin(b)[:,None,None]*w);n_=cos(b)[:,None,None]*d[None]+sin(b)[:,None,None]*w;out.append(piece(p,n_,np.linspace(0,1,seg+1)[None],np.linspace(.5,.95,5)[:,None]))
    from .core import join
    yield mat,join(out)
def pearls(q,mat='pearl',r=.10,gap=1.95,seg=6,rings=4,jitter=0,every=None,other=None,alt=1.):
    """Single pearls on a string. every, other: each so many-th is of another kind."""
    from .core import join
    q=np.asarray(q,float);L=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()];n=max(2,int(L[-1]/(r*gap)));s=np.linspace(0,L[-1],n);one=orb([0,0,0],[1,1,1],seg,rings);a=[];b=[]
    for i,w in enumerate(s):
        c=np.array([np.interp(w,L,q[:,k]) for k in range(3)]);sp=every and i%every==every//2;z=r*(alt if sp else 1)*(1+jitter*sin(7.1*i));v=one.vertices.copy();v[:,:3]=v[:,:3]*z+c;(b if sp and other else a).append(Mesh(v,one.faces))
    yield mat,join(a)
    if b:yield other,join(b)
def coin(c,ax,r,mat='metal',thick=.10,seed=0,seg=24):
    """A struck medallion: a raised and beaded rim round an eight-petalled flower."""
    e,d,o=ax;a=np.linspace(0,TAU,seg+1);k=np.array([[0,1.5],[.16,1.5],[.22,.75],[.36,1.0],[.56,.95],[.66,.45],[.76,.45],[.80,1.15],[.93,1.15],[1.0,.6],[1.0,0]]);rel=np.outer([0,0,0,.55,.45,0,0,0,0,0,0],cos(8*a+seed))+np.outer([0,0,0,0,0,0,0,.22,.22,0,0],cos(12*a))
    p=np.asarray(c,float)+(k[:,:1]*cos(a)*r)[...,None]*e+(k[:,:1]*sin(a)*r)[...,None]*d+((k[:,1:]+rel)*thick)[...,None]*o;p[0]+=.004*r*(cos(a)[:,None]*e+sin(a)[:,None]*d);n=normals(p,True);n=n if (n@o).sum()>0 else -n
    yield mat,piece(p,n,np.linspace(0,1,seg+1)[None],(np.array([.95,.95,.34,.80,.86,.30,.30,.92,.95,.62,.42])[:,None]+.12*np.sign(rel)*(abs(rel)>.1)).clip(.05,.97))
    b=p[-1];m=np.asarray(c,float);yield mat,piece(np.stack([b,m+(b-m)*.03]),np.broadcast_to(-o,(2,seg+1,3)).copy(),np.linspace(0,1,seg+1)[None],np.full((2,1),.45))
def sway(a,b,sag,n=25,out=0.):
    """A line hanging between two points."""
    t=np.linspace(0,1,n)[:,None];p=np.asarray(a)*(1-t)+np.asarray(b)*t+np.array([0,sag,0])*(4*t*(1-t));return p+unit(p*[1,0,1])*out*(4*t*(1-t))
def draped(at,d0,y0,d1,y1,sag,off=.12,n=33,extra=0.):
    """The same on a surface, from one place to another."""
    t=np.linspace(0,1,n);return at((d0+(d1-d0)*t)/360,y0+(y1-y0)*t+sag*4*t*(1-t),off+extra*4*t*(1-t))
def strand(low,wide=2.0,off=.18,y0=.35,n=61,at=onbody,back=.10,round_=1.7):
    """A necklace: round the neck and down the front to the height low."""
    a=np.linspace(-pi,pi,n);f=(.5+.5*cos(a))**round_;y=y0+(low-y0)*f-back*(1-f);t=np.interp(a,[-pi,-pi/2,0,pi/2,pi],[-.5,-.27,0,.27,.5]);w=np.interp(f,[0,.35,1],[1,1,1]);s=np.sign(t)*np.minimum(abs(t),.5);k=ease((f-.18)/.5);x=wide*sin(a);p=at(s,np.maximum(y,-.2),off)
    # Down the chest the two sides run closer together than the shoulders are.
    q=chestline(x*(1-.10*k),np.maximum(y,.2),off);return np.where((k*(f>.18))[:,None]>0,p*(1-k[:,None])+q*k[:,None],p)
def chestline(x,y,off):
    from .accused import chest
    return raised(chest(x,y,off),y)
def neckring(y,off=.12,n=49,tilt=.12):
    """Close round the neck."""
    a=np.linspace(0,TAU,n);sx=np.sign(sin(a))*abs(sin(a))**.80;cz=np.sign(cos(a))*abs(cos(a))**.80;return np.stack([(2.10+off)*sx,y+tilt*cos(a),-(1.88+off)*cz],1)
def stud(side,mat,r=.17,y=-1.72,z=-1.95,x=4.02):return mat,orb([side*x,y,z],[r*.75,r,r],8,6)

# ---------------------------------------------------------------- shoes that show the foot
FOOT=[(22.0,.05,.62,.68),(22.45,-.05,.66,.86),(22.85,-.32,.74,1.22),(23.2,-.62,.84,1.62),(23.5,-.76,.92,1.90),(23.75,-.82,.94,1.98),(23.92,-.82,.88,1.90)]
_foot=smooth(FOOT,60)
def onfoot(a,y,off=0):
    """A place on the foot. a: 0 at the toes, a quarter on her left side."""
    a,y,off=np.broadcast_arrays(np.asarray(a,float),np.asarray(y,float),np.asarray(off,float));z,w,d=[np.interp(y,_foot[:,0],_foot[:,i]) for i in (1,2,3)];e=2/2.4;s,c=sin(a),cos(a);return np.stack([np.sign(s)*abs(s)**e*(w+off),y,z-np.sign(c)*abs(c)**e*(np.where(c>0,d,d*.93)+off)],-1)
def point_(p,k=.5):
    """Draws the front of a shoe out to a point."""
    p=np.array(p,float);z=p[...,2];t=np.clip((-1.55-z)/1.35,0,1);p[...,2]=z-k*t**2;p[...,0]*=1-.42*k*t**1.6;return p
def pumps(h=1.2,upper='satin',sole='sole',heel='stiletto',cut=(23.02,23.42,22.72),toe=.45,cap=None,strap=None,buckle=None,lining=None,scale=None,peep=False):
    """A shoe with a heel of h pixels. cut: height of its edge over the toes, at the side and at the heel."""
    a=np.linspace(0,TAU,49)[None];c=cos(a);edge=np.where(c>0,cut[1]+(cut[0]-cut[1])*ease((c-.25)/.65),cut[1]+(cut[2]-cut[1])*ease((-c-.15)/.75));t=np.linspace(0,1,13)[:,None];y=edge+(23.93-edge)*t;w=lambda p:arch(point_(p,toe),h);p=w(onfoot(a,y,.085+.02*sin(pi*t)));axis=(0,-.8)
    if scale:yield from cloth(p,upper,scale,closed=True,axis=axis)
    else:yield lit(p,upper,.52+.20*(c>0)*c*(1-t)+.12*sin(pi*t)-.10*t,True,axis)
    q=w(onfoot(a,edge+np.array([[0],[.35],[.7]]),np.array([[.055],[.03],[.02]])));yield lit(q,lining or upper,.40,n=-outwards(q,True,axis));yield cord_(p[0],upper,.045,5,closed=True)
    # Sole: a thin edge and the underside.
    r=np.linspace(1,.03,6)[:,None];b=onfoot(a,23.93,.10);mid=np.array([0,23.98,-.75]);under=w(np.concatenate([b[0][None]-[0,.04,0],b[0][None]+[0,.05,0],(mid+(b-mid)*r[1:,:,None])*[1,0,1]+[0,23.985,0]]));n=normals(under,True);n=n if (n[3:]*[0,1,0]).sum()>0 else -n;yield sole,piece(under,n,np.linspace(0,1,49)[None],np.array([.62,.55,.46,.44,.44,.42,.40])[:,None])
    if cap:
        # A toe cap of another cloth.
        k=np.linspace(-1,1,25)[None];s=np.linspace(0,1,8)[:,None];aa=k*(.95-.10*s);yy=np.maximum(np.interp(abs(aa),[0,.95],[23.12,23.45]),np.interp(abs(aa),[0,.95],[23.12,23.45]))+(23.94-np.interp(abs(aa),[0,.95],[23.12,23.45]))*s;g=w(onfoot(aa,yy,.115));yield lit(g,cap,.55+.2*(1-s),axis=axis)
    top=arch(np.array([[0,23.93,.72]]),h)[0];foot_=24+h
    if heel=='stiletto':
        s=np.linspace(0,1,9);R=np.interp(s,[0,.25,.6,.9,1],[.62,.36,.20,.17,.20]);zc=.62-.10*s+.10*sin(pi*s);Y=23.72+(foot_-23.74)*s
    else:s=np.linspace(0,1,7);R=np.interp(s,[0,.4,1],[.66,.56,.54]);zc=.50+.06*s;Y=23.72+(foot_-23.74)*s
    b=np.linspace(0,TAU,17);f=1.0 if heel=='stiletto' else 1.05;q=np.stack([R[:,None]*sin(b)*f,Y[:,None]+0*b,zc[:,None]-R[:,None]*cos(b)*.92],-1);yield lit(q,upper if not scale else sole,.45+.18*cos(b)[None],True,(0,.6));e=q[-1:];m=np.array([0,foot_-.02,zc[-1]]);g=m+(e-m)*np.array([1,.03])[:,None,None];yield sole,piece(g,np.broadcast_to([0,1.,0],g.shape).copy(),b[None]/TAU,np.full((2,1),.35))
    if strap:
        for yy,tilt in strap:
            k=np.linspace(-1,1,5)[:,None];g=arch(np.stack(np.broadcast_arrays(*(np.moveaxis(onfoot(a,yy+tilt*c+.10*k,.09+.03*(1-k*k)),-1,0))),-1),h);yield lit(g,upper,.55+.2*(1-k*k),True,axis)
        if buckle:c0=arch(onfoot(np.array(1.45),strap[0][0],.17)[None],h)[0];yield buckle,orb(c0,[.05,.12,.12],8,5)

# ---------------------------------------------------------------- skirts
def closed_skirt(S,top,hem,mat,lining,scale=None,off=.10,rows=33,cols=105,level_=None,start=(.5,0),slit=None):
    """A close skirt with its own inside. slit: (turn, height where it opens, how far it opens at the hem in turns)."""
    if slit:
        t0,y0,w=slit;lo,hi=t0,t0+1;s=np.linspace(0,1,cols)[None];k=np.linspace(0,1,rows)[:,None];H=hem if callable(hem) else (lambda q:np.full_like(q,float(hem)));T=top if callable(top) else (lambda q:np.full_like(q,float(top)));t=lo+s;y=T(t)+(H(t)-T(t))*k;gapw=w*ease((y-y0)/(H(t)-y0));t=t+gapw*(np.exp(-s/.10)*1.0-np.exp(-(1-s)/.10));o=off(t,y) if callable(off) else off;p=S.at(t,y,o)
    else:p=S.grid(top,hem,off,cols=cols,rows=rows);k=np.linspace(0,1,rows)[:,None];t=np.linspace(0,1,cols)[None];y=p[...,1];o=off(t,y) if callable(off) else off
    if scale:yield from cloth(p,mat,scale,start=start,closed=slit is None)
    else:yield lit(p,mat,level_(t,y) if level_ else .55+.12*cos(TAU*2*t)-.10*k,slit is None)
    n=outwards(p,slit is None)
    if isinstance(S,Trained):
        # The inside is smooth and lies below the deepest fold, so the two never meet, on the floor either.
        f_=lambda x:np.array(np.broadcast_to(x,p.shape[:2]),float);Y_=f_(y);i=np.unique(np.r_[np.arange(0,rows,2),np.where(Y_.max(1)>S.floor-S.bend-.8)[0],rows-1]);j=np.unique(np.r_[np.arange(0,cols,2),cols-1]);pick=lambda x:x[np.ix_(i,j)];T_,Y_,O_=pick(f_(t)),pick(Y_),pick(f_(f_(o).min(1)[:,None]));q=S.at(T_,Y_,O_-.14-.34*ease((Y_-S.floor+S.bend+2.4)/2.0)*np.interp(i/(rows-1),(0,.9,1),(1,1,0))[:,None]);yield lit(q,lining,.42+.05*cos(TAU*9*T_),n=-outwards(q,slit is None))
    else:q,m_=beneath(p,n,.10);yield lit(q,lining,.42+.05*cos(TAU*9*half(np.broadcast_to(t,p.shape[:2]))),n=-m_)
    yield cord_(p[-1]-n[-1]*.05,lining if scale else mat,.050,5,(.22,.50))
    if slit:
        for j in (0,-1):yield cord_(p[:,j]-n[:,j]*.05,mat if not scale else lining,.055,5)
    closed_skirt.p=p
def waistband(S,y0,y1,mat,off=.16,scale=None,base=.56,n=89,rim=None):
    k=np.linspace(0,1,6)[:,None];p=S.at(np.linspace(0,1,n)[None],y0+(y1-y0)*k,off+.05*sin(pi*k))
    if scale:yield from cloth(p,mat,scale,start=(.5,0),closed=True)
    else:yield lit(p,mat,base+.16*sin(pi*k),True)
    if rim:
        for r in (0,-1):yield cord_(p[r]+unit(p[r]*[1,0,1])*.015,rim,.04,4,closed=True)

# ---------------------------------------------------------------- bodices
def bodyat(S):
    """The torso above and the hips below as one surface."""
    def f(turn,y,off=0):
        turn,y,off=np.broadcast_arrays(np.asarray(turn,float),np.asarray(y,float),np.asarray(off,float));k=ease((y-9.0)/.5)[...,None];return onbody(turn,np.minimum(y,9.6),off)*(1-k)+S.at(turn,y,off)*k
    return f
def shell(at,top,low,mat,lining=None,off=.13,scale=None,level_=None,rows=25,cols=113,start=(0,0),edge=None,back=True):
    """A closed fitted body between two lines, seamless in front. top, low: heights by turn."""
    t=np.linspace(-.5,.5,cols);a,b=[f(t) if callable(f) else np.full(cols,float(f)) for f in (top,low)];k=np.linspace(0,1,rows)[:,None];y=a[None]+(b-a)[None]*k;T=t[None]+0*y;o=off(T,y) if callable(off) else off;p=at(T,y,o)
    if scale:yield from cloth(p,mat,scale,start=start,closed=True)
    else:yield lit(p,mat,level_(T,y) if level_ else .56+0*y,True)
    if lining:
        q=at(T[:5],a[None]+np.linspace(0,.9,5)[:,None],(o if np.isscalar(o) else o[:5])-.09);yield lit(q,lining,.45,n=-outwards(q,True))
    if edge:
        for r in (0,-1):yield cord_(p[r]+unit(p[r]*[1,0,1])*.02,edge,.04,5,(.25,.60),closed=True)
def upright(at,turn,y0,y1,mat,repeat=2.6,width=.34,off=.2,v=(.04,.96),n=41,bump=.05):
    """A braid that runs down a seam. turn may change with the height."""
    y=np.linspace(y0,y1,n);t=turn(y) if callable(turn) else np.full(n,float(turn));k=np.linspace(-1,1,5)[:,None];c=at(t,y,off);e=unit(at(t+.004,y,off)-at(t-.004,y,off));p=c[None]+e[None]*(k*width/2)[...,None]+unit(c*[1,0,1])[None]*(bump*(1-k*k))[...,None]
    g=grid(p);turned=(g.vertices[:,5:]*(p*[1,0,1]).reshape(-1,3)).sum()<0;yield from strip(p,mat,repeat,reverse=turned,v=v)
def seamline(at,turn,y0,y1,mat,off=.16,r=.026,n=33):
    y=np.linspace(y0,y1,n);yield cord_(at(turn(y) if callable(turn) else np.full(n,float(turn)),y,off),mat,r,4,(.3,.6))

class Cap(Hat):
    """A hat whose seat follows the head, which is broader at its corners than a circle."""
    def __init__(self,c,up,oval=1.0,square=3.4):super().__init__(c,up,oval);self.square=square
    def at(self,a,r,h):a,r,h=np.broadcast_arrays(np.asarray(a,float),np.asarray(r,float),np.asarray(h,float));k=(abs(sin(a))**self.square+abs(cos(a))**self.square)**(-1/self.square);return super().at(a,r*(1+(k-1)*np.clip(r/4.4,0,1)*np.interp(h,[.2,1.8],[1.,.35])),h)

# ---------------------------------------------------------------- frills
def ruffled(at,A,B,count,depth=.30,off=.12,lift=.25,n=121,rows=7,seed=0,full=.012,curl=.0,ends=.04):
    """Points of a frill sewn on along A whose free edge follows B. A, B: (turn, height) lists. The folds open towards the free edge."""
    s=np.linspace(0,1,n);a=path(np.c_[np.array(A,float),0*np.array(A,float)[:,:1]],n);b=path(np.c_[np.array(B,float),0*np.array(B,float)[:,:1]],n);k=np.linspace(0,1,rows)[:,None];z=np.random.default_rng(abs(seed)).uniform(0,TAU,3)
    ph=TAU*(count*s+.35*sin(TAU*1.7*s+z[0])+.18*sin(TAU*4.1*s+z[1]))[None];amp=(.75+.25*sin(TAU*2.6*s+z[2]))[None]*np.minimum(1,np.minimum(s,1-s)/ends)[None]**.5
    t=a[None,:,0]+(b-a)[None,:,0]*k+full*k*cos(ph)*amp;y=a[None,:,1]+(b-a)[None,:,1]*k+.10*k*k*sin(ph+.6)*amp;return at(t,y,off+lift*k**.8+depth*k**.75*(.5+.5*sin(ph))*amp-curl*k**4)
def openwork(p,mat,scale,back,gap=.045,axis=(0,0),v=(.35,.75),free=True):
    """Cut-out cloth over a plain one, so no hole shows the inside of the figure."""
    n=outwards(p,False,axis);yield from cloth(p,mat,scale,n=n);w=np.linspace(*v,p.shape[0])[:,None]+.10*sin(np.linspace(0,60,p.shape[1]))[None];q,m_,w=half(p-n*gap,n,np.broadcast_to(w,p.shape[:2]));yield lit(q,back,w,n=m_)
    if free:yield lit(q-m_*.02,back,w*.75,n=-m_)
def fringeband(p,mat,rows,gap=.03,repeat=2.6,v=(.04,.96)):
    q=p[rows[0]:rows[1]];n=outwards(p)[rows[0]:rows[1]];q=q+n*gap;g=grid(q);yield from strip(q,mat,repeat,reverse=(g.vertices[:,5:]*n.reshape(-1,3)).sum()<0,v=v)
def knotbow(c,ax,w,h,mat,tails=(),deep=.3,lift=.1,seed=0,inside=None,flat=.0,cols=17,rows=9):
    """A soft bow: two loops with a hollow, a wrapped knot and tails that fall in folds. tails: (along, down, half width)."""
    e,d,o=ax;c=np.asarray(c,float)
    for s in (-1,1):
        t=np.linspace(0,1,cols)[None];k=np.linspace(-1,1,rows)[:,None];wide=h*(.20+.80*sin(pi*np.minimum(1,t*.62+.02))**.8);along_=w*(t-.10*sin(pi*t));open_=deep*sin(pi*np.minimum(1,t*.95+.03))
        for face_,sg in ((1,1.),(-1,-1.)):
            fold_=.07*sin(3.2*pi*k+seed+s)*(1-.7*t);p=c+e*(s*along_)[...,None]+d*(k*wide*(1+.05*sg)+lift*(-t)*h+.10*h*t*t*(1+.3*s))[...,None]+o*(sg*open_*(1-.55*k*k)*.55+fold_+.04)[...,None];n=normals(p,False);n=n*(1 if (n@o).sum()*sg>0 else -1);yield lit(p,mat if sg>0 else inside or mat,.42+.34*(1-t)*(1-k*k)+.20*sin(3.2*pi*k+seed)*(.5+.5*(1-t)),n=n)
        # The rim at the end of the loop joins front and back.
        kk=np.linspace(-1,1,rows);W=wide[0,-1];q=np.stack([c+e*(s*w*(1.0+.05*z))+d*((kk*W-lift*h+.10*h*(1+.3*s)))[:,None]+o*((z_*open_[0,-1]*(1-.55*kk*kk)*.55+.07*sin(3.2*pi*kk+seed+s)*.3+.04))[:,None] for z,z_ in ((0,1),(1,.5),(1.3,0),(1,-.5),(0,-1))]);n=normals(q,False);n=n*(1 if (n@(e*s)).sum()>0 else -1);yield lit(q,mat,.70,n=n)
    for i,(x,y,r) in enumerate(tails):
        t=np.linspace(0,1,15)[:,None];k=np.linspace(-1,1,9)[None];g=.07*(1+t)*sin(2.6*pi*k+i+seed+1.5*t);p=c+e*(x*t**.8+k*r*(.28+.72*t**.6)+.05*sin(5*t+i))[...,None]+d*(y*t+.10*r*k*(1 if i%2 else -1)*t)[...,None]+o*(.02+.10*sin(pi*t)+g-.10*t)[...,None];n=normals(p,False);n=n*(1 if (n@o).sum()>0 else -1);v=.50+.28*sin(2.6*pi*k+i+seed+1.5*t);yield lit(p,mat,v,n=n);yield lit(p-n*.02,inside or mat,v*.8,n=-n)
    a=np.linspace(0,TAU,15)[None];k=np.linspace(-1,1,6)[:,None];p=c+e*((.17*w*cos(a))*(1-.18*k*k))[...,None]+d*(k*h*.36)[...,None]+o*(.06+(deep*.62+.05)*sin(a))[...,None];n=normals(p,True);n=n*(1 if (n*(p-c-o*.06)).sum()>0 else -1);yield mat,piece(p,n,np.linspace(0,1,15)[None],np.clip(.55+.25*cos(5*a+k),.05,.95))
def sprig(at,deg,y,size,petal_,leaf_,core,seed=0,off=.05,turn=0):
    """One blossom of beadwork with leaves and a few loose beads, stitched flat onto a cloth."""
    c,e,d,o=place(at,deg,y,off);rng=np.random.default_rng(abs(seed));b=turn
    yield from flower(c,o,size,((6,1.,.94,.36,.10),(5,.55,.7,.40,.0)),petal_,core,b,abs(seed),3,4,3)
    for i in range(3):a=b+2.1*i+rng.uniform(-.3,.3);g=e*cos(a)+d*sin(a);yield leaf(c+g*size*.75-o*.02,g,o,size*rng.uniform(.75,1.0),leaf_)
    for i in range(6):a=b+1.05*i+.5;g=(e*cos(a)+d*sin(a))*size*rng.uniform(1.25,1.9);yield core,orb(c+g,[.055]*3,6,4)

# ---------------------------------------------------------------- long gowns
class Trained(Sheath):
    """A long skirt that reaches the floor, bends and runs on along it behind. Height counts the length of cloth, so past the floor it measures the train."""
    def __init__(self,rows,floor=24.92,train=0.,fan=.40,bend=2.2,power=1.5,sharp=.94,front=.22):
        super().__init__(rows,sharp);del self.hem;self.floor=floor;self.train=train;self.fan=fan;self.bend=bend;self.power=power;self.front=front
    def rear(self,turn):return ease(np.clip((-cos(TAU*np.asarray(turn,float))+.15)/1.10,0,1))
    def turnup(self,turn):return self.front+self.bend*self.rear(turn)
    def hem(self,turn):R=self.turnup(turn);return self.floor+R*(pi/2-1)+self.train*self.rear(turn)**self.power
    def at(self,turn,y,off=0):
        turn,y,off=np.broadcast_arrays(np.asarray(turn,float),np.asarray(y,float),np.asarray(off,float));R=self.turnup(turn);y0=self.floor-R;s=np.maximum(0,y-y0);th=np.minimum(s/R,pi/2);out=R*(1-cos(th))+np.maximum(0,s-R*pi/2)
        p=super().at(turn,np.minimum(y,self.floor),off*cos(th));p[...,1]=np.minimum(y,y0)+R*sin(th)-(off+.34*self.rear(turn))*sin(th);a=TAU*turn;b=self.rear(turn)[...,None]
        return p+unit(np.stack([sin(a),0*a,-cos(a)],-1)*(1-b)+np.stack([self.fan*sin(a),0*a,1+0*a],-1)*b)*out[...,None]
def hang(at,lo,hi,top,line,count,depth=.35,lift=.12,belly=.10,cols=61,rows=25,seed=0,ends=(.05,.05),rise=.4,uneven=.35,keep=.05,power=1.):
    """A length of cloth gathered along its top. lo, hi: turns, or functions of the share fallen. top, line: heights, or functions of the turn."""
    z=np.random.default_rng(seed).uniform(0,TAU,8);s=np.linspace(0,1,cols)[None];t=np.linspace(0,1,rows)[:,None]**power;f=lambda q,x:q(x) if callable(q) else q+0*x;a=f(lo,t)+(f(hi,t)-f(lo,t))*s;y0=f(top,a[:1]);y1=f(line,a[-1:])
    ph=TAU*count*(s+uneven/count*(sin(TAU*s*max(1,count*.23)+z[0])*.9+sin(TAU*s*max(1,count*.41)+z[1])*.55)+.012*t*sin(TAU*2.1*s+z[2]));fold=pleat(ph)*(.74+.30*sin(TAU*s*max(1,count*.31)+z[3])+.14*sin(TAU*s*1.3+z[4]));crease=.18*pleat(2.3*ph+z[5])*(1-t)**.8+.07*pleat(2*ph+z[6])*t
    side=np.ones_like(s)
    if ends[0]:side=side*ease(np.minimum(1,s/ends[0]))
    if ends[1]:side=side*ease(np.minimum(1,(1-s)/ends[1]))
    return at(a,y0+(y1-y0)*t,keep+np.maximum(0,(lift+belly*sin(pi*t**.8)+depth*(fold+crease))*ease(np.minimum(1,t/rise)))*side)
def gathered(at,lo,hi,top,line,hips,lift=.25,deep=.4,cols=65,rows=33,seed=0,belly=.35,ends=(.05,.05),fine=.05,tuck=0,rest=.6,wide=4.4,keep=.04):
    """Silk gathered at a few points. Folds start in the gathers and widen as they fall. lo, hi in degrees. hips: (degrees, height, folds)."""
    rng=np.random.default_rng(seed);s=np.linspace(0,1,cols)[None];t=np.linspace(0,1,rows)[:,None];a=lo+(hi-lo)*s
    def edge(l):
        if callable(l):return l(a/360)
        if np.ndim(l)==0:return np.full_like(s,l)
        L=np.array(l,float);q=path(np.c_[L,0*L[:,:1]],160);return np.interp(a[0],q[:,0],q[:,1])[None]
    y0=edge(top);y1=edge(line);y=y0+(y1-y0)*(1-(1-t)**1.15);fold=0;total=0
    for d0,h0,count in hips:
        dx=(a-d0)*pi/180*wide;dy=y-h0+.8;d=np.hypot(dx,dy);th=np.arctan2(dx,np.maximum(dy,-.4*d));z=rng.uniform(0,TAU,4);ph=count*(th+.16*sin(3.1*th+z[0])+.07*sin(7.3*th+z[1]))+z[2]+.05*d*sin(2*th+z[3]);size=np.minimum(1,d/4)*(.78+.30*sin(2.3*th+z[1])+.18*sin(5.1*th+z[0]));w=1/(d+.25)**2.4
        fold=fold+w*(size*pleat(ph)+fine*np.exp(-(d/4.5)**2)*pleat(2*ph+1)*ease(np.minimum(1,d/2.5)));total=total+w
    side=ease(np.minimum(1,s/ends[0]))*ease(np.minimum(1,(1-s)/ends[1]));off=.10+lift*ease(np.minimum(1,t/.34))+belly*sin(pi*t**.8)+deep*fold/total*np.minimum(1,t/.12);off=off+(np.minimum(off,rest)-off)*tuck*ease(np.clip((t-.60)/.40,0,1))
    a,y,off=np.broadcast_arrays(a,y,off);return at(a/360,y,keep+np.maximum(off-.04,.10*np.minimum(1,t/.1))*side)
def drape_(p,mat,lining=None,base=.58,gap=.05,rim=('hem',),axis=(0,0),r=.045,closed=False,fade=None):
    """Cloth with folds, lit by its own shape, and its inside. rim: which edges are rolled: top, hem, sides."""
    v=shade(p,closed,base)
    if fade is not None:v=np.clip(v*fade,.04,.96)
    n=outwards(p,closed,axis);low=abs(n[...,1]).max(1)>.45;i=np.unique(np.r_[np.arange(0,len(p),2),np.where(low&(p[...,1].max(1)>21))[0],len(p)-1]);yield lit(p,mat,v,closed,axis,n=n);extra=np.zeros(p.shape[:2])
    for a_,b_ in zip(i[:-1],i[1:]):
        # Where the inside spans a hollow of the cloth it goes deeper, so it never comes through.
        for m in range(a_+1,b_):w=(m-a_)/(b_-a_);dev=np.maximum(0,((p[a_]*(1-w)+p[b_]*w-p[m])*n[m]).sum(-1));extra[a_]=np.maximum(extra[a_],dev);extra[b_]=np.maximum(extra[b_],dev)
    yield lit((p-n*(gap+1.3*extra[...,None]+.10*ease((p[...,1:2]-21)/2)))[i],lining or mat,v[i]*.72,n=-n[i])
    for name,e in (('top',p[0]),('hem',p[-1]),('sides',p[:,0]),('sides',p[:,-1])):
        if name in rim:yield cord_(e,mat,r,5,(.45,.80))
def shaggy(p,mat,tuft,scale=3.6,every=1.15,length=.62,closed=False,axis=(0,0),lift=.16,ends=True):
    """A broad piece of fur: hair on the cloth and rows of longer tufts that overlap down it."""
    n=outwards(p,closed,axis);yield from cloth(p,mat,scale,closed=closed,n=n,axis=axis);d=unit(np.gradient(p,axis=0));L=np.r_[0,np.linalg.norm(np.diff(p,axis=0),axis=2).mean(1).cumsum()];k=int(L[-1]/every)
    for i in range(1,k+1 if ends else k):
        x=L[-1]*i/k;r=min(int(np.searchsorted(L,x)),len(p)-1);q,m_,w=p[r],n[r],d[r];g=(length*(1+.25*sin(3.1*np.arange(len(q))*.37+2.1*i)))[:,None];f=np.stack([q-w*.10-m_*.02,q+w*g*.45+m_*lift,q+w*g*.95+m_*lift*.9])
        yield from stripes(f,tuft,3.1,m_)
def furstole(mat='fur',tuft='tuft',r=1.0,drop=0.,ends=7.6,seed=0,fall_=0.):
    """A roll of fur round both arms and the back. It ends in two tails in front."""
    H=np.array([[2.55,ends+fall_,-4.0],[2.75,5.6+drop,-3.95],[3.55,4.1+drop,-3.55],[5.2,3.15+drop,-2.85],[7.05,2.75+drop,-1.75],[7.75,2.7+drop,0],[7.0,2.75+drop,1.85],[5.0,3.0+drop,3.05],[2.6,3.45+drop,3.75],[0,3.65+drop,3.95]]);q=np.concatenate([H,(H*[-1,1,1])[-2::-1]]);t=np.linspace(0,1,41);R=r*(.86+.20*bell(t-.5,.30))*np.clip(np.minimum(t,1-t)/.035,.35,1)**.5
    return fur(q,R,mat,tuft,seed,11,out=unit(np.concatenate([H,(H*[-1,1,1])[-2::-1]])*[1,0,1]+[0,-.25,0]),flat=.80,step=.46,reach=.50)
def chandelier(s,plan,metal='silver',stone='crystal',x=4.10,z=-1.95,top=-1.75,r=.13):
    """Earring of several tiers. plan: (drop below the ear, half width, stones)."""
    yield stone,orb([s*x,top,z],[r*.8,r*1.2,r*1.2],8,6);last=top
    for d,w,k in plan:
        y=top+d;yield cord_([[s*(x+.02),last,z],[s*(x+.03),y,z]],metal,.025,4)
        for i in range(k):
            u=(i/(k-1)-.5)*2 if k>1 else 0;c=np.array([s*(x+.05),y-.10*(1-u*u),z+w*u]);yield from jewel(c,[s,0,0],r*(.75 if k>1 else 1.1),metal,stone)
            if k>1:yield cord_([[s*(x+.03),last+.05,z],c],metal,.018,4)
        last=y
    yield drop([s*(x+.05),last+.42,z],.20,stone)
def wide_(at,t0,t1,y0,y1,off,cols,rows):return at(np.linspace(t0,t1,cols)[None],np.linspace(y0,y1,rows)[:,None],off)
def tulleveil(mat,tiers,top=-8.95,z=1.2,edge=None,width=5.0,seed=0,cols=77,rows=21,comb='pearl'):
    """Tiers of tulle gathered on a comb at the back of the crown. tiers: (length, spread, lift). They hang from the head, free of the hair."""
    for j,(low,wide,lift) in enumerate(tiers):
        u=np.linspace(-1,1,cols)[None];t=np.linspace(0,1,rows)[:,None];a=u*pi*.60;zz=np.random.default_rng(seed+j).uniform(0,TAU,4);y=top+(low-top)*(t**1.10)*(1-.16*abs(u)**2.5);bow_=ease(np.minimum(1,t/.22));R=(1.2+(4.35+.35*lift)*bow_+wide*np.clip(t-.12,0,1)**1.15);fold=(sin(TAU*6.5*u+zz[0]+.8*sin(TAU*1.4*u))+.45*sin(TAU*14*u+zz[1]))*(.05+.32*t+.05*wide*t)
        k=(abs(sin(a))**3.0+abs(cos(a))**3.0)**(-1/3.0);k=1+(k-1)*np.clip(1-t*1.2,0,1);p=np.stack([(R*k+fold)*sin(a),y-lift*.5*sin(pi*np.minimum(1,t/.24)),z*(1-bow_)+(-.35)*bow_+(R*k*(.98+.05*t)+fold)*cos(a)*bow_+1.0*(1-bow_)*cos(a)+.55*t*wide*.3],-1);n=outwards(p,False,(0,0));yield mat,piece(p,n,(u*.49+.5)*1.0,np.clip(t,.01,.99))
        if edge:yield cord_(p[-1],edge,.028,4,(.6,.9));yield cord_(p[:,0],edge,.024,4,(.6,.9));yield cord_(p[:,-1],edge,.024,4,(.6,.9))
    q=np.stack([np.linspace(-2.3,2.3,17),top-.12+.10*np.linspace(-1,1,17)**2,z+.35+.25*np.linspace(-1,1,17)**2],1);yield from pearls(q,comb,.20,1.75)
def bouquet(blooms,leaf_='leaf',stem='stem',ribbon_='ribbon',size=1.75,seed=0,center=(0,-1.55,-.95),core='gold',count=17,trail=0,tie=None):
    """Flowers for two hands. blooms: (material, rings). The stems run down between the palms, the heads lean forward."""
    c0=np.array(center,float);rng=np.random.default_rng(seed);G=2.39996;up=unit(np.array([0,-.86,-.52]));e=np.array([1.,0,0]);w=np.cross(up,e)
    for i in range(count):
        h=1-1.35*(i+.5)/count;r=np.sqrt(max(0,1-h*h));b=G*i;o=unit(up*h+(e*cos(b)+w*sin(b))*r);mat,rings,k=blooms[i%len(blooms)];z=size*k*rng.uniform(.34,.44);yield from flower(c0+o*size*np.array([1.0,.80,.92]),o,z,rings,mat,core,rng.uniform(0,TAU),i,3,4,3)
    for i in range(16):b=TAU*i/16+rng.uniform(-.15,.15);o=unit(up*-.35+(e*cos(b)+w*sin(b)));yield leaf(c0+o*size*.70,unit(o+up*rng.uniform(-.1,.4)),unit(up+o*.4),size*rng.uniform(.62,.86),leaf_)
    foot=c0-up*size*2.05
    for i in range(9):b=G*i;d=(e*cos(b)+w*sin(b))*.16*np.sqrt(i/8);yield cord_([c0+d*2.6-up*size*.3,c0+d*1.1-up*size*1.05,foot+d*1.7+up*.12*(i%3)],stem,.075,5,(.35,.8))
    a=np.linspace(0,TAU,19)[None];k=np.linspace(0,1,7)[:,None];p=c0-up*(size*(.82+.55*k))[...,None]+(e*cos(a)[...,None]+w*sin(a)[...,None])*(.30+.03*cos(TAU*3*k))[...,None];n=normals(p,True);n=n*(1 if (n*(p-c0+up*size)).sum()>0 else -1);yield ribbon_,piece(p,n,np.linspace(0,1,19)[None],.55+.2*cos(TAU*3*k))
    f=unit(np.array([0,.25,-1.]));yield from knotbow(c0-up*size*.95+f*.34,(e,unit(np.array([0,1.,.10])),f),.95,.42,ribbon_,((-.55,2.3+trail,.17),(.50,2.9+trail,.17)),.20,-.1,seed)

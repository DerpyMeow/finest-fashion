"""Evergreen Winter Ball (Noor): dark green velvet with tiers of ivory lace, champagne swags, strings of pearls, white roses and a halo bonnet with gold leaves."""
from .season import *
from .regent import Court
G=Court([[9.0,3.25,2.26,2.26],[9.7,3.50,2.42,2.60],[10.4,4.25,2.85,3.40],[11.3,5.35,3.50,4.50],[12.4,6.50,4.25,5.55],[13.8,7.65,5.10,6.60],[15.6,8.90,6.20,7.75],[17.8,10.20,7.40,9.10],[20.2,11.45,8.60,10.55],[22.2,12.30,9.40,11.60],[23.8,12.85,9.90,12.25]],tail=(1.1,8.2),wide=(.45,.2,.4))
neck=neckline_(1.1,-.3,-.35,0,.3)
ROSES=((8,1.,.97,.42,.10),(7,.74,.86,.40,.04),(5,.46,.74,.34,.0))
TIERS=((13.35,1.75,46),(16.75,1.95,56),(20.15,2.15,64))
_L={}
def layers(g):
    if g not in _L:
        L=_L[g]=Layers(G,g);L.base(count=16,depth=.24,lift=.16,cols=181,rows=15,seed=2,hem=23.2);L.panel('front',lambda t:-(8+15*t**.9),lambda t:8+15*t**.9,cols=33,y0=9.9,y1=23.4,rows=25);lo,hi=slit(6,21,.9);L.robe('robe',lo,hi,count=13,depth=.45,lift=.50,seed=5,cols=173,rows=23,gap=.24,hem=23.3,ends=(.02,.02))
        L.edge=lo
    return _L[g]
def opening(L,y):
    """Degrees at which the robe opens at a height."""
    p=L.s['robe'][:,0];return float(np.interp(y,p[:,1],np.degrees(np.arctan2(p[:,0],-p[:,2]))))
def under(grand=0):yield from G.under('green',grand,.30)
def skirt(grand=0):
    """Velvet, with a panel in front that is embroidered in white from waist to hem."""
    L=layers(grand);yield from G.lined(L.s['base'],'velvet','green',base=.52,up=((.08,.4),),grand=grand);q=L.s['front'];n=away(q);yield lit(q,'velvet',.55,n=n);w=q+n*.05;yield from trim_(w.transpose(1,0,2)[2:16],'vine',4.6,n.transpose(1,0,2)[2:16]);yield from trim_(w.transpose(1,0,2)[30:16:-1],'vine',4.6,n.transpose(1,0,2)[30:16:-1])
    h,m=along_hem(q,1.05,5,.09);yield from trim_(h,'edge',2.6,m);c=L.c
    for y,z in((13.2,.55),(15.6,.65),(18.2,.78),(21.0,.85)):yield from snow(c.on(0,y,.13,2),z)
def snow(f,r,mat='gold',mid='pearl'):
    """A star of six points sewn from gold lace."""
    c,e,dn,o=f;out=[]
    for i in range(6):
        a=TAU*i/6+pi/6;v=e*cos(a)+dn*sin(a);w=np.cross(o,v);out.append(leaf(c+v*r*.18,v,o,r*.55,mat,.34));out.append((mat,tube(np.stack([c+v*r*.6,c+v*r]),r*.05,3)))
        for s in(-1,1):out.append((mat,tube(np.stack([c+v*r*.62,c+v*r*.88+w*s*r*.24]),r*.045,3)))
        out.append((mid,orb(c+v*r,[r*.09]*3,5,3,True)))
    out.append((mid,orb(c+o*.04,[r*.16]*3,7,5,True)));return merged(out)
def overskirt(grand=0):
    """The robe of velvet. Its open edges are ruched, and snowflakes in gold lace are sewn over the hips."""
    L=layers(grand);p=L.s['robe'];yield from G.lined(p,'velvet','green',base=.52,gap=.2,up=((.07,.35),(.2,.7)),grand=grand);n=away(p)
    for j in(0,-1):
        q=path(p[:,j]+n[:,j]*.10,121);m=path(n[:,j],121);d=unit(p[len(p)//2,1 if j==0 else -2]-p[len(p)//2,j])
        for s in(-1,1):yield from frilled(q,m*.55+d*s,'champagne',.42,32,.13,3,.60)
    c=Cover(G,grand).add(p)
    # Gold snowflakes lie on the plain velvet between waist and first tier.
    for z,y,r in((24,11.6,.62),(46,12.0,.85),(72,11.3,.66),(98,12.1,.90),(128,11.5,.70),(158,12.1,.85),(180,11.2,.55),(202,12.1,.85),(232,11.5,.70),(262,12.1,.90),(288,11.3,.66),(314,12.0,.85),(336,11.6,.62)):yield from snow(c.on(z,y,.10,2),r)
def tiers(grand=0):
    """Three rows of gathered lace. A ruffled ribbon with pearls covers every seam."""
    L=layers(grand);c=Cover(G,grand).add(L.s['robe'])
    for i,(y,d,k) in enumerate(TIERS):
        a=opening(L,y+1)+3.;yield from lacetier(G,c,y,d,k,a,360-a,'chantilly',4.6,None,depth=.18,flare=.36,cols=k*5+1,rows=6,seed=i,gap=.10)
        h,m=[],[]
        for z in np.linspace(a,360-a,241):x,e,dn,o=c.on(z,y,.14,2);h.append(x);m.append(o)
        h,m=np.array(h),np.array(m)
        for s in(-1,1):yield from frilled(h,m*.45+[0,s*1.,0],'champagne',.40,int(k*.80),.12,3,.60)
        yield from strung(h+m*.12,.085,'pearl',2.3,4)
    # A gold vine with pearls and small white flowers runs round the plain velvet above the last tier.
    f=lambda y:[c.on(float(z),y,.10,2) for z in np.linspace(opening(L,20)+4.,356-opening(L,20),181)];A=[f(y) for y in(18.95,19.35,19.75)];P=Patch(np.array([[q[0] for q in r] for r in A]),np.array([[q[3] for q in r] for r in A]));yield from rinceau(P,'gold','gold',('flower','pearl'),4.4,.042,seed=3,off=.03,petal='rose',core='gold',size=1.25)
SWAGS=((24,76,14.0,16.9),(76,130,14.2,17.4),(130,180,14.2,17.2),(180,230,14.2,17.2),(230,284,14.2,17.4),(284,336,14.0,16.9))
def swags(grand=0):
    """Champagne silk hangs in shallow swags between roses and bows, and pearls follow every curve."""
    L=layers(grand);T=Layers(G,grand);T.c.add(L.s['robe']);c=T.c;out=[];rng=np.random.default_rng(4)
    for i,(a,b,y,l) in enumerate(SWAGS):
        w=b-a;k=T.cowl(f's{i}',a,b,[(a,y),(a+w/2,y+1.6),(b,y)],[(a,y+.9),(a+w*.25,l-.2),(a+w/2,l+.5),(a+w*.75,l-.2),(b,y+.9)],2.6,.20,.50,cols=41,seed=i,gap=.42,belly=.16,hang=.25,add=False);n=away(k);yield lit(k,'champagne',shade(k,False,.58),n=n);yield lit(k-n*.07,'champagne',.40,n=-n)
        for r in(.55,.95):
            t=np.linspace(0,1,41);q=[]
            for z in t:x,e,dn,o=c.on(a+w*z,y+.35+(l+.2-y)*(1+.62*r)*(1-(2*z-1)**2)**.85*r/.95,.62,2);q.append(x)
            yield from strung(np.array(q),.10,'pearl',2.2,4)
    for i,(a,y) in enumerate(((24,14.0),(76,14.1),(130,14.2),(180,14.2),(230,14.2),(284,14.1),(336,14.0))):
        x,e,dn,o=c.on(a,y,.55,2);side=i%2==0
        if side:
            for d,(u,v,s) in enumerate(((0,0,.85),(-.95,.35,.62),(.85,.45,.58))):yield from flower(x+e*u+dn*v,unit(o+e*u*.3+dn*v*.2),s,ROSES,'rose','pearl',.5*d,20+i+d,1,4,3)
            for v in(-.9,.0,.9):out.append(leaf(x-o*.12+e*v*.9+dn*(.7-.2*abs(v)),unit(e*v+dn*.5),o,.85,'gold',.30))
        else:yield from knotbow(x,(e,dn,o),1.35,.82,'silver',((-.45,2.6,.34),(.5,3.1,.36)),.42,.12,i);yield from jewel(x+o*.42,o,.20,'gold','emerald',(1,1.2),'pearl');out+=pear(x+o*.44+dn*.28,dn,.75,.13,'pearl','gold')
    # Long ribbons with pearls hang from the roses at both hips.
    for a,g in((24,1),(336,-1)):
        for u,l in((g*2.,20.8),(g*7.,22.6)):
            z=np.linspace(0,1,21);q=np.array([c.on(a+u*k_+1.5*sin(5*k_),14.5+(l-14.5)*k_,.50-.12*k_,2)[0] for k_ in z]);o=np.array([c.on(a+u*k_,14.5+(l-14.5)*k_,.4,2)[3] for k_ in z]);d=unit(np.cross(unit(np.gradient(q,axis=0)),o));w=np.linspace(-1,1,5)[:,None,None]*.34;r=q[None]+d[None]*w+o[None]*(.06*sin(9*z))[None,:,None];n=np.broadcast_to(o,r.shape);yield lit(r,'champagne',.60+.12*sin(9*z)[None]+0*r[...,0],n=n);yield lit(r-o*.03,'champagne',.42,n=-n)
    yield from merged(out)
def bodice():
    """Velvet with a high front of ivory lace, closed with pearls, under a jabot."""
    yield from corset(neck,'velvet',1.0,shaded=panels(.52));t=np.linspace(-.085,.085,25)[None];k=np.linspace(0,1,21)[:,None];y=.62+9.3*k;p=onbod(t*(1-.55*k),y,.17);n=away(p);yield lit(p,'ivory',.60,n=n);yield from trim_(p.transpose(1,0,2)[:13]+n.transpose(1,0,2)[:13]*.03,'edge',2.4,n.transpose(1,0,2)[:13]);yield from trim_(p.transpose(1,0,2)[:11:-1]+n.transpose(1,0,2)[:11:-1]*.03,'edge',2.4,n.transpose(1,0,2)[:11:-1])
    for j in(0,-1):q=p[:,j]+n[:,j]*.05;yield from frilled(q,n[:,j]*.45+np.array([1.,0,0])*(1 if j else -1),'champagne',.48,17,.11,4,.60)
    yield from merged([z for y in np.linspace(3.6,9.3,8) for z in jewel(onbod(0.,y,.26),[0,-.03,-1.],.13,'gold','pearl')])
    for i,(y,w,l) in enumerate(((3.05,.060,1.95),(1.95,.052,1.85),(.85,.042,1.75))):
        # One fall of the jabot: soft flutes that open towards a rounded, corded edge.
        a=np.linspace(-1,1,97)[None];r=np.linspace(0,1,9)[:,None];f=pleat(TAU*3.5*a+.5*sin(5*a+i)+i);h=l*r*(1-.42*abs(a)**2.4)+.10*f*r;q=onbod(a*w*(.78+.42*r),y+h,.20+.03*i+.34*r**.8+.20*f*r**.8);m=normals(q,False);m=m*(1 if m[...,2].sum()<0 else -1);yield lit(q,'ivory',np.clip(.58+.24*f*r-.14*(1-r),.05,.95),n=m);yield lit(q-m*.04,'ivory',.40,n=-m);yield cord_(q[-1],'ivory',.032,4);z=q[-1,4:-4];yield from picots(z,unit(q[-1,4:-4]-q[-3,4:-4]),'ivory',.17,.21,.020)
    z=np.linspace(-.044,.044,25);q=onbod(z,.86+0*z,.34);yield from cable(q,'champagne',.075,.42,4)
    yield from laced(neck,'gold',placket='champagne')
    # Gold sprays climb over the velvet on both sides, in front and behind, and silk is worked over the ends of the bones.
    for s in(-1,1):yield from spray(onb,s*47,9.0,-pi/2-s*.05,4.9,-s*.45,'gold','gold','rose','pearl',.40,seed=2+s,r=.032,off=.17);yield from spray(onb,180-s*40,9.0,-pi/2-s*.05,5.4,s*.45,'gold','gold','rose','pearl',.42,seed=7+s,r=.032,off=.17)
    yield from flossing(onb,[(s*d,9.0,-1) for s in(-1,1) for d in(38,62,118,152)],'gold',.36)
    q=onbod(np.linspace(-.5,.5,97),9.45+.75*bell(TAU*np.linspace(-.5,.5,97),.35),.22);yield from strung(q,.095,'pearl')
def collar():
    """A high collar of lace with a small ruffle at the jaw and a cameo."""
    yield from highneck('ivory',-.75,1.25,.14,.60);t=np.linspace(0,1,97);q=np.array([throat(a,-.62,.16)[0] for a in t]);o=np.array([throat(a,-.62,.16)[1] for a in t]);yield from frilled(q,o*.8-[0,.62,0],'ivory',.50,27,.10,4,.62)
    for y in(-.35,.35):yield from strung(np.array([throat(a,y,.19)[0] for a in t]),.075,'pearl')
    c,o=throat(0,.12,.24);out=list(jewel(c,o,.34,'gold','emerald',(1,1.25)));e,d,u=frame(o)
    for i in range(12):a=TAU*i/12;out.append(('pearl',orb(c+e*cos(a)*.44+d*sin(a)*.54,[.075]*3,6,4,True)))
    yield from merged(out)
def sleeve(side=1):
    """A puff of ivory lace, a close band of velvet to the elbow, then a deep bell over two falls of lace."""
    yield from slim(side,'ivory',8.8,.12);yield from balloon(side,'ivory',[(.80,.16,.02),(1.6,1.05,.16),(2.7,1.25,.20),(3.7,.75,.12),(4.3,.28,.04)],11,.7,3,.05,inner=.5)
    q=armat(side,np.linspace(0,TAU,61),np.full(61,4.25),np.full(61,.36));o=unit((q-[5.95*side,0,0])*[1,0,1])
    for s in(-1,1):yield from frilled(q,o*.55+[0,s*1.,0],'champagne',.42,17,.11,3,.60)
    yield from strung(q+o*.10,.085,'pearl',2.3,4)
    a=np.linspace(0,TAU,73)[None];k=np.linspace(0,1,15)[:,None];f=pleat(5*a+.7*sin(2*a));y=4.3+(5.0+1.0*(.5-.5*cos(a+pi/2*side*0))*0)*k;r=.30+.10*k+1.55*np.clip((k-.35)/.65,0,1)**1.5+.22*f*k**2;p=armat(side,a,y,r);n=outwards(p,True,(5.95*side,0));yield lit(p,'velvet',np.clip(.52+.20*f*k,.05,.95),n=n);yield lit(p-n*.08,'green',.42,n=-n);yield from trim_(p[-4:]+n[-4:]*.05,'vine',2.6,n[-4:]);yield cord_(p[-4]+n[-4]*.05,'gold',.032,3,closed=True);A=np.linspace(0,1,9)
    for b in(8,28):
        q=p[4:11,b*1+4]+n[4:11,b+4]*.05;yield 'gold',tube(q,.030,3)
        yield from merged([leaf(q[i],unit((q[i]-q[i-1])*-1+(p[4+i,b+5]-p[4+i,b+3])*s*2.2),n[4+i,b+4],.50,'gold',.32) for i in range(1,7) for s in(-1,1)]);yield from flower(q[0]+n[4,b+4]*.05,n[4,b+4],.40,((6,1.,.95,.46,.05),(5,.6,.76,.44,0)),'rose','pearl',b,b,3)
    for i,(h,w,b) in enumerate(((13,1.25,.50),(11,1.20,.30))):q=p[h]-n[h]*(.16+.1*i);o=n[h];yield from frilled(q,o*.35+[0,1.,0],'ivory',w,13,.17,4,.60)
    yield from strung(p[-1]+n[-1]*.05,.08,'pearl',2.4,4)
def earrings():
    for s in(-1,1):yield from chandelier(s,((.45,.0,1),(1.0,.0,1)),'gold','pearl')
def halo():
    """A round bonnet brim that stands about the face. Pearls line it, roses and gold leaves crown it, and a veil falls behind."""
    a=np.linspace(-2.12,2.12,81);R=lambda z,o=0.:np.stack([(5.75+o)*np.sign(sin(z))*abs(sin(z))**.86,-4.75-(5.35+o)*np.sign(cos(z))*abs(cos(z))**.86,0*z],-1);out=[]
    k=np.linspace(0,1,9)[:,None,None];q0=R(a)+[0,0,.55];q1=R(a,1.75)+[0,0,-1.55];p=q0[None]*(1-k)+q1[None]*k+np.array([0,0,1.])*(.45*sin(pi*k));s=pleat(a*17);p=p+(p-np.array([0,-4.75,0]))*(.018*s)[None,:,None]*k;n=normals(p,False);n=n*(1 if n[...,2].sum()<0 else -1);yield lit(p,'champagne',np.clip(.60+.22*s,.05,.95)[None]*np.ones((9,1)),n=n);yield lit(p-n*.07,'velvet',.5,n=-n);yield from trim_(p[3:]+n[3:]*.05,'edge',2.4,n[3:])
    o=unit(q1-[0,-4.75,-1.]);yield from frilled(q1,o*.9+[0,0,-.45],'ivory',.70,34,.13,4,.62);yield from strung(q1+o*.05,.15,'pearl');yield from strung(q0+n[0]*.05,.10,'pearl')
    # The caul closes the bonnet behind, over the hair.
    t=np.linspace(0,1,13)[:,None];b=np.linspace(-pi/2,pi/2,49)[None];w=cos(t*pi/2)**.75;x=5.75*np.sign(sin(b))*abs(sin(b))**.86*(.30+.70*w);y=-4.6-5.4*abs(cos(b))**.80*(.15+.85*w);z=.5+5.0*sin(t*pi/2)+0*b;c=np.stack(np.broadcast_arrays(x,y,z),-1);m=normals(c,False);m=m*np.where((m*(c-[0,-4.4,.5])).sum(-1,keepdims=True)>0,1,-1);yield lit(c,'velvet',.52+.12*sin(9*b)*np.ones_like(t),n=m);yield lit(c-m*.08,'green',.40,n=-m)
    top=R(np.linspace(-1.1,1.1,9),1.05)+[0,0,-.55]
    for i,(q,g) in enumerate(zip(top,(.62,.78,.95,.80,1.12,.80,.95,.78,.62))):
        u=unit(q-[0,-4.75,0]);f=unit(u*.55+[0,0,-1.])
        if i%2==0:yield from flower(q+u*.35,f,g,ROSES,'rose','pearl',.7*i,60+i,1,4,3)
        else:out+=[('pearl',orb(q+u*.45,[.42*g]*3,9,7)),('pearl',orb(q+u*.30+[.42,.1,-.1],[.24]*3,8,6)),('pearl',orb(q+u*.30-[.42,-.1,.1],[.24]*3,8,6))]
        for s in(-1,1):e=unit(np.cross(f,u))*s;out.append(leaf(q+u*.3-f*.18,unit(u+e*.55),f,1.55*g,'gold',.30));out.append(leaf(q-f*.12,unit(u*.4+e),f,1.0*g,'gold',.32))
    for s in(-1,1):
        q=R(np.array([s*1.75]),1.2)[0]+[0,0,-.9];u=np.array([s*.8,0,-.6]);yield from flower(q,unit(u),.85,ROSES,'rose','pearl',s,70+s,1,4,3)
        for j,(x,l) in enumerate(((0,3.2),(.45,4.2),(-.4,2.4))):
            h=np.linspace(0,1,13);yield from strung(np.stack([q[0]+x*s+.12*sin(3*h),q[1]+.6+l*h,q[2]-.1-.1*sin(pi*h)],-1),.09,'pearl')
    yield from merged(out)
def veil():
    """Ivory tulle with a lace edge falls from the back of the bonnet to the hip."""
    a=np.linspace(-1,1,73)[None];k=np.linspace(0,1,17)[:,None]
    for i,(l,w) in enumerate(((11.0,1.),(8.2,.86))):f=pleat(TAU*4.5*a+.6*sin(3*a+i));p=np.stack(np.broadcast_arrays((4.4+1.6*k)*w*sin(1.35*a),-7.2-1.6*cos(1.45*a)*(1-k)**2+l*k,5.35+3.3*k**.85+.55*i+(.9*cos(1.35*a)-.9)*(1.6)+.28*f*(.3+.7*k)),-1);n=normals(p,False);n=n*(1 if n[...,2].sum()>0 else -1);yield lit(p,'tulle',np.clip(.6+.2*f,.05,.95),n=n);q=p[-5:]+n[-5:]*.03;yield from trim_(q,'edge',2.8,n[-5:])
parts=dict(skin=bare_skin,under=under,skirt=skirt,overskirt=overskirt,tiers=tiers,swags=swags,bodice=bodice,collar=collar,sleeve=sleeve,earrings=earrings,halo=halo,veil=veil)
parts=shared(parts,dict(green=('cloths',0),champagne=('cloths',1),ivory=('cloths',2),silver=('cloths',3),gold=('trims',0),metal=('trims',0),pearl=('trims',1),emerald=('trims',2)))

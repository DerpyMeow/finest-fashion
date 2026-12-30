"""Royal Masquerade (Priya): royal blue velvet over ivory pleats and yellow satin, with gold lace, a fan ruff, a great satin bow and a mask of gold filigree."""
from .season import *
from .regent import fan as rise,Court
G=Court([[9.0,3.25,2.26,2.26],[9.7,3.50,2.42,2.60],[10.4,4.20,2.80,3.45],[11.3,5.15,3.38,4.55],[12.4,6.20,4.05,5.55],[13.8,7.35,4.90,6.50],[15.6,8.55,6.00,7.55],[17.8,9.85,7.20,8.85],[20.2,11.10,8.35,10.30],[22.2,12.00,9.15,11.30],[23.8,12.60,9.65,11.95]],tail=(1.1,8.0),wide=(.45,.2,.4))
neck=neckline_(2.35,.1,-.45,.45,.24,.15)
_L={}
def layers(g):
    if g not in _L:
        L=_L[g]=Layers(G,g);L.base(count=27,depth=.34,lift=.22,cols=229,rows=17,seed=2,hem=22.6);L.panel('centre',lambda t:-(7+13*t**.9),lambda t:7+13*t**.9,cols=29,y0=11.,y1=23.5)
        L.cowl('swag',-52,52,[(-52,10.0),(0,11.2),(52,10.0)],[(-52,13.6),(-26,15.9),(0,13.9),(26,15.9),(52,13.6)],4.5,.34,.35,cols=81,seed=6,belly=.4,hang=.4);L.robe('robe',*slit(13,43,.8),count=13,depth=.78,lift=.55,seed=7,cols=173,rows=23,gap=.26)
    return _L[g]
def under(grand=0):yield from G.under('ivory',grand,.34)
def skirt(grand=0):
    """Ivory pleats above a ruffle of yellow satin. The panel in front is covered in rows of cream lace and barred by blue ruffles with pearls."""
    L=layers(grand);p=L.s['base'];yield from G.lined(p,'ivory',base=.60,up=((.08,.4),),grand=grand);n=away(p);D=np.degrees(np.arctan2(p[-1,:,0],-p[-1,:,2]));j=np.arange(len(D))
    for w in((D<-20)&(j<len(D)*.55),(D>20)&(j>len(D)*.45)):
        P,M=p[:,w],n[:,w];g=(1-.8*ease((abs(D[w])-30)/10))[:,None];h=P[-3]+M[-3]*(.10+.20*g);yield from frilled(h,unit(h*[1,0,1])*(.06+.36*g)+[0,1.,0],'yellow',2.35,22,.24,5,.56);b,m=along_hem(P,.55,4,.08,rise=1.6);yield from tuck(b,m,'yellow',34,.05,.55);b,m=along_hem(P,.10,2,.12,rise=2.75);yield cord_(b[0]+m[0]*.03,'gold',.06,5)
    q=L.s['centre'];m=away(q);yield lit(q,'cream',.60,n=m);k=np.linspace(0,1,len(q))
    for i,a in enumerate(np.linspace(.02,.86,7)):
        r=np.arange(29);y=np.clip(a+np.linspace(0,.16,5),0,1);w=np.stack([[ [np.interp(z,k,q[:,j,d]+m[:,j,d]*(.10+.16*(z-a)/.16)) for d in range(3)] for j in range(29)] for z in y]);yield from trim_(w,'lace',3.2,away(w))
    for a in(.60,.90):
        l=np.stack([[np.interp(a,k,q[:,j,d]+m[:,j,d]*.26) for d in range(3)] for j in range(29)]);o=np.stack([[np.interp(a,k,m[:,j,d]) for d in range(3)] for j in range(29)])
        for s in(-1,1):yield from frilled(l,o*.40+[0,s*1.,0],'blue',.58,17,.13,4,.55)
        yield from strung(l+o*.12,.10,'pearl')
    for j in(0,-1):yield from strung(q[:,j]+m[:,j]*.10,.10,'gold')
def overskirt(grand=0):
    """The velvet opens wide over the pleats, edged all round in broad gold lace. Above lies a swag of the same velvet with small bows."""
    L=layers(grand);p=L.s['robe'];yield from G.lined(p,'velvet','navy',base=.52,gap=.2,up=((.07,.35),(.2,.7)),grand=grand);yield from edgelace(p,1.75,'guipure',3.4,cord='gold',width2=1.55)
    q,m=along_hem(p,2.1,5,.07,.02,1.75);yield from rinceau(Patch(q[:,3:-3],m[:,3:-3]),'gold','gold',('flower','sapphire','flower','pearl'),4.6,.058,seed=4,petal='yellow',ends=(1.,1.));yield from gimp(q[-1,2:-2],m[-1,2:-2],'gold',.13,1.0,.036)
    c=Cover(G,grand).add(p)
    for i,(d,y,l) in enumerate(((180,13.2,3.4),(146,13.8,3.0),(214,13.8,3.0),(112,14.0,2.7),(248,14.0,2.7))):
        x,e,dn,o=c.on(d,y-1.0,.08,3);yield from merged(jewel(x,o,.20,'gold','sapphire',(1,1.2),'pearl'))
        for s in(-1,1):yield from spray(lambda a,b,h:c.on(a,b,h,3),d+1.2*s,y-.75,pi/2-s*.95,l,s*1.25,'gold','gold','yellow','gold',.58,seed=10*i+s,r=.045)
        yield from spray(lambda a,b,h:c.on(a,b,h,3),d,y-.55,pi/2,l*.62,0,'gold','gold','yellow','gold',.44,seed=50+i,r=.036,n=4)
    p=L.s['swag'];yield from G.lined(p,'velvet','navy',base=.54,gap=.2,up=((.07,.3),(.2,.6)),grand=grand);n=away(p);h=p[-1];yield from frilled(h,unit(h*[1,0,1])*.35+[0,1.,0],'ivory',.62,34,.13,4,.62);yield from strung(p[-4]+n[-4]*.10,.085,'pearl');yield from strung(p[-12]+n[-12]*.10,.085,'pearl')
    for d,y,z in((0,13.9,.75),(-26,15.7,.6),(26,15.7,.6)):c,e,dn,o=L.c.on(d,y,.12,3);yield from knotbow(c,(e,dn,o),z,z*.55,'yellow',((-.35,.9,.20),(.35,.95,.20)));yield from jewel(c+o*.25,o,.13,'gold','sapphire')
def sash():
    """One great bow of gold satin at the waist."""
    t=np.linspace(-.5,.5,97)[None];k=np.linspace(0,1,7)[:,None];y=8.75+.85*k+.95*bell(TAU*t,.34)*k+.35*bell(TAU*t,.4)*(1-k);p=onbod(t,y,.22+.07*sin(pi*k)+.03*sin(TAU*3*k));yield lit(p,'yellow',np.clip(.55+.25*sin(TAU*2.5*k),.05,.95),n=away(p));c=onbod(0.,9.75,.62);yield from bigbow(c,(np.array([1.,0,0]),np.array([0,1.,0]),np.array([0,-.05,-1.])),2.15,1.15,'yellow',.70,(-.1,.0),(.45,.6),3,'yellow',base=.62)
    for i,(x,l) in enumerate(((.55,4.0),(-.45,3.5))):h=np.linspace(0,1,17)[:,None];w=np.linspace(-1,1,9)[None];g=.12*sin(2.6*w+i+2*h);q=np.stack([x*(1+1.1*h)+w*(.30+.42*h),10.0+l*h+.35*abs(w)*h**6,-(3.05+.36*l*h+.35*h+g)],-1);n=normals(q,False);n=n*(1 if n[...,2].sum()<0 else -1);v=np.clip(.58+.26*sin(2.6*w+i+2*h),.05,.95);yield lit(q,'yellow',v,n=n);yield lit(q-n*.05,'yellow',v*.7,n=-n)
    yield from merged(jewel(c+[0,0,-.55],[0,0,-1.],.30,'gold','sapphire',(1,1.2),'pearl'))
    a=np.linspace(-.5,.5,141)
    for y in(8.78,9.62):yield from picots(onbod(a,y+.95*bell(TAU*a,.34)*(y>9)+.35*bell(TAU*a,.4)*(y<9),.27),np.broadcast_to([0,1. if y>9 else -1.,0],(141,3)),'gold',.13,.30,.018)
def bodice():
    """Blue velvet with a front of ivory satin under gold lace."""
    yield from stays(neck,'velvet',1.1,'gold','gold');t=np.linspace(-.075,.075,25)[None];k=np.linspace(0,1,19)[:,None];w=1-.55*k;y=neck(t)+(10.2-neck(t))*k;p=onbod(t*w,y,.17);n=away(p);yield lit(p,'cream',.6,n=n);yield from patterned(p,'laceall',3.0,off=.03)
    for j in(0,-1):yield from strung(p[:,j]+n[:,j]*.05,.08,'gold')
    yield from merged([z for y in np.linspace(3.2,8.0,6) for z in jewel(onbod(0.,y,.27),[0,-.03,-1.],.15,'gold','sapphire')]);yield from laced(neck,'gold',placket='gold')
    for s in(-1,1):yield from spray(onb,s*42,8.9,-pi/2-s*.05,4.6,-s*.10,'gold','gold','yellow','gold',.40,seed=3+s,r=.034,off=.17);yield from spray(onb,180-s*42,8.9,-pi/2+s*.10,4.6,-s*.25,'gold','gold','yellow','gold',.42,seed=13+s,r=.034,off=.17)
    yield from flossing(onb,[(s*d,8.95,-1) for s in(-1,1) for d in(20,39,62)],'gold',.36);u=np.linspace(-.5,.5,161);yield from picots(onbody(u,neck(u)-.04,.19),np.broadcast_to([0,-1.,0],(161,3)),'gold',.17,.27,.020,'pearl')
def collar():
    """A ruff of ivory satin pleats and pointed lace that opens like a fan behind the head."""
    N=21;a=np.linspace(.115,.885,N*8+1);k=np.linspace(0,1,9);f=pleat(TAU*N*np.linspace(0,1,N*8+1));P=[]
    for z in k:P.append(np.stack([rise(t,.05+.95*z)+unit(np.array([0,.55,1.]) if .3<t<.7 else np.array([np.sign(rise(t,.6)[0])*.6,.4,.4]))*0 for t in a]))
    p=np.array(P);d=unit(np.gradient(p,axis=1));e=unit(p[-1]-p[0]);o=unit(np.cross(d,np.broadcast_to(e,p.shape)));o=o*(1 if (o*(p*[1,0,1]-[0,0,-2.])).sum()>0 else -1);q=p+o*(.24*f[None]*k[:,None])[...,None];yield lit(q,'ivory',np.clip(.60+.28*f[None]*(k[:,None]+.2),.05,.95),n=o);yield lit(q-o*.05,'ivory',np.clip(.56-.28*f[None]*(k[:,None]+.2),.05,.95),n=-o);s=np.linspace(0,1,5);L=np.stack([p[-1]+(e*(z*1.25-.12)) for z in s]);yield from trim_(L,'point',3.0,np.broadcast_to(o[-1],L.shape));yield cord_(p[-1]+o[-1]*.05,'gold',.05,5)
    j=np.arange(4,N*8,8);yield from merged([z for i in j[::1] for z in jewel(q[6,i]+o[6,i]*.05,o[6,i],.10,'gold','pearl' if (i//8)%2 else 'sapphire')]+[('gold',cord_(np.stack([q[1,i]+o[1,i]*.03,q[3,i]+o[3,i]*.03,q[6,i]+o[6,i]*.03]),'gold',.022,3)[1]) for i in j]);yield from picots(L[-2],np.broadcast_to(e,L[-2].shape),'gold',.20,.42,.020,'pearl')
    t=np.linspace(0,1,61);yield cord_(onbody(t,.42,.18),'ivory',.12,6,closed=True)
def necklace():
    """A blue velvet band with rows of pearls and a sapphire."""
    yield from choker('velvet',-.06,.62,.12,'gold');out=[]
    for a in np.linspace(-.42,.42,25):c,o=throat(a,.30,.20);out+=list(jewel(c,o,.09,'gold','pearl'))
    c,o=throat(0,.72,.24);out+=list(jewel(c,o,.24,'gold','sapphire',(1,1.2),'pearl'));out+=pear(c+[0,.40,0],[0,1.,0],.52,.13,'pearl','gold');yield from merged(out)
    for a,l in((.10,1.0),(.07,.65)):s=np.linspace(-1,1,41);yield from strung(onbody(a*s,.75+l*(1-abs(s)**1.8),.17),.07,'pearl')
def sleeve(side=1):
    """Blue velvet to the elbow, tied with ribbon, and below it two puffs of white silk with lace."""
    yield from capped(side,'velvet',.13,.5);yield from balloon(side,'velvet',[(.95,.16,.02),(1.7,.70,.12),(2.8,.80,.14),(3.8,.55,.10),(4.6,.24,.03)],10,.7,3,.04,inner=.5);yield from balloon(side,'ivory',[(4.5,.20,.04),(5.4,1.05,.20),(6.4,1.25,.24),(7.4,.80,.18),(8.0,.24,.05)],10,.8,6,.10,inner=.5,droop=.1);yield from balloon(side,'ivory',[(7.9,.22,.04),(8.5,.60,.12),(9.2,.45,.10),(9.6,.18,.03)],10,.8,9,.04,inner=.5);yield from cuff(side,9.3,((1.05,.85,9),),'lacefall','ivory',seed=3 if side>0 else 8)
    for h in(4.55,7.95,9.5):yield armring(side,h,'blue' if h<9 else 'gold',.12 if h<9 else .06,.28)
    a=np.linspace(0,TAU,61)-pi/2
    for h in(4.38,4.72):yield from strung(armat(side,a,h+0*a,.30),.045,'gold')
    on=lambda d,y,h:onarm_(side,d,y,h)
    for i,d in enumerate((20,92,164)):yield from spray(on,d,4.1,-pi/2,1.9,.35*(-1)**i,'gold','gold','yellow','gold',.36,seed=i+5*(side>0),r=.034,n=4,off=.86,scale=2.6)
    c=armat(side,np.array(1.1),np.array(4.6),np.array(.45));o=unit((c-[5.95*side,0,0])*[1,0,1]);yield from knotbow(c,(unit(np.cross(o,[0,1.,0])),np.array([0,1.,0]),o),.60,.36,'yellow',((-.2,.8,.16),(.25,.85,.16)))
def onarm_(side,deg,y,off):
    """A place on the puffed sleeve above the elbow. off is measured from the arm where the puff is widest."""
    f=lambda d,h:armat(side,np.array(np.radians(d)-pi/2),np.array(float(h)),np.array(off*float(np.interp(h,[1.0,1.7,2.8,3.8,4.6],[.32,1.0,1.10,.82,.42]))));c=f(deg,y);e=unit(f(deg+1.5,y)-c);d=unit(f(deg,y+.05)-c);o=unit(np.cross(d,e));o=o*(1 if o@((c-[5.95*side,0,0])*[1,0,1])>0 else -1);return c,e,d,o
def glove(side=1):yield from gloves(side,9.3,'glove')
def earrings():
    for s in(-1,1):yield from chandelier(s,((.45,.0,1),(1.0,.20,3)),'gold','sapphire')
def mask():
    """The half mask: an openwork of gold scrolls that follows brow, temples and nose, and leaves the eyes free."""
    out=[];F=lambda x,y,o=.0:_face(x,y,o)
    for s in(-1,1):
        E=np.array([(.62,-3.55),(1.35,-4.35),(2.35,-4.45),(3.15,-3.95),(3.05,-3.15),(2.2,-2.72),(1.2,-2.88),(.62,-3.55)]);q=path(np.c_[E,0*E[:,:1]],41);out.append(('gold',tube(np.stack([F(s*x,y,.14) for x,y in q[:,:2]]),.085,5)));out.append(('gold',tube(np.stack([F(s*(1.88+(x-1.88)*1.16),-3.6+(y+3.6)*1.22,.12) for x,y in q[:,:2]]),.055,4)))
        O=np.array([(0,-4.25),(.7,-4.95),(1.8,-5.45),(3.1,-5.55),(4.05,-5.05),(4.05,-3.9),(3.6,-2.75),(2.6,-2.15),(1.5,-2.2),(.75,-2.55),(0,-2.35)]);q=path(np.c_[O,0*O[:,:1]],61);out.append(('gold',tube(np.stack([F(s*x,y,.14) for x,y in q[:,:2]]),.095,5)))
        for x,y,a,l,t,r in((.35,-4.35,-1.0,1.3,2.6,.05),(1.2,-4.95,-.5,1.2,-2.8,.05),(2.2,-5.2,.1,1.3,2.8,.05),(3.3,-5.1,.6,1.2,2.6,.05),(3.75,-4.2,1.5,1.1,-2.8,.05),(3.3,-2.9,2.4,1.1,2.8,.05),(2.2,-2.45,2.9,1.0,-2.8,.045),(1.1,-2.55,3.4,.9,2.8,.045),(.3,-3.2,1.7,.8,-2.6,.045),(3.3,-3.6,-.4,.8,2.8,.045)):
            n=16;b=a+t*np.linspace(0,1,n)**1.7;st=l/(n-1)*(1.25-.8*np.linspace(0,1,n));X=x+np.r_[0,(st*cos(b))[:-1].cumsum()];Y=y+np.r_[0,(st*sin(b))[:-1].cumsum()];out.append(('gold',tube(np.stack([F(s*u,v,.13) for u,v in zip(X,Y)]),r,4)))
        for x,y,z,m in((3.55,-4.95,.15,'sapphire'),(1.75,-5.0,.12,'pearl'),(3.7,-3.3,.11,'pearl'),(.55,-4.75,.10,'pearl')):c=F(s*x,y,.16);out+=list(jewel(c,_front(c),z,'gold',m))
        t=np.linspace(0,1,15);out.append(('gold',tube(np.stack([onhead(np.array([[s*(4.0+1.2*z),-4.6-.3*z,-3.2+6.0*z]]),.66)[0] for z in t]),.05,4)))
    for s in(-1,1):
        q=path(np.c_[O,0*O[:,:1]],61)[:,:2];z=path(np.c_[E,0*E[:,:1]],41)[:,:2];L=np.stack([F(s*x,y,.20) for x,y in (q-[2.1,-3.8])*.955+[2.1,-3.8]]);k,at=even(L,.26);out+=[('gold',orb(x,[.036]*3,5,3)) for x in at(L)]
        L=np.stack([F(s*x,y,.19) for x,y in (z-[1.88,-3.6])*1.11+[1.88,-3.6]]);k,at=even(L,.24);out+=[('pearl',orb(x,[.040]*3,6,4)) for x in at(L)[1:-1]]
        for i,b in enumerate(np.linspace(-1.05,.35,6)):x=2.95+np.cos(b)*.62;y=-4.15+np.sin(b)*.95;c=F(s*x,y,.13);h=F(s*(x+.62*np.cos(b)),y+.62*np.sin(b),.13);out.append(leaf(c,h-c,_front(c),.52,'gold',.30))
        for x,y,b in((1.05,-4.72,-2.2),(1.05,-4.72,-.9),(2.7,-5.02,-1.9),(2.7,-5.02,-.7),(2.9,-2.60,2.4),(1.7,-2.45,1.0),(.42,-3.7,1.9)):c=F(s*x,y,.12);h=F(s*(x+.4*np.cos(b)),y+.4*np.sin(b),.12);out.append(leaf(c,h-c,_front(c),.36,'gold',.32))
    c=F(0,-4.55,.18);out+=list(jewel(c,_front(c),.24,'gold','sapphire',(1,1.35),'pearl'));out+=pear(F(0,-4.10,.16),[0,1.,0],.42,.10,'pearl','gold')
    for b in(-1.0,-.5,0,.5,1.0):h=F(.75*np.sin(b),-4.95-.62*np.cos(b),.15);w=F(0,-4.92,.13);out.append(leaf(w,h-w,_front(w),.62,'gold',.24))
    yield from merged(out)
def _front(c):return unit(c*[.25,0,1.])
def _face(x,y,o):
    """A place before the face. At the temples it turns with the head."""
    u,v=x,y
    for _ in range(6):p=onhead(np.array([[u,v,-6.]]),.22+o)[0];u+=x-p[0];v+=y-p[1]
    return p
def tiara():
    """A small crown of gold leaves with pearls set on the crown of the hair."""
    K=Hat((0,-8.75,-.6),(0,-1,-.16),1.0);out=[];a=np.linspace(-1.25,1.25,41)
    for h,r in((0,.10),(.32,.06)):out.append(('gold',tube(K.at(a,3.1,h+0*a),r,5)))
    for i,b in enumerate(np.linspace(-1.12,1.12,9)):
        l=1.55-.75*abs(b)/1.12;c=K.at(b,3.1,.3);o=K.out(b);x=unit(np.cross(o,K.up));out+=list(jewel(K.at(b,3.2,.16),o,.10,'gold','sapphire' if i%2 else 'pearl'))
        for s in(-1,1):out+=list(curl(c,(x*s,-K.up,o),(0,0),-1.35,l*1.25,2.7,.055,'gold',15,4,.02))
        out.append(('gold',tube(np.stack([c,c+K.up*l]),np.array([.06,.03]),4)));out+=list(jewel(c+K.up*l,o,.13,'gold','pearl'));m=c+K.up*l*.52;out+=list(jewel(m+o*.03,o,.12 if i%2 else .15,'gold','sapphire',(1,1.3)))
        for s in(-1,1):out.append(leaf(c+K.up*l*.72,K.up*.8+x*s,o,.30,'gold',.34));out.append(leaf(c+K.up*l*.25,K.up*.5+x*s,o,.34,'gold',.34))
    yield from merged(out)
parts=dict(skin=bare_skin,under=under,skirt=skirt,overskirt=overskirt,sash=sash,bodice=bodice,collar=collar,necklace=necklace,sleeve=sleeve,glove=glove,earrings=earrings,mask=mask,tiara=tiara)
parts=shared(parts,dict(ivory=('cloths',0),yellow=('cloths',1),blue=('cloths',2),navy=('cloths',3),cream=('silks',0),glove=('silks',1),gold=('trims',0),pearl=('trims',1),sapphire=('trims',2),metal=('trims',0)))

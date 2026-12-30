"""Raven Rosette (Katya): a nude corset caged in black bands, taffeta poufs over embossed scrollwork, black rosettes at the shoulders and a towering headpiece of wire coils."""
from .season import *
G=Gown([[9.0,3.25,2.26,2.26],[9.7,3.55,2.42,2.60],[10.6,4.60,2.95,3.50],[12.0,6.10,3.75,4.75],[14.0,7.60,4.85,6.10],[16.5,8.85,5.95,7.40],[20.0,9.90,7.15,9.00],[23.8,10.85,8.20,10.70]],tail=(1.,7.8),wide=(.5,.3,.4))
neck=neckline_(2.75,.2,-.35,.25,.15)
_L={}
def layers(g):
    if g not in _L:
        L=_L[g]=Layers(G,g);L.base(count=21,depth=.42,lift=.26,cols=209,rows=17);L.panel('centre',lambda t:-(8+15*t),lambda t:8+15*t,cols=23,y0=10.5,gap=.05)
        for s,k in((1,'left'),(-1,'right')):
            line=[(6,11.4),(20,15.8),(46,18.0),(84,17.4),(120,18.3),(150,19.4),(180,20.4)]
            L.pouf(k,(2*s,178*s),(6*s,180*s),[(d*s,y) for d,y in line],18,.62,.85,1.15,seed=4 if s>0 else 13,power=1.55,rest=1.15,top=[(-180,9.6),(-60,9.6),(-2,10.7),(2,10.7),(60,9.6),(180,9.6)],cols=151)
    return _L[g]
def under(grand=0):yield from G.under('black',grand,.30)
def skirt(grand=0):
    """Black silk in folds, and in front a velvet panel that is embossed with scrolls from waist to hem."""
    L=layers(grand);yield from G.lined(L.s['base'],'black',base=.50,up=((.08,.4),),grand=grand);q=L.s['centre'];n=away(q);yield lit(q,'velvet',.55+.05*cos(np.linspace(-1,1,23)*3)[None],n=n);c=Cover(G,grand).add(L.s['base'],q);out=[]
    for i,y in enumerate(np.linspace(12.4,22.7,11)):
        w=8+15*(y-9.85)/13.65;m=1+int(w/7.5)
        for j in range(m):
            d=(-w+2*w*(j+.5)/m)*.86
            for z in(0,1):x,e,dn,o=c.on(d,y+.45*z,.07,2);b=1.9*i+2.4*j+pi*z;out+=list(curl(x,(e*(1 if (i+j)%2 else -1),dn,o),(0,0),b,1.55,2.9,.075,'cord',15,4,.03));out.append(leaf(x,e*cos(b+.7)+dn*sin(b+.7),o,.62,'cord',.36))
    yield from merged(out)
    for j in(0,-1):yield from frilled(q[:,j]+n[:,j]*.05,unit(np.cross(unit(np.gradient(q[:,j],axis=0)),n[:,j]))*(1 if j else -1)*-1,'black',.42,38,.10,3,.5)
def overskirt(grand=0):
    """Taffeta drawn from the point of the waist into deep folds that balloon over the hips."""
    L=layers(grand)
    for k in('left','right'):p=L.s[k];yield from G.lined(p,'taffeta','black',base=.54,gap=.24,up=((.07,.30),(.2,.7)),grand=grand);yield edgecord(G,p,'black',.06,None,-1,.02);n=away(p);yield from picots(p[-1]-n[-1]*.02,np.broadcast_to([0,1.,0],p[-1].shape)+n[-1]*.2,'black',.30,.46,.030,'jet');q,m=along_hem(p,1.35,5,.06,.02,.25);yield from rinceau(Patch(q[:,3:-3],m[:,3:-3]),'cord','cord',('jet','flower'),3.6,.046,seed=3,petal='cord',core='jet')
    # Behind, a full rose holds the drapery below the waist. Strings of jet swing out from it over both hips.
    c=L.c;x,e,d,o=c.on(180,10.9,.12,3);o=unit(o+[0,-.25,0]);yield from rose(x+o*.15,o,1.25,'taffeta',seed=5);yield from merged([leaf(x,e*cos(b)+d*sin(b),o,1.55,'black',.36) for b in(.25,1.0,2.1,2.9,-.5,3.6)])
    for s in(-1,1):
        for l,h in((52,2.6),(38,1.7)):
            a=np.linspace(0,1,25);q=np.stack([c.on(180+s*(4+l*t),11.0-.9*t+h*sin(pi*t)**1.0,.14,3)[0] for t in a]);yield from strung(q,.075,'jet',2.2,4)
        k=np.linspace(0,1,13)[:,None];w=np.linspace(-1,1,7)[None];g=np.stack([[c.on(180+s*(2+7*t)+z*(2.2+2.6*t),11.6+(6.4 if s>0 else 5.2)*t+.5*abs(z)*t**8,.22+.10*sin(2.2*z+3*t),3)[0] for z in w[0]] for t in k[:,0]]);yield from twosided(g,'taffeta',np.clip(.52+.24*sin(2.2*w+3*k),.05,.95)+0*g[...,0],.03,'black')
def bodice():
    """Flesh-coloured silk under broad black bands that follow the seams, a beaded front and a torn lace edge."""
    yield from corset(neck,'nude',1.6,shaded=panels(.62,deep=.10));out=[]
    for s in(-1,1):
        for a,b,w in((.036,.012,.0085),(.082,.036,.0085),(.128,.068,.0085),(.178,.110,.0085),(.232,.200,.009),(.300,.322,.009),(.372,.410,.009),(.440,.462,.009)):
            h=np.linspace(0,1,25)[:,None];k=np.linspace(-1,1,5)[None];y0=float(neck(s*a))+.06;t=a+(b-a)*h**.8+w*k*(1-.35*h);y=y0+(9.5+1.6*bell(TAU*b,.32)-y0)*h;p=onbod(s*t,y,.155+.04*(1-k*k));yield lit(p,'velvet',.55+.14*(1-k*k),n=away(p))
            for i in(0,-1):out.append(('black',cord_(p[:,i],'black',.026,4)[1]))
    yield from merged(out);h=np.linspace(2.95,10.95,41);yield cord_(onbod(0*h,h,.17),'black',.10,6)
    B=[]
    for i,y in enumerate(np.linspace(3.05,10.8,34)):
        for x in(-1,1):B.append(('jet',orb(onbod(x*.0085*(1+.6*(i%2)),y,.24),[.085,.085,.07],6,4,True)))
    yield from merged(B)
    # Black lace grows over the flesh-coloured silk, and silk fans finish the bands.
    for s in(-1,1):
        for i,(d,y,a,l) in enumerate(((21,3.4,1.75,3.0),(38,8.9,-1.3,3.4),(57,3.3,1.85,3.2),(76,9.0,-1.45,3.8),(128,3.2,1.5,3.6),(150,9.0,-1.6,3.6))):yield from spray(onb,s*d,y,pi/2+(a-pi/2)*s if a>0 else -pi/2+(a+pi/2)*s,l,.25*s,'black','black','black','jet',.36,seed=7*i+s,r=.022,n=5,off=.145)
    t=np.linspace(-.5,.5,145);q=onbody(t,neck(t)+.03,.17);yield from frilled(q,np.broadcast_to([0,-1.,0],q.shape)+unit(q*[1,0,1])*.35,'black',.34,60,.09,3,.5);yield from edging(neck,'black',.07)
    for s in(-1,1):yield from strap(neck,s,.085,'black',.05)
def rosettes(side=1):
    """Three crushed roses of black taffeta on a band round the arm, just off the shoulder."""
    yield armring(side,2.55,'black',.16,.22)
    q=np.linspace(0,TAU,33)[None];k=np.linspace(0,1,7)[:,None];yield lit(armat(side,q-pi/2,1.75+1.75*k,.16+.42*sin(pi*k)*(.6+.4*pleat(9*q))),'black',.42+.25*pleat(9*q)*sin(pi*k),closed=True,axis=(5.95*side,0))
    for i,(a,y,z) in enumerate(((95,2.30,1.30),(25,2.75,1.12),(165,2.75,1.12),(-55,2.95,.80),(240,2.95,.80))):c,o=onarm(side,a,y,.28);o=unit(o+[0,-.35,0]);yield from rose(c,o,z*.92,'taffeta',seed=i+20*(side>0)+1,whorls=((3,.36,.10),(4,.62,.36),(5,.92,.66)) if z<1 else ((3,.36,.10),(4,.60,.34),(5,.86,.62),(6,1.12,.88)));e=unit(np.cross(o,[0,1.,.1]));yield from merged([leaf(c-o*.05,e*cos(b)+np.cross(o,e)*sin(b),o,z*1.05,'black',.36) for b in((.4,2.2,3.9,5.3) if z>1 else(1.1,4.2))]+[('jet',orb(c+o*z*.50+(e*cos(b)+np.cross(o,e)*sin(b))*z*r,[.055]*3,6,4)) for b,r in((.3,.55),(2.4,.7),(4.1,.42),(5.4,.8))])
def glove(side=1):yield from longglove(side,'black',5.35,.10,.075,15,3)
def necklace():
    """A ragged velvet band at the throat with jet drops."""
    yield from choker('velvet',-.02,.55,.10,'black');p=choker.p;yield from frilled(p[-1],np.broadcast_to([0,1.,0],p[-1].shape)+.3*away(p,True)[-1],'black',.26,30,.08,3,.5);O=[]
    for t,l in((0,.9),(.06,.55),(-.06,.55),(.12,.38),(-.12,.38)):c,o=throat(t,.60,.18);O+=pear(c,[0,1.,0],l,.11,'jet','silver');O.append(('silver',orb(c+[0,l+.03,0],[.035]*3,5,3)))
    yield from merged(O);c,o=throat(0,.27,.17);yield from merged(jewel(c,o,.24,'silver','jet',(1.2,1),'jet'));p=choker.p;yield from strung(p[1]+away(p,True)[1]*.03,.032,'jet',2.4,3)
def earrings():
    """One long drop of jet lace on her left, a small stone on her right."""
    for s in(-1,1):
        c=np.array([s*4.42,-1.75,-1.95]);yield 'jet',orb(c,[.10,.15,.15],7,5,True)
        if s>0:
            O=[('jet',orb(c+[.05,.30+.30*i,0],[.10,.14,.14*(1+.5*(i%2))],6,5,True)) for i in range(5)]+[('black',curl(c+[.06,.55+.55*i,0],(np.array([0,0,z]),np.array([0,1.,0]),np.array([1.,0,0])),(0,0),.2,.9,3.,.04,'black',12,4,.02).__next__()[1]) for i in range(3) for z in(-1.,1.)]+[('jet',grid(teardrop(c+[.05,1.85,0],np.array([0,1.,0]),.8,.12),True))];yield from merged(O)
def headpiece():
    """Black wire bent into loose rings, massed in two high clouds above the smooth head."""
    rng=np.random.default_rng(12);O=[];a=np.linspace(0,TAU,29)
    for i in range(58):
        s=1 if i%2 else -1;u=rng.uniform(.05,1);v=rng.uniform(0,1);c=np.array([s*(.55+3.6*u*(.55+.45*v)),-10.1-4.6*v*(1-.35*u*u)-.2,.75+rng.uniform(-1.1,1.4)*(1-.3*v)]);r=rng.uniform(.75,1.45);n=unit(np.array([rng.normal(0,.55),rng.normal(0,.45),1.]));e=unit(np.cross(n,[.2,1,.1]));d=np.cross(n,e);z=rng.uniform(0,TAU);q=c+e*(r*cos(a)*(1+.10*sin(2*a+z)))[:,None]+d*(r*sin(a)*(1+.12*cos(3*a+z)))[:,None]+n*(.22*sin(2*a+z))[:,None];O.append(('wire',tube(q,.07,4,closed=True)))
    for i in range(14):s=1 if i%2 else -1;x=rng.uniform(.2,2.6);q=path(np.array([[s*x*.6,-8.9,.6+rng.uniform(-.6,.8)],[s*x,-10.4,.6],[s*x*1.25,-12.0,.9+rng.uniform(-.7,.7)]]),13);O.append(('wire',tube(q,.055,4)))
    for i in range(16):
        s=1 if i%2 else -1;x=rng.uniform(.6,3.6);y=-9.8-rng.uniform(.3,4.0);c=np.array([s*x,y,.6+rng.uniform(-1.3,.3)]);O+=list(curl(c,(np.array([s*1.,0,.1]),np.array([0,-1.,0]),np.array([0,0,-1.])),(0,0),rng.uniform(.1,1.3),rng.uniform(1.8,3.),rng.uniform(3.6,5.4),.050,'wire',20,4,.05));O.append(('jet',orb(c+[0,0,-.12],[.10]*3,6,4)))
    for i in range(26):s=1 if i%2 else -1;u=rng.uniform(.1,1);v=rng.uniform(0,1);O.append(('jet',orb([s*(.6+3.9*u*(.55+.45*v)),-10.0-4.8*v,.3+rng.uniform(-1.4,1.)],[rng.uniform(.06,.11)]*3,6,4)))
    yield from merged(O);p=np.linspace(0,TAU,41)[None];k=np.linspace(0,1,6)[:,None];q=onhead(np.stack([(2.9*(1-k))*cos(p)+.0,-9.3+0*k+0*p,.7+(1.9*(1-k))*sin(p)],-1),(.75+.35*sin(pi*k*.5))[...,None]*np.ones(p.shape+(1,)));m=normals(q,True);m=m*np.sign((m*[0,-1,0]).sum());yield 'velvet',piece(q,m,.5,.52+.16*pleat(12*p)*(1-k))
parts=dict(skin=bare_skin,under=under,skirt=skirt,overskirt=overskirt,bodice=bodice,rosettes=rosettes,glove=glove,necklace=necklace,earrings=earrings,headpiece=headpiece)
parts=shared(parts,dict(black=('cloths',0),taffeta=('cloths',1),nude=('cloths',2),cord=('cloths',3),jet=('trims',0),silver=('trims',1),wire=('trims',2)))

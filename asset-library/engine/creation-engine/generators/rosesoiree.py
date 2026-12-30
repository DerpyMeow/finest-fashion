"""Rose Soiree (Freya): a close dress of dusty pink silk under rows of cut feathers, with crystal scrolls, ruched panels at the hips and a pleated chiffon train."""
from .season import *
G=Gown([[9.0,3.25,2.26,2.26],[9.7,3.62,2.50,2.66],[10.8,4.30,2.82,3.28],[12.2,4.62,2.98,3.50],[14.5,4.55,3.00,3.35],[17.0,4.50,3.05,3.35],[18.6,4.85,3.40,3.85],[20.2,5.90,4.20,5.10],[22.0,7.30,5.20,6.70],[23.8,8.50,6.10,8.10]],tail=(1.3,6.4),wide=(.55,.2,.4))
neck=neckline_(3.1,-.9,-.35,.55,.62,.20)
at=lambda grand:(lambda t,y,o:G.surface(t,y,o,grand))
KNEE=17.7
_L={}
def layers(g):
    if g not in _L:
        L=_L[g]=Layers(G,g);p,_=G.fall(-181,181,KNEE-.5,23.6,30,.42,.12,241,13,3,g,(.004,.004),.05,.75,.04,rise=.35);L.add('chiffon',p);L.panel('body',-180,180,gap=.10,y0=9.6,y1=KNEE+.1,rows=21,cols=97)
    return _L[g]
def under(grand=0):yield from G.under('rose',grand,.24)
def skirt(grand=0):
    """The close length to the knee, and below it narrow pleats of chiffon."""
    # Where a pleat lies flat on the gown, the lining keeps a little distance. Its long straight pieces came out through the cloth there.
    L=layers(grand);p=L.s['chiffon'];k,c=p.shape[:2]
    for name,m in G.lined(p,'chiffon',base=.60,up=((.1,.35),),grand=grand):
        q=m.vertices[k*c:,:3].reshape(3,c,3);q[1:]=shift(q[1:],-np.minimum(np.array([[.05],[.11]]),np.maximum(0,.16-G.land(p[-1:],grand))));m.vertices[k*c:,:3]=q.reshape(-1,3);yield name,m
    h,m=along_hem(L.s['chiffon'],.10,3,.03);yield cord_(h[0]+m[0]*.02,'rose',.05,4)
    p=L.s['body'];n=away(p,True);yield lit(p,'silk',.55+.10*cos(TAU*2*np.linspace(0,1,97))[None],n=n);yield cord_(p[-1],'rose',.07,5,closed=True)
    # Ruched panels at both hips, each inside a pointed oval of feathers.
    c=Cover(G,grand).add(p)
    for s in(-1,1):
        t=np.linspace(0,1,45)[:,None];x=np.linspace(-1,1,17)[None];w=(20*sin(pi*np.clip(t*.93+.05,0,1))**.7)*(1+0*x);f=pleat(TAU*15*t+1.3*x*x+.8*sin(3*x+9*t));q=G.surface((s*50+w*x)/360,11.1+6.0*t+.35*(1-x*x),.0,grand);q=c.rest(q,.10+.05*f*(1-abs(x)**5),2);yield lit(q,'rose',np.clip(.56+.24*f,.05,.95),n=away(q))
        for j,z in((0,1),(-1,-1)):e=q[2:-2,j]+away(q)[2:-2,j]*.10;yield from strung(e,.055,'crystal',2.2,4);yield cord_(e+(q[2:-2,j]-q[2:-2,j+z])*.35,'silk',.045,4)
    # Two rows of cut silk petals cover the seam at the knee, every one curled a little differently, with a crystal on every other tip.
    c=L.c;g=np.random.default_rng(6);out=[]
    for y,m,z,lift in((17.9,30,1.75,.16),(17.35,30,1.45,.34)):
        for i in range(m):
            d=360*(i+.5*(y<17.6))/m;x,e,dn,o=c.on(d,y,lift,2);l=z*g.uniform(.84,1.14);b=g.uniform(-.16,.16);out.append(('rose' if (i+int(y*10))%3 else 'chiffon',leaf(x,dn*cos(b)+e*sin(b)+o*.22,o,l,'silk',.40)[1]))
            if i%2==0:t=x+(dn*cos(b)+e*sin(b)+o*.22)*l*.86+o*.14;out+=jewel(t,o,.085,'silver','crystal')
    yield from merged(out);u=np.linspace(-180,180,181);q=np.stack([c.on(float(a),17.25,.36,2)[0] for a in u]);yield from strung(q,.060,'crystal',2.3,4)
    # Tiny crystals are strewn over the pleats and thin out towards the hem.
    P=L.s['chiffon'];n=away(P);out=[]
    for i in range(110):
        r=int(3+9*g.random()**1.7);j=int(g.integers(2,P.shape[1]-2));z=g.uniform(.035,.065);out.append(('crystal' if i%3 else 'silver',orb(P[min(r,len(P)-1),j]+n[min(r,len(P)-1),j]*.04,[z]*3,5,3)))
    yield from merged(out);yield from picots(h[0],np.broadcast_to([0,1.,0],h[0].shape),'rose',.20,.50,.024)
def oval(y):
    t=np.clip((y-11.1)/6.0,0,1);return 20*sin(pi*np.clip(t*.93+.05,0,1))**.7*(0<t<1)
def fringe(grand=0):
    """Feathers in ragged rows. They leave the two hip panels free and end in a deep fringe at the knee."""
    f=at(grand);R=[]
    for y in np.linspace(17.6,9.75,14):
        w=oval(y+.5);R.append((y,[(-180,180)] if w<4 else [(-50+w,50-w),(50+w,310-w)]))
    yield from fringes(f,[(y,[(a,b) for a,b in g if b-a>6]) for y,g in R],'plume',1.25,3.0,.17,.12,5,5.5)
    P=[]
    for i,y in enumerate((10.4,12.3,14.2,16.1,17.9)):
        for s in(-1,1):P+=[(s*4,y,-.6 if s>0 else pi+.6,1.8,s*3.4),(s*13,y+.7,1.9 if s>0 else pi-1.9,1.3,-s*3.),(s*(74 if i%2 else 84),y+.2,.3 if s>0 else pi-.3,1.7,s*3.2)]
    for d in(0,):P+=[(6*s,y,1.2 if s>0 else pi-1.2,1.5,-s*3.) for s in(-1,1) for y in(11.2,13.1,15.0,16.8)]
    for d in(110,145,180,215,250):P+=[(d,17.9,-.5,1.7,3.),(d+14,18.3,pi+.5,1.5,-3.)]
    yield from swirls(f,P,'silver','crystal',.062,off=.46)
def bodice():
    """Folded silk with ragged fringe at the sides and scrolls of crystals."""
    yield from ruching(neck,'rose',lambda t,k:TAU*(7*k+9*abs(t)+.5*sin(9*t)),point=.55,depth=.035,rows=41,cols=121,base=.58,top=.0);f=lambda t,y,o:onbod(t,y,o)
    R=[]
    for y in np.linspace(9.0,4.0,9):w=17+9*bell(y-6.4,1.6)*-1+7*ease((y-7.5)/1.5);R.append((y,[(-80,-w-8),(w+8,80),(88,272)]))
    yield from fringes(f,R,'plume',.95,2.8,.10,.17,7,6.);P=[]
    for s in(-1,1):P+=[(s*5,3.65,-.2 if s>0 else pi+.2,1.7,s*2.6),(s*30,3.9,.4 if s>0 else pi-.4,1.6,-s*3.1),(s*8,5.1,.3 if s>0 else pi-.3,1.9,s*2.8),(s*24,6.2,2.7 if s>0 else .44,1.5,-s*2.8),(s*6,7.0,-.3 if s>0 else pi+.3,1.7,s*3.),(s*18,8.2,.5 if s>0 else pi-.5,1.6,-s*3.),(s*4,8.9,1.1 if s>0 else pi-1.1,1.4,s*3.)]
    yield from swirls(f,P,'silver','crystal',.058,off=.30);yield from edging(neck,'silk',.07);u=np.linspace(-.5,.5,161);yield from strung(onbod(u,neck(u)+.10,.27),.050,'crystal',2.3,4);yield from picots(onbody(u,neck(u)-.05,.19),np.broadcast_to([0,-1.,0],(161,3)),'silk',.17,.30,.020)
    # A spray of cut petals opens at her left breast and one low on her right side.
    for d,y,z in((24,4.35,1.),(-34,8.7,.8)):
        c,e,dn,o=onb(d,y,.36);O=[]
        for k,(m,r,w) in enumerate(((7,1.15,.36),(5,.82,.40),(4,.52,.44))):
            for i in range(m):a=TAU*(i+.5*(k%2))/m+.3*k;v=e*cos(a)+dn*sin(a);O.append(leaf(c+v*.06+o*.07*k,v+o*(.18+.35*k),o,r*z,'silk' if k!=1 else 'chiffon',w))
        O+=jewel(c+o*.30*z,o,.17*z,'silver','crystal',(1,1),'crystal');yield from merged(O)
    yield from buttoned(neck,'crystal',n=10)
def straps():
    """A jewelled strap on her left, and on her right a tuft of feathers that covers the shoulder."""
    for s in(-1,1):yield from strap(neck,s,.115,'silk',wide=.34,off=.16)
    a=np.array([.115,.114,.135,.18,.25,.32]);y=np.array([2.4,1.7,.95,.62,.52,.66]);q=path(np.c_[a,y],15);yield from merged([z for t,h in q for z in jewel(onbody(np.array(t),np.array(h),np.array(.24)),throat(t,h,.2)[1],.115,'silver','crystal')])
def tuft(side=1):
    """Only the right shoulder has its feathers."""
    if side<0:
        out=[];g=np.random.default_rng(3)
        for i,(y,l,o) in enumerate(((2.55,1.5,.20),(1.9,1.5,.34),(1.35,1.3,.42),(1.0,1.15,.42))):
            a=np.linspace(-pi*.62,pi*.62,25)+pi/2;z=l*g.uniform(.8,1.2,25)*(.65+.35*sin(a));k=np.array([0,.5,1.])[:,None];p=armat(side,a[None],y+z[None]*k,o+.28*k**.8*g.uniform(.7,1.3,25)[None]);out+=list(trim_(p,'plume',3.0,outwards(p,False,(5.95*side,0))))
        yield from merged(out)
    else:yield from ()
def necklace():
    """A close collar of crystals with a drop."""
    t=np.linspace(-.5,.5,57)[:-1];y=.42+.62*bell(TAU*t,.9);out=[]
    for i,(a,h) in enumerate(zip(t,y)):
        c,o=throat(a,h,.16);r=.12+.07*bell(a,.12);out+=list(jewel(c,o,r,'silver','crystal'))
        if abs(a)<.16:c,o=throat(a,h+.30,.16);out+=list(jewel(c,o,r*.8,'silver','crystal'))
    yield from merged(out);c,o=throat(0,1.52,.18);yield from merged(jewel(c,o,.13,'silver','crystal')+pear(c+[0,.12,0],[0,1.,-.15],.66,.18,'crystal','silver'))
def earrings():
    for s in(-1,1):yield from chandelier(s,((.45,.0,1),(.95,.22,3)),'silver','crystal')
parts=dict(skin=bare_skin,under=under,skirt=skirt,fringe=fringe,bodice=bodice,straps=straps,tuft=tuft,necklace=necklace,earrings=earrings)
parts=shared(parts,dict(silk=('cloths',0),rose=('cloths',1),chiffon=('cloths',2),silver=('trims',0),crystal=('trims',1)))

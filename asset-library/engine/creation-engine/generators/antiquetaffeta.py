"""Antique Taffeta (Elena): a rose-coloured lace yoke over a striped corset, crumpled sleeves of brown-black taffeta and a sheer dark skirt over warm bronze."""
from .season import *
G=Gown([[9.0,3.25,2.26,2.26],[9.7,3.45,2.42,2.50],[10.6,4.05,2.85,3.15],[12.0,4.85,3.45,3.95],[14.0,5.90,4.25,4.95],[17.0,7.25,5.35,6.35],[20.5,8.65,6.60,7.95],[23.8,9.95,7.75,9.60]],tail=(.9,4.6),wide=(.7,.5,.5))
neck=neckline_(2.6,.2,-.5,.1)
_L={}
def layers(g):
    if g not in _L:
        L=_L[g]=Layers(G,g);L.base(count=17,depth=.29,lift=.24,cols=189,rows=17);L.robe('veil',-181,181,count=13,depth=.50,lift=.50,seed=11,cols=197,rows=19,gap=.16,ends=(.004,.004),uneven=.7,belly=.22)
    return _L[g]
def under(grand=0):yield from G.under('bronze',grand,.36)
def skirt(grand=0):yield from G.lined(layers(grand).s['base'],'bronze',base=.55,gap=.24,up=((.10,.70),),grand=grand)
def overskirt(grand=0):
    """Sheer black silk in soft folds. Tangled black embroidery grows down it from the waist and gathers again at the hem."""
    p=layers(grand).s['veil'];n=away(p);yield lit(p,'gauze',.5,n=n);yield lit(p-n*.02,'gauze',.42,n=-n)
    c=Cover(G,grand).add(p);yield from stems(c,15,'ink',10.6,20.8,.042,3);yield from patterned(p[13:],'thread',5.5,off=.045)
    h,m=along_hem(p,.22,3,.03);yield lit(h,'ink',.45,n=m)
    q,m=along_hem(p,2.0,5,.06,.02,.45);yield from rinceau(Patch(q[:,2:-2],m[:,2:-2]),'ink','ink',('flower','gilt'),4.4,.050,seed=6,petal='ink',core='gilt');yield from picots(h[0],np.broadcast_to([0,1.,0],h[0].shape)+m[-1][[0]*len(h[0])]*0,'ink',.24,.55,.026)
    # Loose tufts of cut threads.
    r=np.random.default_rng(6);out=[]
    for i in range(26):
        d=r.uniform(-175,175);y=r.uniform(11.5,22.3);q,e,dn,o=c.on(d,y,.10,3)
        for j in range(3):b=r.uniform(-.9,.9);out+=list(curl(q,(e*(1 if j%2 else -1),dn,o),(0,0),pi/2+b,r.uniform(1.2,2.4),r.uniform(1.4,3.2),.028,'ink',12,3,.10))
    yield from merged(out)
def bodice():
    """Taupe and gold stripes, eight bones and a long point under black scrollwork."""
    yield from girdled(corset(neck,'stripe',1.75,shaded=panels(.55)),'stripe',14);yield from boning(neck,'taupe',seams_=((.050,.020),(.108,.056),(.172,.122),(.300,.340),(.385,.440)),r=.034);yield from buttoned(neck,'taupe')
    out=[]
    for s in(-1,1):
        for t,y,a,l,k,r in((.018,10.7,-1.9,1.7,2.6,.075),(.030,9.6,-2.4,1.9,3.0,.085),(.055,8.75,-.5,2.0,2.9,.08),(.095,9.05,-2.2,1.7,3.1,.07),(.125,8.55,-.9,1.6,2.8,.07),(.165,9.15,-2.0,1.4,3.0,.065),(.040,8.0,-1.2,1.3,2.6,.06),(.105,7.75,-1.5,1.1,2.7,.055)):
            c=onbod(s*t,y,.20);o=unit(onbod(s*t,y,.7)-c);e=unit(np.cross(np.array([0,1.,0]),o))*(1 if s>0 else -1);d=np.array([0,1.,0]);e=unit(onbod(s*(t+.01),y,.2)-c);out+=list(curl(c,(e,d,o),(0,0),a,l,k,r,'ink',18,5,.05))
            for b in(.3,1.5):out.append(leaf(c+e*.25*cos(a+b)+d*.25*sin(a+b),e*cos(a+b)+d*sin(a+b),o,.55,'ink',.34))
    yield from merged(out);h=np.linspace(-.24,.24,61);yield from cable(onbod(h,9.45+1.75*bell(TAU*h,.32),.19),'ink',.075,.8,3,mats=('ink','gilt'))
    yield from flossing(onb,[(s*d,8.75,-1) for s in(-1,1) for d in(62,108,140)],'ink',.36)
    y=np.linspace(3.5,8.3,9);yield from merged([z for v in y for z in((('gilt',orb(onbod(0.,v,.20),[.17,.085,.07],8,4)),('gilt',orb(onbod(.013,v,.20),[.06,.06,.06],6,4)),rings(onbod(-.013,v,.18),[0,0,-1.],.075,.024,'gilt')))]);yield from stitches(onbod(.026+0*y,y,.150),[0,0,-1.],'taupe',.16,.12,.03,v=.85);yield from stitches(onbod(-.026+0*y,y,.150),[0,0,-1.],'taupe',.16,.12,.03,v=.85)
YOKE=[(2.30,2.05,.02,.10,.05),(3.55,2.42,.12,.75,.55),(5.10,2.86,.18,1.70,1.35),(6.55,3.22,.55,2.65,2.10),(7.35,3.45,1.45,3.45,2.75)]
def collar():
    """A high collar of rose-ivory lace that opens into a wide scalloped yoke. A gold frill follows the edge."""
    yield from bertha(YOKE,'blush',0,.42,11,rows=17,cols=177,v=.64);p,n=bertha.p,bertha.n;q=p+n*.035;yield from patterned(q,'yoke',4.6)
    o=unit(p[-1]-p[-2]);yield from frilled(p[-1]-o*.06,o,'gilt',.42,54,.10,3,.60);yield cord_(p[-1]+n[-1]*.05,'gilt',.05,5)
    # Raised flowers on the lace, one in every scallop, with a pearl between two of them.
    P=Patch(p[9:],n[9:]);out=[]
    for i in range(22):
        x=(i+.5)*P.long/22;e,w,o=P.axes(x,.1);c=P.at(x,.10 if i%2 else -.35,.06);out+=list(flower(c,o,.62 if i%2 else .46,((6,1.,.96,.50,.06),(5,.62,.80,.46,.0)),'ivory','pearl',.6*i,i,1))
        for a in(.45,2.7):out.append(pad(c,e*cos(a)+w*sin(a),o,.62,'ivory',.30,.12,(.45,.95)))
    for x in even(p[-1],1.05)[0]:e,w,o=P.axes(x,P.v[-1]);out.append(('pearl',orb(P.at(x,P.v[-1]-.16,.09),[.075]*3,6,4)))
    yield from merged(out)
    a=np.linspace(0,1,73)[None];k=np.linspace(0,1,7)[:,None];c=onbody(a+0*k,.30-1.12*k,.12+.16*k**2);m=away(c,True);yield lit(c,'blush',.62,n=m,closed=True);yield from patterned(c+m*.03,'yoke',3.2,closed=True);yield lit(c-m*.05,'blush',.4,n=-m,closed=True);t=np.r_[c[-1]];yield from frilled(t,np.broadcast_to([0,-1.,0],t.shape)+.35*m[-1],'gilt',.30,30,.09,3,.62);yield from cable(c[0]+m[0]*.05,'gilt',.055,.6,3);yield from picots(c[0]+m[0]*.05,np.broadcast_to([0,-1.,0],c[0].shape),'blush',.16,.30,.020,'pearl')
    for h in(-.05,-.4):yield 'pearl',orb(onbody(np.array(0.),np.array(h),np.array(.30)),[.10]*3,7,5,True)
def sleeve(side=1):
    """Taffeta crushed by hand: a great puff at the shoulder that dwindles in creases to the wrist."""
    yield from capped(side,'taffeta',.10,.4);yield from balloon(side,'taffeta',[(.95,.15,.04),(1.7,1.35,.30),(2.7,2.10,.42),(3.7,1.95,.38),(4.7,1.30,.30),(5.5,1.05,.34),(6.4,.85,.26),(7.3,.66,.24),(8.3,.42,.18),(9.3,.26,.14),(10.1,.20,.06)],8,.62,7,.16,inner=.42,droop=.14,n=81);p,n=balloon.p,balloon.n
    yield cord_(p[-1],'taffeta',.09,6,closed=True);yield from picots(p[-1]+[0,.05,0],np.broadcast_to([0,1.,0],p[-1].shape),'ink',.22,.34,.024)
    # A corded scroll over the head of the sleeve and four small gilt buttons at the wrist.
    f=lambda d,y,h:(lambda q,o:(q,unit(np.cross([0,1.,0],o))*(1 if side>0 else -1),np.array([0,1.,0]),o))(armat(side,np.array(np.radians(d)-pi/2),np.array(float(y)),np.array(h+float(np.interp(y,[1.,1.7,2.7,3.7,4.7,5.5],[.4,1.70,2.42,2.22,1.55,1.3])))),unit((armat(side,np.array(np.radians(d)-pi/2),np.array(float(y)),np.array(1.))-[5.95*side,y,0])*[1,0,1]+[0,-.35 if y<2.7 else .2,0]))
    for i,d in enumerate((70,110)):yield from spray(f,d,1.35,pi/2,3.0,(.8 if i else -.8),'ink','ink',None,'gilt',.48,seed=4+i,r=.040,off=.0,scale=3.2)
    yield from merged([z for y in(8.2,8.65,9.1,9.55) for z in(('gilt',orb(armat(side,np.array(pi*.97 if side>0 else pi*.03),np.array(y),np.array(.40)),[.085]*3,7,4)),)])
def earrings():
    for s in(-1,1):c=np.array([s*4.42,-1.75,-1.95]);yield 'gilt',orb(c,[.10,.14,.14],7,5);yield 'ink',grid(teardrop(c+[s*.04,.15,0],np.array([0,1.,0]),1.15,.16),True);yield 'gilt',orb(c+[s*.04,.20,0],[.09,.09,.09],6,4);yield from cable(np.stack([c+[s*.05,.62+.12*sin(a),.155*cos(a)] for a in np.linspace(0,TAU,13)]),'gilt',.035,.3,3);yield 'gilt',orb(c+[s*.04,1.36,0],[.06]*3,6,4)
parts=dict(skin=bare_skin,under=under,skirt=skirt,overskirt=overskirt,bodice=bodice,collar=collar,sleeve=sleeve,earrings=earrings)
parts=shared(parts,dict(bronze=('cloths',0),ink=('cloths',1),blush=('cloths',2),taupe=('cloths',3),gilt=('trims',0),pearl=('trims',1),ivory=('trims',2)))

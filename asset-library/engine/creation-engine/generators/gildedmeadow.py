"""Gilded Meadow (Lucia): a golden gown off the shoulder under sheer tulle, with mauve blossoms on green and gold stalks, and long airy sleeves."""
from .season import *
G=Gown([[9.0,3.25,2.26,2.26],[9.7,3.45,2.40,2.55],[10.8,4.15,2.85,3.20],[12.5,4.95,3.45,4.05],[15.0,6.00,4.30,5.15],[18.0,7.25,5.30,6.45],[21.0,8.60,6.40,7.90],[23.8,9.90,7.45,9.40]],tail=(1.,4.4),wide=(.6,.4,.45))
neck=neckline_(2.85,.35,-.30,.10)
_L={}
def layers(g):
    if g not in _L:
        L=_L[g]=Layers(G,g);L.base(count=38,depth=.34,lift=.18,cols=305,rows=13,seed=6);L.robe('tulle',-181,181,count=19,depth=.42,lift=.35,seed=11,cols=229,rows=15,gap=.14,ends=(.004,.004),uneven=.7,belly=.15)
    return _L[g]
def under(grand=0):yield from G.under('gold',grand,.30)
def skirt(grand=0):yield from G.lined(layers(grand).s['base'],'silk',base=.60,up=((.08,.4),),grand=grand)
def meadow(grand=0):
    """Tulle over the pleats. Stalks climb up from the hem, and five-petalled blossoms open on them."""
    p=layers(grand).s['tulle'];n=away(p);yield lit(p,'tulle',.5,n=n);yield lit(p-n*.04,'tulle',.4,n=-n);h,m=along_hem(p,.12,3,.03);yield lit(h,'gold',.6,n=m);yield from picots(p[-1],unit(p[-1]-p[-3]),'gold',.24,.42,.026)
    c=Cover(G,grand).add(p);yield from stems(c,16,'stalk',10.2,21.2,.028,5);yield from blossoms(lambda d,y,o:c.on(d,y,o,2),[(d,y) for d,y in _spots(3,104,10.6,20.9)],.56)
def border(grand=0):
    """A border of the same flowers in raised silk winds round the hem."""
    p=layers(grand).s['tulle'];q,m=along_hem(p,2.1,5,.07,.02,.35);yield from rinceau(Patch(q[:,1:-1],m[:,1:-1]),'gold','leaf',('flower','pearl','garnet'),4.4,.045,seed=7,petal='mauve',core='pearl')
def _spots(seed,n,y0,y1):
    g=np.random.default_rng(seed);out=[]
    while len(out)<n:
        y=y0+(y1-y0)*g.uniform(0,1)**.75;d=g.uniform(-180,180);w=3.5+.55*(y-9)
        if all(abs(y-b)>1.05 or abs((d-a+180)%360-180)*pi/180*w>1.35 for a,b in out[-60:]) or g.uniform()<.01:out.append((d,y))
    return out
def blossoms(on,spots,size,seed=0,leaves=True):
    g=np.random.default_rng(seed);out=[]
    for i,(d,y) in enumerate(spots):
        c,e,dn,o=on(d,y,.09);z=size*g.uniform(.8,1.15);b=g.uniform(0,TAU);out+=list(flower(c,o,z,((5,1.,.95,.42,.10),(5,.52,.70,.42,.0)) if i%3 else ((6,1.,.95,.38,.10),),('mauve','mauve','plum')[i%3],'pearl',b,i,1 if i%2 else 3,3,3))
        # Tiny glass beads lie beside every blossom like dew.
        if leaves and i%2:out+=[('pearl' if k else 'garnet',orb(on(d+4.2*cos(b+1.7+k*2.3)*z/.5,y+z*1.15*sin(b+1.7+k*2.3),.10)[0],[.045]*3,5,3)) for k in range(2)]
        if leaves:
            for a in(b+.6,b+2.9):v=e*cos(a)+dn*sin(a);out.append(leaf(c+v*z*.6-o*.03,v,o,z*1.15,'leaf',.30))
    yield from merged(out)
def onb(d,y,o):
    f=lambda t,h:onbod(t,h,.13+o);c=f(d/360,y);e=unit(f(d/360+.006,y)-c);n=unit(f(d/360,y)-onbod(d/360,y,.05));return c,e,np.cross(n,e)*(1 if np.cross(n,e)[1]>0 else -1),n
def bodice():
    """A boned bodice of gold silk. Thin tulle lies over it, and the blossoms grow up to the edge."""
    yield from stays(neck,'silk',1.05,'gold','gold');z=np.linspace(-.5,.5,121);yield cord_(onbod(z,9.5+1.05*bell(TAU*z,.32),.21),'gold',.055,5);t=np.linspace(-.5,.5,109)[None];k=np.linspace(0,1,17)[:,None];y=neck(t)+(9.45+.95*bell(TAU*t,.32)-neck(t))*k;p=onbod(t,y,.185);yield lit(p,'tulle',.5,n=away(p));q=[]
    for s in(-1,1):
        for a,y0,b,y1 in((.012,10.,.075,3.3),(.055,9.5,.150,3.6),(.13,9.3,.215,4.4),(.29,9.2,.36,3.9)):h=np.linspace(0,1,29);q.append(('stalk',tube(onbod(s*(a+(b-a)*h+.010*sin(9*h+a*40)),y0+(y1-y0)*h,.20),.028,4)))
    yield from merged(q);yield from blossoms(onb,[(s*d,y) for s in(-1,1) for d,y in((7,9.4),(13,7.9),(6,6.6),(19,6.2),(27,4.6),(11,4.6),(24,8.7),(38,7.4),(47,5.6),(43,3.9),(60,8.6),(70,6.6),(100,8.2),(115,5.8),(130,4.2),(140,7.4),(160,6.),(158,8.8))]+[(0,3.7),(180,4.4)],.42,4);w=np.linspace(-.5,.5,121);e=onbody(w,neck(w)+.03,.20);yield cord_(e,'gold',.075,6);yield from laced(neck,'gold',placket='gold');yield from frilled(e+[0,.05,0],unit(e*[1,0,1])*.55+[0,-1.,0],'tulle',.50,30,.10,3,.6);r=frilled.p[-1];yield cord_(r,'gold',.022,3);yield from flossing(lambda d,y,o:onb(d,y,o-.13),[(s*d,9.1,-1) for s in(-1,1) for d in(33,66,96,126)],'gold',.34)
    for h in(.36,):yield from pearlstring(onbod(np.linspace(-.5,.5,161),neck(np.linspace(-.5,.5,161))+h,.24),.05,'pearl',3.2)
def sleeve(side=1):
    """Tulle gathered on a twisted band below the shoulder. It is caught again above the elbow by gold cords with blossoms."""
    yield from balloon(side,'tulle',[(2.35,.14,.03),(3.0,.62,.13),(4.0,.80,.15),(5.0,.62,.12),(5.7,.32,.05)],12,.7,3,.03,inner=.55,droop=.10);p,n=balloon.p,balloon.n;yield lit(p-n*.03,'tulle',.4,n=-n);a=np.linspace(0,TAU,61);
    for h,o in((2.35,.24),(5.7,.42)):
        for z in(0,pi):q=armat(side,a,h+.09*sin(9*a+z),o+.05*cos(9*a+z));yield 'gold',uv(tube(q,.055,5,closed=True),None,(.45,.92))
    for j,b in enumerate((.3,1.2,2.1)):q=armat(side,a[:46]+b-.6,3.0+2.2*np.linspace(0,1,46)+.35*sin(3*np.linspace(0,TAU,46)),.92);yield 'stalk',tube(q,.026,4)
    q=armat(side,a,2.32+0*a,.30);yield from frilled(q,unit((q-[5.95*side,0,0])*[1,0,1])*.6+[0,-1.,0],'tulle',.42,14,.10,3,.6);yield cord_(frilled.p[-1],'gold',.020,3);yield from picots(armat(side,a,5.78+0*a,.42),np.broadcast_to([0,1.,0],(61,3)),'gold',.20,.32,.022,'pearl');out=[]
    for i,(b,h,o) in enumerate(((.2,2.35,.32),(1.0,2.3,.32),(1.9,2.4,.32),(2.8,2.35,.32),(.5,5.7,.5),(1.5,5.7,.5),(2.5,5.7,.5),(.8,3.7,.98),(1.7,4.4,.98),(2.4,3.5,.96),(.2,4.6,.9))):c=armat(side,np.array(b),np.array(h),np.array(o));v=unit((c-[5.95*side,0,0])*[1,0,1]);out+=list(flower(c,v,.42,((5,1.,.95,.40,.10),),'mauve' if i%3 else 'plum','pearl',i,i,1,3,3))
    yield from merged(out)
def hanging(side=1):
    """The open length of the sleeve floats down beside the skirt."""
    yield from mantle(side,'tulle','tulle',[(4.6,7.1,.5),(8.,7.75,1.4),(12.,8.9,2.2),(16.5,10.3,2.6),(20.2,11.4,2.7)],2.2,width=(.75,1.8,2.45,2.5,2.0),count=3.2,depth=.26,seed=5,edge='gold');p,n=mantle.p,mantle.n;r=np.concatenate([p[2:,1],p[-2,2:-2],p[:1:-1,-2]]);m=np.concatenate([n[2:,1],n[-2,2:-2],n[:1:-1,-2]]);yield from strung(r+m*.04,.045,'pearl',4.5,4);P=Patch(p[4:-1].transpose(1,0,2),n[4:-1].transpose(1,0,2));out=[]
    for i,(s,v,a,l,t) in enumerate(((.12,.5,.2,3.6,1.2),(.42,-.6,-.1,3.8,-1.1),(.70,.5,.15,3.2,1.3))):
        m,(x,y)=P.scroll(P.long*s,v,a,l,t,.032,'stalk',15,3,.05);out.append(m);e,w,f=P.axes(x,y);out+=list(flower(P.at(x,y,.07),f,.42,((5,1.,.95,.42,.10),(5,.52,.70,.42,.0)),'plum' if i==1 else 'mauve','pearl',i,i,1,3,3))
        for k in(.25,.5,.75):
            c=m[1].vertices[:,:3].reshape(15,-1,3).mean(1)[int(14*k)]
            for g in(-1,1):out.append(leaf(c,e*.7+w*g,f,.46,'leaf',.30))
    yield from merged(out)
def headband():
    """A narrow band across the brow, set with blossoms of garnet and pearl, and a gold net over the coil behind."""
    a=np.linspace(-pi,pi,97);y=-6.55+.15*cos(a)-.9*(1-cos(a))*.5;q=onhead(np.stack([6*sin(a),y,-6*cos(a)],-1),.74);k=np.linspace(-.27,.27,5)[:,None];p=np.stack([onhead(np.stack([6*sin(a),y+z,-6*cos(a)],-1),.74+.04*(1-(z/.27)**2)) for z in k[:,0]]);yield lit(p,'gold',.62+.15*cos(k*4),n=away(p,True),closed=True)
    for r in(0,-1):yield cord_(p[r],'gold',.045,5,closed=True)
    out=[]
    for i,b in enumerate(np.linspace(-1.75,1.75,13)):
        c=np.array([np.interp(b,a,q[:,j]) for j in range(3)]);o=unit(c*[1,0,1]);out+=list(jewel(c+o*.05,o,.17,'gold','garnet')) if i%2==0 else list(flower(c+o*.04,o,.30,((5,1.,.95,.40,.10),),'pearl','garnet',i,i,1,3,3))
        # Gold leaves lie on both sides of every stone, and a fine cord runs in arches below.
        e=unit(np.cross([0,1.,0],o))
        for s in(-1,1):out.append(leaf(c+o*.03+e*s*.16,e*s+[0,-.35*(-1)**i,0],o,.46,'gold',.32))
        if i<12:
            w=np.linspace(b,b+3.5/12,9);r=np.stack([np.interp(w,a,q[:,j]) for j in range(3)],-1);out.append(('gold',tube(r+unit(r*[1,0,1])*.05+np.array([0,1.,0])*(.27+.30*sin(pi*np.linspace(0,1,9)))[:,None],.026,3)))
        if i in(5,6,7):out+=pear(c+o*.06+[0,.30,0],[0,1.,0],.66 if i==6 else .46,.12 if i==6 else .09,'garnet' if i==6 else 'pearl','gold')
    yield from merged(out)
def earrings():
    for s in(-1,1):yield from chandelier(s,((.45,.0,1),(.95,.0,1)),'gold','garnet')
parts=dict(skin=bare_skin,under=under,skirt=skirt,meadow=meadow,border=border,bodice=bodice,sleeve=sleeve,hanging=hanging,headband=headband,earrings=earrings)
parts=shared(parts,dict(silk=('cloths',0),gold=('cloths',1),stalk=('cloths',2),leaf=('cloths',3),mauve=('petals',0),plum=('petals',1),pearl=('trims',0),garnet=('trims',1),metal=('trims',2)))

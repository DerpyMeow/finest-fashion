"""Teal Medallion (Leila): a column of teal satin under a crossed cape lined in gold, with a beaded collar, an interlaced plastron and round openwork at the corners of the train."""
from .season import *
G=Gown([[9.0,3.25,2.26,2.26],[9.7,3.50,2.42,2.52],[10.8,4.10,2.86,3.05],[12.4,4.55,3.42,3.45],[15.0,4.90,4.10,3.75],[18.0,5.45,4.45,4.40],[21.0,6.20,4.80,5.30],[23.8,7.05,5.05,6.30]],tail=(.6,2.2),wide=(.6,.4,.5))
H=Gown([[9.0,3.25,2.26,2.26],[9.7,3.55,2.42,2.60],[10.8,4.45,2.90,3.35],[12.4,5.35,3.40,4.35],[15.0,6.45,4.10,5.50],[18.0,7.70,5.05,6.90],[21.0,9.10,6.10,8.50],[23.8,10.60,7.20,10.30]],tail=(1.,7.2),wide=(.5,.3,.4))
neck=neckline_(1.25,-.35,-.45,.0,.3)
_L={}
def layers(g):
    if g not in _L:
        L=_L[g]=Layers(G,g);L.base(count=9,depth=.16,lift=.12,cols=145,rows=17,seed=4);M=Layers(H,g);M.robe('train',lambda t:44-4*t,lambda t:316+4*t,count=11,depth=.60,lift=.55,seed=6,cols=165,rows=23,gap=.10,hem=[(40,22.4),(62,23.5),(180,23.5),(298,23.5),(320,22.4)],ends=(.03,.03));L.s['train']=M.s['train']
    return _L[g]
def under(grand=0):yield from G.under('teal',grand,.30)
HEM=[(.0,1.9,-1.35,2.6,2.6),(.0,1.9,-.55,2.2,-3.0),(.55,.9,-1.15,2.0,3.2),(.9,1.7,-.25,2.5,3.1),(.35,.1,-1.35,1.7,2.8),(.3,-.9,-1.2,1.4,3.0),(1.9,1.8,-.7,1.7,-3.3),(2.6,1.9,-.35,1.7,3.3),(1.5,.7,-.2,1.3,-3.2),(3.5,2.0,-.9,1.2,-3.),(.15,-1.9,-1.45,1.0,2.6)]
SIDE=[(.2,1.8,-1.2,1.8,2.8),(.2,1.8,.7,1.4,-3.),(.1,.4,-1.25,1.7,-2.9),(.1,.4,-.6,1.4,3.1),(.1,-1.2,-1.35,1.5,2.7),(.3,-1.2,-.4,1.1,3.2)]
def skirt(grand=0):
    """A close column. Gold scrollwork rises from its hem in front and lies over both hips."""
    p=layers(grand).s['base'];yield from G.lined(p,'teal',base=.55,up=((.08,.4),),grand=grand);c=Cover(G,grand).add(p);on=lambda d,y,o:c.on(d,y,o,2)
    yield from motif(on,0,20.2,HEM,'gold',.075,'bead',1.45);yield from motif(on,0,20.2,[(x*.82,y*.88+.15,a,l*.8,t) for x,y,a,l,t in HEM],'silver',.05,None,1.45)
    for s in(-1,1):yield from motif(on,s*33,13.8,SIDE,'gold',.065,'bead',1.35);yield from motif(on,s*30,17.3,SIDE,'gold',.055,'bead',1.0)
    out=[];q=[]
    # A cut jewel hangs from the point of the plastron over the belly.
    for x,y,z in((0,11.35,.42),(.55,11.0,.26),(-.55,11.0,.26),(.95,10.65,.20),(-.95,10.65,.20),(0,12.15,.34),(.42,11.85,.2),(-.42,11.85,.2),(0,12.8,.24),(0,13.3,.17)):
        d,e,dn,o=on(np.degrees(x/2.9),y,.17);out+=list(jewel(d,o,z,'gold','bead' if abs(x)>.5 else 'emerald',(1,1.2)))
    d,e,dn,o=on(0,13.6,.22);out.append(('gold',grid(teardrop(d,dn,.75,.13),True)));yield from merged(out);h,m=along_hem(p,.50,4,.05);yield lit(h,'gold',.62+.1*cos(np.linspace(0,60,h.shape[1]))[None],n=m);h,m=along_hem(p,.3,2,.08,rise=.25);yield from gimp(h[0],m[0],'silver',.13,.95,.034,'bead')
def cape(grand=0):
    """The train of the cape in satin with a gold lining. Both corners are cut out in interlaced rings, and a bead fringe follows the edge."""
    p=layers(grand).s['train'];yield from H.lined(p,'teal','goldcloth',base=.56,gap=.12,up=((.07,.3),(.2,.6)),grand=grand);c=Cover(H,grand).add(p);n=away(p);out=[]
    for j in(0,-1):e=p[:,j]+n[:,j]*.04;yield from strung(e,.095,'gold');yield from strung(e+unit(p[:,1 if j==0 else -2]-p[:,j])*.24+n[:,j]*.02,.07,'silver')
    h=p[-1]+n[-1]*.05;yield from strung(h,.095,'gold')
    for s in(-1,1):yield from medallions(c,s,grand)
    # Between the two corners a gold vine with stones follows the hem.
    h,m=along_hem(p,2.0,5,.06,.02,.55);j=slice(38,-38);yield from rinceau(Patch(h[:,j],m[:,j]),'gold','gold',('emerald','bead','emerald','silver'),4.6,.055,seed=3,petal='silver',core='gold',leaves=1)
    # Fringe of small bead strings along the lower edge.
    q=path(p[-1]-[0,.02,0],241);k=np.linspace(0,1,4)[:,None];m=np.stack([np.interp(np.linspace(0,1,241),np.linspace(0,1,p.shape[1]),n[-1][:,a]) for a in range(3)],-1);f=np.stack([q+m*(.10+.10*z)-[0,.95-.95*z,0] for z in k[:,0]]);yield from trim_(f,'beadfringe',2.6,away(f))
RING=[(0,0),(2.05,.15),(1.0,-1.75),(3.1,-1.6),(-.95,-1.75),(.05,-3.45),(2.05,-3.4),(4.05,.3),(1.05,-5.1)]
def medallions(c,s,grand):
    """Rings of bead cord that pass over and under each other on dark ground, with coins between them."""
    out=[];a=np.linspace(0,TAU,29);C=lambda x,y:c.on(s*(54+np.degrees(x/7.8)),21.0+y*.93,.09,1);r=1.12
    for i,(x,y) in enumerate(RING):
        m,e,d,o=C(x,y);R=[C(x+r*cos(b),y+r*sin(b)/.93) for b in a[:-1]];P=np.array([z[0] for z in R]+[R[0][0]]);O=np.array([z[3] for z in R]+[R[0][3]]);w=(.07+.05*sin(3*a+i))[:,None];q=P+O*w;out+=list(cable(np.r_[q[:-1],q[:1]],'gold',.095,.62,3));out.append(('silver',tube(m+(P-m)*.85+O*(w-.02),.045,4,closed=True)))
        g=np.stack([m+(P-m)*f+(O*(1-f)+o*f*.0)*.02 for f in(.92,.62,.32,.02)])+o*.035;out.append(lit(g,'dark',.5,n=np.broadcast_to(o,g.shape)));out+=list(coin(m+o*.05,(e,d,o),.38,'gold' if i%2 else 'silver',.07,i,16))
        for b in(3,10,17,24):out.append(('bead',orb(m+(P[b]-m)*.64+O[b]*.06,[.10]*3,6,4,True)))
    yield from merged(out)
def bodice():
    """Close satin with a plastron of four bead cords plaited down to the waist, and scrolls at both sides."""
    yield from corset(neck,'teal',.95,shaded=panels(.55));out=[];y=np.linspace(1.9,10.3,121);w=(1.55-.95*((y-1.9)/8.4)**.8)
    for j in range(4):
        x=w*sin(TAU*(y-1.9)/3.35+j*TAU/4)*(1 if j<4 else 1);z=.25+.055*cos(2*(TAU*(y-1.9)/3.35)+j*pi)
        for d,mat,r in((0,'gold' if j%2 else 'silver',.085),(.17,'gold',.045),(-.17,'gold',.045)):out.append((mat,tube(np.stack([onbod((x_+d)/21.,y_,z_) for x_,y_,z_ in zip(x,y,z)]),r,5)))
    for i,h in enumerate(np.arange(1.9,10.2,.84)):out+=list(jewel(onbod(0.,h,.27),[0,-.05,-1.],.17 if i%2 else .12,'gold','emerald' if i%2 else 'bead'))
    on=lambda d,h,o:_place(d,h,o)
    for s in(-1,1):
        for h,sc in((3.6,.62),(6.3,.66),(8.9,.60)):out+=list(motif(on,s*33,h,SIDE,'gold',.055,'bead',sc*1.25))
    yield from merged(out)
def _place(d,y,o):
    f=lambda t,h:onbod(np.array(t),np.array(h),np.array(.13+o));t=d/360;c=f(t,y);e=unit(f(t+.005,y)-f(t-.005,y));dn=f(t,y+.1)-f(t,y-.1);dn=unit(dn-e*(e@dn));o_=np.cross(e,dn);return c,e,dn,(o_ if o_@(c*[1,0,1])>0 else -o_)
def collar():
    """A high collar and a yoke covered in rows of beads, stones and small plates."""
    rows=[];t=np.linspace(0,1,97)[:-1]
    yield from highneck('goldcloth',-.70,1.55,.15,.55)
    for i,y in enumerate(np.arange(-.62,1.5,.215)):
        q=np.stack([throat(a,y,.24)[0] if y>.35 else onbody(np.array(a),np.array(y),np.array(.20)) for a in t]);rows.append((('gold','silver','bead')[i%3],pearlrow(q,.088 if i%3 else .105)))
    yield from merged(rows);S=[(2.4,2.1,.10,.35,.35),(4.0,2.5,.12,1.0,.80),(5.7,2.86,.20,1.75,1.35)];yield from bertha(S,'goldcloth',0,0,9,rows=7,cols=121,v=.5);p,n=bertha.p,bertha.n
    out=[]
    for i in range(1,7):
        q=p[i]+n[i]*.07;L=np.linalg.norm(np.diff(q,axis=0),axis=1).sum();out.append((('silver','gold')[i%2],pearlrow(path(q,161)[:-1],.10 if i%2 else .085)))
        if i in(2,4,6):
            for j in places(path(q,161),24,0,1-1/24):
                if i==6 and j[2]<-1.5:continue
                o=unit(j-[0,9,0]);out+=list(jewel(j+o*.05,o,.16,'gold','bead' if i!=4 else 'emerald'))
    yield from merged(out)
def pearlrow(q,r):q=np.asarray(q,float);return list(strung(path(np.concatenate([q,q[:1]]),241),r,'x',2.5,4))[0][1]
from .season import _many,Patch
LOW=[[[.10,2.75,-3.75],[2.2,2.6,-3.55],[4.7,2.2,-3.1],[7.0,1.95,-2.45],[8.1,1.7,0],[7.2,1.8,2.2],[4.9,2.4,2.85],[2.5,2.95,3.05],[0,3.1,3.1]],
 [[2.9,3.95,-3.95],[4.4,3.75,-3.7],[6.0,3.6,-3.35],[8.0,3.5,-2.75],[8.9,3.45,0],[7.7,3.6,2.6],[5.1,3.9,3.3],[2.7,4.4,3.5],[0,4.6,3.6]],
 [[5.0,6.4,-3.75],[6.0,6.3,-3.6],[7.2,6.2,-3.3],[8.7,6.1,-2.6],[9.5,6.1,0],[8.4,6.2,2.95],[5.6,6.5,3.8],[2.9,6.9,4.05],[0,7.1,4.15]],
 [[6.2,9.2,-3.4],[7.0,9.3,-3.3],[8.0,9.4,-3.0],[9.4,9.5,-2.3],[10.1,9.6,.1],[9.2,9.8,3.3],[6.2,10.1,4.5],[3.1,10.4,4.8],[0,10.6,4.9]],
 [[6.9,11.6,-3.0],[7.7,11.9,-2.9],[8.7,12.2,-2.6],[10.1,12.4,-1.9],[10.7,12.5,.3],[9.8,12.7,3.6],[6.7,13.0,5.1],[3.3,13.3,5.5],[0,13.5,5.6]]]
def mantle_():
    """The upper cape crosses under the throat and opens over both arms, so its gold lining shows."""
    H_=[]
    for s in(-1,1):
        p=capeshape(LOW,57,37,1,.12,5,.13)
        if s>0:p=p+np.array([0,0,-.10])*np.exp(-(p[...,:1]/2.4)**2)*(p[...,2:]<0)
        p=p*[s,1,1];n=outof(p);yield lit(p,'teal',np.clip(.56+.10*cos(np.linspace(0,14,57))[None]+0*p[...,0],.05,.95),n=n);q=p[6:]-n[6:]*.09;yield lit(q,'goldcloth',np.clip(.60+.14*cos(np.linspace(0,14,57))[None]+0*q[...,0],.05,.95),n=-n[6:]);e=np.concatenate([p[2:,0]+n[2:,0]*.03,p[-1,1:]+n[-1,1:]*.03]);yield from strung(e,.10,'gold');yield from strung(p[2:,1]+n[2:,1]*.06,.07,'silver')
        yield from strung(path(p[3]+n[3]*.06,121),.075,'gold');H_.append((p,n))
        # Inside, a narrow braid covers the seam between satin and lining, and small stitches hold it.
        r=p[-1,1:]-n[-1,1:]*.12-unit(p[-1,1:]-p[-4,1:])*.30;yield from gimp(r,-n[-1,1:],'gold',.09,.80,.026)
    p=np.concatenate([H_[1][0],H_[0][0][:,-2::-1]],1);n=np.concatenate([H_[1][1],H_[0][1][:,-2::-1]],1)
    # The border: a vine of gold with stones along the whole lower edge, and a fringe of real strands with beads.
    P=Patch(p[-9:-2,3:-3],n[-9:-2,3:-3]);yield from rinceau(P,'gold','gold',('emerald','bead'),4.4,.052,seed=5,core='gold',size=.72,leaves=1);a,at=even(p[-1,2:-2],.40);c=at(p[-1,2:-2]);m=unit(at(n[-1,2:-2]));g=np.random.default_rng(6);out=[]
    for i in range(len(c)):l=.95+.25*(i%2)+g.uniform(-.05,.05);q=c[i]+m[i]*.05;out.append(('gold' if i%2 else 'silver',tube(np.stack([q,q+[0,l,0]+m[i]*.10]),.030,3)));out.append(('bead' if i%2 else 'emerald',orb(q+[0,l+.06,0]+m[i]*.10,[.070]*3,5,3)))
    yield from merged(out)
    # In the middle of the back a great knot of four rings, the sign of the outfit, with a stone in every eye.
    B=Patch(p,n);S=B.long/2;out=[];w=np.linspace(0,TAU,33);V=-.4;r=1.45
    for i,(x,y) in enumerate(((0,-1.55),(1.55,0),(0,1.55),(-1.55,0),(0,0))):
        z=.09+.05*sin(4*w+i*pi/2);q=np.stack([B.at(S+x+r*cos(b),V+y+r*sin(b),h) for b,h in zip(w[:-1],z)]);out+=list(cable(np.r_[q,q[:1]],'gold',.090,.60,3));q=np.stack([B.at(S+x+r*.84*cos(b),V+y+r*.84*sin(b),.07) for b in w]);out.append(('silver',tube(q,.040,3)));k=B.at(S+x,V+y,.10);f=B.axes(S+x,V+y)[2];out+=jewel(k,f,.30 if i==4 else .22,'gold','emerald' if i==4 else 'bead',(1,1.2),'silver')
    for i in range(8):
        b=TAU*i/8;x,y=3.25*cos(b),3.25*sin(b);e,u,f=B.axes(S+x,V+y);v=e*cos(b)+u*sin(b);k=B.at(S+x*.93,V+y*.93,.07);out.append(leaf(k,v,f,.95 if i%2 else 1.2,'gold',.30))
        for s in(-1,1):m_,_=B.scroll(S+x*.90,V+y*.90,b+s*.75,1.5,s*2.9,.045,'gold' if i%2 else 'silver',13,3,.07);out.append(m_)
    for s in(-1,1):m_,_=B.scroll(S+s*3.3,V+.75,(.35 if s>0 else pi-.35),2.3,-s*2.9,.060,'gold',17,4,.07);out.append(m_);m_,_=B.scroll(S+s*3.3,V-.75,(-.35 if s>0 else pi+.35),2.3,s*2.9,.055,'silver',15,3,.07);out.append(m_)
    yield from merged(out)
def sleeve(side=1):
    """Long, close sleeves of the same satin with beaded cuffs."""
    yield from slim(side,'teal',9.6,.13);out=[]
    for i,y in enumerate((8.7,8.92,9.14,9.36,9.58)):q=armat(side,np.linspace(0,TAU,49)[:-1],np.full(48,y),np.full(48,.20));out.append((('gold','silver','bead','silver','gold')[i],pearlrow(q,.09)))
    yield from merged(out)
def earrings():
    for s in(-1,1):yield from chandelier(s,((.45,.0,1),(1.0,.24,3)),'gold','emerald')
parts=dict(skin=bare_skin,under=under,skirt=skirt,cape=cape,bodice=bodice,collar=collar,mantle=mantle_,sleeve=sleeve,earrings=earrings)
parts=shared(parts,dict(teal=('cloths',0),goldcloth=('cloths',1),dark=('cloths',2),pearl=('trims',3),gold=('trims',0),silver=('trims',1),emerald=('trims',2),bead=('trims',3)))

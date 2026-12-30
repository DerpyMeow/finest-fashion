"""Crimson Opera Robe (Maeve): an ivory gown with gold and red embroidery inside a vast robe of crimson velvet with balloon sleeves, dark fur and a tall silver crown."""
from .season import *
G=Gown([[9.0,3.25,2.26,2.26],[9.7,3.55,2.45,2.58],[10.8,4.15,2.88,3.35],[12.4,4.50,3.45,4.75],[15.0,4.65,4.15,6.05],[17.0,4.85,4.35,7.00],[19.0,5.50,4.60,8.17],[21.4,6.90,5.20,9.53],[23.8,8.10,5.90,11.10]],tail=(1.16,8.75),wide=(.6,.4,.5))
H=Gown([[9.0,3.25,2.26,2.26],[9.7,3.70,2.50,2.80],[10.8,5.10,3.20,4.00],[12.4,6.40,4.00,5.30],[15.0,7.70,5.00,6.60],[18.0,8.90,5.80,8.10],[21.0,10.20,7.00,9.80],[23.8,11.60,8.20,11.80]],tail=(1.2,8.6),wide=(.5,.3,.4))
neck=neckline_(3.0,-.35,-.25,.75,.16,.55)
_L={}
def layers(g):
    if g not in _L:
        L=_L[g]=Layers(G,g);L.base(count=9,depth=.20,lift=.10,cols=165,rows=19,seed=4);M=Layers(H,g);M.robe('robe',lambda t:58-14*t,lambda t:302+14*t,count=12,depth=.80,lift=.60,seed=9,cols=165,rows=23,gap=.10,ends=(.02,.02),hem=23.0);L.s['robe']=M.s['robe']
    return _L[g]
def under(grand=0):yield from G.under('ivory',grand,.30)
def skirt(grand=0):
    """Heavy ivory silk, close to the knee. A climbing spray of blossoms runs up the front, and three woven bands follow the hem."""
    p=layers(grand).s['base'];yield from G.lined(p,'ivory',base=.60,up=((.08,.4),),grand=grand);c=Cover(G,grand).add(p);on=lambda d,y,o:c.on(d,y,o,2)
    for w,r,mat,sc in((.75,.05,'orphrey',3.0),(.75,1.35,'orphrey',3.0)):h,m=along_hem(p,w,4,.05,rise=r);yield from tape(h,m,mat,sc,cords='red',r=.04)
    h,m=along_hem(p,.3,2,.07,rise=.93);yield from gimp(h[1],m[1],'gold',.13,1.0,.036,'red');h,m=along_hem(p,.1,2,.05,rise=2.16);yield from picots(h[1],np.broadcast_to([0,-1.,0],h[1].shape),'gold',.26,.44,.026)
    P=[(0,12.6,.62),(-7,13.9,.78),(5,15.0,.70),(-4,16.3,.86),(7,17.4,.80),(-8,18.7,.95),(5,20.0,1.05),(-14,20.9,.85),(17,20.7,.85),(-29,21.0,.80),(32,20.9,.78),(-45,20.8,.75),(48,20.7,.75)]+[(d,20.8,.75) for d in(68,92,116,140,164,196,220,244,268,292)]
    for i,(d,y,z) in enumerate(P):yield from blossom_motif(on,d,y,z,'poppy' if i%2 else 'gild','leafgold' if i%3 else 'red','gold',i,6)
    out=[]
    for d,y,a,l,t in((0,13.2,.4,1.8,2.4),(-6,14.6,2.6,1.9,-2.6),(4,15.8,.6,2.1,2.7),(-4,17.2,2.7,2.2,-2.6),(7,18.4,.5,2.2,2.6),(-8,19.8,2.8,2.2,-2.7),(18,19.6,-.6,1.8,-2.8),(-20,19.8,3.7,1.8,2.8),(30,19.6,-1.,1.6,2.6),(-34,19.7,-2.1,1.6,-2.6),(10,20.2,.2,1.9,-2.5)):
        x,e,dn,o=on(d,y,.09);out+=list(curl(x,(e,dn,o),(0,0),a,l,t,.055,'red',16,4,.03));out+=list(curl(x,(e,dn,o),(0,0),a+.5,l*.75,-t,.045,'gold',14,4,.03))
    yield from merged(out)
def peplum(grand=0):
    """A short stiff frill below the point of the waist, embroidered along its edge."""
    a=np.linspace(-78,78,81)[None];k=np.linspace(0,1,9)[:,None];low=(1.75-1.3*ease((abs(a)-40)/38))+.55*bell(np.radians(a),.5)+.25*cos(np.radians(2*a));f=pleat(np.radians(a)*11+.6*sin(np.radians(3*a)));p=G.surface(a/360,9.45+low*k,.16+.95*k**1.3+.20*f*k,grand);c=Cover(G,grand).add(layers(grand).s['base']);p=c.rest(p,.12,2);n=away(p,True);yield lit(p,'ivory',np.clip(.60+.22*f*k,.05,.95),n=n);yield lit(p-n*.06,'gild',.45,n=-n);h,m=along_hem(p,.42,4,.04);yield from tape(h,m,'orphrey',2.6,cords='red',r=.035);yield from picots(p[-1],unit(p[-1]-p[-3]),'gold',.22,.34,.024)
def robe(grand=0):
    """The robe falls open over the gown into a round train, lined in scarlet satin and bordered with fur."""
    p=layers(grand).s['robe'];yield from truesize(H.lined(p,'velvet','satin',base=.55,gap=.14,up=((.07,.35),(.2,.7)),grand=grand),p,'velvet',9.);yield from furedge(p,np.linspace(.66,1.0,12),seed=3,start=1);yield from furedge(p,np.linspace(.50,.80,12),seed=8,start=1,lift=.62,step=.80)
    # Gold embroidery follows the fur round the whole train, and large sprays rise from it.
    q,m=along_hem(p,2.0,5,.06,.02,1.35);yield from rinceau(Patch(q[:,4:-4],m[:,4:-4]),'gold','leafgold',('flower','ruby','flower','crystal'),5.0,.060,seed=6,petal='poppy',ends=(.6,.6));yield from gimp(q[-1,4:-4]+m[-1,4:-4]*.02,m[-1,4:-4],'gold',.13,1.05,.036);c=Cover(H,grand).add(p);on=lambda d,y,o:c.on(d,y,o,3)
    for i,(d,y,l) in enumerate(((180,18.6,6.4),(146,18.6,5.4),(214,18.6,5.4),(112,18.4,4.6),(248,18.4,4.6))):
        for s in((-1,1) if i==0 else ((-1,) if d<180 else (1,))):yield from spray(on,d+s*1.5,y,-pi/2-s*(-.10 if i else .32),l,s*(.45 if i else .85),'gold','leafgold','poppy','gold',.66,seed=30+i+s,r=.050,n=7)
        if i==0:yield from spray(on,d,y+.2,-pi/2,4.2,0,'gold','leafgold','gild','ruby',.60,seed=41,r=.046,n=5)
def bodice():
    """Ivory silk with a bust and point of worked gold."""
    yield from corset(neck,'ivory',1.35,shaded=panels(.60));t=np.linspace(-.25,.25,81)[None];k=np.linspace(0,1,13)[:,None];y=neck(t)+(1.75+.35*cos(TAU*2*t))*k*(.55+.45*cos(TAU*t))+.0;p=onbod(t,y,.17);n=away(p);yield lit(p,'gild',.55,n=n);yield from trim_(p+n*.03,'scroll',2.6,n);yield cord_(p[-1]+away(p)[-1]*.02,'red',.05,5);yield from edging(neck,'gold',.075)
    on=lambda d,h,o:_place(d,h,o);out=[]
    for i,(d,y,z) in enumerate(((0,6.0,.55),(0,7.5,.65),(0,9.1,.75),(-10,8.4,.5),(10,8.4,.5),(-17,9.0,.45),(17,9.0,.45))):out+=list(blossom_motif(on,d,y,z,'poppy' if i%2 else 'gild','leafgold','gold',30+i,5))
    for s in(-1,1):
        for y,a,l,t in((5.2,-.6,1.5,2.6),(6.8,-.4,1.7,-2.6),(8.2,-.8,1.6,2.7),(9.3,-.3,1.8,-2.7)):x,e,dn,o=on(s*3,y,.08);out+=list(curl(x,(e*s,dn,o),(0,0),a,l,t,.045,'red' if y<8 else 'gold',14,4,.03))
    yield from merged(out);yield from boning(neck,'gold',seams_=((.108,.056),(.172,.122),(.300,.340),(.385,.440)),r=.028);yield from laced(neck,'gold');u=np.linspace(-.5,.5,161);yield from strung(onbod(u,neck(u)+.20,.235),.045,'crystal',2.4,4);yield from picots(p[-1]+n[-1]*.02,np.broadcast_to([0,1.,0],p[-1].shape),'gold',.18,.27,.020);c=onbod(np.array(0.),np.array(4.55),np.array(.24));yield from merged(jewel(c,unit(c*[1,0,1]),.24,'gold','ruby',(1,1.25),'crystal')+pear(c+[0,.34,-.02],[0,1.,0],.60,.13,'crystal','gold'))
    for s in(-1,1):yield from spray(_place,s*52,9.1,-pi/2,3.6,-s*.35,'gold','leafgold','poppy','gold',.40,seed=2+s,r=.030,n=5,off=.05)
def _place(d,y,o):
    f=lambda t,h:onbod(np.array(t),np.array(h),np.array(.13+o));t=d/360;c=f(t,y);e=unit(f(t+.005,y)-f(t-.005,y));dn=f(t,y+.1)-f(t,y-.1);dn=unit(dn-e*(e@dn));o_=np.cross(e,dn);return c,e,dn,(o_ if o_@(c*[1,0,1])>0 else -o_)
def upper():
    top=lambda t:np.interp(abs(((t+.5)%1)-.5),[0,.12,.2,.28,.4,.5],[.42,.42,.50,.46,.40,.36]);low=lambda t:9.6+0*t;e=lambda y:np.interp(y,[.3,2.,4.,6.5,9.8],[.135,.135,.128,.118,.108]);yield from fronts(e,top,low,'velvet',.34,97,29,9.,'satin');p,n=fronts.p,fronts.n;on=lambda d,y,o:(lambda c:c)(_shell(d,y,.36+o))
    # Relief between the shoulder blades, and a braid down the seams of the back.
    for s in(-1,1):yield from spray(on,180+s*4,8.6,-pi/2-s*.18,6.0,s*.75,'gold','leafgold','poppy','gold',.52,seed=5+s,r=.040,n=7,off=.02);a=np.linspace(0,1,41);q=np.array([_shell(180+s*(66-30*z**.8),1.3+8.2*z,.385)[0] for z in a]);yield from gimp(q,unit(q*[1,0,1]),'gold',.085,.62,.026)
    yield from spray(on,180,8.9,-pi/2,3.4,0,'gold','leafgold','gild','ruby',.44,seed=9,r=.036,n=5,off=.02)
def _shell(d,y,o):
    c,e,dn,f=_place(d,y,o-.13);return c,e,dn,f
def collar():
    """The robe rises behind the neck in a soft puffed collar. Dark fur lies over the shoulders and runs down both sides of the opening."""
    a=np.linspace(-1,1,49);k=np.linspace(0,TAU,19)[:,None];q=path(np.array([[4.9,1.5,-2.6],[5.6,.15,-1.1],[5.0,-.95,1.3],[3.0,-1.45,3.0],[0,-1.6,3.7],[-3.0,-1.45,3.0],[-5.0,-.95,1.3],[-5.6,.15,-1.1],[-4.9,1.5,-2.6]]),97);t=unit(np.gradient(q,axis=0));o=unit(q*[1,0,1]+[0,-1.2,0]);o=unit(o-t*(o*t).sum(-1,keepdims=True));u=np.cross(t,o);R=1.25*(.62+.38*sin(pi*np.linspace(0,1,97))**.6)*(1+.10*pleat(np.linspace(0,TAU*13,97)));p=q[None]+R[None,:,None]*(o[None]*cos(k)[...,None]*.85+u[None]*sin(k)[...,None]);n=p-q[None];n=unit(n);yield from truesize([lit(p,'velvet',.5,n=n)],p,'velvet',9.)
    # A stand of velvet closes the back between the collar and the robe.
    b=q[14:83];d=np.stack([b[:,0]*.93,np.full(len(b),1.15),np.minimum(b[:,2]*.80,2.62)],-1);w=np.linspace(0,1,7)[:,None,None];z=b[None]*(1-w)+d[None]*w;yield lit(z,'velvetcloth',.42+0*z[...,0],n=away(z));h=d+unit(d*[1,0,1])*.06;yield from gimp(h,unit(d*[1,0,1]),'gold',.10,.70,.030,'crystal')
    for s in(-1,1):yield from fur(np.array([[2.2,.3,2.2],[3.2,.25,.8],[3.9,.35,-.9],[3.8,1.2,-2.35],[3.35,2.6,-3.0],[3.15,4.4,-3.05],[3.2,6.6,-2.75],[3.3,10.3,-2.35]])*[s,1,1],np.array([.75,.95,1.15,1.2,1.05,.90,.80,.70]),'fur','tuft',6+s,9,out=np.array([[.5,-.4,.8],[.7,-.6,.3],[.7,-.6,-.3],[.35,-.4,-.9],[.25,-.1,-1.],[.3,0,-1.],[.3,0,-1],[.3,0,-1]])*[s,1,1],flat=.80,step=.42,reach=.55,fins=(-.75,-.35,.05,.45,.85))
def sleeve(side=1):
    """A balloon of velvet that swells below the shoulder and is gathered in at the wrist."""
    yield from slim(side,'velvetcloth',9.4,.12,scale=None);yield from balloon(side,'velvet',[(.75,.18,.02),(1.5,1.55,.18),(2.8,2.95,.34),(4.4,3.75,.44),(6.0,3.85,.46),(7.5,3.15,.40),(8.8,1.75,.28),(9.6,.55,.10),(9.9,.22,.03)],9,.75,4,.30,n=97,inner=.42,droop=.30,scale=9.);p,n=balloon.p.copy(),balloon.n.copy()
    # Three branches of gold are raised on the outer face of the sleeve.
    P=Patch(p[4:-7,14:-14],n[4:-7,14:-14]);out=[]
    for i,(s,v,a,l,t) in enumerate(((.30,1.6,-1.4,3.4,1.5),(.50,2.3,-1.6,4.2,-1.3),(.70,1.7,-1.7,3.4,-1.6),(.42,-1.6,-1.2,2.,2.4),(.60,-1.4,-1.9,2.,-2.4))):
        m,(x,y)=P.scroll(P.long*s,v,a,l,t,.050,'gold',19,4,.07);out.append(m)
        e,w,f=P.axes(x,y);out+=list(flower(P.at(x,y,.10),f,.62 if i<3 else .42,((6,1.,.95,.46,.05),(5,.60,.76,.44,.0)),'poppy' if i%2 else 'gild','gold',i,i,4))
        for k in range(1,7):
            z=k/7;b=a+t*z**1.6;r=l*(1.25*z-.40*z*z)*.93;xx=P.long*s+np.trapz(np.cos(a+t*np.linspace(0,z,9)**1.6)*l*(1.25-.8*np.linspace(0,z,9)),np.linspace(0,z,9));yy=v+np.trapz(np.sin(a+t*np.linspace(0,z,9)**1.6)*l*(1.25-.8*np.linspace(0,z,9)),np.linspace(0,z,9));e,w,f=P.axes(xx,yy);c=P.at(xx,yy,.07)
            for g in(-1,1):out.append(pad(c,e*cos(b+g*.85)+w*sin(b+g*.85),f,.55*(1-.3*z),'leafgold'))
    yield from merged(out);q=armat(side,np.linspace(0,TAU,61),np.full(61,9.55),np.full(61,.50));yield from cable(q,'gold',.060,.50,4)
    yield from fur(armat(side,np.linspace(0,TAU,29),np.full(29,9.85),np.full(29,.22)),.34,'fur','tuft',2,8,out=unit((armat(side,np.linspace(0,TAU,29),np.full(29,9.85),np.full(29,.22))-[5.95*side,0,0])*[1,0,1]),step=.40)
def necklace():
    """A collar of crystals with two rows of drops."""
    out=[]
    for r,(y0,w,n) in enumerate(((.55,.85,31),(1.05,.85,25))):
        for i,a in enumerate(np.linspace(-.165,.165,n)):
            y=y0+.55*bell(TAU*a,.6);c,o=throat(a,y,.17);out+=list(jewel(c,o,.115,'silver','crystal'))
            if r and i%3==0:c,o=throat(a,y+.42,.19);out+=list(jewel(c,o,.16,'silver','ruby' if i%2 else 'crystal',(1,1.25)));out.append(('crystal',grid(teardrop(c+[0,.2,0]+o*.04,np.array([0,1.,-.12]),.45,.10),True)))
    yield from merged(out)
def earrings():
    for s in(-1,1):yield from chandelier(s,((.45,.0,1),(1.0,.22,3),(1.6,.0,1)),'silver','crystal')
K=Hat((0,-8.35,.35),(0,-1,.10),1.0)
def crown():
    """A tall crown of silver lattice. Eight arches carry stones, and points with pearls rise from the upper ring."""
    out=[];a=np.linspace(0,TAU,65);R=lambda h:3.05+.30*h/3.4
    for h,r in((0,.13),(.42,.07),(2.55,.07),(2.95,.11)):out.append(('silver',tube(K.at(a,R(h),h+0*a),r,6,closed=True)))
    k=np.linspace(0,1,2)[:,None];p=K.at(a[None],R(.2)+0*k,.02+.4*k);out.append(lit(p,'silver',.62,n=outwards(p,True,(K.c[0],K.c[2])),closed=True))
    N=12
    for i in range(N):
        b=TAU*i/N;w=TAU/N
        for s in(-1,1):
            t=np.linspace(0,1,15);out.append(('silver',tube(K.at(b+s*w*.5*sin(pi*t*.5)*1.,R(1.5*t),.45+2.1*(1-cos(pi*t*.5))),.055,4)));out.append(('silver',tube(K.at(b+s*w*.30*sin(pi*t),R(1.5),.55+1.75*t),.045,4)))
        for h,z,m in((.22,.15,'ruby' if i%2 else 'crystal'),(1.45,.20,'crystal'),(2.75,.12,'crystal')):out+=list(jewel(K.at(b,R(h)+.10,h),K.out(b),z,'silver',m))
        q=K.at(b,R(3.0),2.95);u=K.up+K.out(b)*.12;l=1.15 if i%2 else .75;out.append(('silver',tube(np.stack([q,q+u*l*.6,q+u*l]),np.array([.10,.06,.03]),5)));out.append(('crystal',orb(q+u*(l+.08),[.14]*3,7,5)))
        for s in(-1,1):c=np.linspace(0,1,9);out.append(('silver',tube(K.at(b+s*w*.5*c,R(3.),2.95+.55*sin(pi*c)*1.),.045,4)));out.append(leaf(q-K.out(b)*.02,K.up*.9+np.cross(K.up,K.out(b))*s*.75,K.out(b),.62,'silver',.34))
        # A pearl drop swings in every arch, and a small stone sits where two arches meet.
        out+=pear(K.at(b+w*.5,R(2.4)+.06,2.42),-K.up,.62,.12,'crystal','silver');out+=jewel(K.at(b+w*.5,R(.9)+.05,.95),K.out(b+w*.5),.10,'silver','ruby')
    yield from merged(out)
parts=dict(skin=bare_skin,under=under,skirt=skirt,upper=upper,peplum=peplum,robe=robe,bodice=bodice,collar=collar,sleeve=sleeve,necklace=necklace,earrings=earrings,crown=crown)
parts=shared(parts,dict(ivory=('cloths',0),gild=('cloths',1),satin=('cloths',2),velvetcloth=('cloths',3),red=('threads',0),poppy=('threads',1),leafgold=('threads',2),gold=('trims',0),silver=('trims',1),metal=('trims',0),ruby=('trims',2),crystal=('trims',3)))

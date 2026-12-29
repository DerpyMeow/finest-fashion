"""Glacial Procession (Celeste): powder-blue brocade with jewelled bands, an open robe with a long train, hanging sleeves in silver fur and a fur-edged hood."""
from .season import *
G=Gown([[9.0,3.25,2.26,2.26],[9.7,3.50,2.42,2.52],[10.8,4.25,2.85,3.20],[12.6,5.10,3.45,4.10],[15.5,6.25,4.40,5.30],[19.0,7.55,5.55,6.80],[23.8,9.10,6.90,8.80]],tail=(.9,4.6),wide=(.6,.4,.5))
H=Gown([[9.0,3.25,2.26,2.26],[9.7,3.65,2.48,2.75],[10.8,4.85,3.05,3.90],[12.6,5.95,3.75,5.00],[15.5,7.25,4.80,6.35],[19.0,8.75,6.10,8.20],[23.8,10.75,7.75,10.90]],tail=(1.3,9.2),wide=(.5,.3,.4))
neck=neckline_(2.95,-.25,-.35,.55,.22,.35)
_L={}
def layers(g):
    if g not in _L:
        L=_L[g]=Layers(G,g);L.base(count=19,depth=.40,lift=.22,cols=197,rows=17,seed=9);L.panel('centre',lambda t:-(5.5+4.0*t),lambda t:5.5+4.0*t,cols=15,y0=9.9);M=Layers(H,g);M.robe('robe',lambda t:26+6*t,lambda t:334-6*t,count=13,depth=.72,lift=.50,seed=12,cols=173,rows=23,gap=.12,ends=(.03,.03));L.s['robe']=M.s['robe']
    return _L[g]
def under(grand=0):yield from G.under('silk',grand,.30)
def jewels(q,m,every,big=.30,small=.13):
    """Sapphires in gold along the middle of a band, with small stones between them."""
    L=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()];n=max(1,int(L[-1]/every));out=[]
    for i in range(n):
        for z,r,s in((.5,big,'sapphire'),(.0,small,'crystal'),(.25,small*.8,'gold'),(.75,small*.8,'gold')):
            w=(i+z+.25)/n*L[-1]
            if w>L[-1]:continue
            c=np.array([np.interp(w,L,q[:,k]) for k in range(3)]);o=unit(np.array([np.interp(w,L,m[:,k]) for k in range(3)]))
            if s=='gold':out.append(('gold',orb(c+o*.05,[r]*3,6,4)))
            else:out+=list(jewel(c+o*.03,o,r,'gold',s,(1,1.3 if z==.5 else 1)))
    return out
def skirt(grand=0):
    """Brocade in soft folds. A broad band of silver and gold scrolls runs down the middle and carries sapphires."""
    L=layers(grand);p=L.s['base'];yield from G.lined(p,'silk',base=.58,up=((.08,.4),),grand=grand);q=L.s['centre'];n=away(q);yield lit(q,'silk',.62,n=n);x=q+n*.045;yield from trim_(x.transpose(1,0,2),'scroll',3.4,n.transpose(1,0,2))
    for j in(0,-1):yield from strung(q[:,j]+n[:,j]*.09,.085,'gold');yield from strung(q[:,j*1 if j else 1]+n[:,j]*.09 if 0 else q[:,1 if j==0 else -2]+n[:,1 if j==0 else -2]*.08,.055,'crystal')
    yield from merged(jewels(q[:,7]+n[:,7]*.06,n[:,7],1.75,.34,.15));h,m=along_hem(p,.7,4,.05);yield from trim_(h,'scroll',2.4,m)
def robe(grand=0):
    """The robe of figured silk runs out into a train. Jewelled bands follow both edges, and small snow stars are sewn over the back."""
    p=layers(grand).s['robe'];yield from truesize(H.lined(p,'brocade','silk',base=.56,gap=.14,up=((.07,.35),(.2,.7)),grand=grand),p,'brocade',6.5)
    for e in(0,1):q,m=across(p,lambda t:.75+.55*t,5,.07,e,.02);yield from trim_(q,'scroll',3.0,m);yield from strung(q[0]+m[0]*.04,.095,'gold');yield from strung(q[-1]+m[-1]*.03,.06,'crystal');yield from merged(jewels(q[2,2:]+m[2,2:]*.05,m[2,2:],2.1,.27,.12))
    h,m=along_hem(p,.85,4,.06);yield from trim_(h,'scroll',3.0,m);yield from strung(h[0]+m[0]*.03,.085,'gold');c=Cover(H,grand).add(p);out=[]
    for i,(d,y) in enumerate(((62,18.5),(84,21.0),(98,16.6),(120,19.6),(140,21.6),(152,17.4),(180,20.0),(208,17.4),(220,21.6),(240,19.6),(262,16.6),(276,21.0),(298,18.5),(180,15.2),(170,22.6),(192,22.6))):out+=star(c.on(d,y,.09,2),.62 if i%2 else .48)
    yield from merged(out)
def star(f,r):
    c,e,dn,o=f;out=list(jewel(c+o*.03,o,r*.24,'gold','sapphire'))
    for i in range(6):a=TAU*i/6;v=e*cos(a)+dn*sin(a);w=np.cross(o,v);out.append(('gold',tube(np.stack([c+v*r*.25,c+v*r]),.035,4)));out.append(('crystal',orb(c+v*r,[.07]*3,6,4,True)));out+=[('gold',tube(np.stack([c+v*r*.6,c+v*r*.85+w*s*r*.22]),.025,3)) for s in(-1,1)]
    return out
def bodice():
    """A sweetheart bodice whose upper edge and middle are covered in stones, with a jewelled girdle that ends in a point."""
    yield from corset(neck,'silk',.9,shaded=panels(.58));t=np.linspace(-.5,.5,145)[None];k=np.linspace(0,1,6)[:,None];p=onbod(t,neck(t)+(.95+.45*bell(TAU*t,.5))*k,.165);yield from trim_(p,'scroll',3.0,away(p));yield from strung(onbody(t[0],neck(t[0])+.01,.20),.085,'gold');out=jewels(onbod(np.linspace(-.23,.23,61),neck(np.linspace(-.23,.23,61))+.48,.20),away(onbod(np.linspace(-.23,.23,61)[None],neck(np.linspace(-.23,.23,61))[None]+np.array([[.4],[.55]]),.2))[0],1.55,.22,.11)
    y=np.linspace(3.9,9.0,41);q=onbod(0*y,y,.20);out+=jewels(q,np.broadcast_to([0,-.02,-1.],q.shape),1.25,.20,.10);yield from merged(out)
    # The girdle sits low and runs down to a point.
    a=np.linspace(-.5,.5,145)[None];y0=8.35+.35*bell(TAU*a,.5);y1=9.55+2.3*bell(TAU*a,.30);p=onbod(a,y0+(y1-y0)*np.linspace(0,1,8)[:,None],.24+.02*np.linspace(0,1,8)[:,None]);n=away(p);yield lit(p,'deep',.52,n=n);yield from trim_(p+n*.03,'scroll',2.6,n)
    for i in(0,-1):yield from strung(p[i]+n[i]*.05,.09,'gold')
    m=p[3]+n[3]*.06;out=jewels(m[36:109],n[3][36:109],1.5,.24,.12)
    for y,z in((8.95,.36),(9.95,.30),(10.75,.24)):out+=list(jewel(onbod(0.,y,.32),[0,-.03,-1.],z,'gold','sapphire',(1,1.25)))
    yield from merged(out)
def fronts_(s=1):
    """The upper robe: brocade over both shoulders and the back, open in front."""
def upper():
    top=lambda t:np.interp(abs(((t+.5)%1)-.5),[0,.12,.2,.28,.4,.5],[.42,.42,.50,.46,.40,.36]);low=lambda t:9.6+0*t;e=lambda y:np.interp(y,[.3,2.,4.,6.5,9.8],[.128,.128,.120,.108,.098]);yield from fronts(e,top,low,'brocade',.27,97,29,6.5,'silk')
def collar():
    """Thick silver fur lies round the shoulders and runs down both sides of the robe to the hip."""
    for s in(-1,1):yield from fur(np.array([[0,.55,3.0],[2.3,.45,2.75],[4.1,.35,1.4],[4.55,.45,-.5],[4.15,1.35,-2.2],[3.6,2.9,-3.0],[3.35,4.9,-3.1],[3.3,7.2,-2.85],[3.4,9.6,-2.7]])*[s,1,1],np.array([1.0,1.05,1.10,1.15,1.10,1.0,.95,.88,.75]),'fur','tuft',8+s,9,out=np.array([[0,-.3,1.],[.5,-.4,.8],[.8,-.6,.3],[.75,-.65,-.2],[.4,-.4,-.85],[.3,-.1,-1.],[.3,0,-1.],[.3,0,-1],[.35,0,-1]])*[s,1,1],flat=.82,step=.42,reach=.60)
def cap_(side=1):
    """A gathered head in brocade, caught by a band of stones, and a close sleeve below."""
    yield from slim(side,'silk',9.6,.12);yield from balloon(side,'brocade',[(.85,.16,.02),(1.7,.75,.12),(3.0,.95,.16),(4.3,.70,.12),(5.0,.26,.03)],10,.7,3,.05,inner=.5,scale=6.5);yield from strung(armat(side,np.linspace(0,TAU,61),np.full(61,5.0),np.full(61,.32)),.10,'gold');y=np.linspace(8.9,9.6,4)[:,None];p=armat(side,np.linspace(0,TAU,41)[None],y,.17);yield from trim_(p,'scroll',2.4,outwards(p,True,(5.95*side,0)));yield armring(side,9.6,'gold',.07,.22)
def hanging(side=1):
    """The outer sleeve hangs open to the knee, bordered all round with fur."""
    for m in mantle(side,'brocade','silk',[(3.6,7.1,.4),(7.,8.4,1.3),(12.,9.7,2.1),(17.,11.1,2.5),(20.0,12.0,2.6)],2.0,width=(1.0,1.9,2.4,2.5,2.0),count=2.4,depth=.20,seed=2,scale=6.5):yield m
    p,n=mantle.p,mantle.n;q=np.concatenate([p[1:,0],p[-1,2:-2:3],p[:0:-1,-1]]);o=np.concatenate([n[1:,0],n[-1,2:-2:3],n[:0:-1,-1]]);yield from fur(q,.80,'fur','tuft',4,8,out=o,flat=.85,step=.55,reach=.60)
def necklace():
    """Sapphires in gold round the throat, three rows of drops and one great pear-shaped stone."""
    out=[]
    for a in np.linspace(-.40,.40,33):c,o=throat(a,.45,.17);out+=list(jewel(c,o,.115,'gold','sapphire' if round(a*40)%3==0 else 'crystal'))
    for r,(y0,l,n) in enumerate(((1.0,.45,17),(1.45,.55,11))):
        for i,a in enumerate(np.linspace(-.125+.03*r,.125-.03*r,n)):
            y=y0+l*bell(TAU*a,.5);c,o=throat(a,y,.17);out+=list(jewel(c,o,.10,'gold','crystal'))
            if i%2==0:out+=list(jewel(c+[0,.33,0]+o*.04,o,.14,'gold','sapphire',(1,1.35)))
    c,o=throat(0,2.75,.22);out+=list(jewel(c,o,.27,'gold','sapphire',(1,1.35)));yield from merged(out)
def earrings():
    for s in(-1,1):yield from chandelier(s,((.45,.0,1),(1.0,.0,1),(1.6,.0,1)),'gold','sapphire')
def hood():
    """A deep hood of brocade. Long silver fur frames the face."""
    from .milliner import hood as shape
    t=np.linspace(-.24,1.24,89)[None];k=np.linspace(0,1,21)[:,None];e=np.maximum(0,np.maximum(-t,t-1))/.24;p=shape(np.clip(t,.0,1.),k,.10+.05*sin(5*k+2*cos(7*t))*sin(pi*k));p=np.stack(np.broadcast_arrays(p[...,0]*(1-.10*e),p[...,1]+4.1*e,p[...,2]+(-.5*e+.6*e*k)),-1)
    n=normals(p,False);n=n*np.where((n*(p-[0,-4.4,.8])).sum(-1,keepdims=True)>0,1,-1);yield from cloth(p,'brocade',6.5,n=n);yield lit(p-n*.14,'silk',.44,n=-n)
    q=p[0]+[0,0,-.10];o=unit((q-[0,-4.4,0])*[1,1,0]+[0,0,-1.2]);yield from fur(q,np.interp(np.linspace(0,1,13),[0,.2,.5,.8,1],[.85,1.05,1.20,1.05,.85]),'fur','tuft',11,9,out=o,flat=.85,step=.42,reach=.62)
    for j,s in((0,-1),(-1,1)):s=np.sign(p[5,j,0]);yield from fur(p[1:,j]+[0,-.1,0],.62,'fur','tuft',12+int(s),8,out=[1.*s,.3,0],step=.5)
    yield cord_(p[-1]+n[-1]*.05,'gold',.07,5)
parts=dict(skin=bare_skin,under=under,skirt=skirt,robe=robe,bodice=bodice,upper=upper,collar=collar,cap=cap_,hanging=hanging,necklace=necklace,earrings=earrings,hood=hood)
parts=shared(parts,dict(silk=('cloths',0),deep=('cloths',1),gold=('trims',0),sapphire=('trims',1),crystal=('trims',2)))

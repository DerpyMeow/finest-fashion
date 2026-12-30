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
    yield from merged(jewels(q[:,7]+n[:,7]*.06,n[:,7],1.75,.34,.15));h,m=along_hem(p,.7,4,.05);yield from trim_(h,'scroll',2.4,m);yield from strung(h[-1]+m[-1]*.03,.055,'crystal',2.6,4);yield from picots(p[-1],unit(p[-1]-p[-3]),'gold',.22,.40,.024)
    # Branches of frost in gold thread stand on the plain silk beside the middle band.
    c=Cover(G,grand).add(p);on=lambda d,y,o:c.on(d,y,o,2)
    for s in(-1,1):
        for i,(d,y,l) in enumerate(((15,22.4,6.8),(21,22.4,4.6))):yield from frost(on,s*d,y,l,.42-.05*i,s,i)
def frost(on,d,y,l,size,s=1,seed=0):
    """A branch as ice draws it on a window: straight twigs in pairs, each with smaller ones, and a stone at every tip."""
    c0=on(d,y,.08)[0];R=max(2.2,float(np.hypot(c0[0],c0[2])));f=lambda u,v:on(d+np.degrees(u/R),y-v,.075);out=[];h=np.linspace(0,1,9);b=.10*s;q=np.array([f(l*b*t*t,l*t)[0] for t in h]);out.append(('gold',uv(tube(q,np.linspace(.050,.028,9),4),None,(.42,.95))));n=int(l/.62)
    for i in range(1,n):
        t=i/n;w=size*(1.9-1.2*t)*(1 if i%2 else .72)
        for z in(-1,1):
            a=np.array([f(l*b*t*t+z*w*k*.80,l*t+w*k*.72)[0] for k in(0,.5,1.)]);out.append(('gold',tube(a,.026,3)));o=f(l*b*t*t,l*t)[3]
            if i%2:out.append(('crystal',orb(a[-1]+o*.02,[.062]*3,5,3)))
            for k in(.45,.75):
                p0=f(l*b*t*t+z*w*k*.80,l*t+w*k*.72)[0];p1=f(l*b*t*t+z*w*(k*.80+.02),l*t+w*(k*.72+.34))[0];out.append(('gold',tube(np.stack([p0,p1]),.020,3)))
    x,e,dn,o=f(l*b,l);out+=jewel(x+o*.03,o,.14,'gold','sapphire',(1,1.2),'crystal');return merged(out)
def robe(grand=0):
    """The robe of figured silk runs out into a train. Jewelled bands follow both edges, and small snow stars are sewn over the back."""
    p=layers(grand).s['robe'];yield from truesize(H.lined(p,'brocade','silk',base=.56,gap=.14,up=((.07,.35),(.2,.7)),grand=grand),p,'brocade',6.5)
    for e in(0,1):q,m=across(p,lambda t:.75+.55*t,5,.07,e,.02);yield from trim_(q,'scroll',3.0,m);yield from strung(q[0]+m[0]*.04,.095,'gold',2.15,4);yield from strung(q[-1]+m[-1]*.03,.06,'crystal',2.3,4);yield from merged(jewels(q[2,2:]+m[2,2:]*.05,m[2,2:],2.1,.27,.12))
    h,m=along_hem(p,.85,4,.06);yield from trim_(h,'scroll',3.0,m);yield from strung(h[0]+m[0]*.03,.085,'gold',2.15,4)
def frostwork(grand=0):
    """The gold embroidery of the train."""
    p=layers(grand).s['robe'];c=Cover(H,grand).add(p);on=lambda d,y,o:c.on(d,y,o,3);h,m=along_hem(p,.85,4,.06);yield from strung(h[-1]+m[-1]*.03,.055,'crystal',2.6,4);out=[]
    for i,(d,y) in enumerate(((62,18.5),(76,16.2),(110,17.0),(146,17.8),(146,14.2),(214,14.2),(214,17.8),(250,17.0),(284,16.2),(298,18.5),(110,13.6),(250,13.6))):out+=star(c.on(d,y,.09,2),.72 if i%2 else .56)
    yield from merged(out)
    # Above the band a gold vine set with stones runs round the train, and tall frost branches rise behind.
    q,m=along_hem(p,1.9,5,.06,.02,1.0);yield from rinceau(Patch(q[:,6:-6],m[:,6:-6]),'gold','gold',('sapphire','crystal'),4.8,.050,seed=8,core='gold',leaves=1)
    for d,l in((180,8.0),(164,5.6),(196,5.6),(128,5.0),(232,5.0),(92,4.4),(268,4.4)):yield from frost(on,d,20.4,l,.60,0 if d==180 else (1 if d<180 else -1))
def star(f,r):
    c,e,dn,o=f;out=list(jewel(c+o*.03,o,r*.24,'gold','sapphire'))
    for i in range(6):a=TAU*i/6;v=e*cos(a)+dn*sin(a);w=np.cross(o,v);out.append(('gold',tube(np.stack([c+v*r*.25,c+v*r]),.035,4)));out.append(('crystal',orb(c+v*r,[.07]*3,6,4,True)));out+=[('gold',tube(np.stack([c+v*r*.6,c+v*r*.85+w*s*r*.22]),.025,3)) for s in(-1,1)]
    return out
def bodice():
    """A sweetheart bodice whose upper edge and middle are covered in stones, with a jewelled girdle that ends in a point."""
    yield from corset(neck,'silk',.9,shaded=panels(.58));t=np.linspace(-.5,.5,145)[None];k=np.linspace(0,1,6)[:,None];p=onbod(t,neck(t)+(.95+.45*bell(TAU*t,.5))*k,.165);yield from trim_(p,'scroll',3.0,away(p));u=np.linspace(-.27,.27,101);yield from strung(onbody(u,neck(u)+.01,.20),.085,'gold');yield from picots(onbody(u,neck(u)-.05,.20),np.broadcast_to([0,-1.,0],(101,3)),'gold',.16,.26,.020);out=jewels(onbod(np.linspace(-.23,.23,61),neck(np.linspace(-.23,.23,61))+.48,.20),away(onbod(np.linspace(-.23,.23,61)[None],neck(np.linspace(-.23,.23,61))[None]+np.array([[.4],[.55]]),.2))[0],1.55,.22,.11)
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
    # Behind, a frost branch rises between the shoulders and braid follows the seams.
    on=lambda d,y,o:onb(d,y,.36+o)
    yield from frost(on,180,8.0,5.6,.52)
    for s in(-1,1):
        yield from frost(on,180+s*26,8.0,3.8,.40,-s);z=np.linspace(0,1,41);q=np.array([onb(180+s*(66-22*t**.8),1.3+7.0*t,.30)[0] for t in z]);yield from gimp(q,unit(q*[1,0,1]),'gold',.085,.66,.026,'crystal')
def collar():
    """Thick silver fur lies round the shoulders and runs down both sides of the robe to the hip."""
    for s in(-1,1):yield from fur(np.array([[-.55,.55,3.0],[2.3,.45,2.75],[4.1,.35,1.4],[4.55,.45,-.5],[4.15,1.35,-2.2],[3.6,2.9,-3.0],[3.35,4.9,-3.1],[3.3,7.2,-2.85],[3.4,9.6,-2.7]])*[s,1,1],np.array([1.0,1.05,1.10,1.15,1.10,1.0,.95,.88,.75]),'fur','tuft',8+s,9,out=np.array([[0,-.3,1.],[.5,-.4,.8],[.8,-.6,.3],[.75,-.65,-.2],[.4,-.4,-.85],[.3,-.1,-1.],[.3,0,-1.],[.3,0,-1],[.35,0,-1]])*[s,1,1],flat=.82,step=.42,reach=.60,fins=(-.75,-.35,.05,.45,.85))
def cap_(side=1):
    """A gathered head in brocade, caught by a band of stones, and a close sleeve below."""
    yield from slim(side,'silk',9.6,.12);yield from balloon(side,'brocade',[(.85,.16,.02),(1.7,.75,.12),(3.0,.95,.16),(4.3,.70,.12),(5.0,.26,.03)],10,.7,3,.05,inner=.5,scale=6.5);yield from strung(armat(side,np.linspace(0,TAU,61),np.full(61,5.0),np.full(61,.32)),.10,'gold');y=np.linspace(8.9,9.6,4)[:,None];p=armat(side,np.linspace(0,TAU,41)[None],y,.17);yield from trim_(p,'scroll',2.4,outwards(p,True,(5.95*side,0)));yield armring(side,9.6,'gold',.07,.22)
def hanging(side=1):
    """The outer sleeve hangs open to the knee, bordered all round with fur."""
    for m in mantle(side,'brocade','silk',[(3.6,7.1,.4),(7.,8.4,1.3),(12.,9.7,2.1),(17.,11.1,2.5),(20.0,12.0,2.6)],2.0,width=(1.0,1.9,2.4,2.5,2.0),count=2.4,depth=.20,seed=2,scale=6.5):yield m
    p,n=mantle.p,mantle.n;q=np.concatenate([p[1:,0],p[-1,2:-2:3],p[:0:-1,-1]]);o=np.concatenate([n[1:,0],n[-1,2:-2:3],n[:0:-1,-1]]);yield from fur(q,.80,'fur','tuft',4,8,out=o,flat=.85,step=.55,reach=.60,fins=(-.75,-.3,.15,.6,1.0));q=p[-5]+n[-5]*.05;yield from strung(q[2:-2],.055,'gold',2.6,4);S=Patch(p[4:-6].transpose(1,0,2),n[4:-6].transpose(1,0,2));out=[]
    for i in range(5):
        k=S.long*(.10+.20*i);e,w,f=S.axes(k,0);out+=star((S.at(k,0,.07),e,w,f),.60 if i%2 else .44)
    yield from merged(out)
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
    q=p[0]+[0,0,-.10];o=unit((q-[0,-4.4,0])*[1,1,0]+[0,0,-1.2]);yield from fur(q,np.interp(np.linspace(0,1,13),[0,.2,.5,.8,1],[.85,1.05,1.20,1.05,.85]),'fur','tuft',11,9,out=o,flat=.85,step=.42,reach=.62,fins=(-.75,-.35,.05,.45,.85))
    for j,s in((0,-1),(-1,1)):s=np.sign(p[5,j,0]);yield from fur(p[1:,j]+[0,-.1,0],.62,'fur','tuft',12+int(s),8,out=[1.*s,.3,0],step=.5)
    yield cord_(p[-1]+n[-1]*.05,'gold',.07,5);r=p[-3]*.6+p[-4]*.4+n[-3]*.05;r=r[16:-16];w=n[-3][16:-16];yield from gimp(r,w,'gold',.15,.95,.034);yield from merged(jewels(r+w*.02,w,2.4,.17,.09))
    # A star with long branches lies on the back of the head.
    P=Patch(p[4:-4,20:-20],n[4:-4,20:-20]);e,w,f=P.axes(P.long/2,0);out=[]
    for a in np.linspace(0,TAU,9)[:-1]:
        l=1.9 if round(a/(pi/4))%2==0 else 1.25;v=(cos(a),sin(a));L=lambda t,z=0:P.at(P.long/2+(v[0]*t-v[1]*z)*l,(v[1]*t+v[0]*z)*l,.08);out.append(('gold',tube(np.stack([L(.2),L(.6),L(1.)]),.040,3)));out.append(('crystal',orb(L(1.),[.085]*3,6,4)))
        for t in(.45,.7):
            for z in(-1,1):out.append(('gold',tube(np.stack([L(t),L(t+.20,.17*z)]),.028,3)))
    out+=jewel(P.at(P.long/2,0,.09),f,.30,'gold','sapphire',(1,1),'crystal');yield from merged(out)
parts=dict(skin=bare_skin,under=under,skirt=skirt,robe=robe,frostwork=frostwork,bodice=bodice,upper=upper,collar=collar,cap=cap_,hanging=hanging,necklace=necklace,earrings=earrings,hood=hood)
parts=shared(parts,dict(silk=('cloths',0),deep=('cloths',1),gold=('trims',0),sapphire=('trims',1),crystal=('trims',2)))

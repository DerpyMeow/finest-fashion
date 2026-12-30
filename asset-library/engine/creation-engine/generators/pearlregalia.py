"""Pearl Regalia (Beatrice): a robe of crinkled black silk over ivory and gold, with a ruff of long lace petals, hanging sleeves and pearl clasps from neck to hem."""
from .season import *
from .regent import fan as rise,Court
G=Court([[9.0,3.25,2.26,2.26],[9.7,3.45,2.40,2.55],[10.4,4.05,2.74,3.35],[11.3,4.95,3.30,4.45],[12.4,6.05,4.00,5.45],[13.8,7.25,4.85,6.40],[15.6,8.45,5.95,7.45],[17.8,9.70,7.10,8.70],[20.2,10.90,8.20,10.05],[22.2,11.80,8.95,11.00],[23.8,12.35,9.40,11.60]],tail=(1.1,7.4),wide=(.45,.2,.4))
neck=neckline_(2.25,.15,-.55,.35,.22)
_L={}
def layers(g):
    if g not in _L:
        L=_L[g]=Layers(G,g);L.base(count=18,depth=.24,lift=.14,cols=181,rows=13)
        L.panel('front',lambda t:-(6.5+17*t**.9),lambda t:6.5+17*t**.9,cols=43,y0=9.9,y1=23.45,rows=25)
        # In a crouch the hip folds here, and the ivory skirt with its few rows came through. The robe starts under the bodice and stands off a little more at the hip and above the knee.
        p=L.robe('robe',*slit(3.2,17.5,.9),count=15,depth=.85,lift=.55,seed=5,gap=.42,ease_=.10,top=9.25);L.add('robe',shift(p,.32*np.exp(-((p[...,1]-10.3)/.7)**2)+.14*np.exp(-((p[...,1]-14.2)/2.)**2)))
    return _L[g]
def under(grand=0):yield from G.under('ink',grand,.36)
def skirt(grand=0):
    """Ivory silk behind, and in front a panel with upright bands of gold brocade over a broad border."""
    L=layers(grand);yield from G.lined(L.s['base'],'silk',base=.56,up=((.08,.4),),grand=grand);q=L.s['front'];n=away(q);x=np.linspace(-1,1,43);yield lit(q,'ivory',.62+.10*cos(4.7*pi*x)[None],n=n)
    for a,b in((1,6),(9,14),(17,20),(22,25),(28,33),(36,41)):
        s=q[:20,a:b+1]+n[:20,a:b+1]*.045;yield from patterned(s,'scroll',2.3)
        for j in(0,-1):yield cord_(s[:,j]+n[:20,a if j==0 else b]*.01,'gold',.028,4)
    h,m=along_hem(q,1.75,5,.06);yield from tape(h[:,1:-1],m[:,1:-1],'band',3.4,cords='gold',r=.045);h,m=along_hem(q,.55,4,.06,rise=2.15);yield from tape(h[:,1:-1],m[:,1:-1],'band',2.2,cords='gold',r=.03)
def overskirt(grand=0):
    """The black robe, open from the point of the waist, with a clasp of pearls at every hand's breadth."""
    p=layers(grand).s['robe'];yield from truesize(G.lined(p,'crinkle','ink',base=.52,up=((.08,.35),(.2,.7)),grand=grand),p,'crinkle',8.,.45)
    for e in(0,1):
        q,m=across(p,.16,2,.02,e,0);yield cord_(q[0]+m[0]*.02,'gold',.050,5);c,o=edgeline(p,away(p),.62,e);c=c+o*.03;d=unit(np.gradient(c,axis=0));t=np.linspace(.05,.965,11);k=np.linspace(0,1,len(c))
        yield from strung(c+np.cross(o,d)*(.36*(1 if e==0 else -1)),.075,'pearl',2.3,4);yield from merged(x for z in t for x in cluster(np.array([np.interp(z,k,c[:,i]) for i in range(3)]),np.array([np.interp(z,k,unit(np.cross(d,o))[:,i]) for i in range(3)])*(1 if e==0 else -1),unit(np.array([np.interp(z,k,o[:,i]) for i in range(3)])),.40,s=1))
    # Tone in tone: a running vine in dull gold and jet above the hem, and sprays that climb the folds behind.
    q,m=along_hem(p,2.3,5,.08,.02,.55);yield from rinceau(Patch(q[:,3:-3],m[:,3:-3]),'gold','inkleaf',('pearl','flower'),5.0,.050,seed=2,petal='inkleaf',ends=(1.5,1.5));h,m=along_hem(p,.30,2,.06);yield from gimp(h[1,1:-1],m[1,1:-1],'gold',.12,.95,.034,'pearl');h,m=along_hem(p,.30,2,.06,rise=2.95);yield cord_(h[0,1:-1]+m[0,1:-1]*.02,'gold',.035,3)
    c=Cover(G,grand).add(p);on=lambda a,b,h:c.on(a,b,h,3)
    for i,(d,y,l) in enumerate(((180,20.2,5.2),(150,19.9,4.6),(210,19.9,4.6),(118,19.8,4.),(242,19.8,4.))):yield from spray(on,d,y,-pi/2,l,.25*(-1)**i if d!=180 else 0,'gold','inkleaf','pearlsilk','gold',.62,seed=20+i,r=.040,n=7)
def bodice():
    """Close and long-waisted. Two rows of pearl clasps run down to the point."""
    yield from stays(neck,'ink',1.35,'gold');yield from boning(neck,'ink',r=.034);yield from laced(neck,'gold',placket='gold')
    for s in(-1,1):yield from spray(onb,s*46,9.1,-pi/2,5.0,-s*.12,'gold','inkleaf','pearlsilk','gold',.40,seed=3+s,r=.030,off=.17);yield from spray(onb,180-s*44,9.1,-pi/2,5.4,s*.5,'gold','inkleaf','pearlsilk','gold',.42,seed=8+s,r=.030,off=.17)
    for s in(-1,1):
        for i,h in enumerate(np.linspace(3.35,9.6,7)):
            t=s*np.interp(h,[3.,9.7],[.052,.012]);c=onbod(t,h,.20);o=unit(onbod(t,h,1.)-c);yield from cluster(c,[s,0,0],o,.36,s=1)
    y=np.linspace(2.75,10.7,21);yield cord_(onbod(0*y,y,.17),'gold',.030,4)
def collar():
    """Two rows of long rounded petals in needle lace stand round the head, and a scalloped collar lies flat over the shoulders."""
    def row(N,a,k1,wide,bow,k0=.05,grow=1.):
        for i,t in enumerate(np.linspace(a,1-a,N)):
            r=rise(t,k0);e=rise(t,k1*(1+.03*(i%2)));d=unit(rise(t+.01,k1)-rise(t-.01,k1));e=r+(e-r)*grow;o=unit(np.cross(d,e-r));o=o*(1 if o@(e*[1,0,1])>0 else -1);yield from petal(r,e+o*.10*(i%2),o,d,wide*(1+.12*bell(t-.5,.3)),'petal',bow,.32)
    yield from merged(row(21,.140,1.,2.45,.75,grow=1.38));yield from merged(row(18,.125,.86,2.15,.95,grow=1.12));yield from rims(21,.140,1.,2.45,.75,1.38);yield from rims(18,.125,.86,2.15,.95,1.12)
    a=np.linspace(-.415,.415,121)[None];k=np.linspace(0,1,8)[:,None];z=.5+a;w=np.linspace(0,15,121)[None]%1;p=onbody(z,.60+(1.15+.42*(1-(2*w-1)**2)**.6)*k,.22+.50*k**1.3+.03*cos(TAU*15*(a/.83))*k);n=away(p);yield lit(p,'silk',.74-.10*k,n=n);yield lit(p-n*.05,'silk',.45,n=-n);yield from trim_(p[2:]+n[2:]*.03,'edge',2.4,n[2:]);yield cord_(p[-1],'gold',.030,4);yield cord_(p[0]+n[0]*.03,'silk',.09,6)
def rims(N,a,k1,wide,bow,grow):
    """A corded edge with small picots round the upper half of each lace petal, and a pearl on its tip."""
    out=[]
    for i,t in enumerate(np.linspace(a,1-a,N)):
        r=rise(t,.05);e=rise(t,k1*(1+.03*(i%2)));d=unit(rise(t+.01,k1)-rise(t-.01,k1));e=r+(e-r)*grow;o=unit(np.cross(d,e-r));o=o*(1 if o@(e*[1,0,1])>0 else -1);tip=e+o*.10*(i%2);w=wide*(1+.12*bell(t-.5,.3))
        for z in(-1,1):
            k=np.linspace(.40,1.,9);y=k;h=np.where(y>.66,np.sqrt(np.clip(1-((y-.66)/.345)**2,0,1))*.94,.43+.51*ease(y/.66));q=r+(tip-r)*y[:,None]+o*(bow*sin(pi*y)+.32*h*h*(.3+.7*y))[:,None]+d*(z*h*w*.5)[:,None];out.append(('silk',tube(q+o*.02,.032,3)))
        out.append(('pearl',orb(tip+(tip-r)*.012+o*.03,[.075]*3,6,4)))
    yield from merged(out)
def necklace():
    """Pearls close to the throat, a double rope that falls to the waist, and a red heart."""
    t=np.linspace(0,1,81);yield from pearlstring(onbody(t,.28+.18*cos(TAU*t),.16),.165,'pearl',2.02,True)
    for a,b,r in((.062,.052,.115),(.018,.012,.105)):
        for s in(-1,1):h=np.linspace(0,1,51);w=s*((a+(b-a)*h)+(.150-a)*(1-ease(h/.20))**1.6);yield from pearlstring(onbod(w*(1-.9*ease((h-.88)/.12)),.62+(9.35 if a>.03 else 8.2)*h+(.55 if a>.03 else .3)*ease((h-.85)/.15),.30),r)
    c=onbod(0.,2.75,.34);o=unit(np.array([0,-.10,-1.]))
    for s in(-1,1):yield 'ruby',orb(c+[s*.17,-.08,-.02],[.24,.24,.16],9,6,True)
    q=np.linspace(0,1,7)[:,None];z=np.linspace(0,TAU,13)[None];r=.36*(1-q)**.8+.012;yield 'ruby',grid(np.stack([c[0]+r*cos(z),c[1]+.02+.46*q+0*z,c[2]-.02+.45*r*sin(z)],-1),True)
    for i in range(12):b=TAU*i/12;x=.46*sin(b)**3*1.05;y=-.40*(.81*cos(b)-.31*cos(2*b)-.13*cos(3*b)-.06*cos(4*b));yield 'gold',orb(c+[x,y+.05,-.06],[.055]*3,5,4)
def cap_(side=1):
    """A short crinkled sleeve head above the hanging sleeve."""
    yield from slim(side,'silk',9.5,.12,scale=None);yield from capped(side,'ink',.20,.5);yield from balloon(side,'crinkle',[(.95,.16,.02),(1.7,.55,.12),(2.9,.62,.14),(3.9,.34,.08),(4.3,.20,.02)],11,.6,3,.05,inner=.5,scale=5.);yield armring(side,4.3,'gold',.07,.26)
def sleeve(side=1):
    """The inner sleeve of ivory silk with gold sprigs, and a gathered cuff of lace."""
    y=np.linspace(4.1,9.6,13);yield from sleeve_(side,y,.17,'sprig',4.2,'silk',crease=.03,n=33,cap=None);yield from cuff(side,9.35,((1.25,.95,10),(.8,.62,9)),'lace','silk',seed=4 if side>0 else 9);yield armring(side,9.35,'gold',.06,.24)
def hanging(side=1):
    """The long outer sleeve: open from the shoulder, black outside, ivory and gold within."""
    yield from mantle(side,'crinkle','sprig',[(1.5,6.7,.4),(5.,7.95,1.5),(10.,9.1,2.5),(15.,10.5,2.9),(18.6,11.6,3.0)],3.6,width=(.9,2.0,2.5,2.35,1.75),count=2.6,depth=.24,seed=3,edge='gold',lscale=4.2,scale=5.)
# ---------------------------------------------------------------- headdress
AX=unit(np.array([0,-.86,.50]));AF=unit(np.array([0,-.50,-.86]))
def capat(th,az,off):
    """A place on the head by its distance from the crown and its direction. az 0 is in front."""
    th,az,off=np.broadcast_arrays(np.asarray(th,float),np.asarray(az,float),np.asarray(off,float));d=AX*cos(th)[...,None]+(AF*cos(az)[...,None]+np.array([1.,0,0])*sin(az)[...,None])*sin(th)[...,None];return onhead(np.array([0,-4.2,.4])+d*12,off[...,None])
def brim(az):return 1.24+.10*bell(az/1.6,.7)+.16*sin(az)**2+.30*ease((abs(az)-2.0)/1.)
def headdress():
    """A cap of puckered white silk in rolling ruffles, set with garnets and sapphires. Long pins with pearl drops stand out from it like rays."""
    az=np.linspace(-pi,pi,97)[None];k=np.linspace(.02,1,17)[:,None];p=capat(brim(az)*k,az,.72+.13*sin(9*az+6*k)*sin(11*k)+.10*sin(23*az)*k);n=away(p);n=normals(p,False);n=n*np.sign((n*(p-[0,-4.2,.4])).sum());yield lit(p,'silk',.60+.22*sin(9*az+6*k)*sin(11*k),n=n)
    for i,(f,h,c) in enumerate(((1.0,.95,26),(.82,.85,22),(.62,.80,17),(.42,.70,12))):
        a=np.linspace(-pi,pi,c*8+1)[None];v=np.linspace(0,1,5)[:,None];w=pleat(c*a+.8*sin(3*a+i));q=capat(brim(a)*f+(.10+.05*w)*(v-.35)*(1 if i==0 else .9),a+.035*w*v,.78+h*v**.8*(1+.18*w)-.0);m=normals(q,False);m=m*np.sign((m@AF).sum()+1e-9)
        yield from (picots(q[-1],unit(q[-1]-q[-2]),'gold',.19,.42,.020) if i<2 else ());yield 'silk',piece(q,m,.5,np.clip(.40+.42*v+.22*w*v,.05,.96));yield 'silk',piece(q-m*.04,-m,.5,np.clip(.62-.2*w*v,.05,.96));yield 'gold',uv(tube(q[-1],.028,3),None,(.5,.9))
    rng=np.random.default_rng(4);G_=[]
    for i,(f,c) in enumerate(((.91,15),(.72,12),(.52,8))):
        for j in range(c):a=-pi*.78+pi*1.56*(j+.5*(i%2)+.25)/c;q=capat(brim(a)*f,a,1.12);o=unit(q-[0,-4.2,.4]);G_+=[*jewel(q,o,.17,'gold',('ruby','sapphire','pearl')[(i+j)%3])]
    yield from merged(G_);P=[]
    for i,a in enumerate(np.linspace(-1.55,1.55,7)):
        q=capat(brim(a)*.72,a,1.0);o=unit(q-[0,-4.6,.2]);l=2.5+.35*(i%2);P+=[('gold',tube(q+o*np.linspace(0,l*.55,4)[:,None],.045,5)),(('ruby','sapphire')[i%2],orb(q+o*.62*l,[.17]*3,7,5,True)),('pearl',grid(teardrop(q+o*.68*l,o,1.05,.21),True))]
    yield from merged(P)
def earrings():
    for s in(-1,1):c=np.array([s*4.42,-1.75,-1.95]);yield 'gold',orb(c,[.10,.13,.13],7,5);yield 'pearl',grid(teardrop(c+[s*.04,.15,0],np.array([0,1.,0]),.85,.17),True)
parts=dict(skin=bare_skin,under=under,skirt=skirt,overskirt=overskirt,bodice=bodice,collar=collar,necklace=necklace,cap=cap_,sleeve=sleeve,hanging=hanging,headdress=headdress,earrings=earrings)
parts=shared(parts,dict(silk=('cloths',0),ivory=('cloths',1),ink=('cloths',2),inkleaf=('cloths',3),pearlsilk=('cloths',0),gold=("trims",0),metal=("trims",0),pearl=('trims',1),ruby=('trims',2),sapphire=('trims',3)))

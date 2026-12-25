"""2.1 collection, tailored couture: The Maison Ivory, The Olive Promenade and The Camellia Tweed."""
from .modern import *

def table(prefix,parts,cells):
    """Names the parts of one suit and sews its small cloths into shared sheets."""
    return {prefix+'_'+k:v for k,v in shared(parts,cells).items()}
parts={}

# ================================================================ The Maison Ivory
# Cropped collarless jacket, a boned bustier and a short skirt in ivory boucle with gold chain, a coin belt and a baker boy cap.
S1=Sheath([(9.0,3.34,2.29,2.29),(9.8,3.54,2.38,2.52),(10.8,3.88,2.46,2.82),(11.9,4.10,2.52,2.96),(13.0,4.16,2.52,2.90),(14.2,4.14,2.50,2.72),(15.6,4.10,2.46,2.58)],.90)
B1=bodyat(S1)
P1=Profile([(2.6,4.52,2.56),(4.0,4.30,2.80),(5.4,4.12,2.76),(6.6,4.02,2.68),(7.6,4.00,2.64)],.26)
def _bust(t):t=abs(t);return 2.95-.32*np.exp(-((t-.085)/.05)**2)+.25*ease((t-.12)/.12)+.55*ease((t-.28)/.16)
def _point(t):return 10.25+.55*np.exp(-(t/.07)**2)-.15*ease((abs(t)-.2)/.2)
def m_bustier():
    f=lambda t,y:.17+.10*ease((y-9.0)/.9);yield from shell(B1,_bust,_point,'tweed','lining',f,3.0,edge='seam')
    # Panels are joined under gold chain. In front two of them run close together beside the hooked closing.
    for s in (-1,1):
        for a,b,w in ((.022,.016,.30),(.082,.046,.34)):
            g=lambda y,a=a,b=b:s*(b+(a-b)*abs((y-8.2)/5.4)**1.3);yield from upright(B1,g,float(_bust(np.array(a)))+.05,float(_point(np.array(b)))-.08,'chain',2.3,w,.23)
        for a,b in ((.165,.110),(.255,.215),(.36,.330)):yield from seamline(B1,lambda y,a=a,b=b:s*(b+(a-b)*abs((y-8.2)/5.4)**1.3),3.1,10.0,'cream',.20,.030)
    y=np.linspace(3.1,10.55,25)[:,None];k=np.linspace(-1,1,7)[None];p=B1(.014*k,y+0*k,.24+.10*ease((y-9)/.9)+.03*(1-k*k));yield lit(p,'silk',.62+.18*(1-k*k))
    for h in np.linspace(3.35,10.2,12):yield 'gold',orb(B1(0,h,.30+.10*float(ease((h-9)/.9))),[.10,.07,.05],8,5)
    yield from backseams('cream',3.6,9.0,off=.20);yield from buttonrow('cream',3.7,9.6,13,.20,.10,None,rim='gold')
def m_jacket():
    J=Jacket(P1,[(-1,.050),(1.0,.052),(2.6,.064),(5.0,.078),(7.6,.092)],neckline(.28,.36,1.10,.06),7.55);yield from J.shell('tweed','lining',3.0)
    yield from J.border('chain',.34,.05,.05,2.3)
    for s in (-1,1):
        yield from pocket(P1.at,s*36,3.35,8.5,2.0,'tweed',3.0,.78,'gold','gold',.03,tilt=-.10*s,body=False,stud=.17)
        yield from pocket(P1.at,s*37,5.75,9.5,1.2,'tweed',3.0,.62,'gold','gold',.03,tilt=-.08*s,body=False,stud=.15)
        for a in (.150,.215):yield from seamline(P1.at,s*a,1.9,7.45,'cream',.02,.024)
    yield from backseams('cream',1.5,7.4,off=.02,surface=P1.at);yield from seamline(P1.at,.5,.9,7.4,'cream',.02,.026)
def m_sleeve(side=1):
    yield from sleeve_(side,np.r_[.74,.80,.94,1.2,1.6,2.15,2.8,3.4,4.0,4.6,5.2,5.8,6.4,7.0,7.8,8.6,9.35],lambda y:.13+.16*ease((y-5)/4.2),'tweed',3.0,'lining',cap=.13)
    yield from cuffband(side,8.95,9.32,.35,'chain',2.3);yield from cuffband(side,8.05,8.35,.31,'chain',2.3)
    for i in range(3):c=armat(side,.5*pi+.85,8.55-.62*i,.39);yield from button_(c,frame(unit((c-[5.95*side,0,0])*[1,0,1])),.13,'gold')
def m_skirt():
    yield from closed_skirt(S1,9.35,15.35,'tweed','lining',3.0,off=lambda t,y:.10+.05*ease((y-13)/2.4))
    for a in (.13,.87,.36,.64):yield from seamline(S1.at,a,9.6,15.25,'cream',.13,.026)
    yield from upright(S1.at,.5,9.6,12.9,'cream2',2.6,.16,.14)
    k=np.linspace(0,1,5)[:,None];p=S1.at(np.linspace(0,1,113)[None],14.92+.36*k,.17+.03*sin(pi*k));yield from strip(p,'chain',2.3,reverse=(grid(p).vertices[:,5:]*(p*[1,0,1]).reshape(-1,3)).sum()<0,v=(.04,.96))
    for d in (-26,-14,14,26):c,e,g,o=S1.place(d,13.95,.18);yield from button_(c,(e,g,o),.19,'gold')
def _belt(turn):
    """Height of the coin belt: high on her right, lower on her left hip."""
    t=((np.asarray(turn,float)+.5)%1-.5)*TAU;return 11.05-.12*cos(t)+.42*sin(t)
def m_belt():
    n=17
    for i in range(n):
        t=(i+.5)/n;y=float(_belt(t));c,e,d,o=S1.place(t*360,y,.34)
        # Coins follow the slope of the belt.
        yield from coin(c,(e,d,o),.50,'gold',.09,i)
        a=S1.at(np.array([t+.30/n,t+.5/n,t+.70/n]),_belt(np.array([t+.30/n,t+.5/n,t+.70/n])),.34)
        for h in (-.13,.13):yield from links(a+[0,h,0],'gold',.13,.62,.034)
    # A rosette of folded gold and two chains that swing over the hip.
    c,e,d,o=S1.place(62,float(_belt(62/360)),.42)
    for ring_,(m,r,z) in enumerate(((7,.80,.10),(6,.62,.26),(4,.36,.42))):
        for i in range(m):
            b=TAU*i/m+.5*ring_;q=e*cos(b)+d*sin(b);w=e*-sin(b)+d*cos(b);s=np.linspace(-1,1,5)[None];h=np.linspace(0,1,5)[:,None];p=c+q*(r*h)[...,None]+w*(s*r*.62*np.sqrt(h*(1.25-h)+.02))[...,None]+o*(z+.26*h*(1-.6*h)-.10*s*s)[...,None];yield from both(p,'gold',.45+.45*h*(1-.4*s),axis=(c[0],c[2]))
    yield from jewel(c+o*.52,o,.17,'gold','pearl')
    for a,b,g in ((-24,60,1.35),(-20,58,2.05),(66,128,1.5)):
        q=draped(S1.at,a,float(_belt(a/360)),b,float(_belt(b/360)),g,.30,33,.10);yield from links(q,'gold',.115 if g<1.6 else .15,.62,.034)
    for d_,L in ((58,1.5),(66,1.9)):
        q=np.stack([S1.at(d_/360,h,.36) for h in np.linspace(float(_belt(d_/360))+.6,float(_belt(d_/360))+.6+L,9)]);yield from links(q,'gold',.10,.62,.030);c2,e2,g2,o2=S1.place(d_,q[-1,1]+.28,.38);yield from coin(c2,(e2,g2,o2),.27,'gold',.07,int(d_))
def _strand1(low,x,sag=0,y0=.95,off=.42):
    """A long string that lies over the shoulders under the jacket and hangs free in front."""
    a=np.linspace(-1,1,71);y=low-(low-y0)*abs(a)**2.4;xx=x*np.sign(a)*abs(a)**.62*(1-.25*(1-abs(a)));w=ease((y-.8)/1.2);p=chestline(xx,np.maximum(y,.9),off);s=np.sign(a)*.5*0
    q=np.concatenate([[[-2.35,.42,1.05],[-2.45,.55,.0]],p,[[2.45,.55,.0],[2.35,.42,1.05]]]);return path(q,90)
def m_necklace():
    q=_strand1(9.15,1.75,off=.52);yield from pearls(q,'pearl',.135,2.0,every=4,other='gold',alt=.86)
    q=_strand1(6.15,1.45,off=.44);yield from pearls(q,'pearl',.112,2.2,every=5,other='blushpearl',alt=1.25)
    # Behind the neck the strings close the ring.
    a=np.linspace(-2.35,2.35,17);yield from pearls(np.stack([a,.42-.10*(1-(a/2.35)**2),1.05+1.02*np.sqrt(1-(a/2.36)**2)],1),'pearl',.12,2.0)
    q=np.concatenate([[[-2.05,.18,.6]],chestline(np.linspace(-1.55,1.55,25),.75+2.15*(1-abs(np.linspace(-1,1,25))**1.7),.17),[[2.05,.18,.6]]]);yield cord_(path(q,60),'gold',.030,4,(.5,.95));c=chestline(np.array([0.]),np.array([3.12]),.24)[0];yield drop(c,.16,'garnet')
def m_earrings():
    for s in (-1,1):yield stud(s,'gold',.20);c=np.array([s*4.10,-1.42,-1.98]);yield 'pearl',orb(c,[.20,.23,.20],10,7);yield 'gold',orb(c+[0,-.20,0],[.08,.05,.08],8,4)
H1=Cap((.10,-8.22,.18),(-.05,-1,.10),1.02)
def m_hat():
    """A full crown gathered from eight panels, a deep band with a chain and a short stiff peak."""
    a=np.linspace(0,TAU,97)[None];k=np.linspace(0,1,17)[:,None];r=np.interp(k,[0,.16,.40,.62,.82,1],[4.75,5.40,5.70,4.95,2.75,.05]);h=np.interp(k,[0,.16,.40,.62,.82,1],[.55,.85,1.65,2.42,2.78,2.86]);puff=.10*abs(sin(4*a))**.7*sin(pi*np.minimum(1,k*1.1));r=r*(1+.55*puff*.5)+.10*cos(a-2.6)*k;h=h+.28*cos(a+2.4)*sin(pi*k)+puff*.6
    p=H1.at(a,r,h);n=outwards(p,True,(0,.2));c=H1.c+H1.up*.6;n=normals(p,True);n=n*np.where(((p-c)*n).sum(-1,keepdims=True)<0,-1,1);yield from cloth(p,'tweed',3.0,closed=True,n=n)
    for i in range(8):q=H1.at(np.full(15,i*TAU/8),np.interp(np.linspace(.12,.98,15),k[:,0],r[:,0])+.02,np.interp(np.linspace(.12,.98,15),k[:,0],h[:,0])+.02);yield cord_(q,'cream',.030,4)
    yield 'tweedbit',orb(H1.at(0,0,2.92),[.34,.16,.34],10,6)
    u=np.linspace(0,1,5)[:,None];p=H1.at(a,4.66+.10*u+.03*sin(pi*u),-.55+1.15*u);yield from cloth(p,'tweed',3.0,closed=True);q=H1.at(a,4.52+0*u,-.5+1.0*u);yield lit(q,'lining',.42,True,n=-outwards(q,True))
    p=H1.at(a,4.82+.05*sin(pi*u),-.12+.44*u);yield from strip(p,'chain',2.3,reverse=(grid(p).vertices[:,5:]*(p*[1,0,1]).reshape(-1,3)).sum()<0,v=(.04,.96))
    for s in (-1,1):c=H1.at(s*1.22,4.94,.10);yield from button_(c,frame(H1.out(s*1.22)),.24,'gold')
    b=np.linspace(-1.12,1.12,33)[None];z=np.linspace(0,1,9)[:,None];w=np.sqrt(np.clip(1-(b/1.14)**2,0,1))**.8
    for t0,flip in ((0,1),(-.13,-1)):
        p=H1.at(b,4.66+2.05*w*z,-.42+t0-.30*z*w-.55*(z*w)**2-.18*b**2*z);n=normals(p,False);n=n*(1 if (n@H1.up).sum()*flip>0 else -1)
        if flip>0:yield from cloth(p,'tweed',3.0,n=n)
        else:yield lit(p,'lining',.5,n=n)
    e=H1.at(b[0],4.66+2.07*w[0],-.485-.30*w[0]-.55*w[0]**2-.18*b[0]**2);yield cord_(e,'cream',.075,6)
def m_shoes():yield from pumps(1.2,'cream','sole','stiletto',(23.08,23.40,22.72),.50,cap='gilt',lining='lining',strap=[(22.55,-.10)],buckle='gold')
def m_fan():return fan('fan','gold','gold')
def m_handle():return handle('gold','pearl','cream')
CELL1=dict(lining=('cloths',0),cream=('cloths',1),cream2=('cloths',1),seam=('cloths',0),gilt=('cloths',2),sole=('cloths',3),gold=('trims',0),pearl=('trims',1),blushpearl=('trims',2),garnet=('trims',3),tweedbit=('cloths',1))
parts|=table('maison',dict(bustier=m_bustier,jacket=m_jacket,sleeve=m_sleeve,skirt=m_skirt,belt=m_belt,necklace=m_necklace,earrings=m_earrings,hat=m_hat,shoes=m_shoes,fan=m_fan,handle=m_handle),CELL1)

# ================================================================ The Olive Promenade
# Cropped open jacket with covered buttons and gold beadwork, an openwork blouse full of frills with a chiffon bow, pearls and a slanting skirt.
S2=Sheath([(9.0,3.34,2.29,2.29),(9.8,3.54,2.38,2.52),(10.8,3.88,2.46,2.82),(11.9,4.10,2.52,2.96),(13.0,4.18,2.54,2.94),(14.2,4.20,2.54,2.80),(16.6,4.22,2.54,2.64)],.90)
B2=bodyat(S2)
P2=Profile([(2.6,4.56,2.58),(4.0,4.40,2.84),(5.4,4.30,2.86),(6.8,4.24,2.80),(8.2,4.22,2.78)],.26)
def twill_(t,y):return .52+.14*cos(TAU*(np.asarray(t)-.08))*.6+.10*cos(TAU*3*np.asarray(t)+.5*np.asarray(y))-.05*ease((np.asarray(y)-5)/4)
def _hem2(t):return 15.55-.78*sin(TAU*np.asarray(t,float))+.10*cos(TAU*np.asarray(t,float))
def o_skirt():
    yield from closed_skirt(S2,9.3,_hem2,'twill','lining',None,off=lambda t,y:.10+.04*ease((y-13)/2.4),level_=lambda t,y:.50+.13*cos(TAU*(t+.04))+.07*sin(TAU*(3*t+.16*y))*ease((y-10.5)/2)-.03*(y-12))
    yield from waistband(S2,9.35,11.0,'twill',.17,None,.50)
    # The front laps over from her right and is stitched down on a slant.
    t=np.linspace(-.13,.145,33)[None];k=np.linspace(0,1,21)[:,None];end=_hem2(t)+.10+.55*ease((t+.13)/.275);y=11.02+(end-11.02)*k;T=t-.028*k*(t>.0)*ease(t/.14);p=S2.at(T,y,.25+.05*ease((y-13)/2.4)-.13*(t<-.12));yield lit(p,'twill',.56+.13*cos(TAU*(t+.05))+.05*sin(9*k+20*t));n=outwards(p);yield lit(p-n*.07,'lining',.40,n=-n)
    for q in (p[:,-1],p[-1]):yield cord_(q-unit(q*[1,0,1])*.03,'twill',.045,5,(.35,.65))
    # Two inverted pleats behind, and the seams.
    for a in (.36,.64):yield from boxpleat(S2.at,a,12.3,_hem2(np.array(a))-.06,.004,.030,'twill',None,.16,.46)
    for a in (.25,.75):yield from seamline(S2.at,a,11.0,float(_hem2(np.array(a)))-.05,'seam',.125,.022)
    yield from seamline(S2.at,.5,9.5,14.9,'seam',.125,.024)
def o_blouse():
    """Openwork over a plain slip, with a deep neck that the frills frame."""
    top=lambda t:.95+2.35*np.exp(-(np.asarray(t)/.085)**4)-.25*ease((abs(np.asarray(t))-.3)/.2);low=lambda t:10.0+.15*cos(TAU*np.asarray(t))
    t=np.linspace(-.5,.5,89);k=np.linspace(0,1,21)[:,None];y=top(t)[None]+(low(t)-top(t))[None]*k;o=.15+.05*sin(TAU*9*t)[None]*bell(y-8.6,1.6)+.18*bell(y-6.9,1.3);p=B2(t[None]+0*y,y,o);yield from openwork(p,'eyelet',3.0,'slip',free=False)
    for z in (0,):yield cord_(p[z]+unit(p[z]*[1,0,1])*.02,'slip',.05,5,closed=True)
    yield from buttonrow('slip',1.4,9.2,13,.22,.10,'slip')
def o_frills():
    """Three falls of cut-out frills round the neck, chiffon under each."""
    for j,(w,dy,off,c) in enumerate(((1.75,.55,.30,12),(1.30,.30,.42,11),(.85,.05,.55,10))):
        for s in (-1,1):
            A=[(s*.020,5.15),(s*.040,4.0),(s*.062,2.8),(s*.095,1.75),(s*.165,1.0),(s*.28,.72),(s*.5,.62)];K=[(.012,1.25),(.040,.85),(.052,.60),(.050,.60),(.018,.92),(.0,1.0),(0,1.0)]
            B=[(a+s*w*dx,h+w*dv*.92) for (a,h),(dx,dv) in zip(A,K)]
            p=ruffled(P2.at,A,B,c,.34,off-.16,.10+.05*j,75,6,3*j+s,.010);yield from openwork(p,'eyelet',3.0,'slip')
            q=ruffled(P2.at,A,[(a+(b-a)*1.16,h+(v-h)*1.16) for (a,h),(b,v) in zip(A,B)],c+2,.30,off-.24,.10,61,4,3*j+s+7,.010);yield from both(q,'chiffon',.55+.25*np.linspace(0,1,4)[:,None])
def o_peplum():
    """Handkerchief frills that fall from under the jacket."""
    for j,(a,d,off) in enumerate(((9.35,3.0,.30),(8.75,2.15,.52))):
        t=np.linspace(0,1,25);drop=d*(.62+.38*cos(TAU*3*t+.8+j)*.8+.12*sin(TAU*5*t));A=[(x,a+.10*cos(TAU*x)) for x in t];B=[(x,a+z) for x,z in zip(t,drop)]
        p=ruffled(B2,A,B,17-2*j,.42,off,.34,145,6,20+j,.008,ends=1e-6);yield from openwork(p,'eyelet',3.0,'slip')
        q=ruffled(B2,A,[(x,h+.42) for x,h in B],19,.36,off-.10,.30,113,4,30+j,.008,ends=1e-6);yield from both(q,'chiffon',.55+.25*np.linspace(0,1,4)[:,None])
def o_bow():
    c=P2.at(np.array(0.),np.array(5.05),np.array(.62));ax=(np.array([1.,0,0]),np.array([0,1.,0]),np.array([0,0,-1.]));yield from knotbow(c,ax,1.85,.78,'chiffon',[(-.80,5.6,.52),(.62,6.6,.56),(-.15,4.6,.40)],.42,-.35,3,'chiffon')
def o_jacket():
    J=Jacket(P2,[(-1,.072),(1.2,.080),(3.0,.094),(5.0,.104),(8.2,.112)],neckline(.28,.36,1.10,.08),8.15);yield from J.shell('twill','lining',level_=twill_)
    for e in J.rim()[:2]:yield cord_(e+unit(e*[1,0,1])*.02,'twill',.045,5,(.40,.75))
    # A turned facing on both edges. Nine covered buttons on her left, bound holes on her right.
    for s in (-1,1):
        y=np.linspace(1.9,8.1,31)[:,None];k=np.linspace(0,1,6)[None];g=np.interp(y,J.front[:,0],J.front[:,1]);p=P2.at(s*(g+.030*k+.001),y,.03+.05*sin(pi*k));yield lit(p,'twill',.58+.10*sin(pi*k))
        for i in range(9):
            h=2.35+.68*i;x=s*(float(np.interp(h,J.front[:,0],J.front[:,1]))+.014);c,e,d,o=P2.place(x*360,h,.12)
            if s>0:yield from button_(c,(e,d,o),.185,'twill',None)
            else:yield cord_(c[None]+e[None]*np.linspace(-.20,.20,5)[:,None],'seam',.035,4,(.3,.6))
        for a,b in ((.165,.150),(.26,.262)):yield from seamline(P2.at,lambda y,a=a,b=b:s*(b+(a-b)*abs((y-6)/4.6)**1.4),1.7,8.05,'seam',.02,.022)
        # Beadwork on the shoulder.
        for i,(a,h,z) in enumerate(((60,1.28,.40),(46,1.42,.30),(74,1.95,.33),(52,2.15,.24),(120,1.22,.32),(140,1.45,.24))):yield from sprig(P2.at,s*a,h,z,'beadgold','beadleaf','gold',i+5*s,.05,i)
    yield from seamline(P2.at,.5,.75,8.05,'seam',.02,.024);yield from backseams('seam',1.5,8.0,off=.02,surface=P2.at)
def o_sleeve(side=1):
    yield from sleeve_(side,np.r_[.74,.80,.94,1.2,1.6,2.15,2.8,3.4,4.0,4.6,5.2,5.8,6.4,7.0,7.8,8.6,9.45],lambda y:.13+.16*ease((y-5)/4.4),'twill',None,'lining',.52,.045,cap=.13)
    at=lambda t,y,off:armat(side,np.asarray(t)*TAU,y,off)
    for i,(a,h,z) in enumerate(((.27,8.75,.40),(.40,8.35,.30),(.16,8.25,.30),(.33,7.55,.33),(.24,7.0,.22),(.44,9.05,.24),(.10,9.0,.24),(.36,6.6,.18))):
        t=a*TAU;c=armat(side,t,h,.33);o=unit((c-[5.95*side,0,0])*[1,0,1]);e,d,o=frame(o);yield from flower(c,o,z,((6,1.,.94,.36,.10),(5,.55,.7,.40,0)),'beadgold','gold',i,i,3,4,3)
        for q in range(2):b=i+2.4*q;g=e*cos(b)+d*sin(b);yield leaf(c+g*z*.8,g,o,z*.95,'beadleaf');yield 'gold',orb(c+g*z*1.75,[.05]*3,6,4)
    yield from ocuff(side)
def ocuff(side):
    a=np.linspace(0,TAU,49)[None]
    for j,(y0,L,fl) in enumerate(((9.15,1.55,.46),(9.25,1.05,.34))):
        k=np.linspace(0,1,5)[:,None];w=sin(9*a+j+.8*sin(a+j));p=armat(side,a,y0+L*k*(1+.10*sin(2*a+j)),.16+fl*k**.8*.6+.24*k**.8*w);yield from both(p,'chiffon',.50+.18*w*k+.15*k,axis=(5.95*side,0))
def o_blousesleeve(side=1):
    """Under the jacket nobody sees them. Without it the blouse has full chiffon sleeves."""
    a=np.linspace(0,TAU,41)[None]-pi/2;y=np.r_[.80,.94,1.2,1.7,2.6,4,5.4,6.6,7.6,8.5,9.25][:,None];f=.10+.62*np.exp(-((y-7.3)/2.4)**2)*ease((y-1)/2.5);w=sin(9*a+.7*sin(2*a));p=armat(side,a,y,f+.10*w*ease((y-1)/2));yield lit(p,'chiffon',.55+.16*w,True,(5.95*side,0));yield lit(p-outwards(p,True,(5.95*side,0))*.04,'chiffon',.42,True,n=-outwards(p,True,(5.95*side,0)))
    from .empress import shoulder
    for _,m in shoulder(side):v=m.vertices.copy();v[:,:3]+=v[:,5:]*.10;v[:,3]=.5;v[:,4]=.60;yield 'chiffon',Mesh(v,m.faces)
    yield from cuffband(side,8.95,9.4,.14,'chiffon',None,base=.6);yield from ocuff(side)
def o_necklace():
    for i,(h,o_) in enumerate(((-.12,.10),(.14,.12),(.40,.16),(.66,.22))):yield from pearls(neckring(h,o_,61,.10),'pearl',.115,1.92)
    for i,(low,x,r,o_) in enumerate(((1.75,1.75,.135,.20),(2.45,1.80,.120,.22),(3.05,1.86,.125,.24),(3.60,1.92,.120,.26),(4.10,1.98,.135,.28))):
        a=np.linspace(-1,1,61);y=low-(low-.60)*abs(a)**2.1;xx=(x+.12)*np.sign(a)*abs(a)**.75;p=chestline(xx,np.maximum(y,.62),o_);yield from pearls(p,'pearl',r,1.95);b=np.linspace(-1,1,21);yield from pearls(np.stack([(x+.12)*b,.55-.30*(1-b*b),1.0+1.05*np.sqrt(1-b*b*.98)],1),'pearl',.105,2.0)
    c=chestline(np.array([0.]),np.array([1.95]),.30)[0];yield from jewel(c+[0,.10,-.05],[0,0,-1],.13,'gold','pearl');yield drop(c+[0,.52,-.06],.21,'pearl')
def o_earrings():
    for s in (-1,1):yield stud(s,'pearl',.20);yield stud(s,'gold',.10,-1.50)
def o_shoes():yield from pumps(1.2,'satinshoe','sole','stiletto',(23.10,23.42,22.70),.55,lining='lining')
def o_fan():return fan('fan','gold','gold')
def o_handle():return handle('gold','pearl','slip')
CELL2=dict(lining=('cloths',0),slip=('cloths',1),satinshoe=('cloths',2),sole=('cloths',3),gold=('trims',0),pearl=('trims',1),beadgold=('trims',2),beadleaf=('trims',3),seam=('cloths',0))
parts|=table('olive',dict(skirt=o_skirt,blouse=o_blouse,frills=o_frills,peplum=o_peplum,bow=o_bow,jacket=o_jacket,sleeve=o_sleeve,blousesleeve=o_blousesleeve,necklace=o_necklace,earrings=o_earrings,shoes=o_shoes,fan=o_fan,handle=o_handle),CELL2)

# ================================================================ The Camellia Tweed
# Boxy checked suit bound in white and black, a white knit top with a bow and a camellia, a chain belt laced with leather and white gloves.
S5=Sheath([(9.0,3.34,2.29,2.29),(9.8,3.52,2.38,2.52),(10.8,3.86,2.46,2.84),(11.9,4.06,2.52,2.98),(13.0,4.10,2.50,2.90),(14.2,4.00,2.40,2.66),(15.6,3.84,2.28,2.42),(17.6,3.74,2.22,2.34)],.90)
B5=bodyat(S5)
P5=Profile([(2.6,4.60,2.62),(4.2,4.44,2.92),(6.0,4.32,2.94),(8.0,4.26,2.88),(9.6,4.28,2.96),(10.8,4.32,3.08)],.28)
def c_top():
    top=lambda t:1.05+1.75*np.exp(-(np.asarray(t)/.080)**2)-.40*ease((abs(np.asarray(t))-.28)/.2);yield from shell(B5,top,9.9,'knit','ivory',lambda t,y:.13+.02*bell(y-6.8,1.4),3.0,rows=27)
    t=np.linspace(-.5,.5,97);p=B5(t,top(t),.16);yield cord_(p,'ivory',.060,5,closed=True);yield from buttonrow('ivory',1.3,8.7,9,.19,.10)
def c_bow():
    c=B5(np.array(-.004),np.array(3.55),np.array(.32));ax=(unit(np.array([1.,.06,0])),np.array([0,1.,0]),np.array([0,0,-1.]));yield from knotbow(c,ax,1.62,.50,'black',[(-1.05,1.75,.34),(.80,1.55,.32)],.24,-.10,2)
    f=c+[0,-.10,-.42]
    yield from flower(f,[0,-.08,-1],.80,((8,1.,.96,.46,.16),(7,.80,.86,.50,.08),(6,.58,.66,.54,.02),(5,.38,.40,.60,-.03)),'whitepetal','whitepetal',.2,4,0,5,5)
    yield 'whitepetal',uv(orb(f+[0,-.02,-.30],[.15,.15,.12],10,6),(.2,.4),(.5,.9))
def binding(J,lines,w=.44):
    """White braid between two black cords."""
    yield from J.border('ivory',w,.05,.06,None,lines=lines,base=.62,inner='black')
def c_jacket():
    J=Jacket(P5,[(-1,.048),(1.2,.052),(3.0,.066),(6.0,.088),(10.8,.108)],neckline(.28,.36,1.10,.055),10.55,rows=33);yield from J.shell('check','lining',3.6);yield from binding(J,('front','neck','hem'))
    for s in (-1,1):
        for y,w in ((4.0,9.5),(7.9,10.5)):
            yield from pocket(P5.at,s*42,y,w,1.75,'check',3.6,None,'ivory',None,.03,tilt=-.05*s)
            k=np.linspace(-1.06,1.06,13)[None];h=np.linspace(0,1,5)[:,None];p=P5.at((s*42+k*w)/360,y-.08+.42*h-.05*s*k,.17+.05*sin(pi*h));yield lit(p,'ivory',.60+.18*sin(pi*h))
            for r in (0,-1):yield cord_(p[r]+unit(p[r]*[1,0,1])*.015,'black',.036,4)
            c,e,d,o=P5.place(s*42,y+.62,.20);yield from button_(c,(e,d,o),.17,'gold')
        for i in range(5):h=2.2+1.85*i;c,e,d,o=P5.place(s*(float(np.interp(h,J.front[:,0],J.front[:,1]))*360+6.8),h,.12);yield from button_(c,(e,d,o),.18,'gold')
        yield from seamline(P5.at,s*.235,1.9,10.4,'seam5',.015,.02)
    yield from seamline(P5.at,.5,.9,10.4,'seam5',.015,.022);yield from backseams('seam5',1.5,10.3,off=.015,surface=P5.at)
def c_sleeve(side=1):
    yield from sleeve_(side,np.r_[.74,.80,.94,1.2,1.6,2.15,2.8,3.4,4.0,4.6,5.2,5.8,6.4,7.0,7.8,8.5],lambda y:.14+.24*ease((y-4)/4.4),'check',3.6,'lining',cap=.14)
    a=np.linspace(0,TAU,33)[None]-pi/2;k=np.linspace(0,1,5)[:,None];p=armat(side,a,8.06+.46*k,.41+.05*sin(pi*k));yield lit(p,'ivory',.60+.18*sin(pi*k),True,(5.95*side,0))
    for r in (0,-1):yield cord_(p[r]+unit((p[r]-[5.95*side,0,0])*[1,0,1])*.015,'black',.036,4,closed=True)
    for i in range(2):c=armat(side,.5*pi+.8,7.55-.6*i,.42);yield from button_(c,frame(unit((c-[5.95*side,0,0])*[1,0,1])),.14,'gold')
def c_skirt():
    yield from closed_skirt(S5,9.0,17.25,'check','lining',3.6,off=lambda t,y:.10+.03*ease((y-14)/3),rows=41)
    k=np.linspace(0,1,6)[:,None];p=S5.at(np.linspace(0,1,113)[None],16.78+.50*k,.16+.05*sin(pi*k));yield lit(p,'ivory',.60+.16*sin(pi*k),True)
    for r in (0,-1):yield cord_(p[r]+unit(p[r]*[1,0,1])*.015,'black',.036,4,closed=True)
    k=np.linspace(0,1,4)[:,None];p=S5.at(np.linspace(0,1,97)[None],9.0+.22*k,.20+.03*sin(pi*k));yield lit(p,'black',.5+.2*sin(pi*k),True)
    for a in (.125,.875,.37,.63):yield from seamline(S5.at,a,9.4,16.7,'seam5',.115,.02)
    yield from boxpleat(S5.at,.5,14.3,17.2,.003,.030,'check5',None,.18,.5);yield from seamline(S5.at,.5,9.4,14.3,'seam5',.12,.024)
    yield from buttonrow('gold',9.45,10.6,2,.15,.13,surface=S5.at)
def leathered(q,r=.10):
    """A curb chain with a ribbon of leather wound through its links."""
    q=np.asarray(q,float);yield from links(q,'gold',r*1.55,.70,r*.36);L=np.linalg.norm(np.diff(q,axis=0),axis=1).sum();n=max(12,int(L/.10));p=path(q,n);t=np.linspace(0,L/(r*2.25)*pi,n);o=unit(p*[1,0,1]);yield cord_(p+o*(.60*r*sin(t))[:,None]+np.array([0,1,0])*(.55*r*cos(t))[:,None],'black',r*.58,5,(.35,.85))
def emblem(c,ax,r,mat='gold'):
    """House mark of the belt: a camellia of five petals in an open ring."""
    e,d,o=ax;a=np.linspace(.55,TAU-.55,33)-pi/2;ringq=np.asarray(c)+np.outer(r*cos(a),e)+np.outer(r*sin(a),d);yield cord_(ringq,mat,r*.13,6,(.5,.95))
    for s in (0,-1):yield mat,orb(ringq[s],[r*.17]*3,8,6)
    for i in range(5):b=TAU*i/5-pi/2;q=np.asarray(c)+(e*cos(b)+d*sin(b))*r*.40;m=orb([0,0,0],[r*.30,r*.30,r*.13],10,6);v=m.vertices;R=np.stack([e,d,o]);v[:,:3]=v[:,:3]@R+q;v[:,5:]=v[:,5:]@R;yield mat,m
    yield mat,orb(np.asarray(c)+np.asarray(o)*r*.14,[r*.17]*3,8,6)
def c_belt():
    a=np.linspace(0,1,81);yield from leathered(S5.at(a,10.35-.10*cos(TAU*a),.26))
    for g,d0,d1 in ((1.15,-70,66),(2.35,-64,60)):yield from leathered(draped(S5.at,d0,10.45,d1,10.45,g,.30,41,.14))
    c,e,d,o=S5.place(-2,13.35,.48);yield from links(np.stack([S5.at(-2/360,h,.44) for h in (12.72,12.9,13.0)]),'gold',.10);yield from emblem(c+d*.10,(e,d,o),.50)
    q=np.concatenate([S5.at(np.full(3,86/360),np.array([10.4,11.0,11.8]),.34),S5.at(np.array([88,90,91])/360,np.array([12.8,13.8,14.7]),.42)]);yield from leathered(path(q,31),.085);c,e,d,o=S5.place(91,15.25,.48);yield from emblem(c,(e,d,o),.40)
def c_glove(side=1):
    yield from gloves(side,9.15,'glove');c=armat(side,.5*pi+.2,9.55,.13);yield from button_(c,frame(unit((c-[5.95*side,0,0])*[1,0,1])),.10,'pearl')
def c_earrings():
    for s in (-1,1):
        yield stud(s,'gold',.30,-1.95);yield stud(s,'pearl',.24,-1.95,-1.98,4.10)
        for i in (-1,0,1):q=np.array([[s*4.12,-1.62,-1.95+.13*i],[s*4.14,-1.05-.10*abs(i),-1.95+.15*i]]);yield from links(path(q,7),'gold',.055,.62,.02);yield 'gold',orb(q[1]+[0,.07,0],[.06,.08,.06],7,5)
def c_shoes():yield from pumps(.80,'ivoryshoe','sole','stiletto',(23.12,23.42,22.74),.42,cap='patent',lining='lining',strap=[(22.62,-.05)],buckle='gold')
def c_fan():return fan('fan','gold','gold')
def c_handle():return handle('gold','pearl','black')
CELL5=dict(lining=('cloths',0),seam5=('cloths',0),ivory=('cloths',1),check5=('cloths',2),black=('cloths',3),gold=('trims',0),pearl=('trims',1),sole=('trims',2),patent=('trims',3),camellia=('cloths',1),glove=('leathers',0),ivoryshoe=('leathers',1),whitepetal=('leathers',2))
parts|=table('camellia',dict(top=c_top,bow=c_bow,jacket=c_jacket,sleeve=c_sleeve,skirt=c_skirt,belt=c_belt,glove=c_glove,earrings=c_earrings,shoes=c_shoes,fan=c_fan,handle=c_handle),CELL5)
def bareskin():return bare_skin()
def armbare(side=1):
    from .empress import shoulder,bare
    yield from shoulder(side);yield from bare(side)
parts|=dict(skin=bareskin,arm=armbare)
from . import faces
from .penelope import face
parts['face']=face

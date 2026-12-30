"""Houndstooth Atelier (Isolde): a cropped jacket with turned revers, a bandeau and high trousers with wide legs, all in broken check of two sizes."""
from .season import *
from .tailor import gloves,shared,button_
from .modern import _foot

# ---------------------------------------------------------------- trousers
T=Trousers([(8.35,2.98,2.05,2.05),(9.0,3.22,2.22,2.26),(9.8,3.54,2.36,2.52),(10.8,3.92,2.48,2.86),(11.9,4.18,2.56,3.02),(13.0,4.32,2.54,2.98),(14.6,4.42,2.46,2.74),(17.2,4.56,2.42,2.62),(20.2,4.86,2.54,2.72),(23.8,5.30,2.80,3.05)])
def hem(phi):return 23.62-.62*ease((cos(phi)-.1)/.9)
def fold(phi,y):
    """Two soft pleats open below the waistband, and the wide cloth falls in long shallow folds."""
    w=(np.asarray(phi)+pi)%TAU-pi;k=ease((y-15)/7);return .10+.10*bell(w-.42,.10)*np.exp(-((y-9.2)/2.6)**2)+k*(.10*sin(5*w+.6)+.07*sin(9*w+2.))*(1-.8*bell(w,.25))
def leg(side=1):yield from trouserleg(T,side,'small','lining',hem,2.4,fold,edge='ink')
def rise():
    """Fly, slanted pockets and the seam behind."""
    y=np.linspace(9.0,12.3,17);yield cord_(np.stack([.42*ease((12.4-y)/1.2),y,-(np.interp(y,T.t[:,0],T.t[:,2])+.135)],1),'ink',.022,3,(.2,.5))
    y=np.linspace(9.1,12.4,15);yield cord_(np.stack([0*y,y,np.interp(y,T.t[:,0],T.t[:,3])+.135],1),'ink',.026,3,(.2,.5))
    for s in(-1,1):
        t=np.linspace(0,1,17);q=T.at(s,.95+.42*t,9.15+2.5*t,.135);yield cord_(q,'ink',.036,4,(.2,.6));n=unit(q*[1,0,1]);yield from stitches(T.at(s,.87+.42*t,9.15+2.5*t,.150),n,'white',.12,.11,.028);yield from cable(np.stack([q[-1],q[-1]+n[-1]*.04+[0,.16,0]]),'white',.05,.1,3)
        # The seam at the side, pressed open and stitched, and a welt pocket behind with its button.
        y=np.linspace(9.2,23.3,49)
        for o in(-.035,.035):q=T.at(s,pi/2+o*2.2/3,y,fold(pi/2,y)+.02);yield from stitches(q,unit(np.stack([0*y+s,0*y,0*y],1)),'ink',.16,.18,.024,v=.72)
        x=np.linspace(2.35,2.86,11);q=T.at(s,x,10.35+.05*(x-2.6),fold(x,np.array(10.35))+.03);n=unit(q*[1,0,1])
        for z,m in((-.07,'ink'),(.07,'ink')):yield cord_(q+[0,z,0],m,.040,4,(.2,.6))
        c=q[5]+[0,.26,0]+n[5]*.03;yield from button_(c,frame(n[5]),.13,'horn','white')
    # The front crease of each leg carries a line of tiny stitches as far as the pocket, the hem two rows.
    for s in(-1,1):
        f=np.linspace(-pi*.5,pi*1.5,81)
        for z in(.55,.75):q=np.stack([T.at(s,a,hem(a)-z,fold(a,hem(a)-z)+.02) for a in f[20:61]]);yield from stitches(q,away(np.stack([q,q+[0,.1,0]]))[0]*np.sign((away(np.stack([q,q+[0,.1,0]]))[0]*(q-[s*2.4,q[0,1],0])*[1,0,1]).sum()),'ink',.13,.13,.024,v=.72)
def waistat(turn,y,off=0):
    """The waistband lies on the figure. turn as on a bodice."""
    turn=np.asarray(turn,float);phi=TAU*(((turn+.5)%1)-.5);return T.at(np.where(phi>=0,1,-1),abs(phi),np.maximum(y,8.35),off)*[1,0,1]+np.stack(np.broadcast_arrays(0*turn,y,0*turn),-1)
def waistband_():
    t=np.linspace(-.5,.5,113)[None];k=np.linspace(0,1,7)[:,None];y=8.18+.92*k;p=waistat(t+0*k,y+0*t,.20+.07*np.sqrt(np.clip(1-(2*k-1)**4,0,1)));yield from cloth(p,'check',2.05,start=(.5,.1),closed=True)
    for r in(0,-1):yield cord_(p[r]+unit(p[r]*[1,0,1])*.02,'ink',.040,5,closed=True)
    q=waistat(t+0*k[:3],8.18+.4*k[:3]/k[2]+0*t,.08);yield lit(q,'lining',.35,n=-outwards(q,True))
    for d in(-128,-68,-30,30,68,128,180):
        z=np.linspace(-1,1,3)[None];h=np.linspace(8.06,9.22,7)[:,None];b=.36*np.sqrt(np.clip(1-((h-8.64)/.60)**4,0,1));yield lit(waistat(d/360+.0085*z+0*h,h+0*z,.10+b),'ink',.60)
    c=waistat(np.array(0.),np.array(8.64),.34);yield from button_(c,frame([0,0,-1]),.24,'horn','metal')
    # A slim leather belt with a square gilt buckle, its keeper and three punched holes.
    t=np.linspace(-.5,.5,113)[None];k=np.linspace(0,1,4)[:,None];p=waistat(t+0*k,8.44+.40*k+0*t,.30+.03*sin(pi*k));n=away(p,True);yield lit(p,'ink',.50+.22*sin(pi*k)+.05*cos(TAU*t),n=n,closed=True)
    for r in(0,-1):yield cord_(p[r]+n[r]*.01,'metal',.016,3,closed=True)
    c=waistat(np.array(-.018),np.array(8.64),.40);e,d,o=np.array([1.,0,0]),np.array([0,1.,0]),np.array([0,0,-1.]);z=np.linspace(0,TAU,29);x=np.sign(cos(z))*abs(cos(z))**.35;y=np.sign(sin(z))*abs(sin(z))**.35;yield 'metal',uv(tube(c+x[:,None]*e*.40+y[:,None]*d*.34+o*.03,.055,5,closed=True),None,(.35,.98));yield 'metal',uv(tube(np.stack([c-e*.38+o*.05,c+o*.10,c+e*.40+o*.07]),.030,4),None,(.5,.98))
    for u in(.045,.052):yield 'metal',uv(tube(np.stack([waistat(np.array(u),np.array(y),.37) for y in(8.38,8.64,8.90)]),.026,4),None,(.5,.98))
    for u in(.012,.026):yield rings(waistat(np.array(u),np.array(8.64),.345),o,.045,.014,'metal',8)
def chain():
    """A fine chain hangs from the belt to her left hip and carries two charms."""
    for a,b,y0,y1,s in((.055,.170,8.95,9.05,1.35),(.055,.150,8.95,9.05,.85)):
        t=np.linspace(0,1,25);turn=a+(b-a)*t;y=y0+(y1-y0)*t+s*4*t*(1-t);p=T.at(1,TAU*turn,y,.26);yield from links(p,'metal',.115,.62,.030,1.5)
    for d,y,r in((20.5,10.35,.34),(26,10.0,.22)):
        c=T.at(1,np.radians(d),np.array(y),.32);o=unit(c*[1,0,1]);e=unit(np.cross(o,[0,1.,0]));yield cord_(np.linspace(c-[0,1.35,0]+o*.02,c,5),'metal',.030,4);yield from coin(c,(e,np.array([0,1.,0]),o),r,'metal',.09,.4,20)
    yield 'metal',orb(T.at(1,TAU*.055,np.array(8.95),.32),[.13,.13,.11],8,5)

# ---------------------------------------------------------------- bandeau
def upper(t):d=abs(((np.asarray(t,float)+.5)%1)-.5);return 2.72-.34*bell(d-.075,.045)+.10*bell(d,.02)+.30*ease((d-.14)/.1)
def lower(t):return 5.55+.10*cos(TAU*np.asarray(t,float))
def bandeau():
    t=np.linspace(-.5,.5,121);k=np.linspace(0,1,15)[:,None];y=upper(t)[None]+(lower(t)-upper(t))[None]*k;d=abs(t)[None];o=.13+.05*bell(d-.075,.05)*sin(pi*k);p=onbody(t[None]+0*y,y,o);yield from cloth(p,'check',2.05,start=(.5,.2),closed=True)
    for a,b,r in((0.,.42,1),(1-.42/2.9,1.,-1)):
        q=onbody(t[None]+0*k[:5],upper(t)[None]+(0 if r>0 else (lower(t)-upper(t))[None]-.44)+.44*k[:5]/k[4],.185+.03*sin(pi*k[:5]/k[4]));yield from trim_(q,'tape',3.2,outwards(q,True))
        for i in(0,-1):yield cord_(q[i]+unit(q[i]*[1,0,1])*.0,'white',.045,5,closed=True)
    q=onbody(t[None]+0*k[:4],upper(t)[None]+np.linspace(0,.7,4)[:,None],.05);yield lit(q,'lining',.42,n=-outwards(q,True))
    for s in(-1,1):yield cord_(onbody(s*(.066+.020*np.linspace(1,0,15)),np.linspace(float(upper(s*.08))+.45,5.1,15),.155),'ink',.020,3,(.3,.6))

# ---------------------------------------------------------------- jacket
P=Profile([(2.6,4.66,2.66),(3.9,4.46,2.90),(5.2,4.12,2.82),(6.6,3.76,2.60),(7.7,3.62,2.52),(8.6,3.84,2.66),(9.6,4.30,2.98),(11.2,4.80,3.40)],.30)
FRONT=[(.5,.115),(1.2,.100),(2.6,.082),(4.2,.070),(5.4,.066),(7.0,.070),(8.4,.080),(9.8,.094),(11.2,.108)]
def low(t):d=abs(((np.asarray(t,float)+.5)%1)-.5);return 8.55+2.35*np.exp(-((d-.090)/.052)**2*(1+1.4*(d<.09)))+.35*bell(d-.5,.09)
def necks(t):return np.full_like(np.asarray(t,float),.56)
def jacket():
    """The shell in broken check. Its hem runs down to a long point on both sides of the open front."""
    J=Jacket(P,FRONT,necks,low,cols=133,rows=31);yield from J.shell('check','lining',2.05)
    r=J.p;n=outwards(r);L=np.r_[0,np.linalg.norm(np.diff(r[-1],axis=0),axis=1).cumsum()]
    # White tape along both fronts below the lapel and round the whole hem.
    for j,s in((0,1),(-1,-1)):
        i=np.where(J.y[:,j]>5.2)[0];a=np.array([r[i][:,j+s*(0)]]);w=np.linspace(0,.47,4);d=np.linalg.norm(r[i][:,j+s]-r[i][:,j],axis=1);q=np.stack([r[i,j]+unit(r[i,j+s*3]-r[i,j])*z+n[i,j]*(.05+.03*sin(pi*z/.47)) for z in w]);yield from trim_(q,'tape',3.2,n[i,j]);yield cord_(q[0]+n[i,j]*.02,'white',.055,5);yield cord_(q[-1],'white',.035,4)
    q=np.stack([r[-1]-unit(r[-1]-r[-4])*z+n[-1]*(.055+.03*sin(pi*z/.47)) for z in np.linspace(0,.47,4)]);yield from trim_(q,'tape',3.2,n[-1]);yield cord_(q[0]+n[-1]*.02,'white',.055,5);yield cord_(q[-1],'white',.035,4)
    for s in(-1,1):
        for a,b in((.128,.150),(.34,.375)):yield cord_(P.at(s*np.interp(np.linspace(0,1,25),[0,.75,1],[a+.02,b-.012,b]),np.linspace(3.2,8.4,25),.02),'ink',.022,4,(.2,.5))
LAPEL=[(5.65,.066),(4.6,.068),(3.4,.076),(2.2,.087),(1.2,.100)]
def collar():
    """Notched revers with a white taped edge, and the collar that goes on round the neck."""
    for s in(-1,1):yield from lapel(s)
def lapel(s):
    e=path(np.array(LAPEL),41);k=np.linspace(0,1,11)[:,None];way=np.linspace(0,1,41);w=np.interp(way,[0,.06,.30,.70,.84,.86,1.],[.06,.32,1.05,1.85,2.10,2.10,1.95]);up=np.interp(way,[0,.6,.86,1],[0,.05,.42,.50]);turn=e[:,1][None]+w*k/20.5;y=e[:,0][None]-up*k;p=P.at(s*turn,y,.10+.20*sin(pi*np.minimum(1,.12+k*.95))**.7*np.minimum(1,w)[None]);yield from _faced(p,s,.30)
    # The collar: from the notch over the shoulder to the middle of the back.
    c=path(np.array([[1.45,.099],[.95,.112],[.62,.150],[.52,.20],[.52,.27],[.55,.36],[.58,.44],[.60,.5]]),61);way=np.linspace(0,1,61);w=np.interp(way,[0,.02,.16,.35,.6,1],[.9,1.25,1.42,1.40,1.35,1.35]);g=np.interp(way,[0,.10,.30,.45,1],[-.20,.02,.55,1.,1.]);turn=c[:,1][None]+w*k*cos(g*pi/2)/19.;y=c[:,0][None]+w*k*sin(g*pi/2);p=P.at(s*turn,y,.13+.26*sin(pi*np.minimum(1,.10+k*.95))**.7+.05);yield from _faced(p,s,.62)
def _faced(p,s,start):
    n=outwards(p);yield from cloth(p,'check',2.05,n=n,start=(start,.1));yield lit(p-n*.07,'lining',.36,n=-n);j=[i for i in range(p.shape[1]) if np.linalg.norm(p[-1,i]-p[0,i])>.30];q=p[:,j];m=n[:,j];D=np.r_[np.zeros((1,len(j))),np.linalg.norm(np.diff(q,axis=0),axis=2).cumsum(0)]
    t=np.stack([np.stack([[np.interp(D[-1,i]-z*min(1,D[-1,i]/.9),D[:,i],q[:,i,a]+m[:,i,a]*(.035+.03*sin(pi*z/.42))) for a in range(3)] for i in range(len(j))]) for z in np.linspace(0,.42,4)]);yield from trim_(t,'tape',3.2,m[-1]);yield cord_(t[0]+m[-1]*.01,'white',.05,5);yield cord_(t[-1],'white',.032,4)
    for a in(0,-1):yield cord_(p[:,a]+n[:,a]*.015,'white',.045,5)
def pockets():
    """A slanted flap pocket on each side and a narrow welt at her left breast, cut on the same thread as the front."""
    for s in(-1,1):
        for d,y0,w,h,up in(((57,6.85,2.0,.62,.12),) if s<0 else ((57,6.85,2.0,.62,.12),(47,4.25,1.25,.30,.16))):
            x=np.linspace(-1,1,13)[None];k=np.linspace(0,1,5)[:,None];r=.18*np.clip((abs(x)-.80)/.20,0,1)**2;t=s*(d/360+x*w/2/24.5);y=y0-up*x*1.0+h*k*(1-r);p=P.at(t,y,.10+.05*sin(pi*np.minimum(1,.25+k))-.0*x);n=outwards(p);yield from cloth(p,'check',2.05,n=n,start=(.3,.4));rim=np.concatenate([p[:,0],p[-1,1:-1],p[::-1,-1]]);m=np.concatenate([n[:,0],n[-1,1:-1],n[::-1,-1]]);yield cord_(rim,'white',.034,4);yield cord_(p[0]+n[0]*.03,'ink',.034,4)
            q=p[3]*.55+p[4]*.45;yield from stitches(q[1:-1]+n[3,1:-1]*.02,n[3,1:-1],'white',.12,.10,.026)
            if h>.4:c=p[3,6];yield from button_(c+n[3,6]*.03,frame(n[3,6]),.15,'horn','white')
def finish_():
    """Worked buttonholes, cuff buttons and the row of stitches beside every seam."""
    for y in(5.75,6.75,7.75):
        t=-float(np.interp(y,[f[0] for f in FRONT],[f[1] for f in FRONT]))-9.5/360;x=np.linspace(-.016,.016,7);q=P.at(t+x,y+0*x,.10);n=unit(q*[1,0,1]);yield from cable(q+n*.02,'ink',.040,.16,3);yield 'ink',orb(q[-1]+n[-1]*.02,[.055]*3,5,3)
    z=np.linspace(0,1,25)
    for s in(-1,1):
        for a,b in((.128,.150),(.34,.375)):
            for o in(-.006,.006):q=P.at(s*(np.interp(z,[0,.75,1],[a+.02,b-.012,b])+o),np.linspace(3.2,8.3,25),.03);yield from stitches(q,unit(q*[1,0,1]),'ink',.12,.12,.024,v=.7)
    y=np.linspace(1.2,8.7,25);q=P.at(.5+0*y,y,.04);yield cord_(q,'ink',.024,4,(.2,.5))
def cuffbuttons(side=1):
    """Four small buttons that overlap at the back of the cuff, on a stitched vent."""
    a=np.array(pi/2-.62*side);O=lambda y:unit((armat(side,a,np.array(y),np.array(1.))-[5.95*side,y,0])*[1,0,1])
    for y in(7.55,7.95,8.35,8.75):c=armat(side,a,np.array(y),np.array(.44));o=O(y);yield from button_(c,frame(o),.16,'horn','white')
    y=np.linspace(7.2,9.05,13);q=armat(side,a-.16*side,y,.41);yield from stitches(q,O(8.),'white',.12,.10,.026)
    for h in(8.98,):t=np.linspace(0,TAU,73);q=armat(side,t,h+0*t,.40);yield from stitches(q,unit((q-[5.95*side,0,0])*[1,0,1]),'ink',.12,.12,.024,v=.7)
def buttons():
    """Three large dark buttons in white rims at her left edge."""
    for y in(5.75,6.75,7.75):
        c,e,d,o=P.place(360*float(np.interp(y,[f[0] for f in FRONT],[f[1] for f in FRONT]))+9.5,y,.12);yield from button_(c,(e,d,o),.34,'horn','white');yield 'metal',orb(c+o*.17,[.07,.07,.05],6,4);a=np.linspace(0,TAU,17);yield 'metal',uv(tube(c+o*.15+(e*cos(a)[:,None]+d*sin(a)[:,None])*.19,.020,3,closed=True),None,(.5,.98))
        for z in(.7,2.27,3.84,5.41):yield 'white',orb(c+o*.16+(e*cos(z)+d*sin(z))*.10,[.030]*3,4,3)
def sleeve(side=1):
    """Slim, with a high rounded head and a white cuff."""
    y=np.r_[1.2,1.55,1.9,np.linspace(2.5,9.55,19)];off=lambda h:.30-.06*ease((h-3)/3)+.10*ease((h-7)/3);yield from sleeve_(side,y,off,'check',2.05,'lining',crease=.035,n=41,cap=.33)
    yield from armtape(side,9.10,9.58,.375,'tape')
    for h in(9.09,9.60):yield armring(side,h,'white',.050,.40)
def glove(side=1):
    """White kid gloves whose palms are red."""
    for name,m in gloves(side,9.35,'white'):
        v=m.vertices;d=np.minimum(5.95-.40-v[:,0]*side,(v[:,1]-9.95)*2)
        for q,mat in zip(split(m,d),('red',name)):
            if q is not None:yield mat,q
    # Three raised points on the back of the hand and a pearl-headed button at the wrist.
    y=np.linspace(9.75,10.65,9)
    for z in(-.42,0,.42):q=np.stack([np.interp(y,[9.7,10.2,10.7],[6.93,6.95,6.86])*side,y,z*(1-.1*(y-9.75))],1);yield 'white',tube(q,.030,3)
    yield 'metal',orb([side*(5.95+1.02),9.62,0],[.05,.09,.09],7,4)
def earrings():
    for s in(-1,1):a=np.linspace(0,TAU,19);yield 'metal',uv(tube(np.stack([0*a+s*4.42,-1.35+.36*cos(a),-1.9+.36*sin(a)],1),.060,6,closed=True),None,(.35,.98));yield from cable(np.stack([0*a+s*4.42,-1.35+.255*cos(a),-1.9+.255*sin(a)],1),'metal',.030,.2,3);yield 'metal',orb([s*4.44,-1.75,-1.9],[.08]*3,6,4)
parts=dict(leg=leg,rise=rise,waistband=waistband_,chain=chain,skin=bare_skin,bandeau=bandeau,jacket=jacket,collar=collar,buttons=lambda:(x for f in(buttons,pockets,finish_) for x in f()),sleeve=lambda side=1:(x for f in(sleeve,cuffbuttons) for x in f(side)),glove=glove,earrings=earrings)
parts=shared(parts,dict(metal=('trims',0),horn=('trims',1),white=('cloths',0),ink=('cloths',1),lining=('cloths',2),red=('cloths',3)))
from .atelier import plume
from .tailor import Hat
F=Hat((.25,-8.85,.35),(.24,-1,-.04),1.05)
def hat():
    """Red felt, tilted: a soft pinched crown and a narrow brim that rolls up all round."""
    dent=lambda a,k:(-.20*bell(k-.62,.30)*cos(2*a),-.55*np.exp(-((k-1)/.16)**2)*(1-.35*cos(2*a)));yield F.turned([(4.72,-.55),(4.80,.2),(4.78,1.2),(4.66,2.2),(4.40,2.95),(3.75,3.42),(2.5,3.62),(1.2,3.66),(.03,3.66)],'felt',None,dent,65)
    roll=lambda a,k:(0*a,.16*sin(3*a+.7)*k+.22*cos(a)*k)
    yield F.turned([(4.70,-.42),(5.25,-.52),(5.80,-.40),(6.18,-.02),(6.30,.48),(6.20,.95)],'felt',None,roll,73);yield F.turned([(6.14,.95),(6.18,.50),(6.05,.06),(5.72,-.26),(5.2,-.36),(4.72,-.28)],'felt',np.linspace(.62,.36,6)[:,None],lambda a,k:roll(a,1-k),73)
    a=np.linspace(0,TAU,73);yield 'ink',uv(tube(F.at(a,6.18,.95+.16*sin(3*a+.7)+.22*cos(a)),.085,6,closed=True),None,(.3,.7))
    a=np.linspace(0,TAU,97)[None];z=np.linspace(0,1,5)[:,None];p=F.at(a,4.90+.05*sin(pi*z),-.10+.85*z);yield lit(p,'ink',.50+.10*cos(a)+.05*cos(34*a),closed=True,axis=(F.c[0],F.c[2]))
    c=F.at(1.35,5.05,.35);o=F.out(1.35);yield from knotbow(c,(unit(np.cross(o,F.up)),-F.up,o),.95,.62,'ink');yield 'metal',uv(tube(np.stack([c+o*.30-F.up*.30,c+o*.34,c+o*.30+F.up*1.05]),np.array([.03,.035,.03]),4),None,(.5,.98));yield 'metal',orb(c+o*.30+F.up*1.12,[.11]*3,7,5)
    # The brim is stitched in three rows, the ribbon bound at both edges.
    a=np.linspace(0,TAU,145)
    for r,h in((5.45,-.46),(5.68,-.42),(5.90,-.33)):yield from stitches(F.at(a,r,h+(.16*sin(3*a+.7)+.22*cos(a))*(r-4.7)/1.6-.035),np.broadcast_to(-F.up,(145,3))*-1,'ink',.16,.16,.026,v=.7)
    for h in(-.10,.75):yield cord_(F.at(a[::2],4.95,h),'ink',.035,3)
parts['hat']=shared(dict(hat=hat),dict(ink=('cloths',1),felt=('cloths',3),metal=('trims',0)))['hat']

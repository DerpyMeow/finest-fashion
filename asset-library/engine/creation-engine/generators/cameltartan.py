"""Camel Tartan (Adaeze): a belted wool jacket with a pleated peplum and a great scarf bow, over a short skirt in tartan cut on the bias."""
from .season import *
from .tailor import gloves,shared,button_
S=Sheath([(8.8,3.30,2.28,2.28),(9.8,3.66,2.46,2.66),(10.8,4.02,2.62,3.00),(11.9,4.30,2.74,3.14),(13.0,4.46,2.80,3.10),(14.2,4.62,2.86,3.06),(15.6,4.80,2.92,3.02)])
def skirt():
    """Short and close, with a soft fold at her left where it wraps over."""
    yield from closed_skirt(S,8.95,15.35,'tartan','lining',8.4,.12,25,97);t=.105;y=np.linspace(9.1,15.38,25);yield cord_(S.at(np.full(25,t),y,.14),'dark',.030,4,(.2,.5))
    for i in range(3):c=S.at(np.array(t+.006),np.array(13.2+.75*i),np.array(.17));yield 'dark',orb(c,[.10,.10,.07],7,5)
P=Profile([(2.6,4.66,2.66),(3.9,4.46,2.92),(5.2,4.14,2.84),(6.6,3.78,2.62),(7.7,3.58,2.52),(8.5,3.56,2.52),(9.2,3.72,2.62),(10.2,4.40,3.05),(11.5,5.20,3.65),(12.8,5.85,4.20)],.30)
FRONT=[(.4,.020),(13,.010)]
def necks(t):return np.full_like(np.asarray(t,float),.56)
def jacket():
    """The body of the jacket down to the belt, closed in front, and below it a skirt of eight pressed box pleats."""
    n=133;t=np.linspace(-.5,.5,n);k=np.linspace(0,1,25)[:,None];y=.56+(8.95-.56)*k**.95;p=P.at(t[None]+0*y,y+0*t[None],0*y);crease=.10*bell(y-7.9,.6)*sin(TAU*9*t)[None]*.6;p=P.at(t[None]+0*y,y+0*t[None],crease);yield lit(p,'wool',np.clip(.54+.10*cos(TAU*2*t)[None]+1.6*crease,.05,.95),n=away(p,True),closed=True);q=p-away(p,True)*.14;yield lit(q[:6],'lining',.42,n=-away(p,True)[:6])
    yield cord_(P.at(np.full(33,.016),np.linspace(.62,8.6,33),.03),'seam',.030,4,(.25,.55))
    for s in(-1,1):yield cord_(P.at(s*np.interp(np.linspace(0,1,25),[0,1],[.125,.095]),np.linspace(3.0,8.6,25),.02),'seam',.022,4,(.3,.6));yield cord_(P.at(s*np.interp(np.linspace(0,1,25),[0,1],[.36,.40]),np.linspace(1.6,8.6,25),.02),'seam',.022,4,(.3,.6))
    # Box pleats: a broad flat face, then two sharp turns inwards.
    N=10;c=N*12+1;s=np.linspace(0,1,c)[None];f=(s*N)%1;w=np.clip((abs(f-.5)-.36)/.10,0,1);h=np.linspace(0,1,13)[:,None];y=8.75+3.65*h+.35*bell(s-.0,.10)*h+.35*bell(s-1,.10)*h;o=.02+.30*h-.62*h**.8*w;q=P.at((s-.5+.05)%1*1.0,y,o);q=P.at(s-.45,y,o);m=away(q,True);v=np.clip(.62-.48*w*np.minimum(1,3*h+.2)+.05*sin(9*s*TAU),.05,.95);yield lit(q,'wool',v,n=m);r=q-m*.09;yield lit(r[::2],'lining',.42,n=-m[::2]);yield cord_(q[-1]-m[-1]*.045,'wool',.055,5,(.4,.7),closed=True)
    e=q[-1]-(q[-1]-q[-3])*.35+m[-1]*.02;yield cord_(e,'seam',.018,3,(.3,.5),closed=True)
def belt():
    """A cloth belt drawn tight, with a dark square buckle and a long loose end."""
    t=np.linspace(-.5,.5,97)[None];k=np.linspace(0,1,7)[:,None];p=P.at(t+0*k,8.05+1.12*k,.12+.05*sin(pi*k)+.03*sin(TAU*7*t)*sin(TAU*k));yield lit(p,'wool',np.clip(.50+.22*sin(pi*k)+.10*sin(TAU*k+5*t),.05,.95),n=away(p,True),closed=True)
    for r in(0,-1):yield cord_(p[r],'seam',.030,4,closed=True)
    c,e,d,o=P.place(9,8.62,.30);z=np.linspace(0,TAU,33);x=np.sign(cos(z))*abs(cos(z))**.35;y=np.sign(sin(z))*abs(sin(z))**.35;yield 'horn',uv(tube(c+x[:,None]*e*.52+y[:,None]*d*.72+o*.04,.10,6,closed=True),None,(.3,.9));yield cord_(np.stack([c-e*.50+o*.12,c+o*.16,c+e*.5+o*.12]),'horn',.05,5)
    # The loose end falls over the pleats.
    h=np.linspace(0,1,19)[:,None];x=np.linspace(-1,1,7)[None];y=8.7+5.4*h;q=P.at((21+7*h+(5.0-1.0*h)*x)/360,np.minimum(y,12.7),.46+.28*h+.10*sin(2.2*x+4*h));q[...,1]=y+0*x;q[...,1]+=.55*(1-abs(x))*ease((h-.92)/.08);m=away(q);yield lit(q,'wool',np.clip(.55+.22*sin(2.2*x+4*h),.05,.95),n=m);yield lit(q-m*.05,'lining',.42,n=-m)
def collar():
    """A flat collar with rounded points."""
    a=np.linspace(-.462,.462,97);w=1.55+.35*bell(abs(a)-.40,.05);t=(a+.5+.0)%1;k=np.linspace(0,1,8)[:,None];ends=ease(np.minimum(1,np.minimum(a+.462,.462-a)/.045));p=P.at((.5+a)[None]+0*k,.42+w[None]*k*(.42+.58*ends[None])+0*a[None],.10+.30*sin(pi*np.minimum(1,.10+.95*k))**.7*1.);n=away(p);yield lit(p,'wool',np.clip(.60+.12*sin(pi*k),.05,.95)+0*p[...,0],n=n);yield lit(p-n*.08,'wool',.34,n=-n)
    for j in(0,-1):yield cord_(p[:,j],'seam',.035,4)
    yield cord_(p[-1]+n[-1]*.01,'seam',.035,4)
def bow():
    """The scarf of the collar tied below the throat: two broad loops and two long tails."""
    c=np.array([0,1.75,-3.38]);yield from bigbow(c,(np.array([1.,0,0]),np.array([0,1.,.06]),np.array([0,-.06,-1.])),2.75,1.55,'wool',.75,(-.05,.05),(.55,.75),4,'wool',base=.60);yield from tails(c+[0,.35,-.02],((.95,6.4,.92,.0),(-.75,5.4,.85,.0)))
def tails(c,plan):
    for i,(x,y,w,z) in enumerate(plan):
        h=np.linspace(0,1,21)[:,None];k=np.linspace(-1,1,9)[None];g=.16*sin(2.4*pi*k*.5+i+2.2*h)*(.4+.6*h);p=np.stack([c[0]+x*h**.8+k*w*(.30+.70*h**.5),c[1]+y*h+.45*w*k*(1 if i else -1)*ease((h-.8)/.2)+0*k,c[2]-.10*sin(pi*h)+.20*h-g],-1);t=np.arctan2(p[...,0],-p[...,2])/TAU;q=P.at(t,np.clip(p[...,1],.6,8.0),.36+.05*i);p[...,2]=np.minimum(p[...,2],q[...,2]-g);n=normals(p,False);n=n*(1 if n[...,2].sum()<0 else -1);v=np.clip(.56+.26*sin(2.4*pi*k*.5+i+2.2*h),.05,.95);yield lit(p,'wool',v,n=n);yield lit(p-n*.05,'wool',v*.7,n=-n)
        for j in(0,-1):yield cord_(p[:,j],'seam',.022,3)
def sleeve(side=1):
    """Roomy above the elbow, with a tab and a horn button at the cuff."""
    y=np.r_[1.2,1.55,1.9,np.linspace(2.4,9.6,23)];off=lambda h:.32+.24*bell(h-6.6,1.7)+.02*ease((h-9)/.6);yield from sleeve_(side,y,off,'wool',None,'lining',crease=.10,n=41,cap=.36);a=np.linspace(-pi,pi,33)[None];k=np.linspace(0,1,6)[:,None];p=armat(side,a-pi/2,8.35+.62*k,.50+.05*sin(pi*k));yield lit(p,'wool',.56+.16*sin(pi*k),closed=True,axis=(5.95*side,0))
    for h in(8.33,8.99):yield armring(side,h,'seam',.030,.50)
    yield armring(side,9.62,'seam',.035,.36);c=armat(side,np.array(1.15),np.array(8.66),np.array(.60));o=unit((c-[5.95*side,0,0])*[1,0,1]);e=unit(np.cross(o,[0,1.,0]));yield from button_(c,(e,np.array([0,1.,0]),o),.24,'horn')
def glove(side=1):yield from gloves(side,8.9,'leather')
def rings():yield from hoops(.62,.105,'gold')
parts=dict(skirt=skirt,skin=bare_skin,jacket=jacket,belt=belt,collar=collar,bow=bow,sleeve=sleeve,glove=glove,rings=rings)
parts=shared(parts,dict(wool=('cloths',0),lining=('cloths',1),seam=('cloths',2),dark=('cloths',3),gold=('trims',0),horn=('trims',1)))

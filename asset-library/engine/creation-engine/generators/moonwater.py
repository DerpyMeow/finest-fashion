"""Moonwater Satin (Zuri): bias satin gathered to a silver brooch, thin cords to the neck, strings of beads on the arms and a long drape behind that is pinned twice."""
from .season import *
G=Gown([[9.0,3.25,2.26,2.26],[9.7,3.50,2.42,2.50],[10.8,4.05,2.80,2.95],[12.5,4.50,3.10,3.45],[15.0,5.05,3.55,4.05],[18.0,5.75,4.15,4.85],[21.0,6.70,4.85,6.05],[23.8,7.65,5.55,7.25]],tail=(.7,3.2),wide=(.6,.4,.5))
neck=neckline_(2.75,.45,1.35,-.35,.30)
BRO=(0,2.95)
_L={}
def layers(g):
    if g not in _L:
        L=_L[g]=Layers(G,g);L.base(count=17,depth=.38,lift=.20,cols=181,rows=19,seed=14)
        w=lambda t:9+31*np.clip(t,0,1)**.75
        L.robe('low',lambda t:180-w(t),lambda t:180+w(t),count=5,depth=.42,lift=.22,seed=3,cols=57,rows=15,top=15.4,hem=[(140,23.4),(158,20.9),(180,19.4),(202,20.9),(220,23.4)],gap=.14,ends=(.04,.04),ease_=.2,belly=.15,uneven=.3)
        w2=lambda t:15+27*np.clip(t,0,1)**.8
        L.robe('high',lambda t:180-w2(t),lambda t:180+w2(t),count=5,depth=.42,lift=.22,seed=8,cols=57,rows=15,hem=[(138,18.2),(158,15.8),(180,14.3),(202,15.8),(222,18.2)],gap=.14,ends=(.04,.04),ease_=.3,belly=.15,uneven=.3)
    return _L[g]
def under(grand=0):yield from G.under('satin',grand,.30)
def skirt(grand=0):p=layers(grand).s['base'];yield from G.lined(p,'satin',base=.56,gap=.27,up=((.075,.75),),grand=grand);q,m=along_hem(p,.46,3,.03);yield cord_(q[0]+m[0]*.02,'silver',.026,3);yield cord_(q[1]+m[1]*.01,'silver',.020,3);yield from stitches(q[2],m[2],'silver',.14,.22,.028)
def drape(grand=0):
    """Two lengths of satin, each gathered under a small brooch, whose lower corners hang free."""
    L=layers(grand)
    for k in('low','high'):
        p=L.s[k];yield from G.lined(p,'satin','deep',base=.58,gap=.10,up=((.1,.25),),grand=grand);n=away(p)
        for q in(p[-1]+n[-1]*.01,p[:,0]+n[:,0]*.01,p[:,-1]+n[:,-1]*.01):yield cord_(q,'satin',.035,4)
        m=p.shape[1]//2;i=1 if k=='low' else 0;yield from pin(p[i,m]+n[i,m]*.16,n[i,m],.46)
        for q,w in((p[-1],n[-1]),(p[:,0],n[:,0]),(p[:,-1],n[:,-1])):yield cord_(q+w*.035,'silver',.018,3);yield from stitches(q+w*.02+(np.array([0,-.16,0]) if q is p[-1] else 0),w,'silver',.13,.20,.026)
        for j in(0,-1):yield from pear(p[-1,j]-[0,.02,0],[0,1.,0],.42,.10,'crystal','silver')
def pin(c,o,r):
    """A silver star of leaves round a clear stone."""
    e,d,o=frame(o);out=list(jewel(c+o*.05,o,r*.42,'silver','crystal'))
    for i in range(8):a=TAU*i/8;v=e*cos(a)+d*sin(a);out.append(leaf(c,v,o,r*(1.15 if i%2 else .85),'silver',.30));out.append(('crystal',orb(c+v*r*.72+o*.10,[r*.13]*3,6,4,True)))
    for i in range(16):a=TAU*i/16;out.append(('silver',orb(c+(e*cos(a)+d*sin(a))*r*.62+o*.06,[r*.055]*3,5,3)))
    out+=pear(c+d*r*1.05+o*.05,d,.55 if r>.41 else .4,.12,'crystal','silver');yield from merged(out)
def bodice():
    """All folds run out from the brooch at the middle of the bust."""
    def ph(t,k):
        y=neck(t)+(9.5-neck(t))*k;x=t*26;a=np.arctan2(x,(y-BRO[1])+.35);return 17*a+1.3*sin(5*a+1)+.5*np.hypot(x,y-3)
    yield from ruching(neck,'satin',ph,point=.25,depth=.050,rows=45,cols=161,base=.56,off=.15);yield from edging(neck,'satin',.06,off=.16);z=np.linspace(-.5,.5,97);h=onbod(z,9.52+.20*bell(TAU*z,.32),.15);yield cord_(h,'satin',.12,7);k=np.linspace(0,1,4)[:,None,None];w=h[None]*(1-k*[.13,0,.13])+[0,.10,0]*np.sin(k*pi*.8);yield lit(w,'satin',.40,n=unit(np.array([0,.93,0.])+unit(w*[1,0,1])*.36))
    c=onbod(0.,3.0,.30);o=unit(np.array([0,-.12,-1.]));e,d,o=frame(o);out=[]
    for s in(-1,1):
        for x,y,a,l,t in((.25,-.10,-.35,1.7,2.4),(.25,.12,.45,1.5,-2.6),(.9,-.25,-.9,1.0,3.),(.15,.30,1.1,1.1,-2.8),(1.25,.05,.1,.95,-2.6)):out+=list(curl(c,(e*s,d,o),(x,y),a,l,t,.065,'silver',16,5,.06))
        for x,y,z in((.55,.0,.15),(1.05,-.05,.12),(1.6,-.12,.10),(.45,-.42,.09),(.4,.5,.09)):out+=list(jewel(c+e*s*x+d*y+o*.05,o,z,'silver','crystal'))
    out+=list(jewel(c+o*.08,o,.27,'silver','crystal',(1,1.25),'crystal'))
    for x,l in((0,.95),(.42,.62),(-.42,.62),(.84,.42),(-.84,.42)):q=c+e*x+d*(.42-.10*abs(x)) ;out.append(('silver',tube(np.stack([q,q+d*.22+o*.02]),.020,3)));out+=pear(q+d*.20+o*.02,d+o*.05,l,.115 if x==0 else .085,'crystal','silver')
    for s in(-1,1):
        for x,y,b in((1.15,.28,.5),(1.15,.28,-.6),(1.95,-.05,.15),(.55,.62,1.3)):out.append(leaf(c+e*s*x+d*y,e*s*cos(b)+d*sin(b),o,.42,'silver',.30))
    yield from merged(out);yield cord_(np.stack([onbod(np.linspace(-.5,.5,97),neck(np.linspace(-.5,.5,97))+.10,.23)]).reshape(-1,3),'silver',.035,4,closed=False);u=np.linspace(-.5,.5,161);yield from strung(onbod(u,neck(u)+.21,.215),.040,'crystal',2.4,4)
def straps():
    """Five thin cords rise from the brooch and the edge to a narrow band round the neck."""
    for s in(-1,1):
        for a,b in((.012,.060),(.040,.085),(.090,.112)):
            t=np.linspace(0,1,21);q=onbody(s*(a+(b-a)*t),float(neck(a))+(.42-float(neck(a)))*t,.15);yield from cable(q,'satin',.050,.42,3);yield from merged(jewel(onbody(np.array(s*b),np.array(.42),np.array(.17)),throat(s*b,.42,.17)[1],.075,'silver','crystal'))
    t=np.linspace(0,1,73);yield cord_(onbody(t,.36+0*t,.13),'satin',.085,6,closed=True)
def nape():
    """From the neck a length of satin falls over the back to the waist, open at both sides."""
    k=np.linspace(0,1,27)[:,None];x=np.linspace(-1,1,41)[None];w=.075+.060*ease(k/.45)-.075*ease((k-.62)/.38);f=pleat(TAU*3.2*x*.5+.6*sin(3*k))*(.35+.65*k);p=onbod(.5+w*x,.36+9.2*k,.20+.32*sin(pi*k)*(1-.35*x*x)+.11*f);n=away(p);yield lit(p,'satin',np.clip(.57+.27*f,.05,.95),n=n);yield lit(p-n*.06,'deep',.45,n=-n)
    for j in(0,-1):yield cord_(p[:,j],'satin',.035,4)
    yield from pin(onbod(.5,9.35,.42),np.array([0,0,1.]),.40)
def beads_(side=1):
    """Three strings of silver beads lie loosely round the upper arm."""
    a=np.linspace(0,TAU,81)
    for i in range(3):q=armat(side,a-pi/2,2.55+.55*i+(.34+.08*i)*(.5+.5*sin(a-pi/2)),.13+.03*i);yield from pearlstring(q,.075,'silver',2.0,True);k=np.linspace(0,1,8)[:-1];x=np.stack([np.interp(k,np.linspace(0,1,81),q[:,j]) for j in range(3)],-1);yield from merged([z for v in x for z in jewel(v,unit((v-[5.95*side,0,0])*[1,0,1]),.095,'silver','crystal')])
def earrings():
    for s in(-1,1):yield from chandelier(s,((.45,.0,1),(.95,.0,1),(1.5,.0,1)),'silver','crystal')
parts=dict(skin=bare_skin,under=under,skirt=skirt,drape=drape,bodice=bodice,straps=straps,nape=nape,beads=beads_,earrings=earrings)
parts=shared(parts,dict(satin=('cloths',0),deep=('cloths',1),silver=('trims',0),crystal=('trims',1)))

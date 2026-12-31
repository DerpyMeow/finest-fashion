"""Sunset Cascade (Odette): half amber, half rose. The skirt is short in front, falls long behind and carries ruffles along both edges, dyed from light to deep."""
from .season import *
G=Gown([[9.0,3.25,2.26,2.26],[9.7,3.50,2.42,2.52],[10.6,4.10,2.80,3.00],[12.0,4.85,3.30,3.75],[14.0,5.60,3.95,4.60],[17.0,6.75,4.90,5.85],[20.5,8.10,6.00,7.40],[23.8,9.40,7.05,9.10]],tail=(.9,4.8),wide=(.6,.4,.5))
neck=neckline_(3.75,-1.0,-.6,.35,.30)
LINE=[(0,14.6),(18,14.7),(34,15.6),(52,17.6),(72,20.0),(95,21.9),(125,23.1),(180,23.6)]
_L={}
def layers(g):
    if g not in _L:
        L=_L[g]=Layers(G,g)
        for s,k in((1,'rose'),(-1,'amber')):
            lo,hi=(-.6,181) if s>0 else(-181,.6);P=[(s*a,b) for a,b in LINE];P=[(P[0][0]-s*1.,P[0][1])]+P+[(s*182,23.6)];P=P if s>0 else P[::-1]
            p,_=G.fall(lo,hi,9.7,P,17,.62,.34,221,27,5+s,g,(.006,.006),.16,.95,.05,rise=.5)
            # Between the deep folds the chiffon keeps the fine pleats of the waist. They open and fade on the way down.
            t=np.linspace(0,1,len(p))[:,None];x=np.linspace(0,1,p.shape[1])[None];f=pleat(TAU*(55*x+.12*sin(9*x+3*t)));p=p+away(p)*(.055*f*np.minimum(1,9*t)*(1-.75*t)*np.minimum(1,np.minimum(x,1-x)*40))[...,None];L.s[k]=p;L.c.add(p);L.s[k+'f']=f*(1-.75*t)
    return _L[g]
def dyed(parts):
    """Dyed in one length: the colour of a point depends on how far down the gown it hangs."""
    for k,m in parts:
        if k in('rose','amber'):m.vertices[:,3]=np.clip((m.vertices[:,1]-9.4)/14.4,.02,.98)
        yield k,m
def skirt(grand=0):
    """Two halves of finely pleated chiffon that meet in front and behind, dyed from light to deep."""
    L=layers(grand)
    for k in('rose','amber'):
        p=L.s[k];n=away(p);v=np.clip(shade(p,False,.56)+.13*L.s[k+'f'],.05,.95);yield from dyed([lit(p,k,v,n=n),lit(p-n*.10,k,v*.62,n=-n)]);yield cord_(p[-1]-n[-1]*.05,k+'in',.05,4)
        # Fine gold thread is couched along some folds from the waist down and ends in a bead.
        g=np.random.default_rng(4);o=[]
        for j in range(8,221,14):r=int(g.uniform(9,17));r=min(r,len(p)-6);q=p[1:r,j]+n[1:r,j]*.035;o.append(cord_(q,'gold',.018,3));o.append(('gold',orb(q[-1],[.055]*3,5,3)))
        yield from merged(o)
def calm(a,k=9,times=3):
    """A line of points without its small waves."""
    a=np.asarray(a,float);w=np.ones(k)/k
    for _ in range(times):b=np.pad(a,((k//2,k//2),(0,0)),mode='reflect',reflect_type='odd');a=np.stack([np.convolve(b[:,i],w,'valid') for i in range(a.shape[1])],1)
    return a
def flounce(q,down,m,k,width,count,seed,depth=.30,rows=8,curl=.34,rest=None,open_=1.):
    """A soft ruffle cut on the round. No two folds are alike, the free edge rolls outwards here and there and shows its deeper underside. rest(points): how far they lie above the cloth below."""
    z=np.random.default_rng(seed).uniform(0,TAU,8);L=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()];c=int(count*11)+1;x=np.linspace(0,1,c);I=lambda a:np.stack([np.interp(x*L[-1],L,np.asarray(a)[:,i]) for i in range(3)],-1);C=I(q);D=unit(I(down));N=unit(I(m));T=unit(np.gradient(C,axis=0))
    ph=TAU*(count*x+.36*sin(TAU*x*count*.17+z[0])+.22*sin(TAU*x*count*.29+z[1]));f=.90*sin(ph)+.14*sin(2*ph+z[7]);a=.80+.26*sin(TAU*x*count*.23+z[2])+.12*sin(TAU*x*count*.41+z[3]);w=width(x) if callable(width) else width+0*x;w=w*(1+.14*sin(TAU*x*count*.13+z[4])+.07*sin(TAU*x*count*.31+z[5]));end=ease(np.minimum(1,np.minimum(x,1-x+9*(1-open_))*L[-1]/2.4));w=w*(.12+.88*end)
    t=np.linspace(0,1,rows)[:,None];roll=np.maximum(0,sin(ph*.5+z[6]))**2
    p=C[None]+D[None]*(w*(t-.08*t**4*roll))[...,None]+N[None]*(depth*a*end*(f*.85+.75)*t**1.1+curl*roll*t**3*w*.40)[...,None]+T[None]*(-depth*.38*a*end*cos(ph)*t**1.3)[...,None]
    if rest is not None:
        # What lies too deep is lifted together with its neighbours, so the ruffle stays one smooth sheet.
        need=np.maximum.accumulate(np.maximum(0,.05-rest(p)),0);v=np.max([np.roll(need,i,1) for i in range(-3,4)],0)
        for _ in range(3):v=(np.roll(v,1,1)+2*v+np.roll(v,-1,1))/4
        p=p+N[None]*v[...,None]
    p[...,1]=np.minimum(p[...,1],23.72);v=np.clip(.56+.25*f*a*np.minimum(1,2*t)-.14*(1-t)+.08*roll*t**3,.05,.95);n=normals(p,False);n=n*(1 if (n*N[None]).sum()>0 else -1);flounce.p=p;flounce.n=n
    yield lit(p,k,v,n=n);yield lit(p-n*.04,k+'in',np.clip(.56-.22*f*t+.12*t,.05,.95),n=-n)
def ruffles(grand=0):
    """Ruffles run down the rising edge on each side, one over the other like falling water, and close behind along the hem."""
    L=layers(grand)
    for s,k in((1,'rose'),(-1,'amber')):
        p=L.s[k];n=away(p);r=len(p);c=p.shape[1];R=Cover(G,grand).add(p)
        for j,(back,w,lift,a,b,dp) in enumerate(((15,1.7,.30,.13,.44,.40),(12,1.95,.25,.08,.58,.44),(8,2.05,.19,.03,.76,.46),(4,2.0,.13,.0,1.,.42),(1,1.6,.08,.0,1.,.38))):
            J=np.arange(int(a*c),int(b*c));J=J if s>0 else c-1-J;i=r-1-back;m=unit(calm(n[i,J],13));q=calm(p[i,J],13)+m*(lift+.30);down=unit(unit(calm(p[min(r-1,i+3),J]-p[i-3,J],13))+[0,.55,0]);long=np.linalg.norm(np.diff(q,axis=0),axis=1).sum()
            rest=lambda x:G.land(x,grand)-R.at(x,2)
            yield from dyed(flounce(q,down+m*.16,m,k,(lambda x,w=w:w*(1.10-.22*x)),long*(.74 if j<3 else .66),11*j+(s>0),dp,rest=rest,open_=b<1.));f=flounce.p;yield cord_(f[-1],k+'t',.028,3)
            if j==0:
                # The highest seam disappears under a narrow gathered heading.
                yield from frilled(f[0]+flounce.n[0]*.06,-down.mean(0)+m.mean(0)*.4,k+'t',.24,long*.8,.05,3,.62)
def bodice():
    """A deep V of two gathered halves over a close lining of the same colours."""
    for s,k in((1,'roset'),(-1,'ambert')):
        lo,hi=(0,.5) if s>0 else(-.5,0);yield from ruching(neck,k,lambda t,q:TAU*(16*abs(t)*(1-.1*q)+.25*sin(8*t+3*q)),point=.15,depth=.040,rows=25,cols=81,base=.56,lo=lo,hi=hi,top=-.0)
        y=np.linspace(0,1,37)[:,None];h=.52+(9.35-.52)*y;x=np.linspace(0,1,65)[None]
        for back in(0,1):
            a=np.interp(h,[.5,1.2,4.6,5.2,9.4],[.112,.098,.004,.0,.0] if not back else [.112,.100,.010,.0,.0]);b=np.interp(h,[.5,1.4,2.4,3.1,4.2,9.4],[.190,.176,.180,.215,.25,.25]);t=a+(b-a)*x;t=t if not back else .5-t;f=pleat(TAU*(10.5*x+.16*sin(.9*h+4*x)+.10*sin(2.1*h+9*x)));p=onbod(s*t,h,.26+.05*f*np.minimum(1,8*np.minimum(x,1-x)+.2));n=away(p);yield lit(p,k,np.clip(.56+.26*f,.05,.95),n=n);yield lit((p-n*.05)[:14],k,.38,n=-n[:14])
            for j in(0,-1):yield cord_(p[:,j],k,.045,5)
            q=p[:,0]+n[:,0]*.05;yield from strung(q[1:-2],.036,'gold',2.6,4);yield from stitches(p[2:-1,2]+n[2:-1,2]*.02,n[2:-1,2],'gold',.10,.16,.022)
            if not back:
                yield from merged([z for i in range(-2,3) for z in jewel(p[1,32+8*i]+n[1,32+8*i]*.09,unit(n[1,32+8*i]+[0,-.4,0]),.10 if i else .14,'gold','crystal')])
def sash():
    """Two lengths of the same chiffon, laid in fine folds and twisted once round each other. They cross under a gold sunburst at her left hip and hang down from it."""
    t=np.linspace(-.5,.5,289);u=np.linspace(-1,1,11)[:,None]
    for z in(0,pi):
        w=TAU*7*t+z;y=9.42+.20*sin(w)+u*(.27+.05*cos(w));f=pleat(TAU*(2.2*u+1.1*sin(w*.5)*.4+3.5*t));o=.27+.13*cos(w)+.17*np.sqrt(np.maximum(0,1-u*u))+.030*f;q=onbod(t[None],y,o);v=np.clip(.56+.24*f+.10*cos(w)-.10*abs(u)**3,.05,.95)
        for a,b,k in((0,145,'ambert'),(144,289,'roset')):yield lit(q[:,a:b],k,v[:,a:b],n=away(q[:,a:b]))
    yield from strung(onbod(t[::2],9.42+.10*sin(TAU*7*t[::2]+pi/2),.50),.034,'gold',2.6,4)
    c=onbod(np.array(.135),np.array(9.45),np.array(.62));o=unit(c*[1,0,1]);e=unit(np.cross(o,[0,1.,0]));d=np.array([0,1.,0]);O=jewel(c+o*.06,o,.30,'gold','crystal',(1,1.),'gold')
    for i,b in enumerate(np.arange(16)*TAU/16):O.append(leaf(c-o*.02+(e*cos(b)+d*sin(b))*.20,e*cos(b)+d*sin(b),o,.62 if i%2 else .42,'gold',.20))
    yield from merged(O)
    # Two loose ends of the cloth fall over the skirt.
    for x,l,k,z in((.16,4.0,'ambert',.4),(-.14,3.2,'roset',1.9)):
        h=np.linspace(0,1,21);g=np.linspace(-1,1,13)[None];q=c+o*(-.10+1.15*h**.8+.12*sin(4*h+z))[:,None]+d*(l*h)[:,None]+e*(x*(1+3.2*h)+.14*sin(5*h+z))[:,None];w=(.17+.46*h**.8)[:,None];f=pleat(TAU*(1.6*g+.16*sin(3*h+z)[:,None]));p=q[:,None]+e*(w*g)[...,None]+o*(.09*f*(.4+h[:,None]))[...,None]+d*(.28*h[:,None]**4*(1-abs(g))*1.6)[...,None];n=normals(p,False);n=n*(1 if (n@o).sum()>0 else -1);v=np.clip(.57+.26*f,.05,.95);yield lit(p,k,v,n=n);yield lit(p-n*.05,k,v*.66,n=-n);yield cord_(p[-1],'gold',.030,3);yield from merged([y for i in range(0,13,3) for y in pear(p[-1,i]+[0,.03,0],d,.30,.065,'gold','gold',5)])
def sunray(c,o,size,n=9,open_=1.0):
    """A fan of narrow gold rays round a stone."""
    e,d,o=frame(o,(.1,-1,.05));O=[]
    for i,b in enumerate(np.linspace(-open_*pi/2,open_*pi/2,n)):O.append(leaf(c,e*sin(b)-d*cos(b),o,size*(1. if i%2==0 else .70),'gold',.17))
    return O
def necklace():
    """A fine gold chain, and below it a rising sun with drops that lies on the breastbone."""
    from .season import throat
    s=np.linspace(-1,1,49);y=.55+1.05*(1-abs(s)**1.7);q=onbody(.155*np.sign(s)*abs(s)**.8,y,.13);yield from cable(q,'gold',.036,.4,3);J=[]
    for i in range(4,45,4):
        if abs(i-24)>3:J+=jewel(q[i]+[0,.02,-.02],unit(q[i]*[1,0,1]),.060,'gold','crystal')+pear(q[i]+[0,.08,-.03],[0,1.,0],.24+.012*(20-abs(i-24)),.055,'gold','gold',5)
    c,o=throat(0,1.62,.19)
    e=np.array([1.,0,0])
    for i,b in enumerate(np.linspace(-1.25,1.25,11)):J.append(leaf(c,e*sin(b)+np.array([0,1.,0])*cos(b),o,.92 if i%2 else .62,'gold',.17))
    J+=jewel(c+o*.05,o,.19,'gold','crystal',(1,1),'gold');yield from merged(J)
def earrings():
    """A small half sun with a long gold drop."""
    for s in(-1,1):
        c=np.array([s*4.40,-1.52,-1.95]);O=jewel(c,[s,0,0],.17,'gold','crystal')
        for i,b in enumerate(np.linspace(-1.2,1.2,7)):O.append(leaf(c+[0,.10,0],[0,cos(b),sin(b)],[s,0,0],.46 if i%2==0 else .32,'gold',.20))
        O.append(('gold',tube([c+[s*.03,.1,0],c+[s*.05,.56,0]],.026,4)));O+=pear(c+[s*.05,.52,0],[0,1.,0],.66,.15,'crystal','gold');yield from merged(O)
def armlets(side=1):
    """A wide gold cuff of rays on the upper arm and two narrow bangles at the wrist."""
    a=np.linspace(0,TAU,41)-pi/2
    for y,r in((2.92,.055),(3.50,.055)):yield cord_(armat(side,a,y+0*a,.13),'gold',r,5,closed=True)
    k=np.linspace(0,1,4)[:,None];p=armat(side,a[None],2.95+.52*k,.10+.03*sin(pi*k));yield lit(p,'gold',.55+.2*sin(pi*k)+.08*cos(6*a[None]),closed=True,axis=(5.95*side,0));O=[]
    for i in range(20):x=np.array(a[0]+TAU*i/20);c=armat(side,x,np.array(3.44),np.array(.15));o=unit(c-np.array([5.95*side,c[1],0]));O.append(leaf(c,[0,-1.,0],o,.42,'gold',.24))
    x=np.array(pi/2-pi/2+0.) if side>0 else np.array(pi);c=armat(side,x,np.array(3.2),np.array(.20));o=unit(c-np.array([5.95*side,c[1],0]));O+=jewel(c,o,.19,'gold','crystal',(1,1),'gold');yield from merged(O)
    for y,r in((8.35,.075),(8.72,.05)):yield from cable(armat(side,a,y+.05*sin(a),.12),'gold',r,.5,3,closed=True)
def ornament():
    """A half wreath of gold rays with small stones, worn at the back of her head above the hair."""
    from .atelier import onhead
    O=[];t=np.linspace(-1,1,15)
    for i,x in enumerate(t):
        c=np.array([3.3*x,-5.55-1.15*(1-x*x),6.10-.26*x*x]);b=.95*x;O.append(leaf(c,[sin(b),-cos(b),-.13-.10*abs(x)],[.10*x,-.16,1.],1.25-.35*abs(x) if i%2==0 else .80,'gold',.17))
        if i%2==0:O+=jewel(c+[0,.05,.10],[0,-.05,1.],.12 if i!=7 else .2,'gold','crystal')
    q=np.array([[3.5*x,-5.45-1.15*(1-x*x),6.12-.28*x*x] for x in np.linspace(-1.04,1.04,41)]);yield from cable(q,'gold',.075,.5,4)
    # The teeth of the comb hold it in the hair, so it never hovers over a flat hairstyle.
    for x in(-.75,-.25,.25,.75):
        a=np.array([3.5*x,-5.45-1.15*(1-x*x),6.0-.30*x*x]);yield from cable(np.linspace(a,a+[0,.35,-1.9],6),'gold',.07,.5,4)
    yield from merged(O)
parts=dict(skin=bare_skin,skirt=skirt,ruffles=ruffles,bodice=bodice,sash=sash,earrings=earrings,necklace=necklace,armlets=armlets,ornament=ornament)
parts=shared(parts,dict(rosein=('cloths',0),amberin=('cloths',1),roset=('cloths',2),ambert=('cloths',3),gold=('trims',0),crystal=('trims',1)))

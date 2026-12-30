"""Hair and headpiece. From the brow the hair rises in seven great leaves that sweep up and back like the flames of a torch, the middle one highest. Each leaf is
a dark body under sculpted locks of the house (tresses.strand) that run together in one point. Blades of gold stand in the gaps between them and grow from a
band along the hairline. Behind it a long fall runs down her back, and two slim lengths lie before the shoulders."""
import numpy as np
from numpy import sin,cos,pi
from ..core import Mesh,join,unit,TAU
from ..tresses import strand,textile
from . import measures as M
from .form import ease,bell,curve,sheet,rod,ball,table
from .cloth import polish,facet
from .head import place,surface,line_at
HAIR=dict(color='#74101c',deep='#1a0208',lit='#f0665a')
def picture():return textile('hair',HAIR['color'],res=1008,deep=HAIR['deep'],lit=HAIR['lit'],seed=4,gleam=1.12)
def root(t,off=.25):
    off=np.asarray(off)[...,None] if np.ndim(off) else off
    x,Y,z=surface(np.asarray(t,float),line_at(t));p=np.stack([x,Y,z],-1);return p+unit(np.stack([x,0*x,z],-1))*off
def scalp(t,up,off):
    """A point up centimeters above the hairline, off centimeters over the skin."""
    t=np.asarray([float(t)]);x,Y,z=surface(t,line_at(t)-up);p=np.stack([x,Y,z],-1)+unit(np.stack([x,0*x-1.2,z],-1))*off;return place(p)[0]
# A leaf: the part of the hairline it grows from, the way of its middle, the direction it faces, its half width, its vault and the number of its locks.
LEAVES=[dict(at=(-.34,.34),way=[(0,-5.70,-1.45),(0,-6.85,-.95),(0,-8.15,.15),(0,-9.25,1.75),(0,-9.95,3.55),(0,-10.75,5.35)],o=(0,-.55,-.85),wide=1.10,high=.52,n=9),
    dict(at=(.34,.82),way=[(1.16,-5.35,-1.05),(1.80,-6.35,-.55),(2.36,-7.45,.45),(2.62,-8.40,1.85),(2.50,-9.00,3.45),(2.46,-9.72,4.95)],o=(.80,-.35,-.62),wide=.98,high=.46,n=8),
    dict(at=(.82,1.30),way=[(1.46,-4.55,-.35),(2.12,-5.20,.10),(2.72,-6.02,.95),(3.00,-6.78,2.20),(2.88,-7.30,3.60),(2.92,-7.92,4.90)],o=(.95,-.12,-.35),wide=.80,high=.38,n=7),
    dict(at=(1.30,2.05),way=[(1.44,-3.75,.70),(1.70,-4.20,1.35),(1.92,-4.85,2.25),(1.94,-5.50,3.25),(1.76,-6.00,4.20),(1.66,-6.55,5.10)],o=(1.,.05,.0),wide=.62,high=.28,n=6)]
class Leaf:
    def __init__(self,d,side=1):
        self.d=d;self.side=side;self.q=curve(np.array(d['way'])*[side,1,1],80);t=unit(np.gradient(self.q,axis=0));o=np.array(d['o'])*[side,1,1];o=unit(o-t*(t@o)[:,None]);self.t,self.o,self.e=t,o,np.cross(t,o)
        if (self.e[40]@np.array([1.,0,0]))*1.<0 and side*d['o'][0]==0:self.e=-self.e
        if side*d['o'][0]!=0 and self.e[10,2]<0:self.e=-self.e
    def wide(self,s):return self.d['wide']*np.interp(s,[0,.12,.30,.48,.66,.82,.93,1],[.86,.94,1.,.96,.76,.46,.20,.02])
    def at(self,s,f,lift=0.):
        s=np.atleast_1d(np.asarray(s,float));g=lambda a:np.stack([np.interp(s,np.linspace(0,1,80),x) for x in a.T],1);W=self.wide(s);h=self.d['high']*np.interp(s,[0,.25,.55,1],[.75,1.,.85,.05]);return g(self.q)+g(self.e)*(f*W)[:,None]+g(self.o)*((h*(1-abs(f)**2.2)+lift))[:,None],unit(g(self.o)+g(self.e)*(.75*np.broadcast_to(f,s.shape))[:,None])
    def angle(self,f):
        a,b=self.d['at'];return (a+(b-a)*(f+1)/2)*(1 if a<0 else self.side)
    def lock(self,f,w,end=1.,lift=0.,t=0,col=None,wind=0.,start=0.,flat=.42,sides=7):
        """One lock from the skin into the point of the leaf."""
        # f runs from the front edge of a leaf to its back edge, whichever way its middle faces.
        a=self.angle(f if self.d['at'][0]<0 else f);s=np.linspace(.10,end,9);P,O=self.at(s,f*(1-.0*s),lift);P=P+self.e[(s*79).astype(int)]*(wind*np.sin(pi*s))[:,None]
        p=[scalp(a,-.15,-.10),scalp(a,.75,.32+lift*2)] if start==0 else [];q=curve(np.vstack([*[x[None] for x in p],P]),44);k=np.linspace(0,1,44);o=np.stack([np.interp(k,np.linspace(0,1,9),x) for x in O.T],1);sk=np.linspace(0,end,len(k))
        W=w*np.interp(k,[0,.05,.16,.40,.62,.80,.93,1],[.42,.86,1.,1.06,.94,.66,.30,.02]);return strand(q,W,t,flat,sides,out=o,col=col,shine='along',step=.30)[1]
def leaves():
    r=np.random.default_rng(21);out=[];deep=[]
    for i,d in enumerate(LEAVES):
        for side in((1,) if i==0 else(1,-1)):
            L=Leaf(d,side);n=d['n'];s=np.linspace(.0,.97,24)
            # The dark body closes the leaf from below.
            f=np.linspace(-1,1,13);top=np.stack([L.at(s,x*.96,-.10)[0] for x in f],1);base=np.array([scalp(L.angle(x),.5,-.05) for x in f])[None];top=np.concatenate([base,top]);low=top-np.concatenate([L.o[:1]*0,L.o[(s*79).astype(int)]])[:,None]*(.42*d['high']+.55*L.wide(np.r_[0,s])[:,None]*(1-f[None]**2)**.5)[...,None]
            deep.append(under(top));deep.append(under(low))
            for j in range(n):
                f=-1+2*(j+.5)/n;f+=r.normal()*.03;b=1-abs(f);out.append(L.lock(f,d['wide']/n*1.42*r.uniform(.86,1.16),1-.20*abs(f)**1.5-r.uniform(0,.07),.02+.05*(j%2),0 if j%3 else 1))
            # Narrow locks over them, and two that break out of the outline.
            for j in range(max(2,n//3)):out.append(L.lock(r.uniform(-.7,.7),.085,r.uniform(.80,1.),.13,0,wind=r.uniform(-.20,.20),flat=.6,sides=5))
            for f in(-.97,.97):out.append(L.lock(f,.075,r.uniform(.66,.86),.02,1,wind=.16*f,flat=.6,sides=5))
    return deep,out
def under(p):
    """Skin of the dark bodies: the deep half of the hair picture."""
    m=sheet(p,.12,u=np.linspace(.52,.66,p.shape[1])[None]);return m
def rear():
    """The hair of the nape is combed up under the leaves and closes the back of the head."""
    out=[];r=np.random.default_rng(9)
    for i in range(15):
        a=pi+(i-7)*.175;x=sin(a);P=[scalp(a,-.2,-.12),scalp(a,1.4,.30),scalp(a,4.0,.75),scalp(a,7.2,1.1)*[1,1,1]+[0,-.05,.10],np.array([x*.95+.0,-5.55,1.75+.35*cos(a)*-1]),np.array([x*.70,-6.35,2.55]),np.array([x*.40,-7.0,3.3])];q=curve(np.array(P),40);o=unit(np.stack([x*np.ones(40),0*np.ones(40)-.1,-cos(a)*np.ones(40)],1));out.append(strand(q,.30*np.array([.5,1,1.1,1.1,1.05,.9,.6,.1]),1 if i%2 else 0,.40,6,out=o,shine='along')[1])
    t=np.linspace(-pi,pi,49);k=np.linspace(0,1,14);g=np.array([[scalp(x,h*9.6*ease(np.array(1.)),.10+.25*h) if h<.55 else (1-(h-.55)/.45)*scalp(x,5.3,.24)+((h-.55)/.45)*np.array([.0,-6.1,.9]) for x in t] for h in k]);return out,[under(g)]
def fall():
    """The long fall: from the back of the head out over the gap of the collar and down to the hips, in broad waves that end in points."""
    r=np.random.default_rng(8);out=[]
    for layer,(m,w0,back,low) in enumerate(((7,.52,.0,9.8),(8,.40,.24,8.8),(6,.24,.44,7.4))):
        for i in range(m):
            f=(i+.5)/m*2-1;j=r.uniform(-1,1);x0=1.22*f;x1=1.02*f;x2=1.66*f+.1*j;x3=1.20*f+.25*j;x4=.55*f+.35*j;end=low+2.6*(1-abs(f))+.9*j
            P=[[x0*.45,-7.0,2.35-.3*f*f],[x0*.95,-5.7,2.60-.62*f*f+back*.6],[x0*1.14,-4.3,2.62-.68*f*f+back],[x1*1.1,-2.3,2.35-.45*f*f+back],[x1*1.05,.1,2.80-.2*f*f+back],[x2*.90,2.0,3.05-.15*f*f+back],[x2,4.3,2.65+back-.15*f*f],[x2*.98,6.4,2.55+back],[x3,(6.4+end)/2+.4,2.95+back+.2*j],[x4,end,3.0+back+.35*j]]
            q=curve(P,64);s=np.linspace(0,1,64);q[:,0]+=(.24+.08*layer)*sin(TAU*2.0*s+.8*f+layer*1.9)*ease(s*2-.2);q[:,2]+=.14*sin(TAU*1.5*s+layer)*s;o=unit(np.stack([.40*f+0*s,-.05+0*s,1+0*s],1));out.append(strand(q,w0*r.uniform(.85,1.12)*np.array([.35,1,1.05,1.0,1.08,1.1,1.0,.80,.46,.02]),1 if layer==0 else 0,.40,7,out=o,shine='along',twist=.35*j)[1])
    return out
def lengths():
    """Slim lengths that leave the leaves at the temples, pass before the ears and lie on the breast in one long wave."""
    out=[]
    for side in(-1,1):
        for i,(dx,w,end,p) in enumerate(((0,.190,5.0,0),(.16,.115,3.7,1.),(-.13,.090,4.2,2.))):
            P=[[1.16,-4.15,-.62],[1.36+.3*dx,-3.45,-.72],[1.33+.5*dx,-2.3,-.62],[1.12+dx,-.8,-.66],[1.16+dx,.6,-1.10],[1.42+dx,2.0,-2.02],[1.46+dx,3.3,-2.52],[1.20+dx*.4,end,-2.36]];q=curve(np.array(P)*[side,1,1],60);s=np.linspace(0,1,60);q[:,0]+=side*(.05+.13*s)*sin(TAU*1.8*s+p);out.append(strand(q,w*np.array([.35,1,1.06,1,1.05,1.12,1.05,.72,.03]),0 if i!=1 else 1,.46,7,out=unit(np.array([side*.45,0,-1.])),shine='along',twist=side*.4)[1])
        # Two short wisps over the temple, so the hairline is not a line.
        for x,y,w in((1.34,-2.35,.046),):q=curve(np.array([[1.16,-4.35,-.80],[1.36,-3.85,-.92],[x+.12,(y-3.6)/2-.2,-.98],[x-.02,y,-1.02]])*[side,1,1],26);out.append(strand(q,w*np.array([.4,1,1.05,.8,.03]),0,.6,5,out=unit(np.array([side*.6,0,-1.])),shine='along')[1])
    return out
def coiffure():
    deep,a=leaves();b,c=rear();yield 'hair',join(deep+c);yield 'hair',join(a+b)
    yield 'locks',join(fall());yield 'locks',join(lengths())
def spear(q,o,w,thick=.40,seams=True):
    """A blade of gold with a ridge along its middle and a hollow on either side: broad below the middle, needle sharp at its end."""
    q=np.asarray(q,float);s=np.linspace(0,1,len(q));t=unit(np.gradient(q,axis=0));o=unit(o-t*(o*t).sum(-1,keepdims=True));e=np.cross(t,o);W=w*np.interp(s,[0,.12,.34,.60,.85,1],[.42,.66,1.,.72,.30,.01]);a=np.array([-1,-.80,-.40,0,.40,.80,1,.6,-.6,-1]);z=np.array([.0,.50,.06,.95,.06,.50,0,-.35,-.35,0])*thick
    p=q[:,None]+W[:,None,None]*(a[None,:,None]*e[:,None]+z[None,:,None]*o[:,None]);return sheet(p,.5,closed=True)
def headpiece():
    """A band along the hairline, a small lancet window over the brow and seven blades between the leaves."""
    out=[];gems=[]
    t=np.linspace(-1.30,1.30,121);r=root(t,.62+.25*ease((abs(t)-.55)/.5));r[:,1]+=-.10+.78*np.exp(-(t/.095)**2);b=place(r);o=unit(np.stack([sin(t),0*t-.15,-cos(t)],1));e=[0,1.,0]
    out.append(rod(b,[.03,.075,.085,.075,.03],8,.75,up=o));out.append(rod(b+[0,-.20,0]-o*.02,[.02,.036,.036,.02],5))
    for i in range(6,115,4):
        if abs(t[i])>.13:out.append(ball(b[i]+o[i]*.03+[0,-.10,0],.036,7,4))
    # Window: two lancets and a round light in a pointed frame, one behind the other.
    c=b[60];lean=unit(np.array([0,-1.,.02]));n=unit(np.array([0,-.02,-1.]));f=lambda x,y,z=0.:c+n*.14+np.array([1.,0,0])*x+lean*y+n*z
    def arch(w,h,base,x0=0.,k=16):
        s=np.linspace(0,1,k);l=[(x0-w*(1-u**2.1),base+h*u**.92) for u in s];return l+[(2*x0-x,y) for x,y in l[-2::-1]]
    for w,h,z,q in((.52,1.75,.02,.058),(.40,1.44,.08,.030)):out.append(rod(np.array([f(x,y,z) for x,y in arch(w,h,.02)]),q,6))
    for x0 in(-.19,.19):out.append(rod(np.array([f(x,y,.05) for x,y in arch(.165,.74,.06,x0,10)]),.026,5))
    k=np.linspace(0,TAU,21);out.append(rod(np.array([f(.150*sin(a),1.02+.150*cos(a),.07) for a in k]),.028,6,closed=True));gems.append(ball(f(0,1.02,.05),.095,10,6))
    p=np.array([[f(x*.92,y,-.03) for x,y in arch(.50,1.70,.02)],[f(x*.05,.05+(y-.05)*.9,-.05) for x,y in arch(.50,1.70,.02)]]);back=sheet(p,.10,toward=c+np.array([0,0,3.]))
    out.append(spear(np.array([f(0,1.72+u,.0) for u in np.linspace(0,.95,9)]),np.broadcast_to(n,(9,3)),.075))
    out.append(rod(curve([c,c+[0,.10,-.03],c+[0,.18,-.02]],8),[.05,.035,.02],6));gems.append(drop(c+[0,.33,-.01],.075,.155))
    # Blades: they leave the band where two leaves part, stand clear of the hair and follow its sweep.
    for i,(a,w,h) in enumerate(((.34,.150,1.0),(.82,.135,.94),(1.30,.115,.86))):
        A,B=Leaf(LEAVES[i]),Leaf(LEAVES[i+1]);s=np.linspace(.12,.84*h,10);pa,oa=A.at(s,1.,0.);pb,ob=B.at(s,-1.,0.);m=(pa+pb)/2;oo=unit(oa+ob);m=m+oo*(.16+.20*np.sin(pi*s))[:,None];q=curve(np.vstack([place(root(np.array([a]),1.0))[0],m,m[-1]+unit(m[-1]-m[-2])*.55+[0,-.18,0]]),34);oq=np.stack([np.interp(np.linspace(0,1,34),np.linspace(0,1,10),x) for x in oo.T],1)
        for side in(1,-1):g=[side,1,1];out.append(spear(q*g,oq*g,w));gems.append(ball(q[3]*g+oq[3]*g*.09,.062,8,5))
    yield 'gold',polish(join(out));yield 'garnet',facet(join(gems));yield 'velvet',back
def drop(c,w,h,axis=(0,-1.,0)):
    """A stone cut like a drop."""
    u=unit(np.asarray(axis,float));s=np.linspace(-1,1,11);r=w*np.sqrt(np.clip(1-s**2,0,1))*np.where(s>0,1-.45*s,1);r[-1]=r[0]=.004;return rod(np.asarray(c)+u*(s*h)[:,None],r,9)
def earrings():
    """A small crescent at the lobe, a long blade below it and a garnet at its end."""
    out=[];g=[]
    for s in(-1,1):
        e=place(np.array([s*6.70,16.35,-.62]));k=np.linspace(-2.2,2.2,18);q=e+np.stack([0*k,.17+.17*cos(k),.17*sin(k)],1);out.append(rod(q,.040*np.sqrt(np.clip(1-(k/2.3)**2,.05,1))*1.6,6));out.append(ball(e,.045,7,4));q=curve([e+[0,.34,0],e+[0,.95,0],e+[0,1.65,0]],12);out.append(rod(q,[.022,.066,.026],6,.45,up=(s*1.,0,0)));g.append(drop(e+[0,1.86,0],.078,.18));out.append(ball(e+[0,2.09,0],.028,7,4))
    yield 'gold',polish(join(out));yield 'garnet',facet(join(g))

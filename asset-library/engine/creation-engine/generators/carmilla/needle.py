"""Her embroidery: gold thread laid in satin stitch on an open ground, with garnets. Drawn as pictures with holes and worn a hair above the cloth.

border: thorned stems that run in waves between two cords, one repeat. emblem: the great device on the train, a lancet window whose rays become wings of thorn.
stomacher: the front of the bodice, the same stems rising to a crescent."""
import numpy as np
from numpy import sin,cos,pi
from ..core import TAU,unit
from ..materials import rgb
from .form import ease,bell,curve,sheet,normals
GOLD=('#2a1a0a','#6b4a1e','#b58a44','#e6c884','#fff3cf')
class Canvas:
    def __init__(self,w,h,scale):self.w,self.h,self.k=w,h,scale;y,x=np.mgrid[:h,:w]+.5;self.x,self.y=x/scale,y/scale;self.c=np.zeros((h,w,3))+rgb(GOLD[1]);self.a=np.zeros((h,w))
    def lay(self,ink,color):self.c=np.where((ink>0)[...,None],self.c*(1-ink[...,None])+color*ink[...,None],self.c);self.a=np.maximum(self.a,ink)
    def stroke(self,pts,width,n=40,stops=GOLD,stitch=9.,tilt=.6,shift=(0,0)):
        """A line of satin stitch. width: half widths along it."""
        q=curve(pts,n)+shift;t=np.linspace(0,1,n);w=np.interp(t,np.linspace(0,1,len(np.atleast_1d(width))),np.atleast_1d(width));p=w.max()+3/self.k
        i0,i1=(max(0,int((q[:,1].min()-p)*self.k)),min(self.h,int((q[:,1].max()+p)*self.k)+1));j0,j1=(max(0,int((q[:,0].min()-p)*self.k)),min(self.w,int((q[:,0].max()+p)*self.k)+1))
        if i0>=i1 or j0>=j1:return
        X,Y=self.x[i0:i1,j0:j1],self.y[i0:i1,j0:j1];best=np.full(X.shape,9e9);S=np.zeros(X.shape);L=np.zeros(X.shape);l=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()];W=np.zeros(X.shape)+1e-6
        for k in range(n-1):
            d=q[k+1]-q[k];m=max(1e-9,d@d);f=np.clip(((X-q[k,0])*d[0]+(Y-q[k,1])*d[1])/m,0,1);ex,ey=X-q[k,0]-f*d[0],Y-q[k,1]-f*d[1];r=np.hypot(ex,ey);g=w[k]+(w[k+1]-w[k])*f;b=(r-g)<best;best=np.where(b,r-g,best);sgn=np.sign(ex*d[1]-ey*d[0]);S=np.where(b,sgn*r/np.maximum(g,1e-6),S);L=np.where(b,l[k]+f*np.sqrt(m),L);W=np.where(b,g,W)
        s=np.clip(S,-1,1);dome=np.sqrt(np.clip(1-s*s,0,1));thread=.5+.5*cos(TAU*stitch*(L+tilt*s*W));light=np.clip(.30+.42*dome+.24*s*-1*.6+.16*(thread-.5)*2*np.clip(W*self.k/3,0,1),0,1)
        k=np.linspace(0,1,len(stops));c=np.array([rgb(z) for z in stops]);col=np.stack([np.interp(light,k,c[:,z]) for z in range(3)],-1);ink=np.zeros((self.h,self.w));ink[i0:i1,j0:j1]=np.clip(.5-best*self.k,0,1);C=np.zeros((self.h,self.w,3));C[i0:i1,j0:j1]=col;self.lay(ink,C)
    def stone(self,x,y,r,tall=1.):
        dx,dy=(self.x-x)/r,(self.y-y)/(r*tall);d=np.hypot(dx,dy);self.stroke([(x+r*1.18*cos(a),y+r*tall*1.18*sin(a)) for a in np.linspace(0,TAU,17)],r*.24,48);c=rgb('#5a0713')+(rgb('#d8283c')-rgb('#5a0713'))*np.clip(.5+.6*dy,0,1)[...,None];c=c+(255-c)*(.85*np.exp(-((dx+.30)/.24)**2-((dy+.36)/.20)**2))[...,None];self.lay(np.clip((1-d)*r*self.k+.5,0,1),c)
    def crescent(self,x,y,r,turn=0.,w=.24):
        a=np.linspace(-2.25,2.25,25)+turn;self.stroke([(x+r*sin(q),y+r*cos(q)) for q in a],r*w*np.sqrt(np.clip(1-(np.linspace(-1,1,13))**2,.004,1))*1.3,48)
    def curl(self,x,y,r,turn,hand=1,w=.05,turns=1.25,leafs=True):
        """A tendril that rolls up, with thorns on its outside."""
        k=np.linspace(0,1,26);a=turn+hand*TAU*turns*k**.85;R=r*(1-k)**.8;c=np.stack([x+R*cos(a),y+R*sin(a)],1);self.stroke(c,w*np.array([1.,1.05,.95,.8,.6,.5]),52)
        self.stone(*c[-1],w*1.25) if r>.42 else None
        if leafs:
            for i in(3,7,11):d=c[i]-[x,y];d=d/max(1e-6,np.hypot(*d));t=(c[i+1]-c[i])/np.hypot(*(c[i+1]-c[i]));self.stroke([c[i],c[i]+d*r*.16+t*r*.10,c[i]+d*r*.26+t*r*.30],w*np.array([1.,.7,.05]),10)
    def picture(self):
        c=self.c.copy();a=self.a;known=a>.02
        for _ in range(4):
            # Color runs a little beyond the thread, so no dark seam shows at its edge.
            k=[np.roll(known,s,x) for s,x in((1,0),(-1,0),(1,1),(-1,1))];v=[np.roll(c,s,x) for s,x in((1,0),(-1,0),(1,1),(-1,1))];n=sum(z.astype(float) for z in k);m=(~known)&(n>0);c[m]=(sum(z[...,None]*q for z,q in zip(k,v))/np.maximum(n,1)[...,None])[m];known=known|m
        return np.dstack([c,a*255]).clip(0,255).astype('uint8')
def border(res=512):
    """One repeat of 4 pixels by 2, seamless along x."""
    C=Canvas(res,res//2,res/4.)
    for o in(-4.,0.,4.):
        s=(o,0)
        for y,w in((.10,.040),(1.90,.040),(1.77,.018),(.23,.018)):C.stroke([(-.2,y),(2,y),(4.2,y)],w,16,shift=s) if o==0 else None
        x=np.linspace(0,4,17);C.stroke([(q,1.-.34*sin(TAU*q/4)) for q in x],.050,64,shift=s)
        for x0,y0,up in((1.,.66,1),(3.,1.34,-1)):
            C.curl(x0+o+.10,y0+up*.52,.40,-pi/2*up,up,.042);C.stroke([(x0-.55+o,y0+up*.10),(x0-.72+o,y0-up*.10),(x0-.70+o,y0-up*.34)],[.04,.055,.004],14)
            C.stroke([(x0+.55+o,y0+up*.08),(x0+.72+o,y0-up*.12),(x0+.98+o,y0-up*.24)],[.04,.050,.004],14);C.stroke([(x0+o,y0),(x0+.05+o,y0-up*.16),(x0+o,y0-up*.36)],[.035,.075,.004],12)
        for x0,y0 in((0.,1.),(2.,1.)):C.stone(x0+o,y0,.105,1.35)
    return C.picture()
def emblem(res=1024):
    """The device of the train, 16 by 16 pixels, seen with its point towards her."""
    C=Canvas(res,res,res/16.);m=8.
    for g in(-1,1):
        X=lambda x:m+g*x
        # Wings: five long ribs that open like a hand, webbed with thorn.
        for i,(x,y,b) in enumerate(((2.2,1.0,-.6),(4.5,1.9,-.9),(6.3,3.7,-1.0),(7.2,6.2,-.9),(7.0,9.0,-.5))):
            C.stroke([(X(.55),8.3+.28*i),(X(.4*x+.5),8.2+.4*(y-8.2)+b),(X(.8*x),8.2+.8*(y-8.2)+b*.4),(X(x),y)],[.13,.12,.09,.012],50)
            for t in(.38,.62):px,py=.55+t*(x-.55),8.3+t*(y-8.3)+b*.95*sin(pi*t);C.stroke([(X(px),py),(X(px+.26),py+.10),(X(px+.40),py+.46)],[.06,.05,.004],10)
        e=[(2.2,1.0),(4.5,1.9),(6.3,3.7),(7.2,6.2),(7.0,9.0)]
        for a,b in zip(e[:-1],e[1:]):c=((a[0]+b[0])/2*.80,8.2+((a[1]+b[1])/2-8.2)*.78);C.stroke([(X(a[0]),a[1]),(X(c[0]),c[1]),(X(b[0]),b[1])],[.02,.062,.02],30)
        for x,y,r,t,h in((2.6,10.4,1.05,-2.2,1),(4.6,11.0,.85,-2.3,1),(2.0,12.8,.80,-2.0,1),(3.75,4.6,.50,1.2,-1),(5.0,6.6,.52,1.6,-1),(1.75,3.4,.42,1.0,-1)):C.curl(X(x),y,r,t if g>0 else pi-t,h*g,.078 if r>.6 else .055)
        C.stroke([(X(.3),9.6),(X(1.3),9.2),(X(2.1),9.4)],[.10,.09,.05],24);C.stroke([(X(1.7),10.6),(X(3.2),12.0),(X(4.3),11.8)],[.05,.08,.03],24);C.stroke([(X(.2),12.2),(X(.9),12.0),(X(1.5),12.1)],[.07,.08,.04],20)
        C.stroke([(X(6.9),9.1),(X(5.9),11.3),(X(4.0),13.1),(X(1.6),14.6),(X(.0),15.7)],[.02,.07,.08,.07,.02],60);C.stroke([(X(6.55),9.4),(X(5.6),11.1),(X(3.8),12.8),(X(1.5),14.2),(X(.0),15.2)],[.01,.028,.03,.028,.01],60)
    # The lancet window in the middle.
    def arch(w,h,b,r,x0=0.):
        s=np.linspace(0,1,14);l=[(m+x0-w*(1-u**2.1),b-h*u**.92) for u in s];C.stroke(l+[(2*(m+x0)-x,y) for x,y in l[-2::-1]],r,60)
    for w,h,r in((1.25,7.4,.12),(.98,6.6,.045)):arch(w,h,10.6,r)
    for x0 in(-.45,.45):arch(.40,2.9,10.4,.065,x0)
    C.crescent(m,5.9,.62,0.,.26);C.stone(m,5.75,.24,1.35);C.stroke([(m,3.2),(m,1.8),(m,.25)],[.09,.12,.006],24);C.stroke([(m,10.6),(m,12.6),(m,15.6)],[.10,.13,.008],40)
    for y,r in((11.6,.16),(12.9,.20),(14.1,.15)):C.stone(m,y,r,1.4)
    return C.picture()
def stomacher(res=1024):
    """2.4 pixels wide, 9.6 long. The picture is squeezed onto a square."""
    C=Canvas(res//2,res*2,res/4.8);m=1.2
    for g in(-1,1):
        X=lambda x:m+g*x
        C.stroke([(X(.02),9.35),(X(.34),8.1),(X(.10),6.9),(X(.42),5.6),(X(.18),4.2),(X(.62),3.0),(X(.86),1.4),(X(.98),.35)],[.012,.036,.045,.05,.05,.05,.045,.012],110)
        for x,y,r,t,h in((.62,6.9,.24,2.6,1),(.60,4.75,.30,2.7,1),(.66,2.1,.26,-2.6,-1),(.42,8.2,.16,2.4,1)):C.curl(X(x),y,r,t if g>0 else pi-t,h*g,.036,1.15)
        for y in(1.2,2.5,3.6,5.2,6.3,7.5):x=np.interp(y,[.35,1.4,3.,4.2,5.6,6.9,8.1],[.98,.86,.62,.18,.42,.10,.34]);C.stroke([(X(x),y),(X(x-.10),y-.10),(X(x-.13),y-.32)],[.03,.045,.003],10)
    C.crescent(m,3.35,.30,0.,.26);C.stone(m,3.28,.12,1.35)
    for y,r in((5.0,.075),(6.0,.085),(7.35,.065)):C.stone(m,y,r,1.5)
    C.stroke([(m,2.85),(m,1.9),(m,.75)],[.03,.055,.003],24);p=C.picture();return p[::1].reshape(res*2,res//2,4)
def strip(q,n_,edge,width,tiles,per=9,across=4,lift=.05,gap=.10,flip=False):
    """Lays the border on a cloth. q: rows and columns of the cloth, running away from the edge along the first axis; edge: which columns; width along the edge."""
    s=np.linspace(0,1,tiles*per+1);j=np.linspace(edge[0],edge[1],2000);fj=lambda a:np.stack([np.interp(j,np.arange(q.shape[1]),a[0,:,k]) for k in range(3)],1);E=fj(q);l=np.r_[0,np.linalg.norm(np.diff(E,axis=0),axis=1).cumsum()];at=np.interp(s*l[-1],l,j);w=np.interp(s,np.linspace(0,1,np.size(width)),np.atleast_1d(width));P=[];N=[]
    for a,W in zip(at,w):
        i=int(min(a,q.shape[1]-2));f=a-i;c=q[:,i]*(1-f)+q[:,i+1]*f;m=n_[:,i]*(1-f)+n_[:,i+1]*f;l=np.r_[0,np.linalg.norm(np.diff(c,axis=0),axis=1).cumsum()];d=gap+W*np.linspace(0,1,across+1);P.append(np.stack([np.interp(d,l,c[:,k]) for k in range(3)],1));N.append(np.stack([np.interp(d,l,m[:,k]) for k in range(3)],1))
    P=np.array(P).transpose(1,0,2);N=unit(np.array(N).transpose(1,0,2));P=P+N*lift;out=[]
    for t in range(tiles):c=slice(t*per,t*per+per+1);out.append(sheet(P[:,c],(1-np.linspace(0,1,across+1) if not flip else np.linspace(0,1,across+1))[:,None],np.linspace(0,1,per+1)[None],n=N[:,c]))
    return out

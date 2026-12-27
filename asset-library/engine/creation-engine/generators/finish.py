"""Dressmaker's finishing for every outfit: laced backs, gathered waists, drapery with real folds, pocket flaps and pleats.

Nothing here knows an outfit. Every function asks for a surface, a function that returns points of the garment it is sewn to:
surface(turn, height, off), turn 0 in front, .25 at her left, .5 behind."""
import numpy as np
from numpy import sin,cos,pi
from .core import TAU,Mesh,grid,unit,tube,orb
from .atelier import frame,bow,twosided
from .couturiere import pleat,uv,shift
from .empress import bell,ease
from .accused import torso

class Relief:
    """The outer surface of finished meshes by angle and height, for garments that have no formula."""
    N=360;Y0=-1.5;DY=.1;ROWS=258
    def __init__(self,meshes,smooth=1):
        h=np.zeros((self.ROWS,self.N));s=np.linspace(0,1,7)
        for m in meshes:
            p=m.vertices[m.faces][:,:,:3]
            for a in s:
                for b in s:
                    q=(p[:,0]*(1-a)+p[:,1]*a)*(1-b)+(p[:,3]*(1-a)+p[:,2]*a)*b;i=np.round((q[:,1]-self.Y0)/self.DY).astype(int);ok=(i>=0)&(i<self.ROWS);j=np.round(np.arctan2(q[:,0],-q[:,2])/TAU*self.N).astype(int)%self.N
                    np.maximum.at(h,(i[ok],j[ok]),np.hypot(q[:,0],q[:,2])[ok])
        for _ in range(60):
            if (h>0).all():break
            n=np.maximum.reduce([np.roll(h,1,1),np.roll(h,-1,1),np.vstack([h[1:],h[-1:]]),np.vstack([h[:1],h[:-1]])]);h=np.where(h>0,h,n)
        for _ in range(smooth):h=np.maximum(h,(np.roll(h,1,1)+np.roll(h,-1,1)+2*h)/4)
        self.h=h
    def __call__(self,turn,y,off=0):
        turn,y,off=np.broadcast_arrays(np.asarray(turn,float),np.asarray(y,float),np.asarray(off,float));a=(turn%1)*self.N;j=a.astype(int)%self.N;f=a-np.floor(a);k=(j+1)%self.N
        b=np.clip((y-self.Y0)/self.DY,0,self.ROWS-1.01);i=b.astype(int);g=b-i;h=self.h;r=(h[i,j]*(1-f)+h[i,k]*f)*(1-g)+(h[i+1,j]*(1-f)+h[i+1,k]*f)*g+off
        return np.stack([r*sin(TAU*turn),y,-r*cos(TAU*turn)],-1)

def level(m,v):m.vertices[:,4]=np.clip(v,.04,.96).ravel();return m
def facing(p):
    """A sheet whose front looks away from the body."""
    m=grid(p);return m if (m.vertices[:,5:]*(np.asarray(p)*[1,0,1]).reshape(-1,3)).sum()>0 else grid(p,reverse=True)
def laced(surface,y0,y1,cloth,inner,cord,eye,wide=(.020,.030),rows=7,edge=None,tie=.62,off=.05,seed=0,placket=.030,middle=.5):
    """A closing laced over a covered gap. wide: half its width above and below, as shares of a turn. edge: material of the corded border."""
    y=np.linspace(y0,y1,21)[:,None];w=np.interp(y,[y0,y1],wide);k=np.linspace(-1,1,9)[None]
    yield inner,level(facing(surface(middle+w*k*1.12,y+0*k,off-.02)),.34+.10*cos(pi*k)+0*y)
    for s in (-1,1):
        k=np.linspace(0,1,6)[None];p=surface(middle+s*(w+placket*k),y+0*k,off+.07*np.sqrt(np.clip(1-(2*k-1)**2,0,1))**.7);yield cloth,level(facing(p),.52+.20*sin(pi*k)+0*y)
        for e in ((0,-1) if edge else ()):yield edge,uv(tube(p[:,e]+unit(p[:,e]*[1,0,1])*.02,.032,4),None,(.4,.9))
    h=np.linspace(y0+.35,y1-.30,rows);t=np.interp(h,[y0,y1],wide)+placket*.42;hole={}
    for i in range(rows):
        for s in (-1,1):
            c=surface(middle+s*t[i],h[i],off+.09);hole[i,s]=c;o=unit(c*[1,0,1]);e=unit(np.cross([0,1.,0],o));a=np.linspace(0,TAU,9);yield eye,uv(tube(c+np.cos(a)[:,None]*e*.085+np.sin(a)[:,None]*np.array([0,.085,0]),.030,4,closed=True),None,(.4,.95))
    for i in range(rows-1):
        for s in (-1,1):
            a,b=hole[i,s],hole[i+1,-s];o=unit((a+b)*[1,0,1]);u=np.linspace(0,1,7)[:,None];yield cord,uv(tube(a*(1-u)+b*u+o*(.05+(.10 if (s>0)==(i%2==0) else .04)*sin(pi*u)),.044,5,.7),None,(.35,.9))
    yield cord,uv(tube(np.stack([hole[0,-1],(hole[0,-1]+hole[0,1])/2+unit(hole[0,1]*[1,0,1])*.06,hole[0,1]]),.044,5,.7),None,(.35,.9))
    if tie:
        c=surface(middle,y1-.18,off+.18);yield from bow(c,frame([0,-.05,np.sign(c[2])]),tie,.26,cord,.18,((-.24,1.5,.09),(.28,1.9,.09)),.05,seed,None,.2,11,4)
def heading(G,cover,lo,hi,count,mat,top=9.35,drop=1.0,over=.34,depth=.17,base=.58,rows=6,grand=0,flare=.10):
    """The gathered top of a drapery, drawn into small round pleats. It closes the seam between a bodice and whatever stands out below it."""
    s=np.linspace(0,1,count*6+1)[None];t=np.linspace(0,1,rows)[:,None];a=(lo+(hi-lo)*s)/360;ph=TAU*count*s+.5*sin(9*s);f=.5+.5*pleat(ph);y=top+drop*t+.05*sin(3*ph)*t
    side=ease(np.minimum(1,np.minimum(s,1-s)/.05));o=over+depth*f*(.55+.45*t)*side-.24*(t==0);k=ease((y-9.45)/.55)[...,None];y,o=np.broadcast_arrays(y,o)
    p=torso(a+0*y,np.minimum(y,9.9),o)*(1-k)+cover.rest(G.surface(a+0*y,np.maximum(y,9.72),.05+depth*f*side+flare*t,grand),.06+depth*.3)*k;p[...,1]=y
    for name,m in twosided(p,mat,np.clip(base-.24+.36*f+.08*t,0,1),.03):yield name,m
def pouf(G,lo,hi,top,line,count,lift=1.3,deep=.42,seed=0,grand=0,rows=23,belly=1.,tuck=.9,scallop=None,ends=(.05,.05)):
    """Silk gathered above and drawn in again below, so it stands out in between like a cushion of air.

    The pleats run from one gathering to the other. They are deep where they are held and open out where the cloth is free. scallop: how many
    times the lower edge is caught up; long soft creases hang between those places."""
    from .tailor import along
    z=np.random.default_rng(seed).uniform(0,TAU,6);s=np.linspace(0,1,count*8+1)[None];t=np.linspace(0,1,rows)[:,None];a=lo+(hi-lo)*s;y1=along(line,a);ph=TAU*count*(s+.010*sin(TAU*2*s+z[0])+.006*sin(TAU*5*s+z[1]))+.25*sin(TAU*1.5*s+z[2])*t
    n=scallop or max(2,count//4);u=(s*n)%1;hang=sin(pi*u)**.8
    held=np.exp(-(t/.26)**2)+.75*np.exp(-((1-t)/.22)**2)*(1-.55*hang);fold=pleat(ph)*(.80+.25*sin(TAU*1.7*s+z[3]));sag=pleat(TAU*(2.6*t-.9*hang*t)+z[4])*hang*sin(pi*t)**1.2
    y=top+(y1-top)*t**.96+.30*hang*t**2;swell=sin(pi*np.clip(t,0,1)**.78)**.75;side=ease(np.minimum(1,s/ends[0]))*ease(np.minimum(1,(1-s)/ends[1])) if ends[0] else 1
    o=.10+(lift*swell*(.80+.28*hang*belly)+deep*fold*(.28+.72*np.clip(held,0,1))*ease(t/.05)+deep*.42*sag)*side;end=ease((t-.86)/.14)*tuck;o=o*(1-end)+(.14+deep*.35*(.5+.5*fold))*end
    a,y,o=np.broadcast_arrays(a,y,o);return G.surface(a/360,y,o,grand)
def festoon3(surface,plan,lo,hi,mat,folds=3.2,cols=49,rows=19,base=.56,lining=None,seed=0,puff=.55,deep=.20,step=.20):
    """Curved lengths of silk hung between two anchors, one above the other. plan: (height at the anchors, depth in the middle), the lowest first.

    Returns nothing solid: yields (material, mesh) and hands back each edge through the list edges on the function."""
    edges=[]
    for j,(y0,d) in enumerate(plan):
        z=np.random.default_rng(seed+j).uniform(0,TAU,3);u=np.linspace(0,1,cols)[None];t=np.linspace(0,1,rows)[:,None];mid=sin(pi*u)**.72;w=t*(.16+.84*mid)
        y=y0+.95*(.35*mid)*(1-t)+d*w;ph=TAU*(folds*t+.06*sin(TAU*u+z[0])+.05*sin(TAU*2.3*u+z[1]));f=pleat(ph)*(.8+.22*sin(TAU*1.3*u+z[2]))*ease(t/.08)
        o=.10+step*j+mid*(puff*sin(pi*t**.8)+.14*t)+deep*f*(.45+.55*mid);o=o*(1-.62*ease((t-.90)/.10));a=(lo+(hi-lo)*u)+0*t;p=surface(a/360,y,o);v=np.clip(base+.26*f-.10*(1-mid)-.10*ease((t-.9)/.1),.06,.95)
        for name,m in twosided(p,mat,v,.05,lining):yield name,m
        edges.append(p)
    festoon3.edges=edges
def tassels(q,mat,each=.42,length=.62,r=.050):
    """A fringe of small silk tassels along an edge."""
    L=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()];n=max(3,int(L[-1]/each));o=unit(q*[1,0,1])
    for i,x in enumerate(np.linspace(L[0],L[-1],n)):
        c=np.array([np.interp(x,L,q[:,k]) for k in range(3)]);e=np.array([np.interp(x,L,o[:,k]) for k in range(3)]);l=length*(1+.12*(-1)**i)
        yield mat,uv(tube([c-[0,.06,0],c+e*.05+[0,l*.35,0],c+e*.06+[0,l,0]],np.array([r*.7,r*1.5,r*.9]),5),None,(.35,.9))
def tucks(at,middle,y0,y1,count,step,cloth,r=.085):
    """Slim stitched tucks that let the cloth go one after the other below the waist."""
    for i in range(count):
        k=i-(count-1)/2;y=np.linspace(y0,y1-(y1-y0)*.16*abs(k),15);t=(y-y0)/(y1-y0);yield cloth,uv(tube(at(middle+step*k*(1+1.1*t),y,.03),r*np.clip((1-t)*2.2,.10,1)*ease(t/.05+.3),6),None,(.45,.80))
def flap(place,deg,y,w,h,cloth,edge,button,button_,tilt=0,base=.58):
    """A pocket flap with a corded edge and one button. place(degrees, height, off) returns point, left, down and outward."""
    c,e,d,o=place(deg,y,.0);k=np.linspace(-1,1,13)[None];t=np.linspace(0,1,6)[:,None];q=[]
    for i in range(6):
        row=[]
        for x in k[0]:
            yy=y+tilt*x+h*t[i,0]*(1-.18*abs(x)**4);row.append(place(deg+x*w,yy,.10+.05*sin(pi*t[i,0]))[0])
        q.append(row)
    q=np.array(q);yield cloth,level(facing(q),base+.10*sin(pi*t)+.06*(1-k**2));rim=np.concatenate([q[:,0],q[-1,1:-1],q[::-1,-1]]);yield edge,uv(tube(rim+o*.02,.040,4),None,(.4,.9))
    c,e,d,o=place(deg,y+h*.66,.17);yield from button_(c,(e,d,o),.19,button)
def boxpleat(at,middle,y0,y1,w0,w1,cloth,edge=None,deep=.30,base=.54,rows=17):
    """A deep pressed pleat behind: two folds meet over a hollow and open towards the hem."""
    t=np.linspace(0,1,rows)[:,None];y=y0+(y1-y0)*t
    for s in (-1,1):
        k=np.linspace(0,1,6)[None];w=w0+(w1-w0)*t**1.2;a=middle+s*w*(.02+.98*k);o=.05+deep*(.25+.75*t)*np.sqrt(np.clip(1-(1-k)**2*.0-(k)**2.2,0,1));p=at(a,y+0*k,o);yield cloth,level(facing(p),base+.22*(1-k)-.20*k**3+0*y)
        yield (edge or cloth),uv(tube(p[:,0]+unit(p[:,0]*[1,0,1])*.02,.036,4),None,(.35,.85))

# ---------------------------------------------------------------- backs of close-fitting bodices
def onbody(turn,y,off=0):
    from .empress import raised
    turn,y,off=np.broadcast_arrays(np.asarray(turn,float),np.asarray(y,float),np.asarray(off,float));p=torso(turn.ravel(),y.ravel(),off.ravel()).reshape(turn.shape+(3,));return raised(p,y)
def backseams(mat,y0,y1,lines=((.115,.062),(.215,.150)),off=.17,r=.030,surface=onbody):
    """Corded princess seams that run from the shoulder blades into the small of the back."""
    h=np.linspace(y0,y1,21);t=(h-y0)/(y1-y0)
    for s in (-1,1):
        for a,b in lines:yield mat,uv(tube(surface(.5+s*(b+(a-b)*(1-t)**1.7),h,off),r,4),None,(.4,.9))
def buttonrow(mat,y0,y1,count,off=.20,r=.13,placket=None,surface=onbody,rim=None):
    """Covered buttons in a close row down the middle of the back, on a narrow placket."""
    from .tailor import button_
    if placket:
        y=np.linspace(y0-.25,y1+.25,15)[:,None];k=np.linspace(-1,1,9)[None];p=surface(.5+.013*k,y+0*k,off-.05+.05*np.sqrt(np.clip(1-k**6,0,1)));yield placket,level(facing(p),.56+.16*(1-k**2)+0*y)
    for h in np.linspace(y0,y1,count):yield from button_(surface(.5,h,off+.03),(np.array([-1.,0,0]),np.array([0,1.,0]),np.array([0,0,1.])),r,mat,rim)
def cinch(mat,metal,y,off=.22,wide=.17,surface=onbody):
    """The half belt and buckle that draw in the back of a waistcoat."""
    for s in (-1,1):
        u=np.linspace(0,1,17)[None];k=np.linspace(-1,1,5)[:,None];w=.34-.14*u;p=surface(.5+s*(wide*(1-u)+.004*u),y-.10*sin(pi*u)+k*w,off+.03*(1-k**2)+.05*u);yield mat,level(facing(p),.50+.20*(1-k**2)+.10*u)
        for e in (0,-1):yield mat,tube(p[e]+[0,0,.02],.026,4)
    c=surface(.5,y,off+.12);a=np.linspace(0,TAU,17);q=np.stack([np.sign(cos(a))*abs(cos(a))**.4*.36,np.sign(sin(a))*abs(sin(a))**.4*.30,0*a],1);yield metal,tube(c+q,.050,5,closed=True);yield metal,tube([c+[0,-.28,.01],c+[0,.28,.01]],.040,5);yield metal,tube([c+[0,0,.03],c+[.34,0,.05]],.030,4)

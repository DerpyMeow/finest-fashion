"""The body under every outfit: head, neck, torso, arms, five-finger hands, hips, legs and feet, with chemise, drawers and stockings.

The proportions are those of the approved hybrid figure. Figure.java leaves away what clothes hide, draws the rest in under them,
and moves the faces of gloves and stockings onto the cloth an outfit uses for them. Model pixels, Y down, -Z forward."""
import struct
import numpy as np
from math import pi
from .core import Mesh,grid,tube,join,unit,path,TAU,orb
from . import materials,surfaces

sin,cos=np.sin,np.cos
ARM=5.95
def ease(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def bell(x,w):return np.exp(-(x/w)**2)

# ------------------------------------------------------------------ rounded sections
def ring(a,hw,front,back,p,mid=0.,cx=0.):
    """A superellipse round the upright axis. a: 0 in front, a quarter on her left. hw, front, back, p may differ per row."""
    s,c=sin(a),cos(a);e=2/np.asarray(p,float)
    x=np.sign(s)*abs(s)**e*hw;z=-np.sign(c)*abs(c)**e*np.where(c>0,front,back)
    return cx+x,z+mid
def lathe(rows,n=48,cx=0.,start=0.):
    """rows: y, half width, front, back, power, middle in z. Smoothed over the height."""
    rows=np.array(rows,float);a=np.linspace(0,TAU,n+1)[None]+start
    x,z=ring(a,rows[:,1:2],rows[:,2:3],rows[:,3:4],rows[:,4:5],rows[:,5:6],cx)
    return np.stack((x,rows[:,0:1]+0*x,z),-1)
def smooth(rows,n):
    """More rows through the given ones, by monotone cubic steps, so no waist overshoots."""
    r=np.array(rows,float);y=r[:,0];d=np.diff(y);s=np.diff(r,axis=0)/d[:,None];m=np.zeros_like(r);m[0],m[-1]=s[0],s[-1]
    for i in range(1,len(r)-1):
        w1,w2=2*d[i]+d[i-1],d[i]+2*d[i-1];same=s[i-1]*s[i]>0
        m[i]=np.where(same,(w1+w2)/np.where(same,w1/np.where(same,s[i-1],1)+w2/np.where(same,s[i],1),1),0)
    q=np.linspace(y[0],y[-1],n);k=np.clip(np.searchsorted(y,q,'right')-1,0,len(d)-1);t=((q-y[k])/d[k])[:,None];h=d[k][:,None]
    out=r[k]*(1+2*t)*(1-t)**2+m[k]*h*t*(1-t)**2+r[k+1]*t*t*(3-2*t)+m[k+1]*h*t*t*(t-1);out[:,0]=q;return out
def closed(p,reverse=False):return grid(p,True,reverse)
def outward(m,axis):
    """Turns a mesh so that its normals look away from an axis given as (x, z)."""
    v=m.vertices;d=((v[:,0]-axis[0])*v[:,5]+(v[:,2]-axis[1])*v[:,7]).sum()
    if d<0:v[:,5:]*=-1;m.faces=m.faces[:,::-1]
    return m
def dome(p,center,rounds=5,out=1,left=.02):
    """Closes the last ring of rows p (columns+1 points) with a rounded end towards center. left: how much of the quarter circle stays open in the middle. Seen from close by, .02 is a pinhole."""
    rim=p[-1];t=np.linspace(0,pi/2-left,rounds+1)[1:,None,None];c=np.asarray(center,float);mid=(rim[:-1].min(0)+rim[:-1].max(0))/2
    return np.concatenate((p,mid+(rim[None]-mid)*cos(t)+(c-mid)*sin(t)))

# ------------------------------------------------------------------ head
HEAD=[(-7.72,2.60,2.3,2.35,2.6,.05),(-7.45,3.18,2.75,2.80,2.9,.02),(-6.9,3.58,2.95,3.12,3.2,0),(-5.6,3.78,3.05,3.30,3.4,0),(-4.0,3.82,3.05,3.30,3.4,0),(-2.6,3.82,3.05,3.18,3.4,0),
      (-1.5,3.78,3.05,2.92,3.3,0),(-.7,3.68,3.02,2.52,3.1,0),(-.25,3.46,2.95,2.10,2.9,-.05),(.02,2.9,2.6,1.7,2.6,-.1)]
def hairline(a):
    """How far down the hair grows for each direction: over the temples, round the ears, down to the nape."""
    t=abs(((a+pi)%TAU)-pi)                      # 0 in front, pi behind
    return np.interp(t,[0,.75,1.02,1.22,1.42,1.62,1.85,2.2,2.7,pi],[-6.6,-6.0,-5.2,-4.3,-3.7,-3.35,-2.0,-.95,-.55,-.45])
def head():
    """One closed head behind the portrait. The upper part is scalp in the color of the hair, so nothing pale shows between locks."""
    n=72;a=np.linspace(0,TAU,n+1)[None];R=smooth(HEAD,61);line=hairline(a[0])
    def at(y,off=0.):
        y=np.asarray(y,float);r=[np.interp(y,R[:,0],R[:,i]) for i in range(1,6)];x,z=ring(a,r[0]+.04+off,r[1]+.42+off,r[2]+off,np.where(cos(a)>0,7.,r[3]),r[4]);return np.stack((x,y+0*x,z),-1)
    t=np.linspace(0,1,17)[:,None]
    skin=at(line[None]+(.02-line[None])*t);skin=dome(skin,(0,.35,-.3),4,left=.0004)
    yield 'head','skin',outward(closed(skin),(0,0))
    t=np.linspace(0,1,21)[:,None]**.85
    hair=at((line[None]+.10)+(-7.72-line[None]-.10)*t,.035);hair=dome(hair,(0,-8.05,0),5)
    yield 'scalp','scalp',outward(closed(hair),(0,0))
    for s in(-1,1):yield 'head','skin',ear(s)
def ear(s):
    """A small shell with a rolled rim, close to the head."""
    u=np.linspace(0,1,15);q=np.stack((s*(3.92+.20*sin(pi*u)**.6),-3.05+1.55*u,-.35+.10*sin(TAU*u)-.42*sin(pi*u)**.8*(1-1.1*u)),1)
    m=[tube(q,np.interp(u,[0,.12,.45,.85,1],[.03,.15,.17,.19,.04]),8)]
    a,b=np.meshgrid(np.linspace(0,TAU,17),np.linspace(.02,1,5));p=np.stack((s*(3.86+.16*(1-b**2*.4)),-2.30+.66*b*sin(a),-.40+.36*b*cos(a)+.06*b*sin(a)),-1)
    g=grid(p,True)
    if (g.vertices[:,5]*s).sum()<0:g.vertices[:,5:]*=-1;g.faces=g.faces[:,::-1]
    return join([*m,g])

# ------------------------------------------------------------------ torso
TORSO=[(-1.30,1.80,1.60,1.60,2.3,0),(-.9,1.88,1.66,1.66,2.3,0),(-.35,1.98,1.74,1.76,2.3,0),(.10,2.20,1.86,1.90,2.35,0),(.42,2.95,1.98,2.02,2.4,0),(.72,4.02,2.10,2.12,2.5,0),(1.1,4.62,2.20,2.22,2.55,0),(1.6,4.70,2.30,2.32,2.6,0),
       (2.2,4.58,2.40,2.42,2.6,0),(3.0,4.42,2.52,2.50,2.6,0),(3.9,4.16,2.62,2.50,2.55,0),(4.8,3.86,2.56,2.40,2.5,0),(5.6,3.52,2.34,2.26,2.45,0),(6.6,3.12,2.10,2.10,2.4,0),(7.8,2.92,2.00,1.98,2.4,0),(8.6,2.94,2.00,2.00,2.4,0),
       (9.6,3.14,2.08,2.14,2.4,.02),(10.8,3.44,2.18,2.36,2.45,.05),(11.9,3.60,2.16,2.44,2.5,.06),(12.7,3.42,1.98,2.24,2.5,.06)]
def relief(p):
    """Collar bones, the hollow between them, the breast bone and the shoulder blades, as shallow as light needs them."""
    x,y,z=p[...,0],p[...,1],p[...,2];front=z<0;ax=abs(x);d=np.zeros_like(x)
    bone=.95-.17*np.clip((ax-.5)/3.4,0,1);d+=front*(.085*bell(y-bone,.17)*ease((ax-.45)/.5)*ease((4.3-ax)/.7)-.060*bell(y-bone-.36,.22)*ease((ax-.7)/.6)*ease((3.9-ax)/.9))
    d-=front*.11*bell(ax,.36)*bell(y-.62,.30);d-=front*.055*bell(ax,.42)*bell(y-3.5,1.5)
    d+=front*.10*bell(ax-1.75,1.05)*bell(y-4.05,.95)
    d+=~front*(.07*bell(ax-2.05,.75)*bell(y-2.9,1.0)-.09*bell(ax,.34)*bell(y-5.2,3.6))
    k=1+d/np.maximum(.5,np.hypot(x,z));q=p.copy();q[...,0]=x*k;q[...,2]=z*k;return q
def crown(m,columns=64,rounds=14):
    """Closes the neck. The torso is a lathe whose first ring lay open inside the head. As soon as she looked up, the chin left the ring and one saw down into her.
    The throat goes on out of that ring without a crease, for it has the same points and normals there. It keeps its width while its front runs back to the underside
    of the chin, so it meets the head as a throat does and not as a stump. Level heads hide all of it. The skin runs back over the picture of the neck."""
    v=m.vertices;rim=v[:columns+1];s=(np.linspace(0,1,rounds+1)**.85)[:,None];k=ease(s/.95);shut=np.sqrt(np.maximum(0,1-s**7));shut[-1]=.0004;p=np.empty((rounds+1,columns+1,3))
    p[...,0]=rim[:,0]*(1-.12*k)*shut;p[...,1]=rim[:,1]-1.95*s;p[...,2]=rim[:,2]*np.where(rim[:,2]<0,1-.84*k,1-.55*k)*shut
    q=outward(closed(p),(0,0));w=q.vertices.reshape(rounds+1,columns+1,8);n=w[...,5:]
    n[-1]=[0,-1,0];n[0]=rim[:,5:];n[1]=unit(n[1]+rim[:,5:]*.5)
    w[...,3]=rim[:,3];w[...,4]=rim[:,4]+np.linspace(0,.16,rounds+1)[:,None]
    f=q.faces;g=w.reshape(-1,8);e=g[f][:,:,:3];wrong=(np.cross(e[:,2]-e[:,0],e[:,3]-e[:,1])*g[f][:,:,5:].sum(1)).sum(1)<0;f[wrong]=f[wrong][:,::-1]
    # Both share the points of the ring. Two rows in one place would part as soon as the skin is drawn in under a collar.
    f=np.where(f<=columns,f,f+len(v)-columns-1);return Mesh(np.concatenate((v,g[columns+1:])),np.concatenate((m.faces,f)))
def torso():
    p=relief(lathe(smooth(TORSO,54),64));lift=.20*bell(p[...,1]-1.1,.32)*ease((abs(p[...,0])-2.6)/1.4);p[...,1]-=lift
    return crown(outward(closed(dome(p,(0,13.1,.06),4,left=.0004)),(0,0)))
def cloth_ring(y,off,n=96):
    r=smooth(TORSO,72);q=[np.interp(y,r[:,0],r[:,i]) for i in range(1,6)];return q[0]+off,q[1]+off,q[2]+off,q[3],q[4]
def chemise():
    """Fine linen from the breast to below the hips: seen only when nothing covers it."""
    n=96;a=np.linspace(0,TAU,n+1)[None];top=3.05-.35*cos(a)*(cos(a)>0)*-1+.25*bell(sin(a),.25)*(cos(a)>0)-.55*(1-ease((cos(a)+.2)/.8))
    t=np.linspace(0,1,30)[:,None];y=top+(13.1-top)*t
    fold=.055*sin(24*a+1.3*sin(3*a))*(.35+.65*ease((y-9)/3))+.03*sin(41*a)*bell(y-8.3,1.6)
    off=.10+fold+.30*ease((y-9.2)/3.8)+.09*bell(y-8.1,.5)*-1
    r=cloth_ring(y,off);x,z=ring(a,*r);p=np.stack((x,y,z),-1)
    yield 'linen',outward(closed(p),(0,0))
    # Drawstring with a little bow, and the lace of the upper edge.
    q=p[2]+unit(p[2]*[1,0,1])*.05;yield 'ribbon',tube(q,.055,6,closed=True)
    h=np.linspace(0,1,4)[:,None,None];w=unit(p[0]*[1,0,1]);e=p[1][None]+w[None]*(.05+.05*sin(pi*h)+.03*sin(30*a[0])[None,:,None]*h)-np.array([0,1,0])*(.42+.10*abs(sin(15*a[0]))[None,:,None])*h
    yield 'lace',lift_uv(grid(e,True),9)
    c=np.array([0,float(p[2,0,1]),float(p[2,0,2])-.10])
    for s in(-1,1):
        yield 'ribbon',tube(path([c,c+[s*.42,-.26,-.10],c+[s*.62,-.02,-.12],c+[s*.36,.10,-.08],c],16),.05,5,flat=2.0)
        yield 'ribbon',tube(path([c,c+[s*.16,.42,-.10],c+[s*.24,.92,-.06]],9),.045,5,flat=2.2)
    # Two narrow straps.
    for s in(-1,1):
        q=path([[s*2.35,3.0,-2.50],[s*2.55,1.7,-2.32],[s*2.62,.78,-1.60],[s*2.60,.42,-.2],[s*2.52,.72,1.45],[s*2.35,1.6,2.26],[s*2.2,2.65,2.52]],34);yield 'linen',tube(q,.07,6,flat=3.4)
def lift_uv(m,times):
    """Repeats the picture along a strip: the strip is folded back and forth over one tile."""
    v=m.vertices;u=v[:,3]*times;f=u%2;v[:,3]=.02+.96*np.where(f<1,f,2-f);return m

# ------------------------------------------------------------------ arms
ARMS=[(.62,.50,.55,.55,2.1,0),(.78,.88,.90,.90,2.15,0),(1.05,1.10,1.12,1.12,2.2,0),(1.5,1.22,1.25,1.25,2.2,0),(2.2,1.24,1.28,1.28,2.2,0),(3.2,1.16,1.20,1.20,2.2,0),(4.3,1.06,1.11,1.11,2.2,0),(5.1,1.00,1.05,1.05,2.2,0),(5.75,.99,1.04,1.06,2.2,0),
      (6.5,1.00,1.05,1.04,2.2,0),(7.3,.95,1.00,.98,2.2,0),(8.4,.84,.89,.87,2.2,0),(9.4,.70,.78,.76,2.2,0),(9.95,.63,.74,.72,2.2,0),(10.25,.62,.77,.74,2.3,0)]
def arm(side):
    """From the joint to the wrist. A cushion inside the shoulder keeps the joint closed when the arm is raised."""
    cx=side*ARM;p=lathe(smooth(ARMS,46),30,0);p[...,0]=p[...,0]+cx
    top=dome(p[::-1],(cx,.55,0),2)[::-1]
    yield 'skin',outward(closed(top),(cx,0))
    a,b=np.meshgrid(np.linspace(0,TAU,25),np.linspace(-pi/2+.02,pi/2-.02,13));q=np.stack((cx-side*1.12+1.55*cos(b)*sin(a),1.60+.92*sin(b),-1.06*cos(b)*cos(a)),-1)
    yield 'skin',sphere(q,(cx-side*1.12,1.60,0))
def sphere(q,c):
    m=grid(q,True);v=m.vertices
    if ((v[:,:3]-np.array(c))*v[:,5:]).sum()<0:v[:,5:]*=-1;m.faces=m.faces[:,::-1]
    return m

# ------------------------------------------------------------------ hands
# Knuckle: height, place in z. Length, radius, and how much the finger opens to the side. Fore finger in front, beside the thumb.
FINGERS=[(11.36,-.565,1.34,.214,-.045),(11.46,-.185,1.50,.220,-.01),(11.42,.195,1.40,.210,.025),(11.27,.545,1.10,.184,.07)]
# Bend of the three joints in radians, for the hand at rest and the hand that holds.
REST=[(.12,.20,.12),(.20,.32,.18),(.28,.42,.22),(.32,.46,.24)];HOLD=[(.62,1.34,.86),(.64,1.42,.92),(.68,1.44,.92),(.78,1.40,.86)]
def chain(start,length,bends,spread,side,parts=(.44,.31,.25)):
    """Joints of a finger. Bending turns it towards the palm, which looks at the body."""
    p=[np.array(start,float)];angle=0.
    for part,b in zip(parts,bends):
        angle+=b;d=np.array([-side*sin(angle),cos(angle)*cos(spread),cos(angle)*sin(spread)]);p.append(p[-1]+d*length*part)
    return np.array(p)
def digit(p,r,n=21,sides=12,flat=.94,taper=.76):
    """A finger with soft joints and a rounded tip. Rows are alike for every pose, so one hand can turn into the other."""
    t=np.linspace(0,3,n-5);i=np.minimum(t.astype(int),2);f=(t-i)[:,None];q=p[i]*(1-f)+p[i+1]*f
    # Rounded bends: every row looks a little ahead and behind.
    e=.30;qa=np.array([_along(p,max(0,x-e)) for x in t]);qb=np.array([_along(p,min(3,x+e)) for x in t]);q=(qa+qb+2*q)/4
    w=r*(1-(1-taper)*t/3)*(1+.050*bell(t-1,.16)+.045*bell(t-2,.14)-.02*bell(t-.5,.3)-.03*bell(t-1.5,.3))
    d=unit(p[3]-p[2]);k=np.sin(np.linspace(0,pi/2-.05,6))[1:];tip=q[-1]+d*(w[-1]*.92*k)[:,None];q=np.vstack((q,tip));w=np.r_[w,w[-1]*np.sqrt(1-k*k)]
    tang=unit(np.gradient(q,axis=0));z=np.array([0,0,1.]);u=unit(z-(tang@z)[:,None]*tang);v=np.cross(tang,u)
    a=np.linspace(0,TAU,sides+1)[None];g=q[:,None]+w[:,None,None]*(cos(a)[...,None]*u[:,None]+flat*sin(a)[...,None]*v[:,None])
    return g,q,w
def _along(p,t):i=min(int(t),2);return p[i]+(p[i+1]-p[i])*(t-i)
def tubed(g):
    m=grid(g,True);c=np.repeat(g[:,:-1].mean(1),g.shape[1],0);v=m.vertices
    if ((v[:,:3]-c)*v[:,5:]).sum()<0:v[:,5:]*=-1;m.faces=m.faces[:,::-1]
    return m
PALM=[(10.05,.60,.76,.72,2.25,0),(10.32,.52,.74,.72,2.35,0),(10.66,.46,.80,.76,2.5,0),(11.0,.41,.85,.80,2.7,0),(11.3,.35,.84,.79,2.8,0),(11.5,.29,.78,.73,2.8,0),(11.66,.20,.64,.60,2.6,0)]
# Where a stick lies in the closed hand: distance from the middle of the arm towards the body, and height. It runs from the little finger to the thumb.
GRIP=(.50,11.55)
def hand(side,pose):
    """Palm, four fingers and a thumb. pose: 0 rests, 1 closes round something of the thickness of a fan stick."""
    cx=side*ARM;out=[];nails=[]
    p=lathe(smooth(PALM,16),28);x=p[...,0]*side;y=p[...,1];z=p[...,2].copy()
    # The back of the hand is a little rounded, the palm hollow, the ball of the thumb full. The closed hand bends its palm round what it holds.
    back=ease(x/.24+.5);inner=1-back;dx=.05*bell(y-10.95,.5)*back+.07*bell(y-11.1,.30)*bell(z,.45)*inner-(.17+.05*pose)*bell(y-10.80,.34)*bell(z+.46,.30)*inner-.07*bell(y-10.72,.38)*bell(z-.52,.24)*inner
    p[...,2]-=.13*bell(y-10.80,.36)*np.clip(-z/.8,0,1)
    # Knuckles, and the small hollows between them.
    for h,k,_,_,_ in FINGERS:dx+=(.045+.035*pose)*bell(y-h+.08,.18)*bell(z-k,.17)*back
    p[...,0]=(x+dx-pose*.13*ease((y-11.0)/.6))*side+cx
    p=dome(p,(cx-side*.13*pose,11.76,0),3);out.append(('skin',tubed(p)))
    rows=REST if pose==0 else HOLD
    for (h,k,l,r,spread),bends in zip(FINGERS,rows):
        q=chain((cx-side*(.03+.06*pose),h-.22,k*(1-.05*pose)),l+.20,bends,spread*(1-.8*pose),side);g,c,w=digit(q,r,taper=.70);out.append(('skin',tubed(g)));nails.append(nail(q,w,side))
    # The thumb grows out of its ball at the wrist, lies along the fore finger and closes over the fingers when the hand does.
    if pose==0:q=np.array([[cx-side*.16,10.50,-.44],[cx-side*.36,11.00,-.92],[cx-side*.50,11.50,-1.06],[cx-side*.60,11.90,-1.02]])
    else:q=np.array([[cx-side*.16,10.50,-.44],[cx-side*.60,10.88,-.90],[cx-side*.98,11.24,-.80],[cx-side*1.12,11.52,-.50]])
    g,c,w=digit(q,.222,flat=.90,taper=.82);out.append(('skin',tubed(g)));nails.append(nail(q,w,side,1.12,pose))
    return join([m for _,m in out]),join(nails)
def nail(p,w,side,size=1.,pose=-1):
    """An almond on the back of the last joint."""
    d=unit(p[3]-p[2]);z=np.array([0,0,1.]) if pose<0 else unit(np.array([side*.35,0,1.]) if pose==0 else np.array([side*.2,-.9,.25]))
    if pose>=0:
        b=unit(np.array([side*.45,0,-1.]) if pose==0 else np.array([0,-.55,-1.]));b=unit(b-(b@d)*d);z=np.cross(d,b)
    else:
        z=unit(z-(z@d)*d);b=np.cross(d,z)
        if b[0]*side<0:b=-b
    r=w[-6]*.96;c=p[3]+d*r*.30;u=np.linspace(-1,1,7)[None];t=np.linspace(-1,1,9)[:,None]
    half=r*.80*np.sqrt(np.clip(1-np.where(t>0,.92,.60)*abs(t)**2.4,.02,1));s=u*half;bow=np.sqrt(np.clip((r*1.05)**2-s*s,0,None))
    q=c+d*(t*r*1.12*size)[...,None]+np.asarray(z)*s[...,None]+b*(bow-.10*r*np.clip(t,0,1)**2+.018)[...,None]
    m=grid(q);v=m.vertices
    if (v[:,5:]@b).sum()<0:v[:,5:]*=-1;m.faces=m.faces[:,::-1]
    return m
def fist(side):
    """The hand as the player sees it before the camera: the plain block of the game, only with soft edges."""
    cx=side*ARM;p=lathe([(8.2,1.02,1.16,1.16,5,0),(9.0,1.06,1.20,1.20,5,0),(10.4,1.12,1.28,1.28,5,0),(11.7,1.12,1.28,1.28,5,0),(11.93,1.04,1.20,1.20,5,0),(12.0,.90,1.06,1.06,5,0)],32,0);p[...,0]+=cx
    return tubed(dome(p,(cx,12.02,0),2))

# ------------------------------------------------------------------ hips, legs and feet
LEG=[(10.9,1.62,1.95,2.15,2.3,.04),(11.8,1.72,1.92,2.18,2.3,.05),(12.8,1.68,1.78,1.98,2.25,.05),(14.0,1.50,1.60,1.70,2.2,.03),(15.4,1.28,1.38,1.44,2.2,0),(16.6,1.10,1.22,1.20,2.2,-.02),(17.4,1.02,1.20,1.08,2.2,-.04),(18.0,.98,1.10,1.10,2.2,0),
     (18.9,1.00,1.02,1.28,2.2,.06),(19.8,.94,.92,1.20,2.2,.08),(20.8,.76,.76,.90,2.2,.08),(21.6,.62,.66,.70,2.2,.06),(22.1,.60,.68,.70,2.2,.04)]
def leg(off=0.,y0=10.9,y1=22.1,rows=52):
    r=smooth(LEG,90);y=np.linspace(y0,y1,rows);q=np.stack([np.interp(y,r[:,0],r[:,i]) for i in range(6)],1);q[:,1:4]+=off;return lathe(q,32)
def foot(off=0.):
    """A slender foot that stands on its toes only as much as a small heel asks for."""
    c=[(22.0,.05,.62,.68),(22.45,-.05,.66,.86),(22.85,-.32,.74,1.22),(23.2,-.62,.84,1.62),(23.5,-.76,.92,1.90),(23.75,-.82,.94,1.98),(23.92,-.82,.88,1.90)]
    p=lathe([(y,w+off,d+off,d*.93+off,2.4,z) for y,z,w,d in smooth([(a,b,w,d) for a,b,w,d in c],18)],32);return tubed(dome(p,(0,23.97,-.8),2))
def arch(p,h):
    """Bends a flat foot or shoe for a heel of height h. The ankle stays, and the ball stands on the ground, which then lies h lower than for a flat shoe."""
    p=np.array(p,float);y,z=p[...,1],p[...,2];s=np.clip((.62-z)/2.25,0,1);s=s*s*(1.5-.5*s);k=ease((y-21.7)/1.3);p[...,1]=y+h*s*k;p[...,2]=z+.15*h*h*s*k;return p
def arched(m,h):
    """The same for a finished mesh. Its normals turn with the surface."""
    v=m.vertices.copy();e=.02;p=v[:,:3];n=unit(v[:,5:]);a=unit(np.cross(n,np.where(abs(n[:,1:2])<.9,[[0,1.,0]],[[1.,0,0]])));b=np.cross(n,a);q=arch(p,h);n2=np.cross(arch(p+a*e,h)-q,arch(p+b*e,h)-q);v[:,:3]=q;v[:,5:]=unit(n2);return Mesh(v,m.faces)
HEELS=(('_mid',.80),('_high',1.20))
def studs():
    """Small pearls scattered over a leg, for tights."""
    r=smooth(LEG,90);out=[]
    for i in range(34):
        y=12.6+9.2*((i*.7549+.5)%1);a=TAU*((i*.5698+.5)%1);w=[np.interp(y,r[:,0],r[:,j]) for j in range(1,6)];x,z=ring(np.array([a]),*[np.array([w[0]+.05]),np.array([w[1]+.05]),np.array([w[2]+.05]),np.array([w[3]]),np.array([w[4]])]);out.append(orb([float(x.ravel()[0]),y,float(z.ravel()[0])],[.062]*3,6,4))
    return join(out)
def drawers():
    """Linen to above the knee, gathered into a lace edge with a ribbon."""
    a=np.linspace(0,TAU,65)[None];y=np.linspace(11.9,16.1,22)[:,None];r=smooth(LEG,90);q=[np.interp(y,r[:,0],r[:,i]) for i in range(1,6)]
    off=.12+.34*bell(y-14.6,1.5)+.055*sin(18*a+sin(2*a))*(.3+.7*ease((y-12)/3));x,z=ring(a,q[0]+off,q[1]+off,q[2]+off,q[3],q[4]);p=np.stack((x,y+0*x,z),-1);yield 'linen',tubed(p)
    yield 'ribbon',tube(p[-1]+unit(p[-1]*[1,0,1])*.04,.07,6,closed=True)
    h=np.linspace(0,1,4)[:,None,None];w=unit(p[-1]*[1,0,1]);e=p[-1][None]+w[None]*(.10*h+.07*sin(24*a[0])[None,:,None]*h)+np.array([0,1,0])*(.62+.07*abs(sin(12*a[0]))[None,:,None])*h;yield 'lace',lift_uv(tubed(e),7)

def briefs():
    """What closes the figure from below: opaque linen from the waist to between the legs. Worn under every outfit."""
    n=96;a=np.linspace(0,TAU,n+1)[None];t=np.linspace(0,1,26)[:,None];y=9.3+(13.1-9.3)*t+0*a;r=cloth_ring(y,.055+.02*bell(t,.05));x,z=ring(a,*r);p=np.stack((x,y,z),-1)
    yield 'linen',outward(closed(dome(p,(0,13.17,.06),4)),(0,0))
def shorts(low):
    """Fitted linen on the leg, for what is cut close. It ends in a flat hem with a narrow lace."""
    a=np.linspace(0,TAU,65)[None];y=np.linspace(10.9,low,22)[:,None];r=smooth(LEG,90);q=[np.interp(y,r[:,0],r[:,i]) for i in range(1,6)];off=.075+.03*bell(y-low,.25);x,z=ring(a,q[0]+off,q[1]+off,q[2]+off,q[3],q[4]);p=np.stack((x,y+0*x,z),-1);yield 'linen',tubed(p)
    h=np.linspace(0,1,4)[:,None,None];w=unit(p[-1]*[1,0,1]);e=p[-1][None]+w[None]*(.02+.02*sin(24*a[0])[None,:,None]*h)+np.array([0,1,0])*(.30+.04*abs(sin(12*a[0]))[None,:,None])*h;yield 'lace',lift_uv(tubed(e),9)

# ------------------------------------------------------------------ pictures
MATERIALS=['skin','scalp','nail','gloss','pearl','silk','sheer','linen','lace','ribbon','fishnet','wool']
KINDS='khslptt..s..'
def sheet(n=256):
    """Sixteen quiet tiles. Light and folds come from the shape, so these only give each cloth its grain."""
    y,x=np.mgrid[0:n,0:n]/n;r=np.random.default_rng(7)
    def soft(c):
        g=r.random((c,c));u=x*c;v=y*c;i,j=u.astype(int),v.astype(int);p,q=ease(u-i),ease(v-j);i1,j1=(i+1)%c,(j+1)%c
        return (g[j,i]*(1-p)+g[j,i1]*p)*(1-q)+(g[j1,i]*(1-p)+g[j1,i1]*p)*q
    def put(color,g,alpha=None):
        c=np.clip(np.array([int(color[i:i+2],16)/255 for i in(1,3,5)])*np.asarray(g)[...,None],0,1);return np.dstack((c,np.ones((n,n)) if alpha is None else alpha))
    strands=.5+.5*sin(TAU*(x*46+.35*sin(TAU*y*2+3*soft(6))));knit=.965+.030*cos(TAU*x*64)+.016*cos(TAU*y*64)
    mesh=np.minimum(np.abs(((x+y)*16)%1-.5),np.abs(((x-y)*16)%1-.5));net=(mesh>.36)
    weave=.955+.025*cos(TAU*x*84)+.025*cos(TAU*y*84)+.03*(soft(9)-.5)
    # Lace: a net ground, a row of leaves, scallops at the lower edge and a firm upper edge.
    k=8;u=(x*k)%1-.5;edge=.86-.12*np.sqrt(np.clip(1-(2*u)**2,0,1))+.14;scallop=y<edge;flower=np.hypot(u,(y-.52)*2.6)<.23+.09*cos(5*np.arctan2((y-.52)*2.6,u));ground=np.minimum(abs((x*40+y*14)%1-.5),abs((x*40-y*14)%1-.5))>.34
    rim=scallop&(y>edge-.075);lace=(scallop&(ground|flower|(y<.16)|rim)).astype(float)
    tiles=[put('#fbe2d4',1+.016*(soft(5)-.5)+.012*(soft(40)-.5)),put('#8a6a4a',.72+.22*strands+.10*(soft(24)-.5)),put('#d99aa0',np.ones((n,n))),put('#d99aa0',np.ones((n,n))),put('#e6cfd2',1+.03*(soft(4)-.5)),
           put('#efe6dc',knit),put('#d8b8a4',knit),put('#f3ede2',weave),put('#f6f1e8',.96+.04*flower+.05*rim-.05*ground*~flower,lace),put('#dcb6bb',.93+.09*sin(pi*x)),put('#3a3034',.9+.1*mesh*2,net.astype(float)),put('#6d5b58',.90+.12*(soft(64)-.5)+.05*cos(TAU*x*24))]
    out=np.zeros((n*4,n*4,4));out[...,:3]=.8;out[...,3]=1
    for i,t in enumerate(tiles):out[i//4*n:i//4*n+n,i%4*n:i%4*n+n]=t
    return (out*255+.5).astype(np.uint8)
def colors():return ['fbe2d4','8a6a4a','d99aa0','d99aa0','e6cfd2','efe6dc','d8b8a4','f3ede2','f6f1e8','dcb6bb','3a3034','6d5b58']
def letters():
    grid=[['.']*8 for _ in range(8)]
    for i,c in enumerate(KINDS):
        for y in(0,1):
            for x in(0,1):grid[i//4*2+y][i%4*2+x]=c
    return ''.join(''.join(r) for r in grid)

# ------------------------------------------------------------------ file
def panels():
    """Name, slot and mesh. Every mesh lies on tiles of the sheet already."""
    def on(m,name):
        i=MATERIALS.index(name);v=m.vertices.copy();v[:,3:5]=.012+.976*np.clip(v[:,3:5],0,1);v[:,3]=(i%4+v[:,3])/4;v[:,4]=(i//4+v[:,4])/4;return Mesh(v,m.faces)
    out=[];h={}
    for name,mat,m in head():h.setdefault(name,[]).append(on(m,mat))
    out+=[('head',1,join(h['head'])),('scalp',1,join(h['scalp'])),('torso',2,on(torso(),'skin')),('chemise',2,join([on(m,k) for k,m in chemise()]))]
    for side,s,slot in((1,'l',3),(-1,'r',4)):
        out.append(('arm_'+s,slot,on(join([m for _,m in arm(side)]),'skin')))
        for pose,k in((0,''),(1,'_hold')):
            a,b=hand(side,pose);out+=[('hand_'+s+k,slot,on(a,'skin')),('nails_'+s+k,slot,on(b,'nail'))]
        out.append(('fist_'+s,slot,on(fist(side),'skin')))
    from .penelope import face
    out+=[('plate',0,on(next(iter(face()))[1],'skin')),('leg',12,on(tubed(leg()),'skin')),('foot',12,on(foot(),'skin')),('stocking',12,on(tubed(leg(.035,13.6)),'silk')),('stocking_foot',12,on(foot(.035),'silk')),('tights',12,on(tubed(leg(.030)),'silk')),('drawers',12,join([on(m,k) for k,m in drawers()])),
          ('briefs',2,join([on(m,k) for k,m in briefs()])),('shorts',12,join([on(m,k) for k,m in shorts(13.3)])),('longshorts',12,join([on(m,k) for k,m in shorts(16.0)]))]
    for n,h in HEELS:out+=[('foot'+n,12,on(arched(foot(),h),'skin')),('stocking_foot'+n,12,on(arched(foot(.035),h),'silk'))]
    out.append(('studs',12,on(studs(),'pearl')))
    return out
def fold(v,f):
    """The front of every quad looks the way its normals do. Shader packs depend on it."""
    p=v[f][:,:,:3];g=np.cross(p[:,2]-p[:,0],p[:,3]-p[:,1]);s=(g*v[f][:,:,5:].sum(1)).sum(1);f=f.copy();f[s<0]=f[s<0][:,[0,3,2,1]];return f
def encode():
    """An outfit file of its own, and the names of its panels. A holding hand shares the faces of the resting one."""
    all=panels();out=[struct.pack('>4sIBBH',b'RW01',0,0,0,len(all))];faces={}
    for name,slot,m in all:
        v=m.vertices.copy();v[:,:3]/=16;v[:,5:]=unit(v[:,5:]);step=np.array([32768.]*3+[65536.]*2+[1024.]*3);v=np.round(v*step)/step+0.
        faces[name]=f=faces[name[:-5]] if name.endswith('_hold') else fold(v,m.faces)
        out.append(struct.pack('>BBBB7fii',slot,0,0,0,1,.3,.32,0,0,0,1,len(v),len(f))+v.astype('>f4').tobytes()+f.astype('>u2').tobytes())
    return b''.join(out),[n for n,_,_ in all]
def listing(names):
    """The lines of components.txt."""
    return '\n'.join(['sheet figure',*(f'p {i} body {n}' for i,n in enumerate(names)),*(f't {i} {MATERIALS[i]} {KINDS[i]} {c} {c}' for i,c in enumerate(colors()))])+'\n'

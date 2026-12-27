"""Reusable Penelope profile. Face and paired blink, combed fringe and trailing S waves."""
import numpy as np
from numpy import sin,cos,pi,exp
from .core import grid,unit,path,tube,orb,TAU
from .winter import lathe,cord
from .materials import rgb

def portrait(n,color,closed):
    # Symmetric features in a frontal 8-pixel square. Catchlights share one light direction.
    y,x=np.mgrid[:n,:n]/(n-1)
    X=(x-.5)*8;Y=y*8
    a=abs(X)
    def mix(c,b,t):
        return c+(b-c)*np.clip(t,0,1)[...,None]
    base=mix(rgb(color),rgb('#dba6ad'),.23*(a/4)**4+.35*(1-y)**3+.21*y**14)
    def paint(c,t):
        nonlocal base
        base=mix(base,rgb(c) if isinstance(c,str) else c,t)
    def spot(dx,dy,w,h):
        return exp(-(dx/w)**2-(dy/h)**2)
    def cut(t):
        return np.clip(.5+t*62,0,1)
    def stroke(y0,start,end,weight,tint,opacity=1):
        t=np.clip((a-start)/(end-start),0,1)
        width=weight*sin(t*pi)**.57
        paint(tint,opacity*cut(width-abs(Y-y0))*cut(a-start)*cut(end-a))
    paint('#dd7384',.3*spot(a-2.38,Y-5.72,1.05,.42)+.26*spot(a,Y-5.87,.32,.27))
    paint('#ffe9e1',.46*spot(a,Y-5.58,.14,.32))
    paint('#b87278',.52*spot(a-.096,Y-5.99,.089,.023))
    paint('#fffaf2',.92*spot(a-.027,Y-5.804,.085,.084))
    paint('#d36c72',.57*spot(a,Y-6.64,.54,.14))
    paint('#ed9696',.56*spot(a-.089,Y-6.737,.38,.095))
    paint('#91455b',cut(.041*(1-(a/.52)**2)-abs(Y-6.637-.031*cos(9*a)))*cut(.54-a))
    paint('#fff8ef',.81*spot(X+.056,Y-6.747,.16,.024))
    # Slender angled brows and rose-grey lid shadow.
    u=(a-1.86)/1.18
    paint('#b66379',.34*spot(u,Y-4.36+.24*u,1.15,.46))
    stroke(3.89-.22*u+.12*u*u,.65,3.26,.065,'#893554')
    stroke(3.964-.22*u+.12*u*u,.79,3.18,.018,'#cf6e86')
    lo=4.957-.174*u+.39*(1-u*u)
    hi=4.957-.174*u-.451*(1-u*u)
    stroke(hi-.182-.025*u,1.04,2.86,.025,'#975d68',.84)
    if closed:
        hi=4.96+.176*(1-u*u)-.17*u
    else:
        inside=cut(Y-hi)*cut(lo-Y)*cut(1-abs(u))
        paint(mix(rgb('#fffbf5'),rgb('#ba9ba9'),exp(-np.maximum(0,Y-hi)*5)*.81),inside)
        dx=a-1.8;dy=Y-4.887
        r=np.hypot(dx,dy)/.542
        theta=np.arctan2(dy,dx)
        iris=mix(rgb('#082c4b'),rgb('#09bcbd'),(dy+.31)*1.92)
        iris=mix(iris,rgb('#c1f2a4'),(dy-.047)*2.42)
        iris=mix(iris,rgb('#0b414b'),.39*exp(-((r-.86)/.09)**2)+.13*(1+cos(theta*23+3*r)))
        iris=mix(iris,rgb('#361d39'),.89*cut(r-.928))
        iris=mix(iris,rgb('#fadb78'),exp(-((r-.66)/.186)**2)*np.maximum(sin(theta*11+.7),0)**4*np.maximum(0,sin(theta)))
        iris=mix(iris,rgb('#06273f'),cut(.429-r))
        paint(iris,inside*cut(1-r))
        paint('#250f30',.51*inside*exp(-np.maximum(Y-hi,0)*6))
        for xx,yy,sz in [(-.226,-.142,.102),(-.104,-.224,.033),(.235,.23,.062),(.064,.304,.031)]:
            paint('#fffff4',cut(sz-np.hypot(dx*np.sign(X)-xx,dy-yy))*inside)
        stroke(lo,1.01,3.08,.022,'#88465a')
        for j in range(4):
            x0=2.46+j*.149
            slope=.98-j*.11
            stroke(4.957-.174*((x0-1.86)/1.18)+.39*(1-((x0-1.86)/1.18)**2)+(a-x0)*slope,x0-.015,x0+.105,.016,'#5b3046')
    paint('#421c37',cut(.089+.052*u-abs(Y-hi))*cut(1-abs(u)))
    stroke(hi-.047,.87,3.025,.082,'#30162e')
    wing=4.809-.76*(a-2.96)
    paint('#291528',cut(.135-.34*(a-2.96)-abs(Y-wing))*cut(a-2.88)*cut(3.35-a))
    for j in range(5):
        x0=2.33+.162*j
        z=(x0-1.86)/1.18
        y0=4.957-.174*z+(.176 if closed else -.451)*(1-z*z)
        stroke(y0-.04-(1.59-.185*j)*(a-x0),x0-.037,x0+.099+j*.05,.038,'#381a31')
    return np.dstack((base,np.full_like(x,255))).clip(0,255).astype('uint8')

def textile(kind,color,res):
    if kind!='pe_hair':return portrait(res,color,kind=='pe_blink')
    v,u=np.mgrid[:res,:res]/res
    # Vary the sheen along a lock. Broad highlights carry the shape at F5 distance.
    a=TAU*u+.073*sin(6*v+u*3)+.036*cos(15*v-2*TAU*u)
    fine=.018*cos(28*a+v*3)+.022*cos(17*a-.48*sin(10*v))+.013*cos(49*a+v)
    gloss=.94+.046*cos(5*a+.7*sin(v*8))+.033*cos(10*a)+fine
    light=.46+.54*cos(2*a+.34*sin(11*v))
    shine=exp(-((v-.232-.036*sin(3*a))/.065)**2)+.74*exp(-((v-.689-.06*cos(2*a))/.082)**2)
    silk=.29*light**11+.66*light*shine+.15*np.maximum(cos(7*a-.25),0)**12
    c=rgb(color)*gloss[...,None]+np.array([43,40,34])*silk[...,None]
    return np.dstack([c,v*0+255]).clip(0,255).astype('uint8')

def face():
    u,t=np.meshgrid(np.linspace(-1,1,29),np.linspace(0,1,21))
    chin=np.clip((t-.718)/.282,0,1)
    temple=np.clip((.41-t)/.41,0,1)**2
    x=3.915*u*(1-.144*chin**2-.37*temple)
    y=-8+8*t-.24*u**4*chin**3
    z=-3.87+.78*u**6+.25*chin**2+.88*temple
    yield 'portrait',grid(np.stack((x,y,z),2))

def head():
    # Rounded rear anchored behind the portrait, with a shaped underside.
    yield 'skin',lathe([[-7.94,2.87,2.58],[-6.76,3.53,3.12],[-3,3.92,3.14],[-1.33,3.72,3.1],[-.2,3.36,3.04],[-.04,.35,.37]],36,.55)
    u,t=np.meshgrid(np.linspace(-1,1,28),np.linspace(0,1,4))
    yield 'skin',grid(np.stack((u*3.35,-.24*u**4-.14*t,-3.62+.78*u**6+4.01*t),2))
    # Smooth underlayer, open across the brow. Rounded sides sweep behind the ears.
    a,t=np.meshgrid(np.linspace(0,TAU,59),np.linspace(0,1,15))
    f=np.maximum(cos(a),0)
    b=(.008+.992*t)*pi/2
    y=-8.88+(1-cos(b))*(8.82-5.99*f**2.1)+.065*cos(9*a)*t
    x=4.17*np.sign(sin(a))*abs(sin(a))**.72*sin(b)**.64
    z=-4.18*np.sign(cos(a))*abs(cos(a))**.7*sin(b)**.63
    yield 'wine',grid(np.stack([x,y,z],2),True)
    yield 'berry',orb([-.23,-8.72,0],[2.36,.32,2.48],20,7)
    for s in [-1,1]:
        yield 'skin',orb([s*3.8,-2.29,-2.33],[.455,.767,.376],15,8)
        for i in range(4):
            t=i/3
            q=[[-.28,-8.87,-2.51+3.38*t],[s*(1.47+.46*t),-8.91,-3.1+3.66*t],
               [s*3.39,-7.71-.41*t,-3.3+4.01*t],[s*4.18,-5.67-.47*t,-3.03+4.22*t],
               [s*4.08,-3.67,-1.72+3.42*t],[s*3.94,-1.35,.11+2.55*t],[s*(3.78-.68*t),.96+.68*t,2.1+1.32*t]]
            yield 'berry',lock(q,[.24,.76,.91,.89,.9,.69,.07],25,[0,0,1],.53,.24*s,8)

def lock(control,width,n,axis=(1,0,0),flat=.43,twist=0,sides=9,polish=.32):
    """Sweep a flattened lock with a stable transported frame through bends."""
    q=path(control,n)
    t=np.linspace(0,1,n)
    tangent=unit(np.gradient(q,axis=0))
    r=np.asarray(axis,dtype=float)
    us=[]
    for v in tangent:
        r=unit(r-np.dot(r,v)*v)
        us.append(r)
    u=np.array(us);v=np.cross(tangent,u)
    angle=np.linspace(0,TAU,sides+1)[None,:]
    phase=twist*(.5-.5*cos(t*pi))
    h=cos(phase)[:,None]*u+sin(phase)[:,None]*v
    b=np.cross(tangent,h)
    w=np.interp(t,np.linspace(0,1,len(width)),width)
    # A slightly convex ribbon with rounded margins and a soft shadowed underside.
    p=q[:,None]+w[:,None,None]*(cos(angle)[:,:,None]*h[:,None]+flat*sin(angle)[:,:,None]*b[:,None])
    m=grid(p,True,True)
    normal=m.vertices[:,5:].reshape(n,sides+1,3)
    normal[:]=unit(normal*(1-polish)+polish*unit(p-q[:,None]))
    return m

def bangs():
    # The same off-centre part feeds the fringe and the side pieces.
    tips=[(-3.83,-3.07),(-3.32,-3.95),(-2.78,-4.24),(-2.33,-4.19),(-1.62,-4.43),
          (-1.08,-4.16),(-.44,-3.78),(-.06,-4.51),(.85,-4.05),(1.42,-4.27),
          (2.01,-3.84),(2.78,-4.38),(3.27,-3.89),(3.82,-3.16)]
    for i,(x,y) in enumerate(tips):
        s=1 if x>-.35 else -1
        t=abs(x)/3.83
        k=sin(2.47*i)
        q=[[-.27+.26*x,-8.94,-.26+.13*k],[-.24+.36*x,-9.02+.095*t,-2.32+.28*t],
           [-.17+.61*x,-8.38+.09*k,-3.81+.48*t*t],[-.21+.87*x,-7.34,-4.34+.56*t**3],
           [x*.94-.23*s,-6.1,-4.44+.53*t**3-.046*k],[x-.32*s+.15*k,-5.29+.17*k,-4.33+.47*t**3],
           [x,y,-4.04+.53*t**3]]
        m=lock(q,[.22,.48,.62,.555,.53,.41,.223+.049*k,.007],28,flat=.47,sides=9)
        v=m.vertices
        blend=np.clip((-v[:,1]-4.65)/2.,0,1)
        v[:,5:]=unit(v[:,5:]+blend[:,None]*np.array([x*.098,-.57,-1.08]))
        yield 'berry',m
    for s in (-1,1):
        for j in range(2):
            yield 'berry',lock([[-.21,-8.96,-1.34],[s*1.67,-8.52,-3.42],[s*3.09,-7.12,-4.07],[s*3.61,-5.44,-3.88],[s*(4.01+.19*j),-4.71+.51*j,-3.35],[s*(3.89+.1*j),-3.71+.27*j,-2.97]],[.19,.36,.32,.22,.12,.008],25,flat=.51,sides=7)
    for x,drift,y in [(-2.86,-.51,-3.44),(-1.57,.61,-4.08),(-.45,-.49,-3.91),(.84,.41,-3.96),(2.33,-.68,-3.69),(2.81,.55,-3.46)]:
        t=abs(x)*.32
        yield 'berry',lock([[x*.76,-7.32,-4.13],[x-.17,-6.34,-4.64+.44*t**3],[x-.16,-5.46,-4.54+.37*t**3],[x+.39*drift,-4.73,-4.25+.34*t**3],[x+drift,y,-4.09+.25*t**3]],[.05,.138,.138,.078,.005],21,sides=6)
    for i,x in enumerate([-.71,1.23,-2.15,2.69]):
        s=np.sign(x)
        yield 'berry',lock([[-.28,-8.97,-1.06],[x*.61,-8.41,-3.83],[x*.76,-7.14,-4.49],[x-.52*s,-5.81,-4.61],[x+.58*s,-4.03-.19*cos(i),-4.16]],[.08,.12,.17,.066,.006],22,sides=6)

def wave():
    # Root through tip in a single sweep. There is no horizontal row of nape joins.
    for i in range(9):
        d=(i-4)/4
        a=d*1.27
        off=sin(i*2.4)
        swing=.86*sin(2.82*d+.49)
        end=12.76+1.66*cos(i*2.37)-.8*abs(d)
        q=[[-.25+.41*d,-8.91,.1+.75*abs(d)],
           [1.94*d,-8.96+.12*off,2.39-.59*d*d],
           [3.4*d,-8.01+.14*off,3.88-.97*d*d],
           [4.04*d+.25*off,-6.35,4.41-1.74*d*d],
           [4.27*d+.26*off,-4.09,4.54-1.86*d*d],
           [4.05*d+.71*sin(a*2+.37),-1.51+.44*off,4.74-1.83*d*d],
           [5.69*d+.6*cos(3*a),1.41+.66*off,5.1-1.58*d*d],
           [6.61*d-.92*swing+.34,4.44+.41*off,4.86+1.34*cos(a*3)-.53*d*d],
           [5.94*d-1.26*cos(3*a+.68),7.85+.66*off,5.17+.84*sin(i*2.5)-1.17*d*d],
           [6.87*d+1.28*swing,10.03+off,6.43+.8*sin(3*a+.44)-1.31*d*d],
           [6.38*d+1.33*cos(4*a),end,7.37-2.12*d*d],
           [5.44*d+.71*cos(3*a),end+.82+.39*off,7.71-1.89*d*d]]
        widths=[.32,.74,.92,1.03,1.02,1.08,1.21,1.27,1.16,1.01,.62,.26,.009]
        yield 'berry',lock(q,widths,58,[1,0,-.5*d],.478,.75*off,9)
        if i%2==1:
            r=path(q,50);t=np.linspace(0,1,len(r))
            r[:,0]+=.52*sin(t*11+a)
            r[:,2]+=.53*sin(pi*t)**.56
            yield 'berry',lock(r,[.05,.16,.25,.19,.26,.17,.006],37,flat=.54,twist=.46*off,sides=6)
    for s in [-1,1]:
        for i in range(3):
            q=[[s*.74,-8.74,.48],[s*2.81,-8.41,1.37],[s*4.16,-6.76,1.34+i*.49],
               [s*(4.36-.17*i),-4.44,1.04+i*1.05],[s*(4.09-.52*i),-1.63+i*.37,2.11+i*1.13],
               [s*(5.04-.57*i),.69,3.4+i*.79],[s*(7.9-i*1.34),3.86+.64*i,2.91+i*.87],
               [s*(7.34-1.84*i),6.34+i,3.78+i*.67],[s*(8.74-2.33*i),9.35+.67*i,3.74+i*1.14],
               [s*(7.48-2.1*i),12.03+.54*i,5.13+i*.79],[s*(6.17-1.71*i),13.0+i*.29,5.58+i*.66]]
            yield 'berry',lock(q,[.4,.91,1.16,.94,.91,1.06,1.19,1.07,.83,.48,.007],52,[0,0,1],.52,s*1.42,8)
            if i==0:
                v=path(q,50);t=np.linspace(0,1,50)
                v[:,0]+=s*(.33+.71*sin(12*t)*sin(t*pi)+.84*t)
                v[:,2]-=.32
                yield 'berry',lock(v,[.066,.14,.164,.18,.13,.005],47,flat=.7,sides=6)
        fine=[[s*3.38,-5.91,1.74],[s*4.46,-2.83,2.83],[s*4.29,-.03,3.42],[s*7.86,2.56,2.91],[s*8.96,4.53,3.16],[s*7.74,7.14,3.72],[s*8.69,10.73,3.16],[s*7.63,12.34,3.4],[s*7.14,13.65,4.18]]
        yield 'berry',lock(fine,[.04,.142,.18,.115,.094,.158,.054,.006],43,flat=.58,sides=6)
    for i in range(5):
        d=(i-2)/2
        yield 'wine',lock([[3.1*d,-4.45,3.1-d*d],[3.7*d,-.91,3.56-.56*d*d],[5.33*d+.71,3.57,3.68-.51*d*d],[5.71*d-.39,7.71,4.41],[5.3*d+1.17,11.53+.89*sin(i),5.23],[5.91*d,13.17+cos(i),6.61]],[.67,1.36,1.53,1.6,1.24,.65,.011],28,flat=.47,sides=7)

def front(short=False):
    for s in [-1,1]:
        q=[[s*2.2,-8.23,-3.06],[s*3.47,-6.63,-3.64],[s*3.98,-4.47,-3.38],[s*3.46,-2.61,-3.19],[s*3.68,-1.19,-2.94]]
        yield 'berry',lock([[s*3.54,-7.13,-3.49],[s*4.27,-5.4,-2.61],[s*4.37,-4.13,-1.74],[s*4.14,-2.96,-1.38],[s*4.07,-1.61,-1.47],[s*4.21,-.73,-.13],[s*4.35,-.21,1.23]],[.14,.26,.38,.34,.25,.14,.009],32,[0,0,1],.56,s*.43,7)
        if short:
            q+=[[s*4.43,-.51,-1.46],[s*5.28,-.57,.99],[s*5.33,.66,2.94],[s*4.46,3.49,3.81]]
        elif s>0:
            q+=[[s*3.16,.31,-3.52],[s*3.12,1.84,-3.91],[s*4.05,3.54,-4.18],[s*3.81,4.99,-4.1],[s*2.95,6.53,-3.97],[s*3.69,8.48,-3.73],[s*3.14,9.18,-3.91]]
        else:
            q+=[[s*4.21,-.08,-2.98],[s*4.97,1.42,-3.12],[s*4.61,2.45,-3.54],[s*3.79,3.46,-3.71]]
        yield 'berry',lock(q,[.31,.49,.42,.394,.416,.445,.35,.24,.008],48,flat=.57,twist=s*.73)
        v=path(q,44);v[:,2]-=.164;v[:,0]+=.335*cos(np.linspace(.39,12.1,44))
        yield 'berry',lock(v,[.116,.08,.113,.071,.005],42,flat=.65,sides=6)
parts=dict(face=face,head=head,bangs=bangs,wave=wave,front=front)

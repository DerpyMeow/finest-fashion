"""Rose Princess atelier patterns. Model pixels with downward Y, -Z forward."""
from functools import lru_cache
import numpy as np
from numpy import sin,cos,pi,exp
from .core import path,grid,orb,tube,TAU,unit,seal
from .materials import rgb
from .couture import silk_fold, gathered_puff, satin_loop
from .winter import cord,lathe,ring,fan as folding,handle as grip,boot as shoe

@lru_cache(maxsize=2)
def garland(res):
    # Half-drop floral repeat with five spiral ranks and satin stitch foliage.
    v,u=np.mgrid[:res,:res]/res
    ink=np.zeros_like(u)
    for q,h,R in [(.5,.5,.229),(.195,.7,.108),(.805,.7,.108),(.5,.135,.071),(.5,.887,.06)]:
        a=np.arctan2(v-h,u-q)
        r=np.hypot(v-h,u-q)/R
        for i in range(5):
            f=3+i
            radius=.121+.193*i+.103*cos(a*f+1.82*i)+.033*sin(a*f*2+i)
            ink=np.maximum(ink,exp(-((r-radius)/.042)**2)*.98+exp(-((r-radius+.06)/.064)**2)*.23)
    for s in [-1,1]:
        x=(u-.5)*s
        line=.53+.26*sin((x-.10)*9)
        ink=np.maximum(ink,.96*exp(-((v-line)/.006)**2)*(x>.13))
        for cx,cy,w,h,tilt in [(.394,.311,.16,.044,.52),(.352,.43,.105,.038,.15),(.243,.265,.068,.025,1.04),(.118,.81,.073,.038,.5),(.31,.88,.119,.046,-.14),(.42,.56,.082,.034,-.78),(.125,.197,.067,.026,-.76)]:
            d=(x-cx)*cos(tilt)+(v-cy)*sin(tilt)
            j=(v-cy)*cos(tilt)-(x-cx)*sin(tilt)+.014*sin(21*d)
            l=(d/w)**2+abs(j/h)**1.23
            ink=np.maximum(ink,np.where(l<1,.41+.23*cos(231*d-88*abs(j))+.35*exp(-(j/.003)**2),0)+.48*exp(-((l-1)/.127)**2))
    return np.clip(ink,0,1)
def textile(kind,color,res,seed=27):
    y,x=np.mgrid[:res,:res]/res
    X,Y=x*TAU,y*TAU
    base=rgb(color)
    alpha=np.ones_like(y)
    shine=.03*cos(3*X+.48*sin(Y))+.07*np.maximum(cos(2*X+.56*sin(Y)),0)**10+.012*sin(X*57)
    def floral(i,j):
        return garland(res)[np.floor(j*res).astype(int)%res,np.floor(i*res).astype(int)%res]
    def tint(b,c,f):
        return b+(rgb(c)-b)*np.clip(f,0,1)[:,:,None]
    if kind=='rose_skirt':
        base=tint(base,'#ba756d',.167*(1-y)**4+.064*cos(Y*2+.34*sin(X)))
        w=y+.024*cos(X)
        pattern=floral(x,(w-.67)*3.36)*((w>.67)&(w<.96))
        base=tint(base,'#c77d7f',.38*pattern+.36*(abs(w-.924)<.0025))
        base=tint(base,'#fff6e8',.8*np.roll(pattern,2,axis=0)+.67*(abs(w-.931)<.003))
        shine+=.024*sin(83*Y)**8+.085*exp(-((y-.53-.07*sin(X))/.16)**2)
    elif kind=='rose_corset':
        m=floral(3*x,2*y)
        base=tint(base,'#bd686d',.69*m+.19*y)
        base=tint(base,'#fffbed',np.roll(m,-3,axis=1)*.91)
    elif kind=='rose_petal':
        base=tint(base,'#a34e56',.43*(1-y)**1.8+.17*abs(2*x-1)**2)
        base=tint(base,'#fff4dc',.53*y**6)
        shine=.04*sin(7*X+.2*sin(Y))
    elif kind=='rose_veil':
        w=y+.012*cos(9*X)
        rim=np.minimum(np.minimum(x,1-x),1-w)
        m=floral(x*9,w*9)*(rim<.131)
        alpha=.257+.081*cos(X*9+sin(Y))+.022*sin(X*63)*sin(Y*69)+.61*m+.56*(abs(rim-.019)<.004)
        alpha+=.69*(cos(X*23)+cos(Y*18)>1.984)
        base=tint(base,'#f7c9b4',.58*m)
        shine*=.65
    elif kind=='rose_fan':
        m=floral(x*7,y*2.8)
        base=tint(base,'#fff6e5',.64*m+.94*y**3+.57*(cos(16*X)>.88))
        alpha=np.where(y>.69,.17+.83*m+.35*(cos(16*X)>.78),1.)
    elif kind!='rose_silk':raise ValueError(kind)
    out=base*(1+shine[:,:,None])+np.random.default_rng(seed).normal(0,1.7,(*x.shape,1))
    return np.dstack((out,alpha*255)).clip(0,255).astype('uint8')

def bloom(center,radius,normal=(0,0,-1),pale=False,detail=False,phase=0):
    # The lip rolls outward as the petal opens. Offset successive ranks.
    axis=unit(np.array(normal,float))
    e=unit(np.cross([0,1,0],axis));f=np.cross(axis,e)
    rows=[(3,.31,.57),(5,.57,.46),(7,.81,.32),(8,1,.19)] if detail else [(4,.57,.41),(6,1,.22)]
    u,t=np.meshgrid(np.linspace(-1,1,10 if detail else 6),np.linspace(0,1,6 if detail else 4))
    for j,(n,r,h) in enumerate(rows):
        for i in range(n):
            a=phase+TAU*i/n+j*2.4+(pi*1.35/n)*u+.29*t
            d=r*(.24+.8*t-.21*u*u*t+.037*sin(a*4)*t)
            z=h*(.2+.9*t)+.24*sin(t*pi)-.104*u*u*t+.044*t*sin(a*5+j)
            p=center+radius*((cos(a)*d)[:,:,None]*e+(sin(a)*d)[:,:,None]*f+z[:,:,None]*axis)
            yield 'leaf' if pale else 'petal',grid(p)
    yield 'pearl' if not detail else 'ribbon',orb(center+axis*.51*radius,radius*.177,8,5)

def gown(a,t,train,outer):
    front=cos(a);rear=np.maximum(0,-front);offset=1 if outer else 0
    # The outer skirt spills over an inset, independently pleated lower tier.
    ext=train*rear**2.5*t**2.7
    height=(11.58 if outer else 14.01)
    sweep=.49*cos(4*a-.26)+.26*sin(7*a+.77)+.144*sin(15*a)
    y=9.42+height*t+t**3*(sweep*(1 if outer else .31)+.21*sin(3*a))
    y+=np.minimum(ext*.21,1.74 if outer else .27)
    y=np.minimum(y,22.85 if outer else 23.76)
    shift=13*a+.46*cos(5*a+2*t)+.2*sin(7*a-1.4*t)+.39*offset
    fold=.64*cos(shift)-.173*cos(shift*2)+.22*cos(6*a+1.63*t)+.11*sin(24*a+3.4*t)
    fold*=.19+.86*t**.64
    sweep=1-(1-t)**(1.60 if outer else 1.78)
    radius=3.73+(.19*offset)+(7.05+1.39*offset)*sweep+fold+.21*ext
    z=2.42+.13*offset+(5.28+1.32*offset)*sweep+.76*fold+rear*t**2*1.33
    return np.stack([radius*sin(a),y,-front*z+ext],-1)
def skirt(train=0):
    for outer in (False,True):
        for i in range(8):
            u,t=np.meshgrid(np.linspace(0,1,18),np.linspace(0,1,20))
            a=(u+i+.5)*TAU/8
            p=gown(a,t,train,outer)
            yield 'blush' if outer else 'ivory',grid(p)
            rim=p[-1];n=np.stack((sin(a[0]),np.zeros_like(a[0]),-cos(a[0])),1)
            yield 'ribbon' if outer else 'silk',tube(rim,.067,5)
            yield 'pearl',tube(rim+n*.053-[0,.042,0],.031,5)
            b=np.linspace(0,1,4)[:,None,None]
            turn=rim[None]+np.sin(b*pi/2)*(-.39*n[None])+b*[0,-.177,0]
            yield 'lining' if outer else 'blush',grid(turn)
            if not outer:
                q=np.linspace(0,1,5)[:,None,None]
                yield 'silk',grid(rim[None]+q*(n[None]*(.084+.136*cos(56*a[0]))[:,None]+[0,.24,0]))

def bodice():
    chest=lathe([[-1,1.98,1.64],[-.28,2.15,1.73],[.38,3.32,2.08],[1.17,4.5,2.27],[2.61,4.32,2.32],[3.24,4.17,2.5]],48,.76)
    yield 'skin',chest
    yield 'skin',seal(chest,48,.75)
    yield 'corset',lathe([[2.28,4.27,2.43],[3.14,4.34,2.65],[4.41,4.16,2.66],[6.7,3.64,2.37],[8.43,3.52,2.28],[9.65,4.09,2.7],[10.1,4.37,2.84]],48,.76)
    for s in [-1,1]:
        # Two overlapping folds cross beneath the boutonniere.
        for i in [0,1]:
            pts=[[0,3.05+i*.36,-2.97],[s*1.95,2.76+i*.73,-2.95],[s*3.82,2.29+i*.67,-2.18],[s*4.69,1.66+i*.59,-.87],[s*4.52,1.43+i*.61,.87],[s*3.12,1.75+i*.71,2.15],[0,2.05+i*.73,2.49]]
            band,edge=silk_fold(pts,s,i)
            yield 'silk' if i==0 else 'blush',band
            yield 'gold' if not i else 'pearl',tube(edge,.029,5)
        # Fine gathered flounce joining the diagonal silk folds to the sleeve.
        u,t=np.meshgrid(np.linspace(0,1,41),np.linspace(0,1,6))
        x=.56+3.82*u+.26*u*t
        y=3.33-.79*u+.44*sin(u*pi)+(.32+.33*u)*t+.085*sin(10*TAU*u)*t
        z=-3.06+1.25*u**3-.087*cos(9*TAU*u)*t-.15*t
        p=np.stack([s*x,y,z],2)
        yield 'silk',grid(p,reverse=s<0)
        yield 'ribbon',tube(p[-1],.036,5)
        for pt in p[-1,2::4]: yield 'pearl',orb(pt,.068,6,4)
        yield 'ribbon',cord([[s*.64,3.24,-3.43],[s*1.73,3.33,-3.24],[s*3.54,2.87,-2.77],[s*4.35,2.17,-1.58]],.061)
        for x in (1.22,2.94):
            a=np.arcsin((x/4.34)**(1/.76))
            prof=np.array([[3.65,4.29,2.69],[4.4,4.16,2.66],[6.7,3.64,2.37],[8.43,3.52,2.28],[9.57,4.04,2.69]])
            y,r,z=prof.T
            pts=np.stack([s*(r*sin(a)**.76-.33*(y-3.65)/6),y,-z*cos(a)**.76-.13],1)
            yield 'ribbon',cord(pts,.043)
            yield 'pearl',cord(pts+[s*.084,0,0],.029)
        line=path([[s*2.11,-.1,-1.74],[s*1.44,.65,-2.19],[0,1.37,-2.39]],15)
        yield 'gold',tube(line,.035,6)
        for pt in line[2::3]:yield 'pearl',orb(pt,.076,6,4)
        for j in range(2):
            yield 'gold',cord([[0,3.45,-3.43],[s*.83,3.85+j*.24,-3.31],[s*1.88,3.65+j*.31,-3.11],[s*3.18,3.22+j*.24,-2.72]],.032)
    yield 'gold',orb([0,1.43,-2.42],[.21,.32,.11],10,6)
    yield 'pearl',orb([0,1.5,-2.51],[.14,.226,.106],8,5)
    yield from bloom(np.array([0,3.12,-3.28]),1.31,detail=True)
    yield 'gold',orb([0,4.28,-3.37],[.31,.53,.22],10,6)
    yield 'gem',orb([0,4.27,-3.55],[.24,.41,.188],10,6,True)
    yield 'pearl',orb([0,4.89,-3.36],.136,8,5)

def sash():
    a,t=np.meshgrid(np.linspace(0,TAU,65),np.linspace(0,1,6))
    c=cos(a);s=sin(a)
    y=7.66+t*.88+1.12*np.maximum(0,c)**5
    p=np.stack([(3.71+t*.42)*np.sign(s)*abs(s)**.79,y,-(2.47+.39*t)*np.sign(c)*abs(c)**.76],2)
    yield 'ribbon',grid(p,True)
    for edge in [p[0],p[-1]]:yield 'lining',tube(edge,.05,5,closed=True)
    a,t=np.meshgrid(np.linspace(0,TAU,97),np.linspace(0,1,6))
    c=cos(a);s=sin(a)
    r=.14*cos(32*a)*t
    p=np.stack([(4.06+1.21*t+r)*s,8.39+1.67*t+1.13*np.maximum(c,0)**5+.089*t*sin(32*a),-(2.69+.99*t+r)*c],2)
    yield 'blush',grid(p,True)
    yield 'lining',tube(p[-1],.062,5,closed=True)
    # Gather the waistband into the base of the knot.
    yield 'ribbon',orb([0,9.45,-3.04],[1.25,.85,1.1],14,8)
    for side in [-1,1]:
        yield 'ribbon',cord([[side*3.21,8.41,-1.53],[side*2.04,8.93,-2.31],[side*.54,9.41,-3.45]], [.33,.42,.37],14,8,.69)
        loop,lip=satin_loop(side)
        yield 'ribbon',loop
        yield 'lining',tube(lip,.044,6,closed=True)
        yield 'pearl',tube(lip-[0,0,.035],.019,5,closed=True)
    yield 'ribbon',knot()
    
def knot():
    m=gathered_puff([[8.87,.12,.14],[9.03,.58,.43],[9.62,.644,.626],[10.22,.59,.49],[10.46,.12,.13]],0,.073,12,6)
    m.vertices[:,2]-=4.06
    m.vertices[:,0]+=.124*sin(3*(m.vertices[:,1]-9.69))
    return m

def tails():
    # The edge of each ribbon follows the front seam. The same skirt grip moves both.
    for s in [-1,1]:
        u,t=np.meshgrid(np.linspace(-1,1,11),np.linspace(0,1,26))
        y=9.81+(7.54+1.17*s)*t+.56*t**6*(1-abs(u+.15))
        x=s*(.34+.84*t+.27*sin(4.73*t)) + u*(.45+.39*t)
        height=np.clip((y-9.42)/11.58,0,1)
        a=np.arcsin(x/(3.92+8.44*(1-(1-height)**1.6)))
        z=gown(a,height,0,True)[:,:,2]-.31-.76*(1-t)**5+.13*sin(4*u+.44*t)+.12*cos(t*9)
        p=np.stack([x,y,z],2)
        yield 'ribbon',grid(p)
        for edge in (p[:,0],p[:,-1],p[-1]):yield 'lining',tube(edge,.038,5)
        yield 'gold',tube(p[-2]-[0,0,.03],.022,5)

def sleeve(side=1,glove=False):
    cx=side*5.95
    arm=lathe([[.58,.16,.21],[.85,1.1,1.12],[1.74,1.34,1.41],[3.26,1.09,1.25],[5.63,.93,.91],[7.08,.97,1.05],[9.67,.79,.77]],24,.8,cx=cx)
    yield 'skin',arm
    yield 'skin',seal(arm,24,.02,2)
    # Gathered balloon and turned over silk collar.
    yield 'blush',gathered_puff([[1.5,1.32,1.42],[2.01,1.55,1.69],[3.21,1.84,1.92],[4.15,1.93,1.92],[4.98,1.71,1.82],[5.38,1.26,1.31]],cx,.089,14)
    yield 'silk',gathered_puff([[.91,1.02,1.19],[1.24,1.52,1.54],[1.77,1.65,1.69],[2.28,1.54,1.51],[2.84,1.91,1.84]],cx,.041,9)
    yield 'gold',ring(1.55,1.34,1.597,.037,cx)
    yield 'ribbon',gathered_puff([[5.24,1.43,1.52],[5.58,1.48,1.44],[5.86,1.34,1.29]],cx,.043,6)
    for j,(h,r,d,flare,count) in enumerate([(2.58,1.8,.77,.36,16),(5.66,1.33,.68,.36,9),(5.85,1.18,2.86,.88,10),(8.54,1.85,.62,.34,18)]):
        a,t=np.meshgrid(np.linspace(0,TAU,5*count+1),np.linspace(0,1,6 if j!=2 else 10))
        phase=count*a+.43*sin(3*a+.72*t)+.45*t
        w=r+flare*(.84*t+.16*sin(t*pi/2))+.124*sin(phase)*(.13+.87*t)+.056*sin(4*a+t)*t
        y=h+d*t+(.088*sin(phase+.31)+.074*cos(4*a+.57))*t
        if j>=2:y+=.48*(1+cos(a))*(t if j==2 else 1)
        p=np.stack([cx+w*sin(a),y,-w*cos(a)],2)
        yield ['silk','ribbon','corset','silk'][j],grid(p,True)
        yield 'ribbon' if j!=1 else 'lining',tube(p[-1],.033,5,closed=True)
        if j==2:yield 'gold',tube(p[-2],.026,5,closed=True)
    yield 'ivory' if glove else 'skin',lathe([[8.45,.96,.95],[9.21,.878,.867],[10.48,.828,.85],[10.77,.966,.927],[11.57,.92,.89],[11.95,.69,.64],[12.01,.04,.04]],24,.8,0,cx)
    yield 'gold',ring(.91,10.22,.905,.049,cx)
    for a in np.linspace(0,TAU,13)[:-1]:
        yield 'pearl',orb([cx+.9*sin(a),10.22,-.91*cos(a)],.089,6,4)
    if glove:
        yield 'ribbon',ring(.962,9.88,.95,.08,cx)
        yield 'petal',orb([cx,9.91,-.985],[.177,.18,.105],8,4)
def boots():
    for mat,m in shoe():
        yield dict(deep='lining',ivory='silk',silver='gold',ice='petal')[mat],m
    yield from bloom(np.array([0,22.56,-1.68]),.45,(0,-.76,-.66))

def bangs():
    # Feathered fringe, tapered to leave the eyes unobstructed.
    # Sweep the roots over the rounded forehead, exiting the crown tangentially.
    for i in range(16):
        b=(i-7.5)/7.5
        x=3.28*b+.067*sin(i*2.7)
        y=-4.41-.3*abs(b)**1.5+.208*sin(i*2.28)+.134*cos(i*5)
        z=-4.33+.31*abs(b)**4
        curl=.74*cos(b*2.56)-.12
        h=.77+.21*sin(i*2.3)
        q=[[.52*x+.61,-8.64,-2.95],[.65*x+.67,-8.655+.11*b*b,-3.72+.25*b**4],[.73*x+.77,-8.28,-4.26+.20*b**4],[.84*x+.69,-7.46,-4.565+.21*b**4],[.91*x+.47,-6.65,-4.68+.22*b**4],[x+.134+.112*cos(i),-5.46,z-.32*h],[x-.59*curl,y,z+.052]]
        lock=cord(q,[.09,.25,.335,.379,.399,.365,.29*h+.105,.188,.047],26,9,.64)
        v=lock.vertices
        feather=np.clip((-v[:,1]-5.48)/1.7,0,1)[:,None]
        surface=unit(np.stack([.18*v[:,0],np.minimum(0,v[:,1]+6.84)*.64,-np.ones(len(v))],1))
        v[:,5:]=unit(v[:,5:]*(1-.69*feather)+surface*.69*feather)
        yield 'honey' if i%5==1 else 'flax',lock
    for i in range(5):
        q=[[.88-.26*i,-8.61,-3.51],[1.02-i*.47,-8.18,-4.38],[.97-i*.65,-7.41,-4.824],[.78-i*.82,-6.32,-4.87],[.23-i*.88,-5.44+.13*i,-4.82],[.14-i*.96,-4.51+.22*cos(i),-4.46]]
        m=cord(q,[.038,.138,.185,.162,.11,.031],23,7,.52)
        v=m.vertices
        v[:,5:]=unit(v[:,5:]+np.clip((-v[:,1]-5.5)/1.8,0,1)[:,None]*[0,-.37,-1.17])
        yield 'flax',m
    for s in (-1,1):
        for k in range(3):
            q=[[s*(1.39+k*.5),-8.24,-2.7],[s*3.62,-7.22+k*.49,-3.97],[s*4.28,-5.6+k*.65,-2.98],[s*4.48,-4.78+k*.63,.25],[s*3.67,-4.52+k*.55,3.77],[s*2.08,-4.28+k*.32,4.43]]
            yield 'honey' if k==2 else 'flax',cord(q,[.34,.492,.467,.46,.43,.18],29,9,.64)
        yield 'gold',cord([[s*4.06,-2.44,-2.79],[s*4.19,-1.26,-2.98],[s*4.19,-.43,-3.25]],.052)
        yield 'pearl',orb([s*4.19,-.39,-3.25],[.19,.29,.18],9,6)
def curls():
    for s in [-1,1]:
        q=[[s*2.78,-7.53,-3.56],[s*3.59,-6.27,-4.09],[s*3.78,-4.16,-4.35],[s*3.46,-2.42,-4.25],[s*4.05,-.75,-3.79],[s*4.43,.45,-3.13],[s*4.02,1.61,-3.06],[s*3.19,2.88,-3.57],[s*3.12,4.23,-3.27],[s*3.79,5.01,-3.03],[s*3.49,5.65,-3.05]]
        yield 'flax',cord(q,[.23,.69,.61,.47,.51,.58,.52,.41,.28,.17,.008],44,10,.66)
        v=path(q,40)
        t=np.linspace(0,1,len(v))
        v[:,0]+=s*(.37*cos(10*t)+.1)
        v[:,2]-=.22
        yield 'honey',tube(v,[.062,.19,.18,.094,.005],6,.61)
        v[:,0]-=s*(.68+.29*cos(15*t));v[:,2]+=.24
        yield 'flax',tube(v,[.048,.12,.093,.05,.008],6,.71)
def waves():
    for k,count in enumerate([8,7,5]):
        for j in range(count):
            b=2*j/(count-1)-1
            phase=j*.59+k*2.87
            t=np.linspace(0,1,37)
            y=-4.98+t*(16.98-1.06*k-.68*abs(b)+.68*sin(5*j+k))
            x=b*(3.25+.68*sin(pi*t)+2.87*t)+(.43+.71*t)*sin(phase+10.71*t+.54*sin(4*t))
            z=3.52+k*.58+.48*t+.41*sin(phase+12*t)-1.12*b*b+.92*t**3
            p=np.stack([x,y,z],1)
            yield ['honey','flax','flax'][k],tube(p,[.48,.98,1.04,1.04,.97,.89,.72,.55,.31,.009],10,.72,twist=.46*cos(j))
            if k:
                p[:,0]+=.39*cos(t*11+phase)
                p[:,2]+=.49
                yield 'flax',tube(p,[.1,.23,.23,.16,.12,.005],6,.7)
def flowers():
    for s in [-1,1]:
        yield 'honey',cord([[s*1.41,-4.14,4.46],[s*2.86,-3.66,4.94],[s*4.07,-3.58,3.14],[s*4.12,-4.07,1.74]],[.48,.72,.52,.23],20,8)
        yield 'gold',cord([[0,-3.1,5.48],[s*2.46,-3.43,5.68],[s*3.99,-3.61,4.08],[s*4.59,-4.22,1.96]],.067)
        for j,(x,y,z,r) in enumerate([(1.18,-3.34,4.89,.59),(2.32,-3.77,4.87,.83),(3.46,-4.15,4.41,.78),(3.41,-3.04,4.56,.63),(4.09,-3.64,3.64,.78),(4.31,-4.3,2.77,.69),(4.52,-3.49,2.15,.49),(2.44,-2.84,5.11,.46)]):
            yield from bloom(np.array([s*x*1.051,y,z+.99*min(1,(z-2)/1.96)]),r*1.18,(s*x/4.6,-.12,(z-1.58)/3.25),j%3!=1,phase=j)
        for j in range(11):
            a=j/10
            yield 'pearl',orb([s*4.54*sin(a*1.34),-3.78-.81*a+.19*cos(j*4),5.85*cos(a*1.06)+.16],.118,6,4)
    yield from bloom(np.array([0,-3.28,5.82]),.87,(0,0,1),True)
def veil():
    # A single layer of transparent tulle with a rolled edge, gathered at both temples.
    u,t=np.meshgrid(np.linspace(-1,1,69),np.linspace(0,1,29))
    a=u*pi/2
    x=(4.52+3.84*t+1.28*sin(t*pi*.82))*sin(a*.94)
    y=-3.38-.57*u*u+(15.57-2.44*u*u)*t+.28*t**3*cos(5*pi*u)
    fold=.36*cos(8*pi*u+.57*sin(2*pi*t))+.12*cos(15*pi*u-2*t)
    z=2.52+2.95*cos(a)+t*1.57+.64*sin(pi*t)+fold*(.24+.72*t)
    z+=.94*np.minimum(1,t*6)
    p=np.stack((x,y,z),2)
    yield 'veil',grid(p,reverse=True)
    for edge in [p[:,0],p[-1],p[:,-1]]:
        yield 'pearl',tube(edge,.056,5)
        for pt in edge[1::3]:yield 'gold',orb(pt,.079,6,4)
def fan():
    for mat,m in folding():
        yield dict(silver='gold',navy='ribbon',ivory='pearl',fan='fan')[mat],m
def handle():
    for mat,m in grip():yield 'gold' if mat=='silver' else 'petal',m
    yield from bloom(np.array([0,-.04,-.37]),.43)
parts=dict(skirt=skirt,bodice=bodice,sash=sash,tails=tails,sleeve=sleeve,boots=boots,bangs=bangs,curls=curls,waves=waves,flowers=flowers,veil=veil,fan=fan,handle=handle)

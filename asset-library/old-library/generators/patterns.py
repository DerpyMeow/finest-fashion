"""Each pattern yields (material, mesh) pairs. Angles in degrees unless specified."""
import numpy as np
from .core import path,grid,tube,orb,join,unit,TAU
from numpy import sin,cos,pi
patterns={}
def pattern(*names):
    def add(f):
        for n in names:patterns[n]=f
        return f
    return add

def field(n,m):
    return np.meshgrid(np.linspace(0,1,n+1),np.linspace(0,1,m+1))

def polar(a,y,x,z):
    return np.stack((x*sin(a),y,-z*cos(a)),axis=-1)

def trim(p,depth,waves,ruffle):
    u,t=field(len(p)-1,7)
    a=TAU*waves*u
    offset=ruffle*(.55+sin(a+.7*t))*t
    radial=unit(p*[1,0,1])
    return grid(p[None]+offset[:,:,None]*radial[None]+np.stack((u*0,depth*t+.18*depth*sin(a)*t*t,u*0),2))

@pattern('gown','underskirt','panel','cape','cloak','coat','bodice','corset','jacket','sleeve','glove','boot','hat','bonnet','collar','ruffle')
def lathe(kind,material,profile=None,origin=(0,0,0),arc=None,scale=(1,1,1),pleats=0,depth=.0,
          flare=1.,train=0,lift=0,asymmetry=0,scallops=0,scallop=0,neck=0,hem=None,
          hem_depth=.5,hem_waves=22,trim_width=.18,segments=64,rows=24,fur=None,density=55):
    dress=[[9.25,3.45,2.29],[11,4.36,3.08],[15,7.58,5.32],[20,9.5,6.46],[23.65,10.2,7.12]]
    bodice=[[.1,3.8,2.05],[2.7,4.05,2.48],[6.5,3.48,2.18],[9.65,3.35,2.21]]
    mantle=[[-.34,2.5,2.32],[.58,5.8,2.94],[2.1,7.8,3.52],[6.7,8.62,4.48],[9,8.84,5.06]]
    sleeve=[[-.02,.25,.35],[.64,1.38,1.55],[2.24,1.54,1.54],[3.33,1.1,1.1],[6,1.14,1.12],[9.89,.91,.94]]
    defaults=dict(cape=mantle,cloak=mantle,jacket=bodice,coat=bodice,corset=bodice,bodice=bodice,
        sleeve=sleeve,glove=[[4.6,1.16,1.16],[7.4,1.08,1.08],[9.8,.94,.94],[11.6,1,1],[12,.29,.29],[12.06,.015,.015]],
        boot=[[12,.95,1],[19,.93,1],[22,1,1.16],[23.4,1.12,1.56],[23.87,.96,1.43],[23.89,.025,.025]],
        hat=[[-11,.06,.06],[-10.65,3,3],[-9.55,4.7,4.7],[-7.3,5.7,5.65],[-6.5,5.72,5.72]],
        bonnet=[[-10,.08,.09],[-9,4.21,4.4],[-6,5.92,6],[-3,5.69,5.87],[.12,5.12,5.43]],
        collar=[[-.38,2.4,2.22],[.3,3.16,2.42],[1,4.46,2.78]],ruffle=[[0,1.1,1.1],[1,1.75,1.75]])
    if profile is None:profile=defaults.get(kind,dress)
    if arc is None:arc={'bonnet':[43,317],'cape':[11,349],'cloak':[27,333],'panel':[-27,27]}.get(kind,[0,360])
    u,t=field(segments,rows)
    a=np.radians(arc[0]+(arc[1]-arc[0])*u)
    h,x,z=path(profile,rows+1).T[:,:,None]
    if min(x.min(),z.min())<=0:raise ValueError('Profile crossed its axis')
    rear=np.maximum(0,-cos(a))**2
    pleat=depth*sin(a*pleats+.46*sin(3*a+2*t))*(.16+.84*t**1.4) if pleats else 0
    amp=(1+(flare-1)*t*t)*(1+asymmetry*.1*sin(a)*t)
    y=h+lift*t*t+asymmetry*sin(a)*t**2+scallop*sin(scallops*a)*t**4+neck*np.maximum(0,cos(a))**3*(1-t)**5
    reach=train*rear*t**2
    # Ease longer trains onto the floor and give the back a wider sweep.
    y=np.minimum(y+reach*.155,23.93) if train else y
    p=polar(a,y,(x+pleat)*amp+.24*reach,(z+.8*pleat)*amp)
    p[:,:,2]+=reach
    p=p*scale+origin
    yield material,grid(p,abs(arc[1]-arc[0])==360)
    if hem:yield hem,trim(p[-1],hem_depth,hem_waves,trim_width)
    if fur:
        edge=p[-1]
        if kind=='bonnet':edge=np.vstack([p[:-1,0],edge,p[-2::-1,-1]])
        yield fur,pelt(edge,trim_width,density)

def pelt(points,radius,density,seed=9):
    rng=np.random.default_rng(seed);p=np.asarray(points,float)
    closed=np.linalg.norm(p[-1]-p[0])<1e-6
    parts=[tube(p,radius,14,closed=closed)]
    for i in range(density):
        v=(i+rng.random())/density*(len(p)-1)
        j=int(v);t=v-j
        a=(1-t)*p[j]+t*p[j+1]
        tangent=unit(p[j+1]-p[j])
        n=unit(np.cross(tangent,np.eye(3)[np.argmin(abs(tangent))]))
        angle=TAU*i*.618034
        out=n*cos(angle)+np.cross(n,tangent)*sin(angle)
        fall=unit(out*.5+np.array([0,1,0])+tangent*rng.uniform(-.5,.5))
        end=a+radius*(out*1.18+fall*rng.uniform(.36,.94))
        parts.append(tube([a+radius*out*.69,a+radius*out*1.07,end],radius*np.array([.42,.31,.025]),6,.65))
    return join(parts)

@pattern('fur','stole','boa')
def fur(kind,material,points,radius=.64,density=110,seed=5,samples=64):
    yield material,pelt(path(points,samples),radius,density,seed)

@pattern('lock','curl','braid','bangs','hair','strand','chain','ribbon','cord')
def curve(kind,material,points,radius=.35,samples=32,sides=10,turns=2,amplitude=.44,
          taper=.035,width=1.,twist=0.,count=6,spacing=.57):
    p=path(points,samples)
    t=np.linspace(0,1,samples);a=TAU*t*turns
    if kind=='ribbon':
        s=np.linspace(-1,1,7)[None]
        ang=(t*twist)[:,None]
        yield material,grid(p[:,None]+np.stack([s*cos(ang),.085*sin(pi*s)*t[:,None],s*sin(ang)],2)*width/2)
    elif kind=='chain':
        links=[]
        for i,c in enumerate(p):
            d=unit(p[min(i+1,samples-1)]-p[max(0,i-1)])
            u=unit(np.cross(d,np.eye(3)[np.argmin(abs(d))]))
            if i%2:u=np.cross(d,u)
            ang=np.linspace(0,TAU,13)[:,None]
            links.append(tube(c+radius*(d*cos(ang)*1.48+u*sin(ang)),.21*radius,6,closed=True))
        yield material,join(links)
    elif kind=='braid':
        for k in range(3):
            b=a+k*TAU/3
            yield material,tube(p+amplitude*np.stack((sin(b),t*0,.42*sin(2*b)),1),[radius,radius,taper],sides)
    elif kind=='bangs':
        for k in range(count):
            q=p.copy();q[:,0]+=(k-(count-1)*.5)*spacing*(.65+.43*t)
            q[:,1]-=.32*t*t*cos(1.84*k)
            yield material,tube(q,[radius*.7,radius,taper],sides,.52,twist)
    else:
        if kind=='curl':p+=amplitude*np.stack((sin(a),t*0,cos(a)),1)*np.sin(t*pi*.88)[:,None]
        yield material,tube(p,radius if kind=='cord' else [radius*.75,radius,.78*radius,taper],sides,width,twist)

@pattern('veil','drape','sash')
def sheet(kind,material,points,width=8.,spread=1.5,pleats=7,depth=.36,scallop=.08,segments=44,rows=28):
    u,t=field(segments,rows)
    p=path(points,rows+1)[:,None]+np.stack([(u-.5)*width*(1+t*(spread-1)),
        t**3*(scallop*sin(TAU*u*pleats)-1.35*(2*u-1)**2),
        depth*sin(TAU*u*pleats+.65*t)-width*.13*(2*u-1)**2],2)
    yield material,grid(p,reverse=True)

@pattern('pearl','gem','earring','brooch','beads','necklace')
def jewels(kind,material,origin=(0,0,0),size=.21,points=None,count=15,faceted=False):
    centers=path(points,count) if points else [origin]
    yield material,join([orb(c,size,8,5,faceted or kind=='gem') for c in centers])

@pattern('puff','cuff','bell_sleeve')
def cuff(kind,material,start=0.,length=3.,radius=1.25,fullness=.48,folds=12,hem=None,segments=40):
    u,t=field(segments,13)
    fullness_curve=sin(pi*t) if kind=='puff' else t**1.6
    r=radius+fullness_curve*fullness+.073*sin(2*pi*folds*u+.44*t)
    y=start+t*length
    p=polar(2*pi*u,y,r,r)
    yield material,grid(p,True)
    if hem:yield hem,trim(p[-1],.57,folds,.12)

@pattern('flower','rose','cluster')
def bloom(kind,material,origin=(0,0,0),radius=1,petals=7,layers=3,center=None,points=None,count=4):
    for o in (path(points,count) if points else [origin]):
        parts=[]
        for j in range(layers):
            r=radius*(1-.68*j/layers)
            for k in range(petals):
                u,t=field(7,6)
                a=TAU*(k+.48*j+(u-.5)*1.29)/petals
                x=r*(.12+.88*t)*(1-.35*(2*u-1)**2)
                z=radius*(-.11*j-.3*sin(pi*t)-.16*t+.14*(2*u-1)**2)
                parts.append(grid(o+np.stack([x*sin(a),x*cos(a),z],2)))
        yield material,join(parts)
        yield center or material,orb(np.asarray(o)-[0,0,radius*.14*layers],radius*.19)

@pattern('bow')
def bow(kind,material,origin=(0,0,0),width=4,height=1.35,depth=.55):
    u,t=field(14,11);a=TAU*u
    for side in [-1,1]:
        p=np.stack((side*width*.5*(.03+.97*t-.08*t**7*(1+sin(a))),
             height*(.11+.42*t)*sin(a)-.24*t,depth*cos(a)*(.38+.52*t)),axis=2)
        yield material,grid(p+origin,True,side>0)
    yield material,orb(origin,[width*.102,height*.29,depth*.85])

@pattern('fan')
def fan(kind,material,ribs,panels=16,length=5.18,inner=1.66):
    for i in range(panels):
        u,t=field(6,3);a=-1+2*(i+u)/panels
        r=inner+t*(length-inner+.13*sin(pi*u))
        m=grid(np.stack((a,-r,-.068*cos(TAU*u)),2),reverse=True)
        m.vertices[:,3]=(a.ravel()+1)/2
        yield material,m
    for a in np.linspace(-1,1,panels+1):
        yield ribs,grid([[[a-.006,-r,-.09],[a+.006,-r,-.09]] for r in (.04,length)],reverse=True)

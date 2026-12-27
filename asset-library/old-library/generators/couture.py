"""Reusable folded trims and fabric profiles, in model-pixel space."""
import numpy as np
from numpy import sin, cos, pi
from .core import unit, path, grid, tube, join, TAU

def ermine(points,radius,density,seed=14):
    """A rippled undercoat and overlapping, low rounded locks on the same spine."""
    p=np.asarray(points,float)
    rng=np.random.default_rng(seed)
    length=np.linalg.norm(np.diff(p,axis=0),axis=1)
    arc=np.r_[0,length.cumsum()]
    main=tube(p,radius,18,closed=np.allclose(p[0],p[-1]))
    v=main.vertices.reshape(len(p),19,8)
    a=v[:,:,3]*TAU
    b=arc[:,None]/arc[-1]*TAU
    ripple=.034*cos(5*a+round(len(p)*.29)*b)+.022*sin(8*a-round(len(p)*.18)*b)
    v[:,:,:3]+=(v[:,:,:3]-p[:,None])*ripple[:,:,None]
    out=[main]
    # One continuous direction field along the entire trim, including the bends.
    axes=unit(v[:,0,:3]-p)
    u,w=np.meshgrid(np.linspace(-1,1,5),np.linspace(-1,1,4))
    for i in range(density):
        distance=(i+rng.uniform(.17,.83))*arc[-1]/density
        j=np.searchsorted(arc,distance)-1
        fraction=(distance-arc[j])/length[j]
        t=(p[j+1]-p[j])/length[j]
        q=p[j]+fraction*length[j]*t
        axis=axes[j]*(1-fraction)+axes[j+1]*fraction
        n=unit(axis-t*np.dot(t,axis))
        angle=TAU*i*.61803399+rng.uniform(-.29,.29)
        normal=n*cos(angle)+np.cross(n,t)*sin(angle)
        cross=np.cross(t,normal)
        slope=rng.uniform(-.5,.5)
        long=t*cos(slope)+cross*sin(slope)
        wide=cross*cos(slope)-t*sin(slope)
        size=rng.uniform(.82,1.16)
        along=.54*size*u
        across=.346*size*w*(1-.12*u)+.065*(1-u*u)
        height=1.12+.046*size-.177*u*u-.235*w*w+.02*u
        xyz=q+radius*(along[:,:,None]*long+across[:,:,None]*wide+height[:,:,None]*normal)
        tuft=grid(xyz)
        # Blend the edge normals into the undercoat to avoid a hard scale pattern.
        tuft.vertices[:,5:]=unit(tuft.vertices[:,5:]*.61+normal*.39)
        out.append(tuft)
    return join(out)

def silk_fold(points,side,layer):
    """Roll the two margins under a broad, gently creased bias-cut strip."""
    p=path(points,38)
    tangent=unit(np.gradient(p,axis=0))
    outward=unit(np.cross([0,1,0],tangent))*side
    down=unit(np.cross(tangent,outward))*side
    t=np.linspace(0,1,len(p))[:,None]
    u=np.linspace(-1,1,11)[None,:]
    width=.33+.195*sin(pi*t)**.62+.065*sin(5*pi*t)**2
    drape=width*u+.115*sin(4*pi*t)*(1-u*u)
    loft=.105+.13*(1-u*u)-.103*u**8+.053*cos(5.5*u+4*t+layer)-.12*u
    xyz=p[:,None]+drape[:,:,None]*down[:,None]+loft[:,:,None]*outward[:,None]
    return grid(xyz,reverse=side>0),xyz[:,0]

def gathered_puff(profile,cx,depth,rows,count=9):
    y,rx,rz=path(profile,rows).T[:,:,None]
    t=np.linspace(0,1,rows)[:,None]
    a=np.linspace(0,TAU,41)[None]
    phase=count*a+.51*sin(3*a+2.5*t)+.64*t
    fullness=1+depth*(.44+.56*cos(pi*t)**2)*(cos(phase)-.17*cos(phase*2))
    height=y+.075*sin(4*a+2*t)*sin(pi*t)
    return grid(np.stack([cx+rx*fullness*sin(a),height,-rz*fullness*cos(a)],2),True)

def satin_loop(side):
    u,t=np.meshgrid(np.linspace(0,TAU,33),np.linspace(0,1,15))
    # A pinched throat opens into a curved oval, with the fold on the reverse.
    x=.27+2.3*t+.19*sin(u)*t-.45*cos(u)**2*t**3
    y=9.68-.16*t+sin(u)*(.37+.96*sin(t*1.41)**1.26)+.065*t*sin(3*u)
    z=-3.77-.17*t-(.27+.31*t)*cos(u)+.17*sin(t*TAU)
    z+=.12*sin(4*u+.19)*sin(pi*t)**.77-.047*cos(6*u)*t
    xyz=np.stack([side*x,y,z],2)
    return grid(xyz,True,side>0),xyz[-1]

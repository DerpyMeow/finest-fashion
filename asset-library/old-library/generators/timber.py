"""Pictures for the wooden mannequin: limbs, joints, end grain, the turned stand and brass. The figure itself is shaped by Timber.java."""
import numpy as np
from .salon_paint import rgb,ease,mix
N=256
def noise(seed,cells,n=N):
    """Smooth value noise that repeats at the edges. cells: across, down."""
    r=np.random.default_rng(seed).random((cells[1],cells[0]));x=np.arange(n)/n*cells[0];y=np.arange(n)/n*cells[1]
    i,j=x.astype(int),y.astype(int);u,v=ease(x-i)[None],ease(y-j)[:,None];i1,j1=(i+1)%cells[0],(j+1)%cells[1];j,j1=j[:,None],j1[:,None]
    return (r[j,i]*(1-u)+r[j,i1]*u)*(1-v)+(r[j1,i]*(1-u)+r[j1,i1]*u)*v
def grain(light,dark,seed,rings,contrast=1.):
    """Long fibres that run down the tile, with the pointed arches of a board cut near the heart."""
    y,x=np.mgrid[0:N,0:N]/N
    bend=.10*noise(seed,(3,2))+.05*noise(seed+1,(5,3));d=x+bend-.55
    ring=(np.sqrt((d*rings)**2+(.9*(y-.35+.2*noise(seed+2,(2,2))))**2)*2.2+.25*noise(seed+3,(6,2)))%1
    late=ease((ring-.45)/.45)*(1-ease((ring-.93)/.07))
    fibre=.6*noise(seed+4,(128,4))+.4*noise(seed+5,(64,3));pores=ease((noise(seed+6,(128,16))-.80)/.12)
    t=contrast*(.52*late+.26*(fibre-.5)+.16*pores)+.14*noise(seed+7,(3,3))
    return np.clip(mix(rgb(light),rgb(dark),np.clip(t,0,1)),0,1)
def end(light,dark):
    y,x=(np.mgrid[0:N,0:N]/N-.5)*2;r=np.hypot(x*1.05+.06,y)+.05*noise(9,(4,4));ring=(r*8+.2*noise(3,(5,5)))%1
    crack=ease((noise(5,(64,2))-.86)/.1)*ease(1-r);return np.clip(mix(rgb(light),rgb(dark),np.clip(.5*ease((ring-.4)/.5)+.35*r+.3*crack,0,1)),0,1)
def brass():
    t=.5+.35*(noise(21,(2,64))-.5)+.25*(noise(22,(4,4))-.5);return np.clip(mix(rgb('#a87f3c'),rgb('#f1d694'),t),0,1)
def sheet():
    tiles=[grain('#e2bd86','#b07f4a',31,3.2),grain('#cf9f66','#8d5c30',47,4.6,1.1),end('#d9b07a','#94643a'),grain('#8a5531','#4a2a17',63,3.8),
           brass(),grain('#dcb47c','#a87642',71,3.0)]
    out=np.ones((N*4,N*4,3))*rgb('#caa06a')
    for i,t in enumerate(tiles):out[i//4*N:i//4*N+N,i%4*N:i%4*N+N]=t
    return np.dstack(((out*255+.5).astype(np.uint8),np.full((N*4,N*4),255,np.uint8)))
def icon(n=32,k=8):
    """The little picture in the inventory: a bare figure on its stand, drawn large and made smaller."""
    s=n*k;y,x=np.mgrid[0:s,0:s]/s*32+.5/k;c=np.zeros((s,s,3));a=np.zeros((s,s));wide=grain('#e2bd86','#b07f4a',31,3.2)
    def shape(d,nx,color):
        """d: below zero inside. nx: -1 left edge to 1 right edge, for the light."""
        m=d<0;t=np.clip(1.12-.34*np.clip(nx+.25,0,1.4)**1.5,.55,1.15)[...,None];edge=np.clip(1+d*1.1,0,1)[...,None]
        col=np.clip(rgb(color)*(.90+.10*wide[(y*8%N).astype(int),(x*8%N).astype(int)][...,:1]*1.6)*t,0,1);col=col*(1-.45*edge);c[m]=col[m];a[m]=1
    def ball(cx,cy,rx,ry,color='#e0b87f'):q=np.hypot((x-cx)/rx,(y-cy)/ry);shape((q-1)*min(rx,ry),(x-cx)/rx,color)
    def limb(x0,y0,x1,y1,r0,r1,color='#dcb27a'):
        dx,dy=x1-x0,y1-y0;t=np.clip(((x-x0)*dx+(y-y0)*dy)/(dx*dx+dy*dy),0,1);r=r0+(r1-r0)*t;ex=x-x0-t*dx;shape(np.hypot(ex,y-y0-t*dy)-r,ex/r,color)
    ball(16,29.2,8.2,2.2,'#7a4a2b');ball(16,28.4,7.6,1.7,'#94603a')
    for q in (-1,1):
        limb(16+q*2,18.5,16+q*2.1,22.6,1.45,1.1);limb(16+q*2.1,23.6,16+q*2.1,27,1.1,.8);ball(16+q*2.1,23.1,1.1,1.0,'#b98552');ball(16+q*2.4,28,1.6,.9)
        limb(16+q*4.7,10.2,16+q*6.3,14,1.0,.85);limb(16+q*6.4,15.2,16+q*5.4,18.8,.85,.7);ball(16+q*6.4,14.6,.95,.95,'#b98552');ball(16+q*5.1,19.9,.95,1.25);ball(16+q*4.3,9.6,1.35,1.3,'#b98552')
    ball(16,17.4,3.3,2.0);ball(16,14.9,1.9,1.4,'#b98552');limb(16,10.2,16,12.6,3.9,2.7);ball(16,7.9,1.5,1.2,'#b98552');ball(16,4.3,2.9,3.6)
    a4=a.reshape(n,k,n,k).mean((1,3));c4=(c*a[...,None]).reshape(n,k,n,k,3).mean((1,3))/np.maximum(a4,1e-6)[...,None]
    out=np.dstack((c4,(a4>.42)*1.));out[a4<=.42]=0;return (np.clip(out,0,1)*255+.5).astype(np.uint8)

"""Figures other than the first one. Each is a smooth map from the Classic Court Figure, with measures of its own.

The mod carries everything a figure wears through the same map (source/src/main/java/dev/finestfashion/Stature.java), so every garment of the library
fits every figure. Here the body itself is carried, so the asset shows the figure as it stands in the game. Both must stay the same.

measures: axis distance of an arm from the middle, limb length of the arms, head size of the head, neck how much higher it sits, out and foot how far
leg and ankle stand from the middle, tall how much larger all of her is drawn from the ground up.
body: height on the first figure, height on this one, half width, front and back of the first, then of this one. arm, leg: height, radius of the first, of this one.
long, slim, jaw, if named: how much longer and how wide head and hair are, and how wide the front of the face is at the chin. 1 is the first figure.
A leg may have a fourth number, its height on this figure, if her legs are placed apart from her skirts. A short hem then ends higher on a longer leg."""
import numpy as np
def ease(a):a=np.clip(a,0,1);return a*a*(3-2*a)
def at(table,y,k):
    """Smooth steps through the rows. A slope never overshoots, so no height is passed twice."""
    t=np.asarray(table,float);x,v=t[:,0],t[:,k];h=np.diff(x);d=np.diff(v)/h;m=np.empty(len(x));m[0],m[-1]=d[0],d[-1];s=d[:-1]*d[1:];m[1:-1]=np.where(s<=0,0,2*s/np.where(s<=0,1,d[:-1]+d[1:]))
    y=np.asarray(y,float);i=np.clip(np.searchsorted(x,y,'left')-1,0,len(h)-1);f=np.clip((y-x[i])/h[i],0,1);g=1-f
    return v[i]*(1+2*f)*g*g+m[i]*h[i]*f*g*g+v[i+1]*f*f*(3-2*f)-m[i+1]*h[i]*f*f*g
def down(body,y):b=np.asarray(body,float);return np.where(y<b[0,0],y+b[0,1]-b[0,0],np.where(y>24,y,at(b,y,1)))
def limb(m,y):l=m['leg'];return down(m['body'],y) if len(l[0])<4 else np.where((y<l[0][0])|(y>24),down(m['body'],y),at(l,y,3))
def section(w,f,b,s,c):return np.maximum((np.abs(s)/w)**2.45+(np.abs(c)/np.where(c>0,f,b))**2.45,1e-6)
def over(r,old,now):return np.where(r<old,r*now/old,now+r-old)
def place(m,bone,p):
    x,y,z=np.moveaxis(np.asarray(p,float),-1,0)
    if bone in(0,1,6,7,19):
        k=1-ease((y-7)/15);f=1-(1-m['head'])*k;long,slim,jaw=(m.get(n,1.) for n in('long','slim','jaw'));w=1-(1-slim)*k
        # Only the face narrows towards the chin, and what lies on it. The back of the head and the neck keep their width.
        w=w*(1-(1-jaw)*ease((y+4.4)/4.0)*(1-ease((y-.3)/2.5))*ease((1.2-z)/3.2));return np.stack((x*f*w,y-((1-m['head'])*y+m['neck'])*k+m['head']*(long-1)*np.minimum(y,0),z*f),-1)
    if bone in(3,4):
        side=1 if bone==3 else -1;x=x-side*5.95;r=np.hypot(x,z)+1e-5;q=over(r,at(m['arm'],y,1),at(m['arm'],y,2))/r;return np.stack((side*m['axis']+x*q,1.05+(y-1.05)*np.where(y<1.05,1,m['limb']),z*q),-1)
    if bone==12:r=np.hypot(x,z)+1e-5;q=over(r,at(m['leg'],y,1),at(m['leg'],y,2))/r;return np.stack((x*q,limb(m,y),z*q),-1)
    if bone in(16,17,18,20):return np.stack((x,y,z),-1)
    B=m['body'];r=np.hypot(x,z)+1e-5;s,c=x/r,-z/r;a,b=(section(*(at(B,y,k+j) for j in range(3)),s,c)**(-1/2.45) for k in(2,5));e=r-a;d=b-a;low=ease((y-7.5)/3);far=np.maximum(e,0)/6;d=d*(1-low+low/(1+far*far))
    k=np.where((e>.7)&(y<10.5),ease((e-.7)/1.6)*(1-ease((y-8)/2.5))*s*s,0);d=d+(-(5.95-m['axis'])*np.abs(s)-d)*k;q=np.where(e<0,r*b/a,r+d);return np.stack((s*q,down(B,y),-c*q),-1)
def carried(m,bone,v):
    """Points and normals of one panel: x y z u v and the normal."""
    r=np.array(v,float);p,n=r[:,:3].copy(),r[:,5:8];q=place(m,bone,p);flat=np.abs(n[:,1])<.8;a=np.where(flat[:,None],np.stack((-n[:,2],0*n[:,0],n[:,0]),1),np.stack((0*n[:,0],n[:,2],-n[:,1]),1));a*=.03/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-4)
    w=np.cross(place(m,bone,p+a)-q,place(m,bone,p+np.cross(n,a))-q);l=np.linalg.norm(w,axis=1,keepdims=True);r[:,:3]=q;r[:,5:8]=np.where(l>1e-9,w/np.maximum(l,1e-9),n);return r

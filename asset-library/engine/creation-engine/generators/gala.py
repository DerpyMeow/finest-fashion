"""Painted pieces for the TO1 gowns: embroidered bodices, the Sapphire front panel and the fan leaves."""
import numpy as np
from numpy import sin,cos,pi
from .core import TAU
from .materials import rgb
from .empress import bell,ease
from .couturiere import Thread,needlework
from .atelier import cutout,grainy,ramp

def paint(kind,color,res,deep,lit,accent,petal):
    name=kind[len('at_art_'):];y,x=np.mgrid[:res,:res]/res;X=x*TAU;Y=y*TAU;c=rgb(color);rng,grain=grainy(res,77+len(name))
    weave=.012*cos(TAU*96*x)*cos(TAU*96*y)+.012*grain
    def out(img,alpha=255):return np.dstack((img,np.full_like(x,alpha))).clip(0,255).astype('uint8')
    if name=='bodice':
        # Half of the body. x = .5 is its middle. Shaped seams and small scattered sprays.
        m=x-.5;seam=np.zeros_like(x);roll=np.zeros_like(x)
        for q in (-.42,-.27,-.13,.13,.27,.42):line=q*(1-.20*sin(pi*y));seam+=bell(m-line,.0034);roll+=bell(m-line-.013,.014)
        img=ramp(np.clip(.60+.12*cos(2*pi*m)+.10*roll-.46*seam-.10*y+.05*cos(8*X+.8*sin(Y)),0,1),[deep,color,lit])*(1+weave)[...,None]
        t=Thread(res,12.6,7.2,77)
        for u,v,r,k in ((4.2,1.35,.42,0),(8.5,1.45,.40,1),(5.45,3.25,.32,2),(7.3,2.75,.34,.6),(3.05,3.45,.36,1.4),(9.6,3.65,.36,.2),(6.5,5.05,.32,.9),(1.4,1.95,.36,.5),(11.2,2.05,.36,1.2),(4.6,5.55,.28,.1),(8.2,5.75,.30,.8),(1.6,4.9,.32,.3),(11.,5.2,.30,.7)):
            t.flower(u,v,r*1.15,k);t.scroll(u+.30,v+.12,.55+.7*k,1.7,.95,.050,4);t.scroll(u-.30,v-.05,3.4+.5*k,1.6,-.95,.047,4);t.scroll(u,v+.34,1.7,1.3,.8 if k>.5 else -.8,.042,3)
        return out(needlework(img,cutmask(t,petal),1.,accent) if petal!='#ffffff' else needlework(img,t,1.,accent))
    if name=='panel_vine':
        # Front panel, waist to knee. An open cartouche above, gold sprays below it.
        t=Thread(res,8.,14.,31)
        for s in (-1,1):
            def X_(v):return [[4+s*a,b] for a,b in v]
            t.stroke(X_([(0,1.0),(1.3,1.5),(2.25,3.1),(1.75,4.7),(2.3,6.3),(1.35,8.0),(0,8.7)]),[.05,.11,.13,.10,.13,.11,.05]);t.stroke(X_([(0,1.45),(1.0,1.9),(1.8,3.2),(1.35,4.7),(1.85,6.2),(1.05,7.6),(0,8.2)]),[.03,.05,.05,.05,.05,.05,.03])
            for a,b,q,l,k in ((1.6,1.9,-.6,1.7,1),(2.2,3.2,.3,1.5,-1),(1.8,4.7,.1,1.6,1),(2.2,6.2,.6,1.5,-1),(1.3,7.9,1.2,1.4,1),(.5,2.6,1.2,1.6,-1),(.6,4.6,.8,1.5,1),(.5,6.4,1.4,1.3,-1)):t.scroll(4+s*a,b,q if s>0 else pi-q,l,k*s*.95,.065,4)
            t.flower(4+s*1.15,3.6,.42,.3);t.flower(4+s*1.1,5.9,.38,.8);t.flower(4+s*2.55,4.7,.34,.5)
            for i in range(9):t.crystal(4+s*(.3+.42*i),.45+.05*(i%2),.07)
        t.flower(4,2.6,.55);t.flower(4,4.75,.66,.4);t.flower(4,6.9,.52,.2)
        soft=cutout(t,color,petal,lit)
        g=Thread(res,8.,14.,32)
        for k in range(5):
            u=.8+1.6*k;w=10.6+.55*(1-abs(k-2)/2);g.flower(u,w,.42,.6*k)
            for d in (-1,1):g.scroll(u+d*.2,w+.1,-.5 if d>0 else pi+.5,1.25,d*1.0,.085,3);g.leaf(u+d*.15,w+.35,1.57-d*.55,.75)
            g.leaf(u,w+.3,1.57,1.0)
        gold=cutout(g,accent,lit,'#fff2cf');a=gold[...,3:]>0;return np.where(a,gold,soft)
    if name=='fan':
        # Sixteen folds. y from the ribs to the edge: leaf, flower sprays, colored border.
        p=(x*16)%1;light=.80+.24*p-.14*bell(p,.10);t=Thread(res,9.4,3.4,19)
        for i in range(6):
            u=.78+i*9.4/6;t.flower(u,1.62+.20*(i%2),.46,.3*i);t.scroll(u+.38,1.6,-.9,1.35,1.,.044,4);t.scroll(u-.38,1.55,4.,1.25,-1.,.042,4);t.flower(u+.78,.85+.2*(i%2),.27,i)
            for q in (.3,.75,1.15):t.leaf(u+q,2.2-.25*q,-.9+q,.42)
        img=ramp(np.clip(.62+.18*y,0,1),[deep,color,lit])*(light*(1+weave))[...,None];border=ease((y-.80)/.025);img=img+(rgb(accent)*(light*(.92+.14*p))[...,None]-img)*border[...,None]
        img=needlework(img,t,light,accent);line=bell(y-.80,.009)+bell(y-.975,.012)+.8*bell(y-.035,.018)+bell((y-.888)*3.4,.05)*(bell(((x*32)%1)-.5,.16));img=img+(rgb(petal)*light[...,None]-img)*np.clip(line,0,1)[...,None]
        return out(img)
    raise ValueError('Unknown art '+name)
def cutmask(t,petal):return t

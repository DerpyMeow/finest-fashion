"""Painted portraits for new characters. The brushwork is that of the Crimson Empress. Every feature that makes a person is a parameter."""
import numpy as np
from numpy import sin,cos,exp,pi
from .core import path
from .materials import rgb
from .empress import bell,ease
# a is the distance from the middle of the face in model pixels, Y runs down. Lists follow a feature from the nose outwards.
ISOLDE=dict(upper=[(.92,5.09),(1.22,4.83),(1.64,4.60),(2.14,4.475),(2.62,4.49),(2.96,4.60),(3.16,4.70)],
    lower=[(.92,5.09),(1.26,5.19),(1.72,5.245),(2.22,5.205),(2.66,5.06),(2.97,4.87),(3.16,4.70)],shut=[(.94,5.05),(1.28,5.13),(1.72,5.165),(2.22,5.12),(2.66,4.99),(2.97,4.83),(3.16,4.72)],
    crease=[(1.22,4.60),(1.66,4.385),(2.16,4.265),(2.66,4.285),(3.08,4.42)],wing=(3.47,4.47),brow=[(.80,3.98),(1.32,3.74),(1.98,3.53),(2.60,3.48),(3.08,3.61),(3.44,3.86)],browsize=.92,
    brown=('#4d4a55','#23222b'),iris=('#1d2d42','#50708f','#9dbdd2','#d4e6ee','#0c121d'),eye=(1.96,4.86,.50),lash='#17161e',warm='#6f5560',cheek=.17,lid='#7b7f98',lashes=.92,
    mouth=('#c4757d','#a4505f','#bf6872','#5f2438'),smile=.004,half=.52)
ROSALIE=dict(upper=[(.88,5.13),(1.14,4.78),(1.56,4.47),(2.06,4.33),(2.56,4.36),(2.92,4.54),(3.12,4.73)],
    lower=[(.88,5.13),(1.22,5.27),(1.70,5.345),(2.20,5.30),(2.64,5.12),(2.94,4.92),(3.12,4.73)],shut=[(.90,5.10),(1.24,5.20),(1.70,5.25),(2.20,5.20),(2.64,5.05),(2.94,4.88),(3.12,4.76)],
    crease=[(1.16,4.52),(1.58,4.25),(2.08,4.115),(2.58,4.145),(3.00,4.31)],wing=(3.46,4.42),brow=[(.86,3.86),(1.34,3.68),(1.96,3.52),(2.56,3.50),(3.02,3.62),(3.34,3.83)],browsize=.80,
    brown=('#b98290','#8d5a69'),iris=('#4c2a56','#9a68a4','#dba6cc','#f6dbe8','#241026'),eye=(1.95,4.87,.555),lash='#3a2130',warm='#a35d6c',cheek=.33,lid='#c98a9c',lashes=1.12,
    mouth=('#e08c92','#c25f70','#dd7f88','#8a3a4e'),smile=.034,half=.50)
VIVIENNE=dict(upper=[(.90,5.10),(1.18,4.83),(1.60,4.57),(2.10,4.44),(2.60,4.47),(2.95,4.61),(3.15,4.76)],
    lower=[(.90,5.10),(1.24,5.21),(1.71,5.27),(2.21,5.225),(2.65,5.075),(2.96,4.90),(3.15,4.76)],shut=[(.92,5.06),(1.26,5.15),(1.71,5.19),(2.21,5.14),(2.65,5.00),(2.96,4.86),(3.15,4.78)],
    crease=[(1.20,4.60),(1.62,4.36),(2.12,4.24),(2.62,4.27),(3.06,4.43)],wing=(3.42,4.55),brow=[(.78,3.86),(1.30,3.70),(1.96,3.58),(2.58,3.56),(3.06,3.67),(3.42,3.90)],browsize=1.06,
    brown=('#5c4033','#35231c'),iris=('#33231a','#7b5a3a','#b58f5c','#e6cf9d','#170e0a'),eye=(1.95,4.87,.525),lash='#1f1512',warm='#86594e',cheek=.20,lid='#b08878',lashes=.96,
    mouth=('#d58079','#b5534f','#cf726c','#74302f'),smile=.006,half=.54)
AMARA=dict(tone=1,upper=[(.90,5.09),(1.18,4.80),(1.60,4.53),(2.10,4.40),(2.62,4.42),(2.98,4.55),(3.19,4.68)],
    lower=[(.90,5.09),(1.24,5.21),(1.71,5.275),(2.22,5.22),(2.68,5.05),(3.00,4.85),(3.19,4.68)],shut=[(.92,5.05),(1.26,5.14),(1.71,5.19),(2.22,5.13),(2.68,4.98),(3.00,4.81),(3.19,4.70)],
    crease=[(1.20,4.56),(1.62,4.31),(2.12,4.19),(2.66,4.21),(3.12,4.36)],wing=(3.52,4.38),brow=[(.82,3.92),(1.32,3.66),(1.98,3.44),(2.60,3.38),(3.10,3.52),(3.46,3.80)],browsize=1.02,
    brown=('#4a2c20','#26150f'),iris=('#24120b','#5d3520','#9a6238','#dcab6c','#0f0705'),eye=(1.96,4.86,.53),lash='#160c0a',warm='#70392a',cheek=.30,lid='#8f5846',lashes=1.06,
    mouth=('#b85a4e','#8c3a35','#b0564c','#4c1a1a'),smile=.016,half=.57)
MARCELLE=dict(upper=[(.92,5.08),(1.20,4.80),(1.62,4.55),(2.12,4.43),(2.62,4.44),(2.98,4.55),(3.20,4.67)],
    lower=[(.92,5.08),(1.26,5.19),(1.72,5.25),(2.22,5.205),(2.68,5.05),(2.99,4.85),(3.20,4.67)],shut=[(.94,5.04),(1.28,5.13),(1.72,5.17),(2.22,5.12),(2.68,4.97),(2.99,4.81),(3.20,4.69)],
    crease=[(1.20,4.53),(1.64,4.29),(2.14,4.16),(2.66,4.18),(3.12,4.34)],wing=(3.66,4.32),brow=[(.86,3.78),(1.34,3.50),(1.98,3.28),(2.58,3.27),(3.08,3.47),(3.44,3.79)],browsize=.74,
    brown=('#a98d72','#7a5f48'),iris=('#2c3f3c','#5d857c','#a5c7b6','#dcefdd','#101a19'),eye=(1.97,4.86,.515),lash='#17131a',warm='#7d5a5a',cheek=.24,lid='#a78f97',lashes=1.16,
    mouth=('#cf3f45','#a61f2c','#c8323b','#5c0f1a'),smile=.010,half=.50)
STYLES=dict(isolde=ISOLDE,rosalie=ROSALIE,vivienne=VIVIENNE,amara=AMARA,marcelle=MARCELLE)
# Colors of light on skin. On a darker complexion they are deepened with it.
SKINS=set('#ffe6da #ea8f93 #f4b3a6 #d99a94 #c98a94 #d18d86 #e39a8f #fff9f0 #a65c5c #ffe9e2 #bd7a74 #d79a92 #fff0e6 #fff3ea'.split())

def portrait(n,color,closed,S):
    y,x=np.mgrid[:n,:n]/(n-1);X=(x-.5)*8;Y=y*8;a=abs(X)
    def mix(c,b,t):return c+(b-c)*np.clip(t,0,1)[...,None]
    tone=np.minimum(1,rgb(color)/rgb('#ffeee4'))**.92 if S.get('tone') else 1.
    base=mix(rgb(color),rgb('#e3a7a0')*tone,.18*(a/4)**4+.18*(1-y)**3+.14*y**12)
    def paint(c,t):
        nonlocal base
        base=mix(base,(rgb(c)*tone if c in SKINS else rgb(c)) if isinstance(c,str) else c,t)
    def spot(dx,dy,w,h):return exp(-(dx/w)**2-(dy/h)**2)
    def cut(t,soft=1):return np.clip(.5+t*62/soft,0,1)
    def curve(points,m=48):return path(np.array([[p[0],p[1],0] for p in points],float),m)[:,:2]
    def brush(points,width,c,opacity=1,soft=1,across=None,fade=(0,0)):
        q=curve(points);t=np.linspace(0,1,len(q));w=np.interp(t,np.linspace(0,1,len(width)),width);H=a if across is None else across;pad=max(width)+.05*soft
        box=(H>q[:,0].min()-pad)&(H<q[:,0].max()+pad)&(Y>q[:,1].min()-pad)&(Y<q[:,1].max()+pad)
        if not box.any():return
        P=np.stack([H[box],Y[box]],1);best=np.full(len(P),9.);at=np.zeros(len(P))
        for k in range(len(q)-1):
            d=q[k+1]-q[k];f=np.clip(((P-q[k])@d)/max(1e-9,d@d),0,1);gap=np.hypot(*(P-q[k]-f[:,None]*d).T)-(w[k]+(w[k+1]-w[k])*f);near=gap<best;best[near]=gap[near];at[near]=(t[k]+(t[k+1]-t[k])*f)[near]
        ink=np.clip(.5-best*62/soft,0,1)*opacity
        if fade[0]:ink*=ease(at/fade[0])
        if fade[1]:ink*=ease((1-at)/fade[1])
        layer=np.zeros((n,n));layer[box]=ink;paint(c,layer)
    # Washes, nose.
    paint('#ffe6da',.50*spot(X,Y-5.2,1.5,2.2));paint('#ea8f93',S['cheek']*spot(a-2.62,Y-5.55,.98,.44));paint('#f4b3a6',.6*S['cheek']*spot(a-2.30,Y-5.90,1.2,.60))
    paint('#d99a94',.14*spot(a-3.95,Y-6.9,.85,1.5));paint('#c98a94',.20*bell(Y-3.02,.62));paint(S['lid'],.26*spot(a-2.15,Y-4.18,1.10,.34));paint(S['lid'],.18*spot(a-2.95,Y-4.34,.52,.28))
    paint('#d18d86',.20*spot(X-.23,Y-5.15,.12,.50));paint('#e39a8f',.40*spot(X-.03,Y-5.77,.33,.20));paint('#fff9f0',.58*spot(X+.05,Y-5.34,.070,.38)+.70*spot(X+.05,Y-5.67,.095,.105))
    brush([(-.02,5.905),(.075,5.940),(.18,5.895)],[.004,.015,.004],'#a65c5c',.75,1.5,X)
    # Mouth.
    m0,m1,m2,m3=S['mouth'];h=S['half'];s=np.clip(a/h,0,1);seam=6.506+.026*cos(8.2*a*.56/h)*ease((h-.10-a)/.2)-(.012+S['smile'])*s*s;top=seam-.092*(1-s*s)**.75*(1-.30*bell(a,.075));low=seam+.140*(1-s*s)**.80
    paint(m0,.30*spot(X,Y-6.53,.56,.17));paint(m1,.70*cut(Y-top,4)*cut(seam-Y,2)*ease((h-a)/.28));paint(m2,.64*cut(Y-seam,2)*cut(low-Y,6)*ease((h-.04-a)/.32));paint('#ffe9e2',.62*spot(X+.05,Y-6.578,.140,.022))
    brush([(0,6.523),(.10*h/.56,6.498),(.24*h/.56,6.503),(.40*h/.56,6.496-.5*S['smile']),(h-.01,6.488-S['smile'])],[.016,.016,.014,.011,.003],m3,.94);paint('#bd7a74',.30*spot(X,Y-6.765,.25,.050))
    # Brows.
    k=S['browsize'];brush(S['brow'],np.array([.030,.066,.074,.062,.036,.004])*k,S['brown'][0],.52,3,None,(.30,.10));brush(S['brow'],np.array([.018,.050,.058,.047,.024,.003])*k,S['brown'][1],.90,1.4,None,(.26,0))
    def level(points):q=curve(points,90);return np.interp(a,q[:,0],q[:,1])
    x0,x1=S['upper'][0][0],S['upper'][-1][0];hi=level(S['upper']);lo=level(S['lower']);brush(S['crease'],[.004,.013,.016,.013,.003],S['warm'],.70,1.5)
    if closed:paint('#d79a92',.40*cut(Y-hi,8)*cut(level(S['shut'])-Y,3)*cut(a-x0-.02,6)*cut(x1-.06-a,6));paint('#fff0e6',.32*spot(a-1.95,Y-4.70,.52,.16));lid=S['shut']
    else:
        inside=cut(Y-hi)*cut(lo-Y)*cut(a-x0)*cut(x1-a);depth=np.maximum(0,Y-hi)
        paint(mix(mix(rgb('#fffbf6'),rgb('#ead0cf'),.42*spot(a-x0-.08,Y-5.05,.22,.16)+.32*bell(a-x1+.14,.22)),rgb('#978aa2'),.74*exp(-depth*6.2)),inside)
        c0,c1,c2,c3,c4=S['iris'];ex,ey,size=S['eye'];dx=a-ex;dy=Y-ey;r=np.hypot(dx/.96,dy)/size;th=np.arctan2(dy,dx);fibre=.5+.5*cos(th*37+2.6*sin(5*th)+3*r);wide=.5+.5*cos(th*13+1.1+1.7*sin(3*th));z=size/.525
        iris=mix(rgb(c0),rgb(c1),(dy/z+.40)*1.75);iris=mix(iris,rgb(c2),.88*ease((dy/z-.02)/.44)*(.72+.28*wide));iris=mix(iris,rgb(c0),.30*fibre*ease((r-.36)/.22)*ease((1.02-r)/.24));iris=mix(iris,rgb(c3),.60*wide**3*fibre*bell(r-.63,.20)*ease((dy/z+.10)/.34))
        iris=mix(iris,rgb(c0),.55*bell(r-.44,.085));iris=mix(iris,rgb(c4)*.6+rgb(c0)*.4,.90*ease((r-.80)/.17));iris=mix(iris,rgb(c4),cut((.350-r)*size,1.6));paint(iris,inside*cut((1-r)*size,1.3))
        paint(c3,.75*inside*bell(r-.735,.050)*ease((sin(th)-.42)/.40));paint(c4,inside*(.66*exp(-depth*7.5)+.18*exp(-depth*2.6))*cut((1-r)*size,1.3))
        side=dx*np.sign(X);paint('#fffdfa',inside*cut(1-np.hypot((side+.185)/.115,(dy+.170)/.135),9));paint('#ffffff',.95*inside*cut(.046-np.hypot(side+.045,dy+.045),1.2));paint(c3,.90*inside*cut(.058-np.hypot(side-.215,dy-.185),1.4))
        L=S['lower'];brush([(1.30,L[1][1]+.015)]+[(p[0]-.02,p[1]+.008) for p in L[2:6]],[.003,.012,.017,.020,.012],S['warm'],.80,1.4,None,(.35,0));paint('#fff3ea',.36*bell(Y-lo-.060,.034)*(a>1.2)*(a<2.7))
        for u,v,w in ((2.38,.115,.125),(2.60,.145,.115),(2.80,.165,.090)):f=np.interp(u,[p[0] for p in L],[p[1] for p in L]);brush([(u,f),(u+.55*v,f+.45*w),(u+v,f+w)],[.013,.009,.002],S['lash'],.70)
        lid=S['upper']
    end=S['wing'] if not closed else (S['wing'][0]-.02,S['wing'][1]+.16);k=S['lashes'];tail=(lid[-1][0]+.03,lid[-1][1]-.035)
    brush(lid[:-1]+[tail,end],np.array([.010,.024,.041,.050,.056,.060,.048,.003])*k,S['warm'],.70,2.4);brush([(p[0],p[1]-.016) for p in lid[:-1]]+[(tail[0]+.01,tail[1]-.01),end],np.array([.006,.021,.036,.044,.050,.052,.038,.002])*k,S['lash'])
    top=curve(lid,90)
    for u,dx1,dy1,w in ((2.02,.035,-.100,.015),(2.24,.075,-.155,.019),(2.45,.125,-.190,.022),(2.64,.180,-.215,.024),(2.82,.240,-.215,.024),(2.98,.300,-.180,.022)):
        v=np.interp(u,top[:,0],top[:,1])-.020;dx1*=k;dy1*=k
        if closed:dx1,dy1=dx1*1.05,.36*abs(dy1)+.045
        brush([(u,v),(u+.62*dx1+(.030 if not closed else -.02),v+.46*dy1),(u+dx1,v+dy1)],[w,.70*w,.002],S['lash'])
    return np.dstack((base,np.full_like(x,255))).clip(0,255).astype('uint8')

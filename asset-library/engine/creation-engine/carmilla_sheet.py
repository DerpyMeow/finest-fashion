"""Pictures of Carmilla's design without the game. python carmilla_sheet.py OUT.png WHAT [fabric|game|studio] [HEIGHT]

WHAT: form (her body in a plain suit), face, bald, hand, front, back, side, quarter, bust, rear, train, above. Several with commas stand beside each other."""
import sys,time
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent;sys.path[:0]=[str(here),str(here.parent/'compatibility-engine')]
from sketch import View,draw,save
from generators.carmilla import form,head,hair,gown,cloth,needle,measures as M
from generators.materials import rgb
def plain(c):return np.array([[[*rgb(c),255]]]).astype('uint8')
def cloths(shut=False):
    t=dict(face=head.paint(shut=shut),suit=plain('#2a2126'),gray=plain('#8d8a92'));t.update({n:cloth.texture(n) for n in cloth.CLOTHS});t['hair']=t['locks']=hair.picture();t.update(border=needle.border(),emblem=needle.emblem(),stomacher=needle.stomacher());return t
def limbs(s,dressed):
    limb=([] if dressed else [('skin',form.sheet(form.arm(s),.5,closed=True))])+[*form.hand(s)]
    if dressed:limb+=[*gown.sleeve(s)];return [(n,form.bend(m,s)) for n,m in limb]+[(n,form.bend(m,s,elbow=.12)) for n,m in gown.wing(s)]
    return [(n,form.bend(m,s)) for n,m in limb]
def person(dressed=True,haired=True):
    out=list(form.body(4.2 if dressed else 11.3))+list(head.head())
    for s in(-1,1):
        out+=limbs(s,dressed)
        if not dressed:out+=[('suit',form.leg(s)),('suit',form.foot(s))]
    if not dressed:out+=list(form.fitted(low=11.29))
    if dressed:out+=list(gown.everything())
    if haired:
        for f in(hair.coiffure,hair.headpiece,hair.earrings):out+=list(f())
    return out
def player():
    """An ordinary player beside her, plain and gray, for the scale."""
    k=1/M.TALL;out=[]
    for x,y,z,w,h,d in((0,-4,0,8,8,8),(0,6,0,8,12,4),(-6,6,0,4,12,4),(6,6,0,4,12,4),(-2,18,0,4,12,4),(2,18,0,4,12,4)):
        for ax in range(3):
            for s in(-1,1):
                u,v=[q for q in range(3) if q!=ax];g=np.zeros((2,2,3));H=np.array([w,h,d])/2*.985;g[...,ax]=s*H[ax];g[...,u]=np.array([[-1,1],[-1,1]])*H[u];g[...,v]=np.array([[-1,-1],[1,1]])*H[v];n=np.zeros(3);n[ax]=s;p=(g+[x,y,z]-[0,24,0])*k+[-14.,24.,0.];out.append(('gray',form.sheet(p,.5,n=n+0*p)))
    return out
def house(face='1-2-9',hair='1-3-39'):
    """The head of another lady of the house, to compare."""
    sys.path.insert(0,str(here.parent/'other-engine'));import assetlib;P=[]
    for i in(face,hair):
        a=assetlib.load(i)
        for p in a.panels:
            for k,c in enumerate(a.cloths):
                on=(p.cloth==k) if len(p.cloth)==len(p.faces) else (p.cloth[p.faces[:,0]]==k)
                if on.any():P.append((c.pixels,p.vertices,p.faces[on],'.svthmpgkfuolc'.index((c.fabric or '.')[0])))
    return P
mid=(0,M.CROWN+12*M.CM,0);top=(0,-5.2,1.4)
VIEWS=dict(h20=(View(24,4,top,60,12.),900),h90=(View(90,2,top,60,12.),900),h180=(View(180,6,top,60,12.),800),h0=(View(0,2,top,60,12.),800),house=(View(24,2,(0,-4.4,0),60,14.),900),front=(View(0,3,(0,6.8,0),90,24.),620),quarter=(View(32,4,(1,6.8,2),90,24.),700),side=(View(90,3,(0,6.8,8),90,24.),1000),back=(View(180,5,(0,6.8,0),90,24.),700),rear=(View(148,12,(0,9,10),110,25.),1000),bust=(View(24,2,(0,-2.6,.4),60,14.),900),face=(View(0,0,mid,60,5.2),700),turn=(View(38,2,mid,60,5.2),700),profile=(View(90,0,mid,60,5.2),700),train=(View(152,20,(0,16,36),150,30.),1500),scale=(View(0,3,(-5.,7.6,0),90,24.),900),tail=(View(205,32,(0,22,72),80,32.),1000),above=(View(180,75,(0,20,38),150,36.),900))
def main():
    file,what=sys.argv[1:3];light=sys.argv[3] if len(sys.argv)>3 else 'fabric';H=int(sys.argv[4]) if len(sys.argv)>4 else 1000;t=time.time();names=what.split(',');tex=cloths('shut' in names);names=[n for n in names if n!='shut'];bare=names[0]=='form';bald=names[0]=='bald'
    extra=player() if 'scale' in names else []
    P=[(tex[n],m.vertices,m.faces,cloth.fabric(n)) for n,m in person(not(bare or bald),not(bare or bald))+extra];
    if 'house' in names:P=house();names=['house']
    if bare:names=['f0','f35','f90','f180'];VIEWS.update({n:(View(int(n[1:]),3,(0,9.6,0),90,20.),430) for n in names})
    if bald:names=['face','turn','profile']
    if names[0]=='hand':names=['h20','h90','h250'];VIEWS.update({n:(View(int(n[1:]),3,(4.0,11.6,-1.),60,5.),500) for n in names})
    img=[]
    for w in sorted({VIEWS[n][1] for n in names}):
        g=[n for n in names if VIEWS[n][1]==w];q=draw(P,[VIEWS[n][0] for n in g],int(w*H/1000),H,light,floor=24.,back=(.33,.315,.34));img+=[(names.index(n),q[:,i*int(w*H/1000):(i+1)*int(w*H/1000)]) for i,n in enumerate(g)]
    save(file,np.concatenate([q for _,q in sorted(img,key=lambda r:r[0])],1));print(file,f'{time.time()-t:.1f} s',sum(len(q[2]) for q in P),'quads')
if __name__=='__main__':main()

"""Sunset Cascade (Odette): half amber, half rose. The skirt is short in front, falls long behind and carries ruffles along both edges, dyed from light to deep."""
from .season import *
G=Gown([[9.0,3.25,2.26,2.26],[9.7,3.50,2.42,2.52],[10.6,4.10,2.80,3.00],[12.0,4.85,3.30,3.75],[14.0,5.60,3.95,4.60],[17.0,6.75,4.90,5.85],[20.5,8.10,6.00,7.40],[23.8,9.40,7.05,9.10]],tail=(.9,4.8),wide=(.6,.4,.5))
neck=neckline_(3.75,-1.0,-.6,.35,.30)
LINE=[(0,14.6),(18,14.7),(34,15.6),(52,17.6),(72,20.0),(95,21.9),(125,23.1),(180,23.6)]
_L={}
def layers(g):
    if g not in _L:
        L=_L[g]=Layers(G,g)
        for s,k in((1,'rose'),(-1,'amber')):
            lo,hi=(-.6,181) if s>0 else(-181,.6);P=[(s*a,b) for a,b in LINE];P=[(P[0][0]-s*1.,P[0][1])]+P+[(s*182,23.6)];P=P if s>0 else P[::-1]
            L.robe('in'+k,lo,hi,count=11,depth=.30,lift=.16,seed=4+s,cols=121,rows=21,hem=[(a,b-.9) for a,b in P],gap=.0 if s>0 else .0,ends=(.006,.006),ease_=0,belly=.08) if 0 else None
            p,_=G.fall(lo,hi,9.7,P,14,.50,.30,157,23,5+s,g,(.006,.006),.12,.75,.05,rise=.6);L.s[k]=p;L.c.add(p)
    return _L[g]
def skirt(grand=0):
    """Two halves of crinkled chiffon that meet in front and behind."""
    L=layers(grand)
    for k in('rose','amber'):
        p=L.s[k];n=away(p);v=shade(p,False,.56);x=np.linspace(.03,.97,len(p))[:,None]+0*v;yield lit(p,k,v,n=n,u=x);yield lit(p-n*.10,k,v*.62,n=-n,u=x);yield cord_(p[-1]-n[-1]*.05,k+'in',.06,5)
        # Fine gold thread is couched along every second fold from the waist down and ends in a bead.
        g=np.random.default_rng(4)
        for j in range(8,157,12):r=int(g.uniform(8,15));r=min(r,len(p)-6);q=p[1:r,j]+n[1:r,j]*.035;yield cord_(q,'gold',.016,3);yield 'gold',orb(q[-1],[.045]*3,5,3)
def ruffles(grand=0):
    """Two rows of ruffles run down the rising edge on each side and close behind along the hem."""
    L=layers(grand)
    P=np.concatenate([L.s[k].reshape(-1,3) for k in('rose','amber')]);M=np.concatenate([unit(away(L.s[k]).reshape(-1,3)) for k in('rose','amber')])
    for s,k in((1,'rose'),(-1,'amber')):
        p=L.s[k];n=away(p);r=len(p);g=1 if s>0 else -1
        for j,(back,w,lift) in enumerate(((0,1.35,.17),(3,1.25,.25),(6,1.10,.29))):
            q=p[r-1-back]+n[r-1-back]*lift;q=q if s>0 else q[::-1];m=n[r-1-back] if s>0 else n[r-1-back][::-1];keep=slice(6 if j else 2,None) if j<2 else slice(18,118);q=q[keep];m=m[keep];down=unit(p[r-1-back]-p[r-2-back]);down=(down if s>0 else down[::-1])[keep];L_=np.linalg.norm(np.diff(q,axis=0),axis=1).sum();e=np.minimum(1,np.minimum(np.linspace(0,1,len(q)),1-np.linspace(0,1,len(q))+.05)*9)[:,None]
            
            for name,h in frilled(q,down*(.85)+m*.36,k,w,L_*1.35,.13,5,.56,None,(0,.10,0)):h.vertices[:,1]=np.minimum(h.vertices[:,1],23.72+.02*j);h.vertices[:,:3]=outside(h.vertices[:,:3],P,M,j);yield name,h
            # The free edge is rolled and bound in the deeper colour of its half, the seam is covered by a gathered heading.
            f=frilled.p.copy();f[...,1]=np.minimum(f[...,1],23.72+.02*j);yield cord_(outside(f[-1],P,M,j),k+'t',.034,3)
            for name,h in frilled(q+m*.09,-down*.92+m*.34,k+'t',.21,L_*1.1,.04,3,.62):h.vertices[:,:3]=outside(h.vertices[:,:3],P,M,j+.6);yield name,h
def outside(x,P,M,j):
    """Points of a ruffle, moved out to where they lie on the folds of the skirt. The folds deepen towards the hem, and a ruffle sewn on above sank into them."""
    x=np.asarray(x,float);i=np.concatenate([((c[:,None]-P[None])**2).sum(-1).argmin(1) for c in np.array_split(x,max(1,len(x)//400))]);d=((x-P[i])*M[i]).sum(1);lo=.06+.05*j;hi=lo+.20
    return x+M[i]*(np.where(d<hi,lo+(hi-lo)*np.exp((np.minimum(d,hi)-hi)/(hi-lo)),d)-d)[:,None]
def bodice():
    """A deep V of two gathered halves over a close lining of the same colours."""
    for s,k in((1,'roset'),(-1,'ambert')):
        lo,hi=(0,.5) if s>0 else(-.5,0);yield from ruching(neck,k,lambda t,q:TAU*(16*abs(t)*(1-.1*q)+.25*sin(8*t+3*q)),point=.15,depth=.040,rows=25,cols=81,base=.56,lo=lo,hi=hi,top=-.0)
        y=np.linspace(0,1,37)[:,None];h=.52+(9.35-.52)*y;x=np.linspace(0,1,33)[None]
        for back in(0,1):
            a=np.interp(h,[.5,1.2,4.6,5.2,9.4],[.112,.098,.004,.0,.0] if not back else [.112,.100,.010,.0,.0]);b=np.interp(h,[.5,1.4,2.4,3.1,4.2,9.4],[.190,.176,.180,.215,.25,.25]);t=a+(b-a)*x;t=t if not back else .5-t;f=pleat(TAU*(6.5*x+.10*sin(.9*h+4*x)));p=onbod(s*t,h,.26+.05*f*np.minimum(1,8*np.minimum(x,1-x)+.2));n=away(p);yield lit(p,k,np.clip(.56+.26*f,.05,.95),n=n);yield lit((p-n*.05)[:14],k,.38,n=-n[:14])
            for j in(0,-1):yield cord_(p[:,j],k,.045,5)
            q=p[:,0]+n[:,0]*.05;yield from strung(q[1:-2],.036,'gold',2.6,4);yield from stitches(p[2:-1,2]+n[2:-1,2]*.02,n[2:-1,2],'gold',.10,.16,.022)
            if not back:
                c=p[0,16]+n[0,16]*.10;o=unit(n[0,16]+[0,-.4,0]);yield from merged([z for i in range(-2,3) for z in jewel(p[1,16+4*i]+n[1,16+4*i]*.09,unit(n[1,16+4*i]+[0,-.4,0]),.10 if i else .14,'gold','crystal')])
def sash():
    """A narrow twisted belt in both colours."""
    t=np.linspace(-.5,.5,145);tri=lambda t:np.where(t>0,1,0)
    for z in(0,pi):
        q=onbod(t,9.42+.19*sin(18*TAU*t/2+z),.30+.08*cos(18*TAU*t/2+z))
        for a,b,k in((0,73,'ambert'),(72,145,'roset')):yield cord_(q[a:b],k,.20,7,(.25,.95))
    t=np.linspace(-.5,.5,145);yield from strung(onbod(t,9.42+0*t,.42),.040,'gold',2.4,4)
    # A gold buckle of two leaves holds the twist at her left, and two cords with tassels fall from it.
    c=onbod(np.array(.135),np.array(9.45),np.array(.52));o=unit(c*[1,0,1]);e=unit(np.cross(o,[0,1.,0]));d=np.array([0,1.,0]);O=jewel(c,o,.24,'gold','crystal',(1,1.15),'gold')
    for b in(.35,-.35,pi-.35,pi+.35):O.append(leaf(c-o*.03,e*cos(b)+d*sin(b),o,.72,'gold',.32))
    yield from merged(O)
    for x,l,k in((.10,3.1,'ambert'),(-.12,2.5,'roset')):
        h=np.linspace(0,1,15);q=c+o*(.02+.55*h+.10*sin(4*h))[:,None]+d*(l*h)[:,None]+e*(x*(1+2.2*h))[:,None];yield from cable(q,k,.060,.5,3,mats=(k,'gold'));b=q[-1];yield 'gold',orb(b,[.13,.12,.13],7,5);yield from merged([(k,tube(np.stack([b+[.05*cos(a),.05,.05*sin(a)],b+[.11*cos(a),.40,.11*sin(a)],b+[.13*cos(a),.80,.13*sin(a)]]),.030,3)) for a in np.linspace(0,TAU,13)[:-1]])
def earrings():
    for s in(-1,1):yield from merged(jewel([s*4.36,-1.6,-1.95],[s,0,0],.17,'gold','crystal')+[('gold',tube([[s*4.42,-1.5,-1.95],[s*4.44,-1.2,-1.95]],.03,4))]+pear([s*4.44,-1.24,-1.95],[0,1.,0],.58,.15,'crystal','gold')+[leaf([s*4.42,-1.42,-1.95],[0,.8,z],[s,0,0],.26,'gold',.34) for z in(-.7,.7)])
parts=dict(skin=bare_skin,skirt=skirt,ruffles=ruffles,bodice=bodice,sash=sash,earrings=earrings)
parts=shared(parts,dict(rosein=('cloths',0),amberin=('cloths',1),roset=('cloths',2),ambert=('cloths',3),gold=('trims',0),crystal=('trims',1)))

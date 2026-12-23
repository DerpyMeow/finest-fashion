def surface(name,pts,coords,sign,weights=None):
    rows,cols=pts.shape[:2]
    norms=unit(np.cross(np.gradient(pts,axis=0),np.gradient(pts,axis=1)))*sign
    faces=[]
    for i in range(rows-1):
        for j in range(cols-1):
            a=i*cols+j
            face=[a,a+cols,a+cols+1,a+1]
            faces.append(face if sign>0 else face[::-1])
    put(name,pts,norms,coords,faces,weights)
def scalp():
    # Sweep a continuous crown from the forehead over the top to the gathered nape.
    # The outer edges curl around the two rear corners of the player head.
    section=np.array([
      [-6.1,-4.05,4.26,.10],[-7.24,-4.5,4.46,.18],[-8.02,-4.31,4.56,.17],
      [-8.55,-3.86,4.56,.42],[-8.96,-2.29,4.6,.79],[-9.11,-.38,4.62,.95],
      [-9.01,1.65,4.64,.86],[-8.7,3.28,4.68,.65],[-8.35,4.04,4.69,.37],
      [-7.92,4.45,4.68,.23],[-7.25,4.8,4.6,.09],[-6.33,5.03,4.56,.01],
      [-5.28,5.24,4.56,0],[-4.72,5.39,4.62,0],[-3.86,5.7,4.85,0],
      [-2.9,6.21,5.19,0],[-1.87,6.87,5.62,0],[-.22,7.19,6.37,0],[1.1,7.23,7.03,0]])
    rows=np.linspace(0,len(section)-1,43)
    across=np.linspace(-1,1,65)
    surf=[]; tex=[]
    for v,(y,z,w,r) in zip(rows,CubicSpline(np.arange(len(section)),section)(rows)):
        row=[]
        for u in across:
            k=abs(u)
            strand=cos(7*pi*u+.25*sin(v*.9)*u)
            f=min(1,max(0,(v-9)/4))
            # The central part converges at the barrette then fans out below it.
            x=u*w-.27*sin(u*pi*1.3)*np.exp(-((v-12.6)/2.7)**2)
            yp=y+r*(.58*k**2+.6*k**7)
            yp+=min(1,max(0,(v-15)/3))**2*(1.14*strand+.71*cos(3*pi*u)-.22)
            yp+=max(0,1-v/2.5)*(.86*cos(3*u)-.34)
            zp=z-(.72*k**9+.49*k**2)*f
            zp+=.048*strand*f+.067*sin(5*pi*u+1.2)*f
            zp-=max(0,(v-16)/2)**2*(1.77+.68*k)
            yp-=.063*strand*min(1,max(0,(v-1)/2))*min(1,max(0,(11-v)/3))
            row.append([x,yp,zp])
            tex.append(uv(16,(u+1)/2,v/18))
        surf.append(row)
    surface('clip',np.array(surf),tex,-1)
    # Fold a smooth temple layer from the same rail to cover the side faces.
    for side in [-1,1]:
        outer=np.array(surf)[4:32,0 if side<0 else -1]
        pts=[]; tex=[]
        for t in np.linspace(0,1,14):
            row=[]
            for j,(x,y,z) in enumerate(outer):
                u=j/(len(outer)-1)
                x+=side*(sin(t*pi)*.16+t**2*(.32+1.53*u))
                y=y*(1-t)+(-.48+sin(u*6.28)*.61+u*2.48)*t
                z=z+t*t*(.29+1.93*u)+sin(t*pi)*.14
                row.append([x,y,z])
                tex.append(uv(16,.12+.75*u,.36+.54*t))
            pts.append(row)
        surface('clip',np.array(pts),tex,side)
    # Jewel sits directly on the gathered centre.
    facet('clip',(0,-4.91,5.83),(.44,.93,.17),ivory,star=.41)
    facet('clip',(0,-4.92,6.025),(.19,.38,.082),ice)
def nape(s):
    def h(p,mat,**kw):blade('clip',p,mat,s,**kw)
    h([(.04,-4.84,5.83,.012),(1.15,-5.48,5.74,.145),(2.21,-5.5,5.58,.17),
       (3.18,-5.2,5.19,.155),(4.01,-4.63,4.85,.005)],ivory,n=15)
    h([(.07,-4.77,5.85,.007),(1.27,-5.13,5.86,.14),(2.24,-5.39,5.68,.16),
       (3.24,-5.82,5.22,.13),(3.67,-6.34,4.86,.005)],gold,n=13)
    h([(.21,-4.98,5.83,.005),(1.32,-5.9,5.7,.058),(2.44,-5.73,5.44,.09),(3.69,-5.18,5.02,.004)],pearl,n=12)
    facet('clip',(1.95,-5.38,5.89),(.35,.57,.16),navy,s,.36,.07)
    facet('clip',(1.93,-5.41,6.059),(.092,.162,.025),azure,s)
    # Very fine face-framing strands with staggered edges.
    h([(1.22,-7.67,-4.56,.02),(2.09,-6.09,-4.89,.36),(2.79,-4.3,-4.7,.14),
       (3.73,-2.35,-4.64,.17),(4.8,-1.12,-4.03,.003)],hair,n=21,tex=(.06,.53))
    h([(3.36,-7.64,-3.11,.01),(4.34,-5.73,-3.6,.47),(4.65,-3.27,-3.03,.55),
       (4.78,-1.37,-2.92,.37),(6.33,1.57,-2.5,.005)],hair,n=18,tex=(.12,.59),thick=.66)
    h([(4.13,-6.81,1.3,.006),(4.68,-4.6,1.51,.35),(4.87,-1,1.91,.48),
       (5.36,1.04,3.04,.4),(7.8,3.42,4.29,.006)],hair,tex=(.05,.67),thick=.88,n=18)
def blendLocks(s,main,inner,twist,ribbon):
    # Crescent contours comb across the base locks. Each has a pointed, concealed start.
    for j in range(5):
        u=j/4
        pts=[(.21+3.45*u,-6.6-.78*u,3.56-.43*u,.006),
             (.39+3.5*u,-4.37,4.84-.59*u,.44),
             (.42+4.62*u,-2.63,6.39-.91*u,.77),
             (.74+5.75*u,-.38,8.82-1.68*u,.91+.31*u),
             (1.04+7.78*u,2.73,12.73-2.23*u,1.04+.21*sin(5*u)),
             (1.57+11.69*u,6.57,16.51-2.37*u,.76),
             (2.01+14.53*u,9.6+1.03*cos(6*u),19.84-1.9*u,.006)]
        blade('veil',pts,hair,s,weight=inner if j<2 else main,n=26,rounding=1,thick=.33,
              depth=(0,.6+.08*u),tex=(.02,.56+.08*u))
    # The central golden fork rejoins the longer ribbon pair.
    blade('veil',[(.01,-5.81,4.4,.004),(.12,-3.63,5.55,.34),(.08,-.74,9.72,.32),
            (.93,2.43,13.58,.34),(1.73,5.32,16.7,.15),(.89,9.86,23.84,.006)],
          braid,s,weight=twist,depth=(0,.56),n=25,thick=.25)

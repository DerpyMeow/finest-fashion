from pathlib import Path
s=Path('../v5/model.py').read_text()
a=s.index('    # Fold a smooth temple')
b=s.index('        # Reflected light',a)
s=s[:a]+'''    # Turn the crown into the scalp above the temples. Both exposed forward
    # edges disappear under the fringe instead of extending to the shoulders.
    for side in [-1,1]:
        outer=np.array(surf)[4:32,0 if side<0 else -1]
        pts=[]; tex=[]
        for t in np.linspace(0,1,12):
            row=[]
            for j,(x,y,z) in enumerate(outer):
                u=j/(len(outer)-1)
                f=1-(1-t)**2
                xt=3.68+.075*cos(5*pi*u)
                yt=-5.4+1.69*u+.27*sin(6*pi*u)
                zt=-3.52+7.21*u
                x=side*(abs(x)*(1-t*t)+xt*t*t+.063*sin(pi*t))
                y=y*(1-f)+yt*f
                z=z*(1-t*t)+zt*t*t
                row.append([x,y,z])
                tex.append(uv(16,.12+.75*u,.36+.33*t))
            pts.append(row)
        surface('clip',np.array(pts),tex,side)
'''+s[b:]
a=s.index('    # The temple layers move backward')
b=s.index('\ndef assemble()',a)
s=s[:a]+'''    # Separate locks sweep behind the head at different heights. No jaw-length hem.
    for j in range(3):
        u=j/2
        h([(2.37,-8.62,-2.99+4.74*u,.006),
           (3.74,-8.18,-3.17+4.81*u,.48),
           (4.36,-7.03,-3.39+5.52*u,.81),
           (4.55,-5.31,-3.03+5.95*u,.88-.15*u),
           (4.57+.24*u,-3.86,-2.28+6.52*u,.67-.13*u),
           (4.92+.45*u,-2.21+.43*u,-.46+6.19*u,.46),
           (5.42+.83*u,-1.19+.64*u,1.73+6.17*u,.237),
           (6.3+1.31*u,-1.66+1.98*u,3.59+6.04*u,.006)],
           n=25,thick=.42,rounding=1,axis=[.53,0,1],tex=(.045,.655+.064*u))
    # One lower sweep carries into the long hair behind the ear.
    h([(3.73,-6.61,-1.88,.005),(4.29,-4.6,-1.45,.57),
       (4.54,-2.47,-.04,.66),(4.76,-1.05,1.72,.52),
       (5.48,-.08,4.14,.355),(6.7,.44,6.3,.174),(8.47,.19,8.88,.006)],
       n=23,rounding=1,thick=.5,axis=[.42,0,1],tex=(.07,.705))
    # Lighter strand across the temples, terminating above the shoulder.
    h([(3.66,-6.91,-3.1,.005),(4.4,-5.15,-3.46,.22),
       (4.62,-3.38,-2.74,.23),(5.15,-2.24,-1.31,.172),
       (6.04,-1.74,.69,.112),(6.87,-2.03,2.21,.005)],
       n=17,thick=.53,axis=[.64,0,1],tex=(.1,.67))
''' +s[b:]
s=s.replace('(4.68,-1.35,-3.39,.71),(5.44,.11,-2.36,.006)','(4.51,-1.94,-3.38,.435),(5.94,-1.11,-1.76,.006)')
Path('model.py').write_text(s)

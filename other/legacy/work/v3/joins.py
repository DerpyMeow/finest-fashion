from pathlib import Path
s=Path('revision1.py').read_text()
s=s.replace('(.79,-5.12,4.84,.51),(2.33,-.53,9.26,.61),','''(.045,-5.05,6.14,.006),(.14,-4.56,6.36,.108),(.69,-3.44,6.81,.28),
          (1.82,-1.93,7.78,.439),(2.12,-.3,9.82,.56),''')
s=s.replace('(.27,-5.71,4.58,.65),(.29,.24,8.59,.98)','''(.04,-5.71,4.58,.012),(.25,-2.61,6.64,.24),(.4,.24,8.59,.77)''')
s=s.replace('(.01,-5.81,4.4,.004),(.12,-3.63,5.55,.34),(.08,-.74,9.72,.32)','''(.01,-5.11,6.3,.004),(.105,-3.63,6.84,.194),(.08,-.74,9.72,.32)''')
s=s.replace('1.77+.68*k','1.09+.54*k')
s=s.replace('    # The central golden fork', '''    # Long surface pieces nest below the arched pin. The colour runs
    # from the shaded crown through to the same honey as the underlying veil.
    for j in range(4):
        u=j/3
        x0=.25+3.86*u
        p=[(x0*.86,-6.33,5.33-.94*u**3,.004),
           (x0*.92,-5.22+.33*u,6.003-.84*u**3,.19+.09*u),
           (x0+.2,-4.23+.63*u,6.5-.648*u**3,.49+.10*u),
           (x0*1.16+.61,-2.19+.71*u,7.17-.53*u**3,.64+.135*u),
           (x0*1.32+.86,.4+.46*u,9.66-.62*u,.72+.29*u),
           (x0*1.63+1.46,3.47,13.26-.32*u,.62+.24*u),
           (x0*1.89+1.83,6.88+1.47*sin(11*u),16.14-.38*u,.32),
           (x0*2.31+2.61,9.77+1.88*sin(11*u),19.42-.15*u,.006)]
        blade('veil',p,hair,s,n=27,rounding=1,thick=.38,tex=(.01,.59),
              weight=inner if j<2 else main,depth=(0,.66))
    # The central golden fork''')
s=s.replace('    # Bury the exposed', '''    # Lift the lower petals out of the collision plane so the points stay visible.
    def rise(x,y,z):
        f=max(0,(y-16.)/9.05)**1.4*max(0,min(1,(abs(x)-14)/4))
        return x,y-f*2.05,z-1.32*f
    for bone in rig['dress']:
        for tag in ['head','tail']:
            bone[tag]=list(rise(*bone[tag]))
    ptr=parts['dress']['v']
    for j in range(0,len(ptr),8):
        ptr[j:j+3]=[round(i/16,6) for i in rise(*(np.array(ptr[j:j+3])*16))]
    # Bury the exposed''')
Path("model.py").write_text(s)
s=Path("Materials.orig").read_text()
s=s.replace('return mix(c,0xfff2b2,min(1,.96*pow(edge,5)+.22*sheen(u,.28,.15)+(m==12?.08:.01)));','''int color=mix(c,0xfff2b2,min(1,.96*pow(edge,5)+.22*sheen(u,.28,.15)+(m==12?.08:.01)));
      double x=min(1,max(0,(v-.008)/.266));
      return m==12?mix(hairTone(u,v,false),color,x*x*(3-2*x)):color;''')
s=s.replace('double ridge=.5+.5*sin(158*fiber+.77*sin(53*fiber));','double ridge=.5+.5*sin((root?158:33)*fiber+.69*sin((root?53:9)*fiber));').replace('cos(320*fiber)','cos((root?320:76)*fiber)').replace('0xeec887,0xffe8ac,0xffe4a3','0xe9b877,0xffe3a2,0xffe4a3')
s=s.replace('0xf5c77e,0xffdfa1','0xf6cd87,0xffe5aa').replace('.17*pow(1-wave,4)+.12*pow(ridge,6)', '.136*pow(1-wave,4)+.088*pow(ridge,6)')
Path("Materials.java").write_text(s)

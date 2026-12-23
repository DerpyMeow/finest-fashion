from pathlib import Path
s=Path("revision2.py").read_text()
s=s[:s.index('    # Long surface pieces')]+Path('surface.part').read_text()+s[s.index('    # The central golden fork'):]
s=s.replace('    # The central golden fork', '    # The central golden fork')
s=s.replace('(.105,-3.63,6.84,.194),(.08,-.74,9.72,.32)','(.105,-3.63,7.08,.194),(.08,-.74,9.89,.32)')
s=s.replace('(.69,-3.44,6.81,.28)','(.69,-3.44,7.31,.28)').replace('(1.82,-1.93,7.78,.439),(2.12,-.3,9.82,.56)','(1.82,-1.93,8.29,.439),(2.12,-.3,10.45,.56)')
s=s.replace('(.14,-4.56,6.36,.108)','(.14,-4.56,6.53,.108)')
s=s.replace('def blendLocks(s,main,inner,twist,ribbon):','''    # Soft, swept sideburns flowing past the outer corners of the head.
    for j in range(3):
        u=j*.5
        h([(3.82,-8.23,-2.59+3.56*u,.02),(4.81,-7.08,-2.4+3.65*u,.58),
           (4.91,-5.3,-1.95+3.78*u,1.14),(5.19,-3.37,-1.62+4.46*u,1.18),
           (5.36,-1.21,-.76+5.04*u,1.12),(5.81,.51+u,1.64+5.11*u,.81),
           (6.83,1.18+u*2.7,4.16+5.39*u,.006)],
           hair,n=25,thick=.24,tex=(.025,.55),rounding=1,axis=[0,0,1])
def blendLocks(s,main,inner,twist,ribbon):''')
s=s.replace('        if p[1]<-1.3:', '''        if seq[i*8+3]>.5 and seq[i*8+3]<.75 and .25<seq[i*8+4]<.5:
            p[2]-=.87*np.exp(-((p[1]+1.54)/3.63)**2)
        if p[1]<-1.3:''')
Path('model.py').write_text(s)

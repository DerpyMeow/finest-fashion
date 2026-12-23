from pathlib import Path
p=Path('model.py')
s=Path('second.py').read_text()
s=s.replace('            p[0]*=1-.09*spread*np.exp(-((p[2]-14)/8)**2)','''            # Delay the flare of the hair until it passes the shoulders.
            lateral=np.clip((abs(p[0])-4)/4.2,0,1)
            p[0]*=1-.29*lateral*np.exp(-((p[2]-14)/8.9)**2)
            p[1]+=1.22*lateral*np.exp(-((p[2]-15)/8.1)**2)''')
s=s.replace('x=side*(9.17+1.64*(abs(x)-7.7))','x=side*(9.96+1.48*(abs(x)-7.7)-.122*(y-6.88))')
s=s.replace('x+=side*(1.68-1.58*t+', 'x+=side*(3.68-3.58*t+').replace('y+=.56+3.37*np.sin','y+=1.39+2.59*np.sin')
s=s.replace('    # Floating calligraphic wisps.', '''    # Hairline filaments peel off the flowing back early, leaving open gaps.
    curl([(3.81,-3.9,3.63,.004),(5.17,-.17,6.9,.17),(9.25,1.93,10.56,.16),
          (14.62,2.67,14.91,.11),(17.34,1.97,17.91,.003)],
          main,(.03,.68),hair,n=18,tex=(.1,.79))
    curl([(3.64,-4.16,3.89,.007),(5.1,-.7,6.88,.34),(9.02,2.41,10.68,.27),
          (12.87,3.71,13.47,.21),(15.38,3.36,15.68,.002)],
          main,(0,.63),hair,n=18,tex=(.02,.64))
    # Floating calligraphic wisps.''')
s=s.replace('    # Raised, airy hip ornaments', '''    # Pair of asymmetric-length, fine spiral tendrils, anchored to the collar
    # so that they stay clear of the face as the player looks around.
    k=.51*(s+1)
    b([(3.82,-.99,-3.42,.005),(4.14,.11,-4.28,.276),(4.9,1.44,-4.27,.206),
       (5.57,2.74,-4.11,.19),(5.49,3.89+k*.64,-3.86,.142),
       (4.62,5.22+k*.52,-3.4,.008)],hair,n=22,thick=.61,tex=(.18,.82))
    b([(3.81,-.91,-3.42,.005),(4.34,.49,-4.46,.09),(5.34,1.65,-4.27,.087),
       (5.89,2.46,-3.97,.111),(5.84,3.58+k*.42,-3.74,.005)],hair,n=15,tex=(.19,.83))
    # Raised, airy hip ornaments''')
s=s.replace('    # Three interwoven arcs', '    # Three interwoven arcs')
s=s.replace('    # Fluted trailing barbs','    # Fluted trailing barbs')
s=s.replace("    # Indigo, cornflower",'''    # Light curved upper leaves hover just in front of the simulated skirt.
    petal([(2.7,10.27,-1.24,.01),(4.23,11.69,-1.86,.41),(5.39,12.97,-1.69,.66),
           (6.32,14.88,-.69,.58),(7.12,16.51,1.17,.36),(8.86,17.56,4.22,.005)],
           plume,gate,(.0,.38),tex=(.12,.92),n=18,thick=.58,roll=(-11,16))
    petal([(3.77,10.81,-1.72,.008),(5.36,11.86,-1.83,.19),(6.75,12.99,-1.81,.26),
           (7.72,14.39,-.97,.21),(8.89,15.83,.34,.144),(10.74,16.17,2.88,.005)],
           ivory,gate,(0,.48),n=19,thick=.63)
    petal([(4.54,11.72,-1.45,.01),(6.81,12.38,-1.94,.09),(8.47,13.83,-1.02,.116),
           (9.75,14.36,.44,.09),(11.78,14.05,3,.006)],gold,gate,(.05,.49),n=14)
    facet('dress',(7.52,13.88,-1.92),(.44,.85,.22),gold,s,.33,-.51,gate(.29))
    # Indigo, cornflower''')
s=s.replace("    # The temple layers move backward",'''    # Cover the rail with three fine loops descending from above the tiara.
    h([(1.51,-8.87,-.47,.004),(2.98,-8.95,-.16,.37),(4.46,-8.09,.12,.42),
       (4.91,-7.12,.93,.24),(4.93,-5.54,1.27,.005)],n=17,
       axis=[0,0,1],thick=.57,tex=(.08,.49))
    h([(1.02,-8.81,1.04,.01),(2.24,-8.94,1.68,.41),(3.96,-8.38,2.11,.461),
       (4.69,-7.43,2.63,.45),(4.86,-6.03,3.52,.22),(4.86,-4.78,4.12,.006)],
       n=20,axis=[0,0,1],tex=(.06,.47),thick=.54)
    # The temple layers move backward''')
p.write_text(s)
s=Path('../v3/CelestialMotion.in').read_text().replace('x=side*7.7; y=6.88; z=1;','x=side*9.96; y=7.41; z=-2.27;').replace('x=side*11.68; y=5.56','x=side*13.68; y=6.39')
Path('CelestialMotion.in').write_text(s)
s=Path('../v3/Materials.java').read_text()
s=s.replace('    }else c=mix(c,0xbd7237,.22*pow(abs(2*u-1),5));','''    }else {
        c=mix(c,0xae562e,.27*pow(abs(2*u-1),4)+.09*sheen(u,.79,.17));
        c=mix(c,0xfff8cc,.31*sheen(u,.35,.14)*sheen(v,.36,.28)+.19*sheen(u,.62,.09));
        c=mix(c,0xffd176,.2*sheen(v,.69,.13));
    }''')
s=s.replace('    jewel(g,4,.67,.51,.84);','''    if(!rear){
        var neckline=wash(4,0,4,4.32,0x9fafc6,0xe4ecf9,0xc6d5e7,0x243659,0x14264b);
        fill(g,neckline,.26,-.04,2.07,1.17,2.03,1.59,4,3.32,5.97,1.59,5.93,1.17,7.74,-.04);
        fill(g,wash(4,0,4,3.54,marine),2.63,.05,3.23,.52,3.57,1.01,4,2.93,4.43,1.01,4.77,.52,5.37,.05);
    }''')
Path("Materials.java").write_text(s)

from pathlib import Path
p=Path("model.py")
s=p.read_text().replace('    # Store the geometry',Path('sides.part').read_text()+'    # Store the geometry').replace('def assemble():',Path('waves.part').read_text()+'\ndef assemble():')
s=s.replace('(-.45-.82*sin(u*3.14)+u*1.48+.61*cos(6.3*u*3))','(.46-.54*sin(u*3.14)+u*.98+.48*cos(6.3*u*4))').replace('(.045+.79*u)-.41*t**1.18*(1-u)','(.01+.44*u)-.26*t**1.18*(1-u)')
s=s.replace("(.37+.91*i,-7.34,-4.37,.01)","(.37+.91*i,-7.33,-4.21,.01)").replace('(xx+.16,-8.26+.175*i,3.93,.335)','(xx+.16,-8.26+.175*i,3.74,.29)').replace('(xx-.22,-6.38,zz,.007)','(xx-.22,-6.38,zz-.44,.007)')
s=s.replace('    # An airy pair', '''    # Fine crossing strands over the upper temple.
    h([(1.88,-7.98,-3.37,.005),(3.52,-7.12,-3.91,.14),(4.38,-5.43,-3.87,.27),
       (4.43,-4.1,-4.1,.14),(4.14,-3.16,-4.38,.005)],n=18,tex=(.05,.53),thick=.66)
    h([(1.06,-9.04,-1.71,.004),(2.19,-9.09,-1.46,.35),(3.86,-8.68,-.23,.456),
       (4.74,-7.52,1.07,.49),(4.97,-5.88,1.91,.27),(4.94,-4.98,2.86,.004)],
       n=21,tex=(.03,.41),axis=[0,0,1],thick=.62)
    # An airy pair''')
s=s.replace('center(3.68,-4.17,.7,.95,.32,ivory,.36)','center(3.68,-4.17,.76,.91,.32,gold,.36)')
s=s.replace('center(3.68,-4.74,.217,.31,.13,ice)','center(3.68,-4.74,.257,.324,.13,opal)')
p.write_text(s)

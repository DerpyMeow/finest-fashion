from pathlib import Path
s=Path('base2').read_text().replace(' p[:,:,0]*=side',''' # Let the top fabric fully cover the rear gathering and leave a channel for the stole.
 z-=({13:.66,14:.49,15:0}[slot])*ease(z/3)*ease((y-9.55)/1.77)*ease((17.5-y)/2.31)
 x*=1-.039*ease((abs(x)-7.3)/2)*ease((y-11.8)/2.5)*ease((19.3-y)/2.7)
 p[:,:,0]*=side''').replace('[.23,1.04,1.55,1.52]','[.61,.99,1.42,1.18]').replace('z-=.6*v**4*r**3*rib','z-=.83*v**4*r**3*rib').replace('+.64*sin(5.6*u+.73)','+.59*sin(5.6*u+.73)').replace('+.34*sin(11*u+1.8)','+.24*sin(11*u+1.8)').replace('v**2.65','v**2.55').replace('  z+=r*billow','  z+=r*billow*.68')
s=s.replace(' y+=lift',''' if k:
  # Tuck the edge down as the silk rolls back over the layer beneath.
  y+=.19*r*ramp((v-.88)/.12)
  z-=.28*r*ramp((v-.87)/.13)
 y+=lift''')
Path('train.py').write_text(s)

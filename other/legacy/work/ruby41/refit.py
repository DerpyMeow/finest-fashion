from pathlib import Path
s=Path('source1').read_text()
s=s.replace('    if(mesh.gather!=null', '''    if(slot==5&&Events.grand&&z>0){
     // Tuck the lining under the hip pleats, keeping the hair and waist untouched.
     z*=1-.415f*ease(z/.184f)*ease((y-.565f)/.127f)*ease((1.115f-y)/.158f);
    }
    if(mesh.gather!=null''')
Path('Rudbeckia.java').write_text(s)
s=Path('base1').read_text()
s=s.replace('ease((16.34-y)/2.2)','ease((17.92-y)/4.29)*(.94-.51*ease((abs(x)-1.9)/5))').replace('3.57+.115','3.27+.122')
s=s.replace('22.25-6.87*b**2.21+.44*sin(6.7*u+.32)+.21*sin(11*u+1.83)','21.9-7.46*b**2.23+.64*sin(5.6*u+.73)+.34*sin(11*u+1.8)')
s=s.replace('20.06-6.89*b**2.06+.92*sin(6.4*u+2.31)+.32*sin(11*u)','19.93-6.42*b**1.94+1.05*sin(5.81*u+3.4)+.19*sin(13*u-.71)')
s=s.replace('17.58-5.84*b**1.87+.81*sin(7.8*u-.59)+.30*sin(14.3*u+1.1)','17.12-4.87*b**1.74+.83*sin(5.73*u+.27)+.34*sin(9.82*u+.5)')
s=s.replace('1.62,1.81','1.55,1.52').replace('*.08*r*d','*.08*r*d')
s=s.replace(' z+=r*v**2.65',''' z+=r*v**2.65''')
s=s.replace('if k==0:z+=.20*v**4*sin(10*a)','''if k==0:z-=.6*v**4*r**3*rib
 if k:
  # curved folds sweep out of the gathered hip
  g=.47*sin(3.75*a+.3*k)+.27*cos(6.4*a+.4)-.5*u
  billow=(.29*cos(13*v+g*4+.15*k)+.12*sin(v*22+7*g))*sin(pi*v)**.74
  z+=r*billow
  x+=s*billow*.75''')
Path("train.py").write_text(s)

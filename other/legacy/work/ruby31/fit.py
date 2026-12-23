from pathlib import Path
p=Path('drape31');s=Path('drape0').read_text().replace('1.61-.12*v+.043','1.66-.047*v+.033').replace('4.14+1.52*v+.09*cos(3*a)-.16*sin(a)','3.81+1.18*v+.067*cos(3*a)-.09*sin(a)').replace('a=1.62-1.62*v','a=1.03-1.03*v').replace('7.21+1.76*t+.45*sin(4.23*t)+u*(.82+.84*t)','7.95+1.09*t+.42*sin(4.23*t)+u*(.37+1.19*t)').replace('-.66+2.96*t','-1.37+3.62*t').replace('(.86','.86' if False else '(.86').replace('3.95*f','5.45*f').replace('1.2+.39*t','1.04+.67*t').replace('7.51+1.30*v','7.72+1.35*v').replace('*d**.56','*d**.44').replace('(f-.45)/.55','(f-.53)/.47')
p.write_text(s)
p=Path('gown.py');s=p.read_text().replace('(.91,-.38),(.77,-1.86),(.25,-5.3),(.025,-5.93)','(.923,-.43),(.916,-1.69),(.866,-3.19),(.8,-4.5)')
p.write_text(s[:s.index("W='stole'")]+Path('drape31').read_text()+'\n'+s[s.index('def save()'):])
p=Path('Rudbeckia.java');s=p.read_text().replace('      pull*=1-front*(.19f+.275f*run);','''      pull*=1-front*(.19f+.275f*run);''').replace('      if(outer){dz+=','''      // Keep the leading shoe behind the hem, even on the ungathered side.
      if(z<0 && w>.42f){
       float toe=ease((.352f-abs(x))/.161f)*ease((-z-.109f)/.14f);
       float room=max(0,(z+dz*w+.307f));
       dz-=toe*room/w;
      }
      if(outer){dz+=''')
p.write_text(s)

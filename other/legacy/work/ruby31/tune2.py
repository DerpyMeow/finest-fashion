from pathlib import Path
p=Path('Rudbeckia.java');s=Path('refit.java').read_text()
a=s.index('      if(z<0 && w>.42f)');b=s.index('      if(outer){',a)
s=s[:a]+'''      // Push the lining and outer edge together so lace trim retains its relief.
      float toe=ease((.38f-abs(x))/.178f)*front;
      dz-=toe*min(.136f,max(0,trail*.42f))*(1-.54f*hold);
'''+s[b:]
s=s.replace('float s=x>0?1:-1;\n    float dx=fall','''float s=x>0?1:-1;
    if(follow==1 && s==arm && carry>0 && z<0){
     float ux=s*x*16-5.95f;
     float phi=(float)atan2(-16*z,ux);
     if(phi>1.03f){
      float r=(float)sqrt(ux*ux+256*z*z);
      phi-=(phi-1.03f)*carry*(.34f+.33f*open+.11f*veil);
      x=s*(5.95f+r*(float)cos(phi))/16;z=-r*(float)sin(phi)/16;
     }
    }
    float dx=fall''')
p.write_text(s)
p=Path('gown.py');s=Path('refit.py').read_text().replace('7.95+1.09*t+.42*sin(4.23*t)+u*(.37+1.19*t)','7.95+1.04*t+.24*sin(4.23*t)+u*(.38+1.41*t)').replace('1.04+.67*t','1.03+1.22*t').replace('11.48*t','12.26*t').replace('t*2.53','t*2.53')
p.write_text(s)

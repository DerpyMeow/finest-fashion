from pathlib import Path
s=Path("Render.first").read_text()
s=s[:s.index("      double a=180*")]+'''      double a=180*(smooth((t-3.79)/3.89)+smooth((t-11.37)/3.88));
      double back=smooth((t-7.95)/1.21)-smooth((t-10.14)/1.24);
      double front=smooth((t-1.12)/1.06)-smooth((t-2.76)/1.06);
      double side=pow(abs(sin(toRadians(a))),4);
      double pitch=2+5*pow(sin(toRadians(a*.5)),2)-back*2-front*2;
      double center=9+6*side-3.7*back-10*front;
      double zoom=19.39+1.25*side+38.55*back+11.84*front;
      BufferedImage img=view(w,h,a,pitch,zoom,0,.84+3.85*front-3.52*back,center);
'''+s[s.index('      if(stills){'):]
s=s.replace('new BufferedImage(2004,1904','new BufferedImage(4008,3808')
s=s[:s.index('       brush.drawImage')]+'''       brush.setColor(new Color(0x34405a));brush.fillRect(0,0,4008,3808);
       brush.drawImage(view(2000,1900,180,3,127,0,-4.93,4.6),0,0,null);
       brush.drawImage(view(2000,1900,137,8,117,0,-4.52,2.0),2008,0,null);
       brush.drawImage(view(2000,1900,0,0,131,0,-4.56,-3.4),0,1908,null);
       brush.drawImage(view(2000,1900,0,0,72,0,11.68,0),2008,1908,null);
'''+s[s.index("       brush.dispose();"):]
Path('Render.java').write_text(s)

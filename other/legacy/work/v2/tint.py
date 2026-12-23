from pathlib import Path
p=Path('Materials.java')
s=Path('../Materials.java').read_text()
s=s.replace('int w=128,h=256','int w=256,h=256').replace('ImageIO.write(skin,"png",new File(dest,"ronova_skin.png"));','wardrobe();')
s=s.replace('  public static void main',Path('style.java.part').read_text()+'  public static void main')
s=s.replace('double cut=u<.49?(.24+.25*u):(.68+.18*u);','''double cut=u<.11?u:(u<.608?.31+.23*u:(u<.898?.71+.11*u:.87+.11*u));
    if(u>.56&&u<.61)cut=.49;
    if(m==2&&u<.53)cut=.44;
    if(m==0&&u<.55)cut=.39;''')
s=s.replace('u*.39+cut*.61','u*.15+cut*.85').replace('double d=.13*cos(v*11+u*1.4)+.06*cos(v*27);','''double d=.1*cos(v*11+u*1.4)+.04*cos(v*27);
    if(u<.03||u>.975)c=mix(c,0x6e553e,.65);
    if(u>.81&&u<.83)c=mix(c,0xffe79e,.65);
    if((m==1||m==2)&&abs(u-.55)<.035*sheen(v,.41,.18))c=0xfffdf3;''')
s=s.replace('0xf3d690,0xffefb7,0xffe5a1,0xffcf77,0xf7a04d','0xe9bf76,0xffefb4,0xffe9ac,0xffc973,0xffa342')
s=s.replace('0xffcb6e,0xffaa37,0xef801d,0xff941e','0xffeb9e,0xffc570,0xffae4b,0xff9942')
s=s.replace('0x142542,0x28477e,0x628dd3,0xadd8ff,0xcbeaff','0x162340,0x3c5699,0x6b9de4,0xb6e0ff,0xe3f3ff')
s=s.replace('c=mix(c,0x263e7c,.23*pow(edge,4));','''c=mix(c,0x263e7c,.28*pow(edge,6));
      double inlay=abs(.89-.81*pow(1-v,2)-edge);
      if(v>.47&&inlay<.014)c=mix(c,0xffefbe,.68);
      if((edge*.58+abs(v-.8)*3)<.115)c=mix(c,0xe9f4ff,.9);
      if((abs(edge-.21)*.78+abs(v-.7)*4)<.084)c=mix(c,0xd0edff,.8);''')
s=s.replace('if(edge>.78||v>.84+.075*(1-edge))','if(edge>.79||v>.84+.085*(1-edge))')
p.write_text(s)

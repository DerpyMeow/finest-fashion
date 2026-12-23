from pathlib import Path
s=Path('../ruby41/Brocade.java').read_text()
i=s.index(' static void cloth')
s=s[:i]+''' static void bead(double x,double y,double size,boolean pearl){
  var old=g.getTransform();g.translate(x,y);g.scale(size*.59,size);
  Shape mount=new Ellipse2D.Double(-1,-1,2,2);
  g.setColor(C(0x241020,150));g.fill(new Ellipse2D.Double(-1.15,-.79,2.36,2.23));
  if(pearl){
   g.setPaint(new RadialGradientPaint(-.29f,-.37f,1.39f,new float[]{0,.29f,.69f,1},new Color[]{C(0xfffaf0,255),C(0xf7debb,255),C(0xc89c76,255),C(0x806051,255)}));
   g.fill(mount);
  }else{
   int[] facets={0xe6d1ac,0xb2abb9,0xfff3df,0xc3cee0,0x988b9c,0xe9e4e9};
   Path2D shape=new Path2D.Float();
   for(int k=0;k<6;k++){
    double a=k*PI/3,b=a+PI/3;
    double ax=sin(a),ay=1.36*cos(a);
    Path2D tr=new Path2D.Double();tr.moveTo(-.18,-.22);tr.lineTo(ax,ay);tr.lineTo(sin(b),1.36*cos(b));tr.closePath();
    g.setColor(C(facets[k],255));g.fill(tr);if(k==0)shape.moveTo(ax,ay);else shape.lineTo(ax,ay);
   }
   shape.closePath();mount=shape;
  }
  stroke(mount,.18f,0xc59467,229);
  g.setColor(C(0xfffdf0,248));g.fill(new Ellipse2D.Double(-.5,-.6,.58,.55));
  g.setTransform(old);
 }
 static void jewels(int tile){
  // Seed pearls on the turned silk and occasional clear stones among the sprays.
  for(int j=0;j<48;j++)bead((j+.5)*1024/48,993,j%3==1?6.4:3.65,j%3!=1);
  var random=new java.util.Random(42+tile);
  for(int i=0;i<(tile==0?42:25);i++){
   double x=24+976*random.nextDouble(),y=460+463*random.nextDouble();
   if(tile==1&&y>630)continue;
   bead(x,y,3.6+3.3*random.nextDouble(),i%4==0);
  }
  if(tile==1){
   for(int j=0;j<3;j++){
    double l=(j*1024.-2)/3,r=((j+1)*1024.+2)/3;
    for(int row=0;row<2;row++){
     double rise=row==0?99:166;
     if(row==1&&j!=1)continue;
     var chain=new QuadCurve2D.Double(l,715,(l+r)/2,715+2*rise,r,715);
     stroke(chain,7,0x321a28,134);stroke(chain,4,0xb88a5b,220);stroke(chain,1.65f,0xffdb9c,233);
     for(int k=1;k<18;k++){
      double f=k/18.;bead(l+f*(r-l),715+4*rise*f*(1-f),k%3==0?10:6.7,k%3!=0);
     }
    }
   }
   for(int j=0;j<=3;j++){
    double x=j*1024./3;
    for(int d:new int[]{-1,1}){
     leaf(x,715,d*.94,.36,0xe4bb85,166);bead(x+d*13,704,8,true);
    }
    bead(x,721,15,false);
    bead(x,752,7,true);
   }
  }
  if(tile==0){
   int[] swatches={0xc89457,0xf2d196,0x9b8898,0xbec9dc,0xf7ecdf,0xfffcf0,0xd3ab86,0xfce3bd};
   for(int k=0;k<8;k++){g.setColor(C(swatches[k],255));g.fillRect(k*128,0,128,20);}
  }
 }
''' +s[i:]
s=s.replace('  g.dispose();','  jewels(tile);g.dispose();')
Path('Brocade.java').write_text(s)

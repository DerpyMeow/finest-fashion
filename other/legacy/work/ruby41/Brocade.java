import java.awt.*;
import java.awt.geom.*;
import java.awt.image.BufferedImage;
import java.io.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;
class Brocade {
 static BufferedImage map=new BufferedImage(2048,2048,BufferedImage.TYPE_INT_ARGB);
 static Graphics2D g;
 static Color C(int color,int a){return new Color(color|(a<<24),true);}
 static void stroke(Shape p,float w,int c,int alpha){g.setStroke(new BasicStroke(w,1,1));g.setColor(C(c,alpha));g.draw(p);}
 static void line(int y,float w,int c,int a){stroke(new Line2D.Float(0,y,1024,y),w,c,a);}
 static void leaf(double x,double y,double angle,double r,int ink,int a){
  var t=g.getTransform();g.translate(x,y);g.rotate(angle);g.scale(r,r);
  Path2D l=new Path2D.Double();l.moveTo(0,0);l.curveTo(-34,-57,9,-60,2,-105);l.curveTo(41,-53,30,-36,0,0);
  g.setColor(C(ink,a/3));g.fill(l);stroke(l,3.8f,ink,a);stroke(new QuadCurve2D.Double(1,0,17,-42,5,-81),3,ink,a);
  g.setTransform(t);
 }
 static void flower(int x,int y,double s,int ink,int a){
  var t=g.getTransform();g.translate(x,y);g.scale(s,s);
  for(int j=0;j<8;j++){
   g.rotate(PI/4);
   var p=new Path2D.Float();p.moveTo(0,0);p.curveTo(-4,-14,-31,-35,0,-58);p.curveTo(27,-39,5,-16,0,0);
   stroke(p,3,ink,a);g.setColor(C(ink,a/3));g.fill(p);
   stroke(new QuadCurve2D.Float(0,-8,-7,-29,0,-43),2,ink,a);
  }
  g.setColor(C(ink,a));g.fillOval(-9,-9,18,18);g.setTransform(t);
 }
 static void cloth(int tile,int[] colors,int alpha,int pattern){
  g=map.createGraphics();g.translate((tile%2)*1024,(tile/2)*1024);g.clipRect(0,0,1024,1024);
  g.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);
  Color[] silk=new Color[5];for(int i=0;i<5;i++)silk[i]=C(colors[i],alpha);
  g.setPaint(new LinearGradientPaint(0,0,0,1024,new float[]{0,.23f,.55f,.88f,1},silk));g.fillRect(0,0,1024,1024);
  // Fine satin grain and shadow in the turn of the hem.
  for(int j=0;j<1024;j++){
   for(int i=0;i<1024;i++){
    double u=i/1024.,v=j/1024.;
    double f=u*PI*2+.19*sin(6*v+.46*tile)+.04*cos(8*u+4*v);
    double l=cos(5*f+tile)+.55*cos(9*f-.8)+.19*cos(18*f);
    int c=map.getRGB(i+1024*(tile%2),j+1024*(tile/2));
    double h=1+.058*l+.041*pow(max(l,0),3)+.008*sin(i*2.67+j*1.8)
      -.16*exp(-pow((v-.977)/.019,2))+.085*exp(-pow((v-.992)/.005,2));
    int rgb=0xff000000;
    for(int k=0;k<24;k+=8)rgb|=(int)min(255,round(h*((c>>k)&255)))<<k;
    map.setRGB(i+1024*(tile%2),j+1024*(tile/2),rgb);
   }
  }
  int base=0xe5af96;
  // Tone-on-tone woven sprays.
  for(int y=25;y<978;y+=148)for(int x=(y%296==25?0:-64);x<=1024;x+=128){
    var t=g.getTransform();g.translate(x,y);g.scale(.54,1);
    stroke(new CubicCurve2D.Double(-63,5,21,-9,-33,-71,54,-105),3,base,pattern);
    leaf(-11,-37,.86,.39,base,pattern);
    leaf(-13,-34,-.39,.39,base,pattern);
    leaf(21,-82,-.25,.24,base,pattern);
    flower(53,-110,.41,base,pattern);
    flower(-64,-42,.22,base,pattern);
    g.setTransform(t);
  }
  // Slim scrolling vine and spaced silk buds. No vertical panel outlines.
  int gold=0xffd89c;
  for(int x=-64;x<1024;x+=64){
   stroke(new CubicCurve2D.Float(x,980,x+20,958,x+44,1002,x+64,980),2.35f,gold,83);
   var t=g.getTransform();g.translate(x,976);g.scale(.49,1);
   flower(0,-10,.227,gold,107);
   leaf(14,-3,1.22,.27,gold,86);
   leaf(-10,10,-1.12,.23,gold,86);
   g.setTransform(t);
  }
  line(1004,2,0xdba566,117);line(1010,3,0xf8d69e,157);
  g.dispose();
 }
 public static void main(String[] a)throws Exception{
  cloth(0,new int[]{0x301d31,0x47283f,0x492b43,0x3c2137,0x32182d},255,13);
  cloth(1,new int[]{0x412234,0x634156,0x754c65,0x5b354e,0x4b293e},255,20);
  cloth(2,new int[]{0x472535,0x76515a,0x895f64,0x704850,0x5c3546},255,19);
  cloth(3,new int[]{0x361d31,0x604058,0x69425e,0x512c46,0x411f36},255,17);
  ImageIO.write(map,"png",new File("out/assets/rudbeckia/textures/grand.png"));
 }
}

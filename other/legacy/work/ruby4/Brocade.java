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
  for(int i=0;i<1024;i++){
   double u=i/1024.,l=cos(14*PI*u)+.38*cos(28*PI*u-.55);
   g.setColor(C(l>0?0xffe8c9:0x160a1c,(int)(abs(l)*(l>0?12:55))));
   g.drawLine(i,0,i,1024);
  }
  int base=tile==3?0xffdfca:0xfac797;
  for(int y=0;y<900;y+=224)for(int x=(y%448==0?0:-128);x<=1024;x+=256){
   for(int d:new int[]{-1,1}){
    stroke(new CubicCurve2D.Double(x,y,x-24*d,y-68,x+110*d,y-43,x+128*d,y-224),4,base,pattern);
    leaf(x+d*37,y-68,d*.95,.55,base,pattern);
    leaf(x+d*90,y-121,-d*.4,.65,base,pattern);
   }
   flower(x,y,.86,base,pattern);flower(x+128,y-34,.36,base,pattern/2);
  }
  if(tile!=3)line(991,67,0x2a1627,118);
  for(int x=-64;x<1120;x+=128){
   int a=tile==3?175:145;
   for(int d:new int[]{-1,1}){
    stroke(new CubicCurve2D.Double(x,963,x+62*d,921,x+35*d,839,x+3*d,885),4,base,a);
    leaf(x,961,d*.96,.57,base,a);
    leaf(x,899,d*.33,.65,base,a);
   }
   flower(x,922,.48,base,a);flower(x+64,883,.26,base,a);
   stroke(new CubicCurve2D.Double(x,974,x+37,1013,x+91,1013,x+128,974),4,base,a);
   g.setColor(C(0xffdfa0,197));g.fillOval(x+58,981,12,12);
  }
  line(963,5,0xae784f,208);line(967,3,0xffdfb3,210);line(1010,10,0x835034,230);line(1007,5,0xf4c783,236);
  if(tile>0)for(int x:new int[]{8,1015})stroke(new Line2D.Double(x,0,x,1010),8,0xe7b77f,166);
  g.dispose();
 }
 public static void main(String[] a)throws Exception{
  cloth(0,new int[]{0x301a2a,0x4a2b42,0x55304b,0x382036,0x261221},255,27);
  cloth(1,new int[]{0x422336,0x75516a,0x845770,0x59314e,0x3e2438},255,36);
  cloth(2,new int[]{0x452638,0x82565b,0x9d7266,0x70444b,0x492d3c},255,41);
  cloth(3,new int[]{0x78465e,0xb08487,0xd5a5a0,0xc9948d,0xc1918c},110,84);
  ImageIO.write(map,"png",new File("out/assets/rudbeckia/textures/grand.png"));
 }
}

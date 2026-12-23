import java.awt.*;
import java.awt.geom.*;
import java.awt.image.BufferedImage;
import java.io.*;
import javax.imageio.*;
import static java.lang.Math.*;
class Lace{
 static Graphics2D g;
 static Color c(int rgb,int alpha){return new Color(rgb|(alpha<<24),true);}
 static final Color silk=c(0x25132f,207),light=c(0x775076,171),edge=c(0x291831,245),thread=c(0xa6778d,167);
 static void line(Shape s,float w,Color col){g.setColor(col);g.setStroke(new BasicStroke(w,1,1));g.draw(s);}
 static void vine(Shape s,float w){line(s,w+4,edge);line(s,w,light);line(s,w*.31f,thread);}
 static void rose(int x,int y,double size){
  var tr=g.getTransform();g.translate(x,y);g.scale(size,size);
  for(int i=0;i<6;i++){
   g.rotate(PI/3);
   var p=new Path2D.Double();p.moveTo(0,0);p.curveTo(-12,-12,-43,-56,-13,-62);p.curveTo(-5,-76,8,-76,13,-62);p.curveTo(39,-59,18,-20,0,0);
   g.setColor(silk);g.fill(p);line(p,6,edge);line(p,2,light);
   line(new QuadCurve2D.Float(0,-11,10,-42,0,-56),4,light);
   line(new QuadCurve2D.Float(0,-11,-15,-32,-11,-47),2,thread);
  }
  g.setColor(edge);g.fillOval(-15,-15,30,30);g.setColor(c(0xc19b73,228));g.fillOval(-6,-6,12,12);
  g.setTransform(tr);
 }
 static void leaf(int x,int y,double a){
  var tr=g.getTransform();g.translate(x,y);g.rotate(a);
  var p=new Path2D.Float();p.moveTo(0,0);p.curveTo(-22,-29,-21,-50,5,-78);p.curveTo(31,-37,21,-17,0,0);
  g.setColor(silk);g.fill(p);line(p,3,edge);line(new QuadCurve2D.Float(0,-5,7,-34,4,-70),3,light);g.setTransform(tr);
 }
 static double scallop(double x){return 24+17*cos(x*PI/64);}
 public static void main(String[] args)throws Exception{
  var a=new BufferedImage(1024,512,BufferedImage.TYPE_INT_ARGB);g=a.createGraphics();
  g.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);
  g.setColor(c(0x1a0d27,127));g.fillRect(0,0,1024,512);
  for(int x=-512;x<1600;x+=32)for(int s:new int[]{-1,1})line(new Line2D.Double(x,0,x+s*512,512),2.3f,c(0x42264e,123));
  for(int x=-256;x<1150;x+=256){
   for(int d:new int[]{-1,1}){
    int y=256;
    vine(new CubicCurve2D.Float(x,y,x+188,y-221*d,x+101,y-190*d,x+256,y),6);
    vine(new CubicCurve2D.Float(x,y-115*d,x+46,y-228*d,x+168,y-6*d,x+112,y-72*d),3);
    leaf(x+71,y-92*d,d>0?.4:2.75);leaf(x+190,y-79*d,d>0?-.43:3.55);
    rose(x+128,y-144*d,.66);
   }
   rose(x,256,1.05);
  }
  for(int i=0;i<2;i++){
   var path=new Path2D.Double();path.moveTo(0,scallop(0));
   for(int x=1;x<=1024;x++)path.lineTo(x,scallop(x));
   var mask=new Path2D.Double(path);mask.lineTo(1024,0);mask.lineTo(0,0);mask.closePath();
   g.setComposite(AlphaComposite.Clear);g.fill(mask);g.setComposite(AlphaComposite.SrcOver);
   line(path,11,edge);line(path,3,light);
   for(int x=0;x<=1024;x+=128){
    vine(new CubicCurve2D.Double(x,43,x+28,89,x+100,89,x+128,43),4);
    rose(x,65,.42);
    for(int j=0;j<8;j++){int dx=x+j*16;g.setColor(edge);g.fillOval(dx-6,(int)scallop(dx)-8,12,12);}
   }
   g.translate(0,512);g.scale(1,-1);
  }
  g.dispose();ImageIO.write(a,"png",new File("out/assets/rudbeckia/textures/aubergine.png"));
 }
}

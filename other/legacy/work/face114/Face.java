import java.io.*;
import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import static java.lang.Math.*;
class Face {
 static double g(double x,double m,double w){return exp(-pow((x-m)/w,2));}
 static int blend(int a,int b,double t){
  int v=0;t=max(0,min(1,t));
  for(int i=0;i<=16;i+=8)v|=(int)round((a>>i&255)*(1-t)+(b>>i&255)*t)<<i;
  return v;
 }
 static int tone(double dx,double y){
  double x=abs(dx);
  int c=blend(0xfff6ef,0xe1acc2,.19*pow(x/4,2)+.14*g(y,7.96,.44)+.26*g(y,1+.64*x,.63));
  // Soft porcelain, with a tapered cheek shadow and cooler recessed temples.
  c=blend(c,0x97829a,.145*g(x,3.52,.76)*g(y,5.92,2.31)+.24*g(x,1.99,.94)*g(y,3.84,.48));
  c=blend(c,0xfffcf6,.34*g(x,.05,1.58)*g(y,4.29,1.37));
  c=blend(c,0xc07877,.138*g(x,2.42,.93)*g(y,5.53-.18*(x-2.4),.39));
  double lid=5.035-.178*pow(x-1.59,2);
  c=blend(c,0x9d6775,.27*g(x,1.85,1.05)*g(y,lid-.16,.29));
  c=blend(c,0x764f61,.43*g(x,1.73,.88)*g(y,lid-.29-.054*g(x,1.5,.54),.039));
  c=blend(c,0xfffcf1,.55*g(x,1.67,.64)*g(y,lid-.112,.089));
  c=blend(c,0x583b52,.44*g(x,2.04,.91)*g(y,lid+.024,.073));
  c=blend(c,0xc98c75,.13*g(x,1.91,.96)*g(y,lid+.18,.09));
  c=blend(c,0xb68182,.26*g(x,1.84,.8)*g(y,3.87-.18*(x-1.5),.096));
  // Restrained bridge, nose tip and lower lip highlights.
  c=blend(c,0xb78077,.13*g(dx,.2,.138)*g(y,5.4,.54)+.26*g(dx,.035,.195)*g(y,5.99,.07));
  c=blend(c,0xffffff,.87*g(dx,-.048,.10)*g(y,5.81,.125));
  double lip=6.78+.014*g(x,0,.135)-.012*g(x,.21,.12);
  c=blend(c,0xc77878,.31*g(x,0,.535)*g(y,lip,.115));
  c=blend(c,0x623a46,.85*g(x,0,.55)*g(y,lip,.039));
  c=blend(c,0xa9696a,.19*g(x,.02,.38)*g(y,7.023,.06));
  c=blend(c,0xfffdf6,.78*g(dx,-.05,.25)*g(y,6.91,.048));
  return c;
 }
 public static void main(String[]args)throws Exception{
  BufferedImage base=ImageIO.read(new File("base.png"));
  BufferedImage out=new BufferedImage(1024,1024,BufferedImage.TYPE_INT_ARGB);
  int count=0;
  for(int j=0;j<1024;j++)for(int i=0;i<1024;i++){
   int v=base.getRGB(i,j);
   double x=(i+.5)/16-12,y=(j+.5)/16-8;
   if(abs(x)<3.89&&y<8&&y>1.14+.64*abs(x)){
    int r=0,b=0,h=0;
    for(int sy=0;sy<4;sy++)for(int sx=0;sx<4;sx++){
     int c=tone(x+(sx-1.5)/64,y+(sy-1.5)/64);
     r+=c>>16&255;h+=c>>8&255;b+=c&255;
    }
    v=(v&0xff000000)|((r+8)/16<<16)|((h+8)/16<<8)|(b+8)/16;
    count++;
   }
   out.setRGB(i,j,v);
  }
  ImageIO.write(out,"png",new File("celestial.png"));
  BufferedImage check=ImageIO.read(new File("celestial.png"));
  for(int j=0;j<1024;j++)for(int i=0;i<1024;i++){
   double x=(i+.5)/16-12,y=(j+.5)/16-8;
   if(check.getRGB(i,j)!=base.getRGB(i,j)&&!(abs(x)<3.89&&y<8&&y>1.14+.64*abs(x)))throw new AssertionError();
  }
  System.out.println("Face UV only verified. "+count+" texels in mask.");
 }
}

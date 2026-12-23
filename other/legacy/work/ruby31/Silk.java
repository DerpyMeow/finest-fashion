import java.awt.*;
import java.awt.image.*;
import java.awt.geom.*;
import java.io.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;
class Silk{
 static Graphics2D g;static BufferedImage a=new BufferedImage(2048,2048,1);
 static Color c(int h){return new Color(h);}
 static Color c(int h,int alpha){return new Color(h|alpha<<24,true);}
 static void start(int i){g=a.createGraphics();g.translate(i%4*512,i/4*512);g.clipRect(0,0,512,512);g.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);}
 static void grad(boolean hor,int...colors){Color[] v=new Color[colors.length];float[] f=new float[v.length];for(int j=0;j<v.length;j++){f[j]=j/(float)(v.length-1);v[j]=c(colors[j]);}g.setPaint(new LinearGradientPaint(0,0,hor?512:0,hor?0:512,f,v));}
 static void wash(int x,int y,int w,int h,int color,int alpha){var t=g.getTransform();g.translate(x,y);g.scale(w,h);g.setPaint(new RadialGradientPaint(0,0,1,new float[]{0,.54f,1},new Color[]{c(color,alpha),c(color,alpha/2),c(color,0)}));g.fillRect(-1,-1,2,2);g.setTransform(t);}
 static void dot(double x,double y,double r,int col){g.setColor(c(col));g.fill(new Ellipse2D.Double(x-r,y-r,2*r,2*r));}
 static void line(float w,Color col,double...p){g.setColor(col);g.setStroke(new BasicStroke(w,1,1));Path2D b=new Path2D.Double();b.moveTo(p[0],p[1]);for(int i=2;i+5<p.length;i+=6)b.curveTo(p[i],p[i+1],p[i+2],p[i+3],p[i+4],p[i+5]);g.draw(b);}
 static void face(boolean blink){
 grad(false,0xe2b8a1,0xeed1be,0xffebdf,0xffeee4,0xffe7dc,0xf5d5c8);g.fillRect(0,0,512,512);
 for(int s=0;s<2;s++){
  if(s==1){g.translate(512,0);g.scale(-1,1);}
  wash(104,346,96,39,0xf37e85,85);wash(135,273,99,56,0x974147,73);
  line(6,c(0xb5896c),76,235,110,213,161,226,205,236);
  line(2,c(0x8d664f),61,241,100,211,164,222,197,232);
  line(2,c(0xac6259,154),70,270,103,247,150,247,190,270);
  if(!blink){
   Path2D e=new Path2D.Double();e.moveTo(69,278);e.curveTo(107,250,171,266,201,297);e.curveTo(153,331,88,330,69,278);e.closePath();
   g.setPaint(new GradientPaint(0,265,c(0xb799a7),0,313,c(0xfffdf9)));g.fill(e);
   Shape old=g.getClip();g.clip(e);
   dot(137,284,40,0x38293e);g.setPaint(new GradientPaint(0,267,c(0x272641),0,321,c(0x9bbbe7)));g.fillOval(101,249,72,71);
   dot(138,283,19,0x231d36);wash(141,309,27,11,0x96dffe,192);
   line(3,c(0xe8dafa),113,301,120,314,144,317,157,307);
   dot(117,280,8,0xfffbf3);dot(130,288,2.8,0xf8ffff);dot(157,300,3.4,0xffe9e9);g.setClip(old);
   line(2.7f,c(0x814e50),80,299,85,309,99,317,119,321);
   line(2,c(0xa86c64),150,320,165,319,176,313,184,309);
   line(4,c(0x311f2c),56,274,104,250,170,262,201,297);
   line(10,c(0x291c2d),65,276,100,259,128,261,158,273);
   line(6,c(0x291c2d),55,270,75,280,66,286,83,298);
   line(2,c(0x291c2d),45,260,68,288,78,248,133,266);
   for(int j=0;j<4;j++)line(2.6f,c(0x38202b),72+j*10,276-j*3,67+j*10,272-j*3,58+j*10,266-j*3,56+j*10,255-j*3);
  }else{line(7,c(0x322036),61,284,95,310,153,309,197,297);line(3,c(0x342433),49,277,79,310,123,307,134,306);}
  line(1.8f,c(0xb16862),85,327,87,326,90,324,92,318);
 }
 g.scale(-1,1);g.translate(-512,0);
 wash(254,360,22,16,0xe48c79,110);wash(249,349,7,15,0xffffff,235);
 line(1.6f,c(0xba7b72),252,366,254,368,258,368,262,365);
 wash(256,415,52,14,0xde6f79,130);
 line(3,c(0x864548),216,410,236,413,242,409,256,412,267,409,273,412,296,410);
 line(2.2f,c(0xfff1ef),246,418,253,419,255,419,261,418);
 }
 static void rose(int x,int y,double r,Color l,Color h){
  var t=g.getTransform();g.translate(x,y);g.scale(r/32,r/32);
  for(int i=0;i<8;i++){g.rotate(PI/4);line(3,l,0,0,-36,-29,14,-42,2,-8);line(1.6f,h,0,0,-32,-29,16,-40,2,-8);}
  dot(0,0,6,0x89613b);dot(-1,-2,3,0xffebb9);g.setTransform(t);
 }
 static void leaf(int x,int y,int d,Color l,Color h){
  var t=g.getTransform();g.translate(x,y);g.scale(d,1);
  line(3,l,0,0,63,-46,11,-93,6,-58,6,-45,27,-49,18,-62);line(1.5f,h,2,0,65,-46,13,-93,8,-58);
  line(3,h,26,-29,59,-49,33,-68,57,-82,58,-64,58,-45,26,-29);line(2,h,35,-38,37,-45,48,-52,54,-74);
  g.setTransform(t);
 }
 static void tile(int i,int...colors){
  start(i);if(i==0||i==15){face(i==15);return;}
  grad(i==2||i==3||i==8||i==9||i==10,colors);g.fillRect(0,0,512,512);
  var random=new java.util.Random(i);
  if(i==2||i==3){
   for(int j=0;j<185;j++){int x=random.nextInt(550)-20;line(j%4==0?4:1.6f,c(j%3==0?0x9c6336:0xffffee,30),x,0,x+24,122,x-29,345,x,512);}
   wash(250,133,290,57,0xfffee1,109);wash(205,402,202,89,0xfff2c1,61);
  }
  if(i==4||i==5||i==6||i==7||i>=11){
   int al=i==4||i==5?40:i==7||i==6?24:i==11?68:i==12?94:105;
   Color l=c(0x32162b,al),h=c(i==13?0xfff5f1:0xffdf9b,al);
   for(int y=0;y<660;y+=128)for(int x=y%256==0?0:-64;x<553;x+=128){
    for(int s:new int[]{-1,1})leaf(x,y,s,l,h);
    rose(x,y,i==14?29:19,l,h);
   }
   for(int x=0;x<512;x+=2){g.setColor(c(0xfff2db,random.nextInt(14)));g.drawLine(x,0,x,512);}
   if(i==13){
    Color thread=c(0xfff4e3,205),shadow=c(0x795464,114);
    for(int pass=0;pass<2;pass++){
     g.translate(pass==0?3:-3,pass==0?4:-4);
     var ink=pass==0?shadow:thread;
     for(int k=0;k<=512;k+=256){
      for(int y=-128;y<640;y+=256){
       for(int d:new int[]{-1,1}){
        line(10,ink,k,y,k+d*29,y+53,k+d*136,y+47,k+d*128,y+128,k+d*119,y+225,k+d*20,y+197,k,y+256);
        line(6,ink,k,y+89,k+84*d,y+41,k+103*d,y+152,k+d*50,y+129,k+29*d,y+95,k+78*d,y+91,k+62*d,y+112);
        line(5,ink,k,y+203,k+111*d,y+152,k+d*38,y+130,k,y+203);
       }
       for(int j=0;j<6;j++){
        var t=g.getTransform();g.translate(k,y);g.rotate(PI*j/3);line(7,ink,0,0,-51,-79,51,-79,0,0);g.setTransform(t);
       }
      }
      for(int x=k;x<k+256;x+=64){
       line(8,ink,x,440,x+8,519,x+56,519,x+64,440);
       line(6,ink,x,76,x+12,-5,x+56,-5,x+64,76);
      }
     }
    }
    for(int x=0;x<=512;x+=128)for(int y=0;y<=512;y+=256){
     dot(x,y+(x%256==0?0:128),14,0xb7895a);dot(x,y+(x%256==0?0:128),9,0xffefd1);
    }
   }
   if(i==12||i==11||i==14){
    for(int v:new int[]{17,28,476,489}){g.setColor(c(0xe3c085));g.fillRect(0,v,512,4);}
    for(int x=0;x<=512;x+=64){dot(x,54,8,0x997658);dot(x,52,5,0xfff0dc);line(4,h,x,439,x+19,483,x+45,483,x+64,439);}
   }
  }
  if(i==9||i==10||i==8){wash(173,147,122,115,0xffffff,200);wash(332,417,167,60,0xffedbc,110);}
 }
 public static void main(String[]args)throws Exception{
 tile(0);tile(1,0xf8d9c7,0xffeadc,0xf6cfc2);tile(2,0xbe8b57,0xf8dba5,0xffedc6,0xfff8df,0xffedbe,0xecc68b,0xb68251);
 tile(3,0x905838,0xe3b782,0xffe2ac,0xf6d9a9,0xbd8054);
 tile(4,0x43263d,0x55334c,0x4c2941,0x43263d);tile(5,0x674b43,0x775b4d,0x705145,0x674b43);
 tile(6,0xe3c7ad,0xfff4e6,0xffead5,0xe5c2ae);tile(7,0x947087,0xdbc3d3,0xb498b5,0x967289);
 tile(8,0x875c3c,0xc39767,0xffeac2,0xd8ad73,0x9c7152);tile(9,0xbe967f,0xffeed4,0xfffcec,0xe5c2ad,0x906554);tile(10,0x243152,0x436590,0x283d61,0x718999,0x233355);
 tile(11,0x34212d,0x533b39,0x281b27);tile(12,0x452435,0x583446,0x301b29);tile(13,0x91697d,0xc7aec0,0xb497af,0xb49bb6);
 tile(14,0x94542b,0xedc67d,0xd8a65e,0x885531);tile(15);
 ImageIO.write(a,"png",new File("out/assets/rudbeckia/textures/vespers.png"));
 }
}

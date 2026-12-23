import java.awt.image.BufferedImage;
import java.io.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;

class Materials{
  static File dest=new File("assets/ronova/textures/entity");
  static int mix(int c,int d,double t){
    t=max(0,min(1,t));
    int out=0;
    for(int i=0;i<24;i+=8)out|=((int)round((c>>i&255)*(1-t)+(d>>i&255)*t))<<i;
    return out;
  }
  static int grad(double v,int...colors){
    double f=max(0,min(.999999,v))*(colors.length-1);
    return mix(colors[(int)f],colors[(int)f+1],f-floor(f));
  }
  static double sheen(double x,double at,double width){
    return exp(-pow((x-at)/width,2));
  }
  static double edgeWeight(double u){return min(u,1-u);}
  static int metal(int m,double u,double v){
    int[] stops=switch(m){
      case 0 -> new int[]{0x98602e,0xf2ba58,0xffec9f,0xfff9dc,0xe4a946,0xffcc5e,0x9d5829};
      case 1 -> new int[]{0x72513e,0xd0a976,0xffecb3,0xfffcdf,0xba925b,0xe6ca8d,0x885a3b};
      case 2 -> new int[]{0x927354,0xe5d2b3,0xfffae6,0xfffef8,0xbcb9b4,0xf4e7cd,0x9a734e};
      case 10 -> new int[]{0x534342,0x8e7965,0xcbb495,0xffefcf,0x816b50,0xc5aa87,0x675348};
      default -> new int[]{0xae7c46,0xf0c982,0xffe9ae,0xfffbe2,0xfad886,0xffeec0,0xb67946};
    };
    double cut=u<.11?u:(u<.608?.31+.23*u:(u<.898?.71+.11*u:.87+.11*u));
    if(u>.56&&u<.61)cut=.49;
    if(m==2&&u<.53)cut=.44;
    if(m==0&&u<.55)cut=.39;
    if(edgeWeight(u)<.055)cut=u;
    int c=grad(u*.15+cut*.85,stops);
    double d=.1*cos(v*11+u*1.4)+.04*cos(v*27);
    if(u<.03||u>.975)c=mix(c,0x6e553e,.65);
    if(u>.81&&u<.83)c=mix(c,0xffe79e,.65);
    if((m==1||m==2)&&abs(u-.55)<.035*sheen(v,.41,.18))c=0xfffdf3;
    if(d<0)c=mix(c,0x724b3f,-d);
    return mix(c,0xfffef4,max(d,0)+.51*sheen(v,.37-u*.061,.04)+.39*sheen(v,.78+u*.088,.045));
  }
  static int shader(int m,double u,double v){
    double edge=abs(2*u-1);
    if(m<=2||m==10||m==11)return metal(m,u,v);
    if(m==6)return hairTone(u,v,false);
    if(m==15)return (u>.986&&v>.986)?0xc78b85:hairTone(u,v,true);
    if(m==7||m==12){
      int c=grad(v,0xffeb9e,0xffc570,0xffae4b,0xff9942);
      int color=mix(c,0xfff2b2,min(1,.96*pow(edge,5)+.22*sheen(u,.28,.15)+(m==12?.08:.01)));
      double x=min(1,max(0,(v-.008)/.266));
      return mix(hairTone(u,v,false),color,x*x*(3-2*x));
    }
    if(m==3||m==9){
      int c=grad(v,0x375287,0x5a9ddd,0xb8e6ff,0x93b6e7);
      if(edge>(m==9?.5:.68))return metal(0,u,v);
      return mix(c,0xe8faff,.42*sheen(u,.4,.13));
    }
    if(m==4){
      int c=grad(v,0x1d2f53,0x425b99,0x8db5ec,0xc6e6ff,0xb7dbff);
      c=mix(c,0x263e7c,.28*pow(edge,6));
      double inlay=abs(.89-.81*pow(1-v,2)-edge);
      if(v>.47&&inlay<.014)c=mix(c,0xffefbe,.68);
      if((edge*.58+abs(v-.8)*3)<.115)c=mix(c,0xe9f4ff,.9);
      if((abs(edge-.21)*.78+abs(v-.7)*4)<.084)c=mix(c,0xd0edff,.8);
      return mix(c,0xe2f6ff,.12*sheen(u,.36,.15)+.32*sheen(u,.96,.018));
    }
    if(m==5){
      if(edge>.79||v>.84+.085*(1-edge))return metal(1,u,v);
      double arch=abs(v*3.9-.35*pow(edge,1.5)-rint(v*3.9-.35*pow(edge,1.5)));
      int c=grad(u,0xaaaec7,0xecf3ff,0xfffdf7,0xdde2ef,0xb4b9d4);
      c=mix(c,0x967c68,.63*sheen(arch,0,.026)+.53*sheen(u,.5,.009));
      return c;
    }
    if(m==8)return grad(u,0x111232,0x293062,0x5862a2,0x29275e,0x111636);
    if(m==13)return mix(0xffbf34,0xfffee2,1.34-hypot(u-.42,v-.34)*2.1);
    if(m==14)return grad(u,0xe78b2b,0xffda64,0xfff9c2,0xffdd79,0xe89438);
    return u<.1&&v<.2?0xfff2e8:0xce9390;
  }
  static void atlas()throws Exception{
    int w=256,h=256;
    var img=new BufferedImage(w*4,h*4,BufferedImage.TYPE_INT_RGB);
    for(int i=0;i<w*4;i++)for(int j=0;j<h*4;j++){
      double u=((i%w+.5)/w-.025)/.95,v=((j%h+.5)/h-.025)/.95;
      img.setRGB(i,j,shader(i/w+4*(j/h),max(0,min(1,u)),max(0,min(1,v))));
    }
    for(String name:new String[]{"wing","wing_eye","wing_glow","veil","veil_clip","dress","clasp"})
      ImageIO.write(img,"png",new File(dest,"custom_"+name+".png"));
  }
  static BufferedImage skin=new BufferedImage(64,64,BufferedImage.TYPE_INT_ARGB);
  static String keys="abcdefghiJKLmnoprstuvwxyz";
  static int[] palette={0xffecb0,0xffdb85,0xfff2ca,0xe9b66a,0xc89153,0xfff2e8,0xf5e3d9,0xffc6b5,0x715047,
    0xfdfbf4,0xe4ebfc,0xb8c7e0,0x7497c7,0x284883,0x172349,0x68c7ea,0xadedef,0xd6a656,0xffd67a,0x946139,0x99cafa,0x493956,0xc98880,0x6071a2,0xb08572};
  static void grid(int x,int y,boolean flip,String... rows){
    for(int j=0;j<rows.length;j++)for(int i=0;i<rows[j].length();i++){
      char k=rows[j].charAt(i);
      if(k=='.')continue;
      int c=palette[keys.indexOf(k)];
      skin.setRGB(x+(flip?rows[j].length()-1-i:i),y+j,0xff000000|c);
    }
  }
  static void base(int x,int y,int w,int h,int d,String colors){
    for(int j=0;j<d+h;j++)for(int i=0;i<2*(w+d);i++){
      if(j<d&&(i<d||i>=d+2*w))continue;
      char k=colors.charAt(max(0,j-d));
      skin.setRGB(x+i,y+j,0xff000000|palette[keys.indexOf(k)]);
    }
  }
  static void character()throws Exception{
    base(0,0,8,8,8,"aaabcabd");
    grid(8,8,false,"abbccbba","cabccbac","bdaggadb","bagffgab","affffffa","giiffiig","ghffffhg","agffffga");
    grid(24,8,false,"accbbcca","abcaacba","babccbab","daaabaab","bdaccadb","abdccdba","abaddaba","bbabbabb");
    for(int i:new int[]{0,16})grid(i,8,i==16,"baacccab","caabacba","aabbcaaa","bbacaabd","babbccab","adabcada","adbababb","bbdabdbd");
    base(16,16,8,12,4,"KJKnmnmnvmno");
    grid(20,20,false,"KJtootJK","JLoppoLJ","KnorronK","KnoooonK","JLonnoLJ","KsmnnmsK","JLsppsLJ","KLmrrmLK","LmnvvnmL","nKmppmKn","oLmssmLo","nLnrrnLn");
    grid(32,20,false,"JKLttLKJ","KJsnnsJK","LKmnnmKL","LmnoonmL","KnopponK","KmnrrnmK","LmnvvnmL","snmppmns","onmrrmno","nomvvmon","KnnssnnK","LnottonL");
    for(int a=0;a<2;a++){
      boolean left=a==1;
      int u=left?32:40,v=left?48:16;
      base(u,v,3,12,4,"JKLsJKKstKJJ");
      grid(u+4,v+4,left,"JKL","KJL","Lts","snm","JKn","KJm","LJK","sLt","tus","nKL","LJK","KJL");
      grid(u+(left?7:0),v+4,false,"KJJK","JLKK","LtsK","snns","KmLK","JKJK","LKJL","sKLs","stts","nonn","KJKK","JJJK");
      u=left?16:0;v=left?48:16;
      base(u,v,4,12,4,"nnLKKJKLJJKL");
      grid(u+4,v+4,left,"nKno","sLmn","JKLp","KJJv","KJKm","sJKL","LtKL","KJsL","KJKL","LsJL","tJKm","LKLm");
      grid(u+12,v+4,left,"noKn","nmLs","pLKJ","LJJK","JJJK","LJKK","KJLs","KJJK","KJJK","KJKs","KJtL","LLKL");
      grid(u+(left?8:0),v+4,false,"onnn","nKms","KJtK","LJJL","KJJK","KJJK","KtJK","LsLL","KJJK","KJJs","LtsL","LLKL");
    }
    wardrobe();
  }
  static final int scale=16;
  static final BufferedImage hd=new BufferedImage(64*scale,64*scale,BufferedImage.TYPE_INT_ARGB);
  static final int[] steel={0x647496,0xd4e5f5,0xfffef9,0xf4f7fd,0x94aac7};
  static final int[] gilt={0x654030,0xb99159,0xffefba,0xf6d797,0x92734f,0xedd49c};
  static final int[] marine={0x101933,0x243961,0x3177ad,0x6dc7ef,0x357eb0,0x173766};
  static final int[] lightGold={0x91623c,0xe0bb7b,0xffffdc,0xf8cb76,0xb98748};
  static final int[] gem={0x16326d,0x258abb,0xd2ffff,0x64e5fa,0x3d75bb};
  static java.awt.Color color(int c){return new java.awt.Color(c);}
  static java.awt.Paint wash(double ax,double ay,double bx,double by,int... colors){
    float[] steps=new float[colors.length];
    java.awt.Color[] inks=new java.awt.Color[colors.length];
    for(int j=0;j<colors.length;j++){steps[j]=j/(colors.length-1f);inks[j]=color(colors[j]);}
    return new java.awt.LinearGradientPaint((float)ax,(float)ay,(float)bx,(float)by,steps,inks);
  }
  static java.awt.Graphics2D panel(int x,int y,int width,int height,boolean mirror){
    var g=hd.createGraphics();
    g.scale(scale,scale);
    g.translate(x,y);
    g.clipRect(0,0,width,height);
    if(mirror){g.translate(width,0);g.scale(-1,1);}
    g.setRenderingHint(java.awt.RenderingHints.KEY_ANTIALIASING,java.awt.RenderingHints.VALUE_ANTIALIAS_ON);
    return g;
  }
  static java.awt.geom.Path2D.Double curve(double... p){
    var path=new java.awt.geom.Path2D.Double();
    path.moveTo(p[0],p[1]);
    for(int i=2;i<p.length;i+=6)path.curveTo(p[i],p[i+1],p[i+2],p[i+3],p[i+4],p[i+5]);
    return path;
  }
  static void fill(java.awt.Graphics2D g,java.awt.Paint paint,double... p){
    g.setPaint(paint);g.fill(curve(p));
  }
  static void line(java.awt.Graphics2D g,java.awt.Paint paint,double width,double... p){
    g.setPaint(paint);
    g.setStroke(new java.awt.BasicStroke((float)width,java.awt.BasicStroke.CAP_ROUND,java.awt.BasicStroke.JOIN_ROUND));
    g.draw(curve(p));
  }
  static void inlay(java.awt.Graphics2D g,double width,double... p){
    var body=curve(p);
    java.awt.geom.Rectangle2D r=body.getBounds2D();
    line(g,color(0x735740),width+.046,p);
    line(g,wash(r.getMinX(),r.getMinY(),r.getMaxX(),r.getMaxY(),gilt),width,p);
    if(width>.1)line(g,new java.awt.Color(0xfff6d0aa,true),.028,p);
  }
  static void jewel(java.awt.Graphics2D g,double x,double y,double a,double b){
    var diamond=new java.awt.geom.Path2D.Double();
    diamond.moveTo(x,y-b);diamond.lineTo(x+a,y);diamond.lineTo(x,y+b);diamond.lineTo(x-a,y);diamond.closePath();
    g.setPaint(wash(x-a,y-b,x+a,y+b,gem));g.fill(diamond);
    g.setStroke(new java.awt.BasicStroke(.115f));g.setPaint(color(0x654937));g.draw(diamond);
    g.setStroke(new java.awt.BasicStroke(.075f));g.setPaint(wash(x,y-b,x,y+b,lightGold));g.draw(diamond);
    line(g,color(0xdbffff),.044,x-a*.46,y-.07,x-.02,y-.08,x,y-b*.59,x,y-b*.62);
  }
  static void gauntlet(int x,int y,int w,boolean mirror,boolean front,boolean raised){
    var g=panel(x,y,w,12,mirror);
    g.scale(w/3.,1);
    g.setPaint(wash(0,0,3,0,steel));g.fillRect(0,0,3,12);
    var steelEdge=wash(0,0,3,0,0x8c909a,0xe2e4ea,0xfffcf1,0xa5b3c9);
    var fade=wash(0,0,0,12,0x596e89,0xa4bfdf,0xe5effd,0x9bb0cf,0x87899c);
    var navy=wash(0,0,3,.2,0x152546,0x346498,0x172547,0x3d6094,0x1c2f58);
    fill(g,navy,-.1,1.4,1,1.65,1.98,1.61,3.1,.84,3.2,1.9,2.9,3.94,3.14,4.7,1.99,3.22,.67,3.62,-.1,2.82);
    fill(g,raised?wash(.2,.1,2.8,2,gilt):steelEdge,-.3,-.2,1,-.06,2,-.1,3.2,-.2,3,1.38,1.9,1.16,1.24,2.87,.99,2.28,0,2.04,-.3,1.75);
    inlay(g,.16,-.2,1.73,.39,2.05,1.07,2.19,1.24,2.87,1.72,1.38,2.79,1.44,3.18,.84);
    inlay(g,.065,.14,1.49,.66,1.5,1.22,2,1.32,2.27,1.83,1.3,2.32,1.1,3,.62);
    fill(g,steelEdge,-.18,2.44,.93,3.98,1.72,2.73,2.55,2.46,1.85,3.58,2.1,4.31,3.01,5.25,1.99,4.39,.86,4.7,-.18,4.11);
    inlay(g,.106,.01,2.72,.96,3.89,1.85,3.12,2.55,2.48,2,3.4,2.06,4.47,3.02,5.21);
    line(g,fade,.084,.29,4.1,.66,5.02,1.02,6.39,1.42,7.47,1.68,6.16,2.67,5,2.6,4.31);
    line(g,color(0xfffff8),.09,.84,4.33,1.23,5.31,1.4,5.52,1.47,6.21);
    if(front)jewel(g,1.27,1.69,.25,.55);
    fill(g,navy,-.1,7.26,.76,8.92,1.16,7.9,1.5,6.34,1.97,7.54,2.32,8.11,3.08,6.87,3.07,8.08,3.08,9.43,3.12,10.18,1.87,10.1,1.74,10.64,1.49,11.23,1.18,10.53,.83,10.01,-.15,10.37);
    fill(g,wash(0,7.11,3,10.4,gilt),-.1,7.15,.72,8.46,1.06,8.49,1.51,7.21,1.8,8.65,2.55,7.94,3.1,6.66,2.94,8.96,2.41,9.57,1.48,9.95,.62,9.68,.31,9.01,-.1,7.15);
    inlay(g,.114,-.1,9.08,.26,9.54,.76,9.74,1.49,10.66,1.91,9.9,2.31,9.67,3.16,8.88);
    inlay(g,.07,.23,7.84,.79,8.04,1.11,7.44,1.49,6.22,1.99,7.39,2.32,7.6,2.9,7.13);
    if(front)jewel(g,1.48,8.68,.45,1.03);
    else jewel(g,1.48,8.68,.29,.65);
    for(int i=0;i<4;i++)line(g,fade,.055,.39+i*.56,10.93,.51+i*.52,11.38,.51+i*.53,11.75,.56+i*.54,12);
    g.dispose();
  }
  static void boot(int x,int y,boolean mirror,boolean front){
    var g=panel(x,y,4,12,mirror);
    g.setPaint(wash(0,0,4,.11,0x556989,0xc7d7ed,0xfcfbfc,0xf7fafc,0xc0cfe2,0x8292b0));g.fillRect(0,0,4,12);
    var edging=wash(0,0,4,0,0x59617b,0x9db5ce,0xf9feff,0x9dafc6,0x7c8999);
    var shadow=wash(0,0,0,10,0x253358,0x6484ae,0xcbdded,0x9caac6,0x7388a0);
    var white=wash(0,0,4,0,0x7d94b5,0xd7e7fc,0xffffff,0xf5f6fb,0x7789a8);
    fill(g,wash(0,0,0,6.6,marine),-.15,-.26,1.91,-.13,2.85,-.11,4.3,-.12,3.33,.76,2.66,.93,2.13,1.73,1.38,2.76,.52,4.25,.02,6.85);
    inlay(g,.128,.04,6.29,.56,3.84,1.62,1.41,3.72,.13);
    inlay(g,.064,.06,4.13,.71,2.04,1.13,1.38,2.5,-.15);
    fill(g,edging,4.1,.47,3.65,2.38,2.05,2.19,1.31,4.51,1.19,3,2.26,2.09,2.76,1.7,3.21,1.4,3.41,.79,4.1,.47);
    inlay(g,.086,4.15,.46,3.49,2.33,2.05,2.32,1.31,4.51);
    line(g,shadow,.125,3.96,1.71,3.58,3.99,2.08,4.11,2.11,6.13,2.19,7.36,2.72,7.56,2.94,8.78);
    line(g,color(0xffffff),.095,3.69,2.71,3.28,4.33,1.32,4.76,1.99,7.23);
    fill(g,white,.09,4.84,1.25,6.04,2.94,5.86,3.99,3.56,3.79,5.4,2.4,6.08,1.9,7.8,1.65,6.66,.47,6.72,.09,4.84);
    line(g,shadow,.092,0,5.25,.37,6.61,1.17,6.55,1.86,7.99,2.52,6.1,3.7,5.77,4.23,3.91);
    inlay(g,.079,4.14,6.28,3.28,7.66,2.43,8.06,2.09,10.04,1.53,8.71,1.14,8.06,.62,7.86);
    fill(g,edging,4.2,7.45,2.93,8.93,2.2,9.92,2.51,11.69,3.34,10.82,3.39,10.08,4.05,9.74);
    inlay(g,.13,4.12,7.69,3.11,8.62,2.45,10.03,2.52,11.56,2.88,10.57,3.55,9.99,4.21,9.72);
    inlay(g,.061,3.91,7.12,3.42,8.66,2.95,8.8,2.72,9.92);
    line(g,shadow,.08,.22,8.03,1.08,9.09,.86,10.08,1.36,11.61);
    if(front){
      jewel(g,.29,5.93,.38,1.23);
      jewel(g,2.08,9.44,.22,.64);
      line(g,color(0x9fb7d7),.055,1.09,8.94,1.35,10.37,1.98,10.52,2.08,11.7);
    }
    fill(g,wash(0,11,4,11.45,gilt),-.13,11.95,.89,11.38,2.99,12,4.2,11.48,4.1,11.8,4.2,12.2,4.2,12.36,-.2,12.26,-.2,12.2,-.13,11.95);
    g.dispose();
  }
  static void cuirass(int x,int y,boolean rear){
    var g=panel(x,y,8,12,false);
    g.setPaint(wash(0,0,0,12,0x112133,0x192c4a,0x24395e,0x5088b8,0x70c6ee,0x5193c9,0x3373b4));g.fillRect(0,0,8,12);
    for(int i=0;i<2;i++){
      if(i==1){g.translate(8,0);g.scale(-1,1);}
      fill(g,wash(.12,0,3.23,.2,steel),-.1,-.1,.7,.33,1.82,2.94,2.46,5.21,3.42,7.94,1.1,8.7,2.09,12.11,-.14,12.2,-.2,12.29,-.31,12.08);
      inlay(g,.14,.26,.21,1.86,2.59,2.89,5.75,2.56,7.37,2.28,8.81,1.5,10.42,2.35,12.08);
      line(g,color(0x7ddcec),.073,3.98,7.7,2.88,6.4,2.52,5.41,2.23,3.56);
      line(g,color(0x204777),.07,3.28,4.48,3.22,7.37,3.02,7.77,2.41,10.01);
      inlay(g,.056,3.99,7.36,3.71,8.27,3.43,9.61,3.99,11.74);
      fill(g,wash(2.62,.19,3.84,2.96,gem),3.97,-.37,3.63,1.12,3.27,1.62,2.32,2.88,3.01,2.47,3.67,2.01,3.97,1.32);
      inlay(g,.092,.28,.16,1.7,.46,3.44,1.93,3.99,3.92);
      line(g,color(0x89c5da),.085,3.17,3.61,3.23,4.94,3.81,5.46,3.99,6.95);
    }
    if(!rear){
        var neckline=wash(4,0,4,4.32,0x9fafc6,0xe4ecf9,0xc6d5e7,0x243659,0x14264b);
        fill(g,neckline,.26,-.04,2.07,1.17,2.03,1.59,4,3.32,5.97,1.59,5.93,1.17,7.74,-.04);
        fill(g,wash(4,0,4,3.54,marine),2.63,.05,3.23,.52,3.57,1.01,4,2.93,4.43,1.01,4.77,.52,5.37,.05);
    }
    jewel(g,4,7.86,.19,.55);
    if(rear)jewel(g,4,3.23,.7,1.08);
    g.dispose();
  }
  static int hairTone(double u,double v,boolean root){
    double fiber= u + .027*sin(4.7*v+2*u) + .009*sin(5.1*v-5*u);
    if(root)fiber=u+.024*sin(v*7+.74)*sin((u-.5)*7);
    double wave=.5+.5*cos(2*PI*(root?7:1)*fiber);
    double ridge=.5+.5*sin((root?158:33)*fiber+.69*sin((root?53:9)*fiber));
    double gloss=pow(max(0,cos((root?320:76)*fiber)),9);
    int c=root?grad(v,0xffe7a6,0xffebaf,0xf9d592,0xffe5a6,0xf6cd87,0xffe5aa):
          grad(v,0xe9b877,0xffe3a2,0xffebae,0xffd782,0xffab55);
    c=mix(c,0xae652e,.136*pow(1-wave,4)+.088*pow(ridge,6)+.039*(1-wave));
    c=mix(c,0xfff3ca,.16*wave+.09*gloss+.16*sheen(v,.29+.033*wave,.05));
    if(root){
       c=mix(c,0xffefbf,.25*sheen(v,.57+.038*wave,.047));
       c=mix(c,0xb97849,.21*sheen(v,.714+.017*wave,.048)*sheen(u,.5,.37));
    }else {
        c=mix(c,0xae562e,.27*pow(abs(2*u-1),4)+.09*sheen(u,.79,.17));
        c=mix(c,0xfff8cc,.31*sheen(u,.35,.14)*sheen(v,.36,.28)+.19*sheen(u,.62,.09));
        c=mix(c,0xffd176,.2*sheen(v,.69,.13));
    }
    return c;
  }
  static void wardrobe()throws Exception{
    for(int i=0;i<hd.getWidth();i++)for(int j=0;j<hd.getHeight();j++){
      int c=skin.getRGB(i/scale,j/scale);
      if((c>>>24)==0)continue;
      double u=(i+.5)/scale,v=(j+.5)/scale;
      if(v<16){
        double height=v<8?.09+v*.015:.3+(v-8)*.059;
        c=hairTone(u/8%1,height,true);
        if(u>=8&&u<16&&v>=8){
          double x=abs(u-12),y=v-8;
          if(y>1.14+.64*x&&x<3.89){
            c=mix(0xfff6ef,0xe1acc2,.19*pow(x/4,2)+.14*sheen(y,7.96,.44)+.26*sheen(y,1+.64*x,.63));
            c=mix(c,0xff9488,.36*sheen(x,2.58,.71)*sheen(y,6.04,.36));
            if(x>.9&&x<3.04&&abs(y-5.61+.22*pow(x-1.93,2))<.088)c=0x574458;
            if(y>6.98&&y<7.09&&x<.36)c=0xc78b85;
          }
        }
      }else c=grad((u%4)/4,steel);
      hd.setRGB(i,j,0xff000000|c);
    }
    cuirass(20,20,false);cuirass(32,20,true);
    for(int a=0;a<2;a++){
      int x=a==0?40:32,y=a==0?20:52,leg=a==0?0:16;
      gauntlet(x,y,4,a==1,false,a==1);
      gauntlet(x+4,y,3,a==0,true,a==1);
      gauntlet(x+7,y,4,a==0,false,a==1);
      gauntlet(x+11,y,3,a==1,false,a==1);
      for(int j=0;j<4;j++)boot(leg+4*j,y,(a==0)^(j>=2),j==1);
    }
    ImageIO.write(hd,"png",new File(dest,"ronova_skin.png"));
  }
  public static void main(String[]args)throws Exception{atlas();character();}
}

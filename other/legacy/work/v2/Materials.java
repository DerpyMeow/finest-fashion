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
      case 0 -> new int[]{0x98602e,0xfbb449,0xffeb95,0xfffbdf,0xe6a643,0xffce5d,0x9d5829};
      case 1 -> new int[]{0x72513e,0xd0a976,0xffecb3,0xfffcdf,0xba925b,0xe6ca8d,0x885a3b};
      case 2 -> new int[]{0x927354,0xe5d2b3,0xfffae6,0xfffef8,0xbcb9b4,0xf4e7cd,0x9a734e};
      case 10 -> new int[]{0x503b3a,0x997453,0xd3b684,0xffedc7,0x84614c,0xbe9368,0x5c4236};
      default -> new int[]{0xa7753d,0xffc875,0xffe5a3,0xfffbe2,0xfad886,0xffeec0,0xb67946};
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
    if(m==6){
      int c=grad(v,0xe9bf76,0xffefb4,0xffe9ac,0xffc973,0xffa342);
      double fine=sin(103*u+v*3)+.4*cos(u*78-v*6);
      c=mix(c,0xa05534,.19*pow(edge,3)+.18*pow(max(fine/1.4,0),8)+.24*sheen(u,.915,.01));
      c=mix(c,0xfffae1,.18*(1-edge)+.18*sheen(u,.24,.04)+.29*sheen(v,.27+.045*cos(6*u),.032));
      return c;
    }
    if(m==7||m==12){
      int c=grad(v,0xffeb9e,0xffc570,0xffae4b,0xff9942);
      return mix(c,0xfff2b2,min(1,.96*pow(edge,5)+.22*sheen(u,.28,.15)+(m==12?.08:.01)));
    }
    if(m==3||m==9){
      int c=grad(v,0x375287,0x5a9ddd,0xb8e6ff,0x93b6e7);
      if(edge>(m==9?.5:.68))return metal(0,u,v);
      return mix(c,0xe8faff,.42*sheen(u,.4,.13));
    }
    if(m==4){
      int c=grad(v,0x162340,0x3c5699,0x6b9de4,0xb6e0ff,0xe3f3ff);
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
  static int bodyColor(double x,double y){
    double u=abs(x-4);
    double edge=abs(u-(1.33+pow(abs(y-6)*.245,1.6)));
    int c=grad(y/12,0x0d1733,0x233a60,0x508fc2,0x72ccf0,0x4789be);
    if(u>1.42+abs(y-6)*.32)c=grad(u/4,0x859bbb,0xc0d5ed,0xfffdf4);
    if(edge<.17)c=metal(1,edge/.17,y*.1);
    if(y<3.15&&abs(u-y*.36)<.24)c=0x81e1f1;
    if(y>5&&u<.14+.29*sheen(y,8.4,1.15))c=0x326493;
    if(y>8&&u>.29+(y-7)*.49)c=0x23427a;
    return c;
  }
  static int boots(double u,double v){
    int c=grad(u/4,0x7686a8,0xd8e5fa,0xfffdf6,0xe0ecff,0x94a5c1);
    double border=2.87-.79*v+.21*sin(v*1.5);
    if(u<border)c=grad(v/4,0x253963,0x506bad,0x88bfee,0xd8ffff);
    if(abs(u-border)<.22)c=metal(1,.5+(u-border)*2,v/4);
    double gold=abs(u-3.5+.14*v-.49*cos(.85*v));
    if(gold<.28&&v<6)c=metal(1,gold*2,v/6);
    if(v>2.4&&abs(u-(.5+1.25*sheen(v,6.4,1.96)))<.12)c=0x9caec6;
    if(v<7&&u<.26+.22*sheen(v,4.8,1.21))c=0x5794c3;
    if(v>6&&abs(u-(4.25-.33*(v-6)))<.17)c=metal(1,u%1,v/12);
    if(abs(u-1.31)+.45*abs(v-8.48)<.67)c=metal(1,u/2,v/10);
    if(abs(u-1.31)+.45*abs(v-8.48)<.32)c=0x639cd9;
    if(abs(u-2.8)+.48*abs(v-10.23)<.46)c=metal(0,(u-2.3),v/11);
    if(v>11.43)c=grad(u/4,0x5b5264,0xbaa688,0xc4b18e,0x675b5c);
    if(u<.16)c=0x556489;
    return c;
  }
  static int glove(double x,double y){
    int c=grad(x/3,0x758aae,0xdceaff,0xfffdf1,0xe1e6ee,0xa8b8d0);
    double a=y-.32*abs(x-1.5);
    if(a<3.2&&a>1.48)c=grad(a-1.67,0x22274b,0x506bb1,0x183961);
    if(abs(a-1.6)<.23||abs(a-3.1)<.21)c=metal(1,abs(sin(a*6)),x/3);
    if(abs(x-1.51)+abs(y-2.36)*.49<.58)c=0xffdd8b;
    if(y>6.3&&y<8.4&&abs(x-1.5)>.34+.5*(y-6.3))c=0x405187;
    if(a>7.51&&a<9.67)c=metal(1,x/3,(a-7.5)/2.2);
    if(abs(x-1.5)+abs(y-8.69)*.38<.74)c=0x2b355b;
    if(abs(x-1.5)+abs(y-8.69)*.38<.46)c=0x8dd9fe;
    if(a>9.28&&a<9.6)c=0x39497a;
    if(y>11&&x>.46&&x<2.67&&x%.65<.125)c=0xb9c7de;
    return c;
  }
  static void wardrobe()throws Exception{
    var hd=new BufferedImage(256,256,BufferedImage.TYPE_INT_ARGB);
    for(int i=0;i<256;i++)for(int j=0;j<256;j++){
      int c=skin.getRGB(i/4,j/4);
      double u=(i+.5)*.25,v=(j+.5)*.25;
      if(u>=20&&u<28&&v>=20&&v<32)c=0xff000000|bodyColor(u-20,v-20);
      for(int a=0;a<2;a++){
        int arm=a==0?40:32,leg=a==0?0:16;
        double y=v-(a==0?20:52);
        if(y<0||y>=12)continue;
        if(u>=leg&&u<leg+16){
          double x=(u-leg)%4;
          if((a==0)^(u-leg>=8))x=4-x;
          c=0xff000000|boots(x,y);
        }
        if(u>=arm&&u<arm+14){
          double x=u-arm;
          if(x<4)x*=.75;else if(x<7)x-=4;else if(x<11)x=(x-7)*.75;else x-=11;
          c=0xff000000|glove(x,y);
        }
      }
      if(u>=8&&u<16&&v>=8&&v<16){
        double x=abs(u-12),y=v-8;
        if(y>=4&&y<8&&x<3.1){
          c=mix(0xfff2e8,0xff9c89,.42*sheen(x,2.56,.72)*sheen(y,6.14,.41));
          if(x>.96&&x<3&&abs(y-5.58+.25*pow(x-1.93,2))<.17)c=0x574458;
          c|=0xff000000;
        }
      }
      hd.setRGB(i,j,c);
    }
    ImageIO.write(hd,"png",new File(dest,"ronova_skin.png"));
  }
  public static void main(String[]args)throws Exception{atlas();character();}
}

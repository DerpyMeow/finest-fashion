import java.io.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;
public class Nap{
 static int tone(double n){return (int)min(255,max(0,round(n)));}
 public static void main(String[] args)throws Exception{
 String f="out/assets/rudbeckia/textures/crimson.png";
 var atlas=ImageIO.read(new File("../vv13/"+f));
 var rng=new java.util.Random(241);
 double[] phase=rng.doubles(80,0,2*PI).toArray();
 for(int j=0;j<512;j++)for(int i=0;i<512;i++){
 double x=(i-2.56)/506.88*PI*2, y=abs(j-255.5)/253.44;
 double a=x+.082*sin(5*x+9*y)+.115*sin(12*y+2*x)+.044*sin(23*y+3*x);
 double lum=1.015+.117*cos(4*a+7*y)+.115*sin(7*a-6*y)+.060*cos(11*a+9*y)+.09*sin(y*19+sin(x*3));
 for(int k=0;k<40;k++){
  double wave=cos((k*5+12)*a+phase[k]+sin(phase[k+40]+y*(10+k*.65))*1.9);
  lum+=wave*(k<12?.047:.026);
 }
 double sheen=pow(max(0,cos(71*a+7*y+sin(32*y+x*4))),8)*9+4*rng.nextGaussian();
 int c=tone(49*lum+sheen)<<16|tone(35*lum+sheen*.84)<<8|tone(37*lum+sheen*.84);
 atlas.setRGB(i,j,c|0xff000000);
 }
 ImageIO.write(atlas,"png",new File(f));
 }
}

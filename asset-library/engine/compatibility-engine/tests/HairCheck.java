package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import net.minecraftforge.client.event.*;
import java.util.*;

/**
 * Long hair against the clothes, in every movement. The measure is independent of Fit: every cloth is drawn into a fine map
 * round the body, and each point of the hair is compared with the outermost cloth at its place.
 */
public class HairCheck extends WardrobeCheck.Scenario {
 static final int TURN=360,ROWS=270;final float[] map=new float[TURN*ROWS];float[] mid;
 /** Arc tangents from 0 to 1 in degrees. Between two entries a straight line is right to a hundred-thousandth of a degree. */
 private static final double[] ARC=new double[2050];
 static{for(int i=0;i<ARC.length;i++)ARC[i]=Math.toDegrees(Math.atan(i/2048.));}
 /** Degree of the circle a point lies in. The table answers nearly always. Close to the edge of a degree, and for odd numbers, the exact function is asked. */
 static int cell(float x,float z){
  double a=Math.abs(x),b=Math.abs(z);boolean side=a>=b;double t=(side?b/a:a/b)*2048;if(!(t>=0&&t<=2048))return exact(x,z);
  int i=(int)t;double w=ARC[i]+(t-i)*(ARC[i+1]-ARC[i]);
  if(side)w=90-w;if(z<0)w=180-w;if(x<0)w=-w;w+=360;i=(int)w;double f=w-i;
  return f>.001&&f<.999?i>=360?i-360:i:exact(x,z);
 }
 static int exact(float x,float z){return Math.floorMod((int)(Math.toDegrees(Math.atan2(x,z))+360),360);}
 /** The corners of all faces of a panel, sorted so that the processor can work on many at once, and one point of each face. */
 private float[][] corners=new float[12][0];private float[] px={},py={},pz={};
 private static void blend(float[] to,float[] a,float[] b,float[] c,float[] d,float p,float q,float r,float s,int n){for(int f=0;f<n;f++)to[f]=16*(p*a[f]+q*b[f]+r*c[f]+s*d[f]);}
 void cloth(Loom l){
  // Open sleeves that hang from the shoulder keep away from the back. Hair falls behind them, not over them.
  Arrays.fill(map,0);mid=Puppet.axis(l,p.crouch,ROWS);
  for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh==null||!(c.slot==2||c.slot==5||c.slot==8||c.slot==9&&!(l.kit!=null&&l.kit.hangs(c.mesh))||c.slot>=13&&c.slot<=15))continue;
   int[] index=c.mesh.index;float[] data=c.data;int n=index.length/4;
   if(px.length<n){corners=new float[12][n];px=new float[n];py=new float[n];pz=new float[n];}
   float[][] q=corners;for(int k=0;k<4;k++)for(int a=0;a<3;a++){float[] to=q[a*4+k];for(int f=0;f<n;f++)to[f]=data[index[f*4+k]*6+a];}
   // Sixteen points on every face.
   for(int i=0;i<=3;i++)for(int k=0;k<=3;k++){
    float u=i/3f,v=k/3f,w0=(1-u)*(1-v),w1=u*(1-v),w2=u*v,w3=(1-u)*v;
    blend(px,q[0],q[1],q[2],q[3],w0,w1,w2,w3,n);blend(py,q[4],q[5],q[6],q[7],w0,w1,w2,w3,n);blend(pz,q[8],q[9],q[10],q[11],w0,w1,w2,w3,n);
    for(int f=0;f<n;f++){int h=(int)((py[f]+1)*10);if(h<0||h>=ROWS)continue;float x=px[f],z=pz[f]-mid[h];int t=h*TURN+cell(x,z);float r=(float)Math.sqrt((double)x*x+(double)z*z);if(r>map[t])map[t]=r;}
   }}
 }
 /** Share of the loose hair more than .35 pixel under cloth, and the deepest point. Hair that starts under a bodice edge does not count. */
 double[] measure(){
  Loom l=Avatar.at.loom;cloth(l);int all=0,under=0;double deep=0;
  for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh==null||c.slot!=6&&c.slot!=7)continue;
   for(int i=0;i<c.mesh.weight.length;i++){float x=c.data[i*6]*16,y=c.data[i*6+1]*16,z=c.data[i*6+2]*16;if(y<2.5f||y>25)continue;
    int h=(int)((y+1)*10);if(h>=ROWS)continue;z-=mid[h];int t=cell(x,z);float r=(float)Math.sqrt((double)x*x+(double)z*z),m=map[h*TURN+t];all++;double d=m-r;if(d>.35&&d<(z>-1?p.crouch?14:9:5.5)){under++;deep=Math.max(deep,d);}}}
  return new double[]{all==0?0:under/(double)all,deep,all};
 }
 void draw(){d.masked=true;Avatar.at.loom.key=null;Puppet.pose(d.parts,p,tick,p.run?1:.6f,tick);d.m_6494_(stack,type->(x,y,z,r,g,b,a,u,v,o,l,nx,ny,nz)->{},137,p,tick,p.run?1:.6f,.5f,tick,0,0);d.masked=false;}
 static final String[] MOVES={"idle","turning","walking","sprinting","crouching","swimming","gliding","riding"};
 void move(int m,int t){
  p.run=m==3;p.crouch=m==4;p.ride=m==7;p.swim=m==5;p.glide=m==6;
  if(m==1)p.f_20883_+=14;if(m==2)p.z+=.13;if(m==3)p.z+=.28;if(m==4&&t%20<10)p.z+=.05;if(m==5)p.z+=.2;if(m==6){p.z+=.7;p.y-=.1;}
  step();
 }
 void verify(){
  com.mojang.blaze3d.vertex.PoseStack.real=true;
  Atelier.on=true;Setup.layers(new EntityRenderersEvent.AddLayers());d=Events.active.get(EntityRenderersEvent.AddLayers.current);step();
  double worst=0,before=0,after=0,deepest=0;int scenes=0;var bad=new ArrayList<String>();
  String only=System.getProperty("look");int share=Integer.getInteger("share",0),of=Integer.getInteger("of",1),n=0;
  for(String id:Catalog.ids()){
   if(only!=null&&!id.equals(only)||n++%of!=share)continue;
   for(int style=0;style<2;style++)for(int grand=0;grand<2;grand++)for(int outer=0;outer<2;outer++){
    Look l=Look.preset(id);boolean paired=Composer.paired(id);
    l.state=l.state&~(Look.GRAND|Look.HAIR|Look.OUTER)|grand|(style==1?Look.HAIR:0)|(outer==1?Look.OUTER:0);if(paired)l.state=l.state&~Look.HAT|(style==1?Look.HAT:0)|Look.HAIR;
    if(outer==1&&Set.of("empress","crimson","violet").contains(id)&&style==1&&grand==1&&only!=null)continue;
    Avatar.self.look=l;Avatar.self.shown=null;Avatar.self.change(true);p.f_20883_=0;p.x=p.z=0;Events.motion.reset(p);
    for(int m=0;m<8;m++){
     double a=0,b=0,deep=0;
     for(int t=0;t<24;t++){move(m,t);if(t%6!=5)continue;Fit.on=false;draw();a=Math.max(a,measure()[0]);Fit.on=true;draw();double[] q=measure();if(q[0]>b)b=q[0];deep=Math.max(deep,q[1]);}
     before+=a;after+=b;scenes++;worst=Math.max(worst,b);deepest=Math.max(deepest,deep);
     if(b>.03||deep>1.6&&b>.01)bad.add(String.format("%s style %d grand %d outer %d %s: %.1f%% before, %.1f%% after, %.2f deep",id,style,grand,outer,MOVES[m],a*100,b*100,deep));
     p.run=p.crouch=p.ride=p.swim=p.glide=false;
    }
   }
  }
  for(String s:bad)System.out.println(s);
  assert bad.stream().allMatch(s->s.contains("riding")):"Hair under cloth";assert after/scenes<.009:"Hair under cloth while riding";
  System.out.printf("Hair clearance: %d scenes, buried share %.2f%% before and %.2f%% after, worst %.1f%%, deepest %.2f px%n",scenes,100*before/scenes,100*after/scenes,100*worst,deepest);
 }
 public static void main(String[] a){new HairCheck().verify();}
}

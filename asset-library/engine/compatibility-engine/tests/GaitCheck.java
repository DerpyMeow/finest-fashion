package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import net.minecraftforge.client.event.*;
import java.util.*;

/**
 * Plays one long scene with every way of moving, for every outfit. Between two frames nothing may jump, in every state on the ground a foot
 * carries the figure, hands stay out of the face and outside the clothes, and the classic choice leaves the pose alone.
 */
public class GaitCheck extends HairCheck {
 static final String[] SCENE={"idle","walk","stately","runway","turning","leap","landing","stop","curtsy","gathered","fight","crouch","climb","ride","saddle","stairs","swim","glide","idle","act0","act1","act2","act3","act4"};
 static final int LONG=22;
 /** Narrow gowns down to the floor. Their hems go with the feet and a little further, and their trains hang behind whatever is worn on the legs. */
 static final Set<String> LONG_GOWNS=Set.of("ermine","peony","glacier","gobelin","chapel","swan","organza");
 float[][] before={};int[] sizes={};String spot="";
 double jump(){
  Loom l=Avatar.at.loom;double worst=0;boolean same=sizes.length==l.used;
  for(int b=0;b<l.used&&same;b++)same=sizes[b]==(l.bolts.get(b).mesh==null?0:l.bolts.get(b).mesh.weight.length);
  if(same)for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh==null||c.slot==0||c.slot==11)continue;
   for(int i=0;i<sizes[b];i+=3){double s=0;for(int k=0;k<3;k++){double q=c.data[i*6+k]-before[b][i*3+k];s+=q*q;}if(s>worst){worst=s;spot=String.format("slot %d at %.1f %.1f %.1f",c.slot,c.mesh.v[i*8]*16,c.mesh.v[i*8+1]*16,c.mesh.v[i*8+2]*16);}}}
  sizes=new int[l.used];before=new float[l.used][];
  for(int b=0;b<l.used;b++){var c=l.bolts.get(b);sizes[b]=c.mesh==null?0:c.mesh.weight.length;before[b]=new float[sizes[b]*3];for(int i=0;i<sizes[b];i++)for(int k=0;k<3;k++)before[b][i*3+k]=c.data[i*6+k];}
  return Math.sqrt(worst)*16;
 }
 /** Under a cape that reaches below the elbows both hands gather the skirt. */
 static boolean draped(Look l){var s=l.asset("stole");return (l.state&Look.OUTER)!=0&&s!=null&&Ruff.FLOWING.contains(s.id());}
 double feet(){double y=-99;Loom l=Avatar.at.loom;for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh!=null&&c.slot==12)for(int i=0;i<c.mesh.weight.length;i++)y=Math.max(y,c.data[i*6+1]*16);}return y;}
 private static final int SPAN=120;private final float[] roof=new float[SPAN*SPAN];
 private static int spot(float a){return Math.round(a*3)+SPAN/2;}
 /** The highest cloth over every third of a pixel. On a lap the knees can be higher than the hand behind them, so cloth farther out says nothing there. Only cloth above a hand hides it. */
 void roof(Loom l){
  Arrays.fill(roof,99);
  for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh==null||c.slot!=5&&c.slot!=8)continue;float[] q=c.data;int[] f=c.mesh.index;
   for(int i=0;i<f.length;i+=4)for(int u=0;u<=6;u++)for(int w=0;w<=6;w++){float s=u/6f,t=w/6f,x=0,y=0,z=0;for(int k=0;k<4;k++){float g=(k==0||k==3?1-s:s)*(k<2?1-t:t)*16;x+=g*q[f[i+k]*6];y+=g*q[f[i+k]*6+1];z+=g*q[f[i+k]*6+2];}
    int X=spot(x),Z=spot(z);if(X>=0&&Z>=0&&X<SPAN&&Z<SPAN)roof[X*SPAN+Z]=Math.min(roof[X*SPAN+Z],y);}}
 }
 /** Share of the hands more than a pixel under cloth, and whether one is in the face. */
 double[] hands(){
  Loom l=Avatar.at.loom;cloth(l);if(p.ride)roof(l);int all=0,under=0;double face=0;float hy=(float)(Avatar.at.gait.py);
  for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh==null||c.slot!=3&&c.slot!=4)continue;
   for(int i=0;i<c.mesh.weight.length;i++){if(c.mesh.v[i*8+1]*16<10.2f)continue;float x=c.data[i*6]*16,y=c.data[i*6+1]*16,z=c.data[i*6+2]*16;
    if(y<hy-.6f&&y>hy-7.5f&&Math.abs(x)<3.7f&&z>-6&&z<3)face++;
    int h=(int)((y+1)*10);if(h<0||h>=ROWS)continue;all++;if(p.ride){int X=spot(x),Z=spot(z);if(X<0||Z<0||X>=SPAN||Z>=SPAN||roof[X*SPAN+Z]>y-1)continue;}z-=mid[h];double d=map[h*TURN+cell(x,z)]-Math.hypot(x,z);if(d>1)under++;}}
  return new double[]{all==0?0:under/(double)all,face};
 }
 double stride;
 /** With -Dbits=true: a fingerprint of every point that was drawn, to compare two versions of the code to the last bit. */
 private final boolean exact=Boolean.getBoolean("bits");private long bits;
 private void mark(float a){bits=bits*1000003+Float.floatToRawIntBits(a);}
 void show(float partial,float speed){d.masked=true;Avatar.at.loom.key=null;Puppet.pose(d.parts,p,(float)stride,speed,tick+partial);d.m_6494_(stack,type->(x,y,z,r,g,b,a,u,v,o,l,nx,ny,nz)->{assert Float.isFinite(x+y+z+nx+ny+nz):odd();if(exact){mark(x);mark(y);mark(z);mark(nx);mark(ny);mark(nz);}},137,p,(float)stride,speed,partial,tick+partial,0,0);d.masked=false;}
 /** Names the panel with a point that is no number. */
 static String odd(){Loom l=Avatar.at.loom;for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh!=null)for(int i=0;i<c.mesh.weight.length*6;i++)if(!Float.isFinite(c.data[i]))return Avatar.at.look.base+" slot "+c.slot+" point "+i/6+" value "+i%6+" at rest "+c.mesh.v[i/6*8]*16+" "+c.mesh.v[i/6*8+1]*16+" "+c.mesh.v[i/6*8+2]*16+" normal "+c.mesh.v[i/6*8+5]+" "+c.mesh.v[i/6*8+6]+" "+c.mesh.v[i/6*8+7];}return "";}
 void act(String m,int t){
  p.run=Set.of("runway","turning","leap","landing","gathered").contains(m);p.crouch=m.equals("crouch");p.climb=m.equals("climb");p.ride=m.equals("ride")||m.equals("saddle");p.seat=m.equals("saddle")?new net.minecraft.world.entity.LivingEntity():null;p.swim=m.equals("swim");p.glide=m.equals("glide");
  p.ground=!Set.of("leap","climb","glide").contains(m);p.f_20916_=m.equals("fight")&&t<8?9-t:0;
  double v=switch(m){case "walk","stately","stairs"->.215;case "runway","turning","leap","landing","gathered"->.281;case "crouch"->.065;case "swim"->.2;case "glide"->.9;default->0;};
  if(m.equals("turning"))p.f_20883_+=9;double a=Math.toRadians(p.f_20883_);p.x-=v*Math.sin(a);p.z+=v*Math.cos(a);stride+=Math.min(1,v*4);
  if(m.equals("leap"))p.y+=t<11?.42-.08*t:0;if(m.equals("climb"))p.y+=.11;if(m.equals("stairs")&&t%3==0)p.y+=.5;if(m.equals("glide"))p.y-=.2;
  if(m.equals("curtsy")&&t==0)Avatar.self.gait.play(Gait.SALUTE);
  step();
 }
 /** Both faces of thin cloth are bent along the same diagonal, or the inner one comes through where it is twisted. */
 static void folded(){
  int w=5;for(int turn=0;turn<4;turn++)for(int back=0;back<2;back++){
   int[] q={7,7+w,8+w,8},r=new int[4];for(int k=0;k<4;k++)r[k]=back==0?q[(k+turn)%4]:q[(turn-k+7)%4];int[] was=r.clone();FinestFashion.Mesh.fold(r);
   assert r[0]==7&&r[2]==8+w:"the faces of thin cloth are bent along different diagonals";for(int k=0;k<4;k++){int a=0;while(was[a]!=r[k])a++;assert was[(a+1)%4]==r[(k+1)%4]:"a face was turned over";}}
 }
 void verify(){
  folded();
  com.mojang.blaze3d.vertex.PoseStack.real=true;
  Atelier.on=true;Setup.layers(new EntityRenderersEvent.AddLayers());d=Events.active.get(EntityRenderersEvent.AddLayers.current);step();
  int share=Integer.getInteger("share",0),of=Integer.getInteger("of",1),n=0;String only=System.getProperty("look");var scenes=List.of(System.getProperty("scene","").isEmpty()?new String[0]:System.getProperty("scene").split(","));
  double fastest=0,inside=0;int frames=0;var bad=new ArrayList<String>();
  for(String id:Catalog.ids()){
   if(only!=null&&!id.equals(only)||n++%of!=share)continue;
   for(int fan=0;fan<2;fan++){
    Look l=Look.preset(id);l.shape=System.getProperty("figure");l.state=l.state&~Look.FAN|(fan==1?Look.FAN:0);Avatar.self.look=l;Avatar.self.shown=null;Avatar.self.change(true);p.f_20883_=0;p.x=p.y=p.z=0;Events.motion.reset(p);Avatar.self.gait.reset();sizes=new int[0];if(exact)Avatar.self.gait.salt=1000;
    for(int i=0;i<30;i++)step();
    for(String m:SCENE){
     if(!scenes.isEmpty()&&!scenes.contains(m))continue;
     l.sprint=m.equals("gathered")?1:0;l.walk=m.equals("stately")?2:0;double fast=0,low=99,high=-99,in=0;int face=0;String where="";
     int time=m.equals("curtsy")?Gait.LENGTH+4:m.startsWith("act")?76:LONG;if(m.startsWith("act"))Avatar.self.gait.salt=3100+310*(m.charAt(3)-48)-(int)Avatar.self.gait.time;
     for(int t=0;t<time;t++){
      act(m,t);float speed=p.run?1:m.equals("walk")||m.equals("stately")||m.equals("stairs")?.8f:0;
      for(int h=0;h<2;h++){show(h*.5f,speed);frames++;double j=jump();if((t>0||h>0)&&j>fast){fast=j;where=spot;}
       if(t>8){double y=feet();low=Math.min(low,y);high=Math.max(high,y);}
       if(h==0&&t%3==0){double[] q=hands();if(t>8)in=Math.max(in,q[0]);face=Math.max(face,(int)q[1]);}}
     }
     boolean stands=!Set.of("leap","ride","saddle","stairs","swim","glide","climb","crouch").contains(m),free=!Set.of("swim","glide").contains(m);
     fastest=Math.max(fastest,fast);if(free)inside=Math.max(inside,in);
     if(exact)System.out.printf("BITS %s %s fan %d %s %016x%n",id,l.shape,fan,m,bits);
    // There is no floor under somebody who swims or glides, and the pointed toe of a flat shoe reaches 25.31 there.
    String s=String.format("%-10s fan %d %-8s fastest %.2f px  feet %.2f to %.2f  hands under cloth %.0f%%  in face %d  (%s)",id,fan,m,fast,low,high,in*100,face,where);
     if(only!=null)System.out.println(s);
     if(fast>(LONG_GOWNS.contains(id)?7.5:6.5)&&!p.glide&&!p.swim||stands&&low<22.6||high>(free?25.3:25.4)||free&&face>0||free&&in>(m.equals("curtsy")?LONG_GOWNS.contains(id)?.99:.95:m.equals("gathered")?draped(l)?.99:.85:p.ride?.08:.45))bad.add(s);
    }
   }
   // The classic choice: nothing of this may touch the pose.
   Look l=Look.preset(id);l.idle=l.walk=1;l.sprint=1;Avatar.self.look=l;Avatar.self.shown=null;Avatar.self.change(true);Avatar.self.gait.reset();
   for(String m:new String[]{"idle","walk","crouch"})for(int t=0;t<6;t++){act(m,t);show(.5f,.5f);assert !Avatar.self.gait.live:id+" "+m;}
   p.run=p.crouch=p.climb=p.ride=p.swim=p.glide=false;p.ground=true;
  }
  for(String s:bad)System.out.println(s);assert bad.isEmpty():bad.size()+" movements out of bounds";
  System.out.printf("Movements: %d frames of %d outfits, fastest point %.2f px in half a tick, hands at most %.0f%% under cloth%n",frames,(n+of-1)/of,fastest,inside*100);
 }
 public static void main(String[] a){new GaitCheck().verify();}
}

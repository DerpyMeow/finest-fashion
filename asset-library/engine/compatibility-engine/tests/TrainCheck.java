package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import net.minecraftforge.client.event.*;
import java.util.*;

/**
 * The long train of every outfit that has one, through standing, walking, turning on the spot, running, backing up, floating, sitting and sitting on a throne with a high back. The cloth
 * keeps its length and width, stays on the ground, never enters the skirt, comes to rest, and no drawn point jumps between two frames.
 * Every length starts anew, so shares of them (share, of) can run side by side.
 */
public class TrainCheck extends GaitCheck {
 static final String[] WAYS={"rest","regal","walk","turn","about","run","back","rise","sit","throne","rest"};
 double[] net(){try{var f=Train.class.getDeclaredField("now");f.setAccessible(true);return (double[])f.get(Avatar.self.train);}catch(ReflectiveOperationException e){throw new AssertionError(e);}}
 @Override void verify(){
  com.mojang.blaze3d.vertex.PoseStack.real=true;Atelier.on=true;Setup.layers(new EntityRenderersEvent.AddLayers());d=Events.active.get(EntityRenderersEvent.AddLayers.current);step();
  int outfits=0,turn=0;var bad=new ArrayList<String>();
  for(String id:Catalog.ids()){
   Look l=Look.preset(id);Avatar.self.look=l;Avatar.self.shown=null;Avatar.self.change(true);var cut=Train.worn(Wardrobe.current);if(cut==null)continue;outfits++;
   for(float size:Boolean.getBoolean("tell")?new float[]{1}:new float[]{1,Train.LEAST,Train.MOST}){
    if(turn++%Integer.getInteger("of",1)!=Integer.getInteger("share",0))continue;
    l.train=size;p.f_20883_=0;p.x=p.y=p.z=0;p.ground=true;p.ride=p.run=false;Avatar.self.court=0;Events.motion.reset(p);Avatar.self.gait.reset();Avatar.self.train.reset();sizes=new int[0];
    double u=.9375/16*Wardrobe.current.build.tall,step=cut.step*size*u;
    for(String m:WAYS){
     double fast=0,longest=0,middle=0,widest=0,deep=0,near=99,calm=0;String where="";int time=m.equals("rest")?Boolean.getBoolean("tell")?140:100:m.equals("about")?40:m.equals("throne")?120:50;Avatar.self.court=m.equals("regal")?.68f:0;
     for(int t=0;t<time;t++){
      p.run=m.equals("run");p.ride=m.equals("sit")||m.equals("throne");Avatar.self.train.walled=m.equals("throne");double v=switch(m){case "regal"->.034;case "walk"->.215;case "run"->.281;case "back"->-.12;default->0;};
      if(m.equals("turn"))p.f_20883_+=4;if(m.equals("about"))p.f_20883_+=t<10?18:0;double a=Math.toRadians(p.f_20883_);p.x-=v*Math.sin(a);p.z+=v*Math.cos(a);stride+=Math.min(1,Math.abs(v)*4);
      if(m.equals("rise"))p.y=t<25?t*.08:(50-t)*.08;p.ground=p.y<=0;if(m.equals("rest")&&t==0)p.y=0;
      double[] was=net().clone();step();double[] q=net();
      if(t>=time-5)for(int i=0;i<q.length;i++)calm=Math.max(calm,Math.abs(q[i]-was[i]));
      if(Boolean.getBoolean("tell")&&m.equals("rest")&&t%8==7){int w=0;double most=0;for(int i=0;i<q.length;i++)if(Math.abs(q[i]-was[i])>most){most=Math.abs(q[i]-was[i]);w=i;}System.out.printf("  %s %d: row %d column %d axis %d moves %.4f, is at %.2f %.2f %.2f%n",m,t,w/3/Train.COLS,w/3%Train.COLS,w%3,most,(q[w/3*3]-p.x)/u,(q[w/3*3+1]-p.y)/u,(q[w/3*3+2]-p.z)/u);}
      for(int r=0;r<Train.ROWS;r++)for(int c=0;c<Train.COLS;c++){int i=(r*Train.COLS+c)*3;for(int k=0;k<3;k++)assert Double.isFinite(q[i+k]):m;
       // Before a throne the first rows turn sharply under her seat. In a curve the outer edge of a wide train is longer than its middle.
       if(r>(m.equals("throne")?6:0)){double e=far(q,i,i-Train.COLS*3)/step;longest=Math.max(longest,e);if(c==Train.COLS/2)middle=Math.max(middle,e);}if(c>0&&r>1)widest=Math.max(widest,far(q,i,i-3)/(cut.half[r]*2/(Train.COLS-1)*u));
       if(r>0)deep=Math.max(deep,-q[i+1]);if(r>1&&t>20&&!p.ride&&q[i+1]<p.y+.3&&q[i+1]>p.y-.02)near=Math.min(near,Math.hypot(q[i]-p.x,q[i+2]-p.z)/u);}
      for(int h=0;h<2;h++){show(h*.5f,(float)Math.min(1,Math.abs(v)*4));double j=jump();if((t>2||h>0)&&j>fast){fast=j;where=spot;}}
     }
     String s=String.format("%s x%.2f %-6s longest %.2f in the middle %.2f widest %.2f below ground %.3f nearest %.1f px at rest %.4f fastest %.2f px (%s)",id,size,m,longest,middle,widest,deep,near,calm,fast,where);System.out.println(s);
     if(longest>1.5||middle>1.15||widest>1.25||deep>.01||near<4||m.equals("rest")&&calm>.01||fast>(m.equals("about")?17:m.equals("sit")||m.equals("throne")?12:10))bad.add(s);
    }
   }
  }
  for(String s:bad)System.out.println("BAD "+s);assert bad.isEmpty():bad.size()+" ways out of bounds";
  System.out.println("Trains: "+outfits+" outfits");
 }
 static double far(double[] q,int a,int b){double x=q[a]-q[b],y=q[a+1]-q[b+1],z=q[a+2]-q[b+2];return Math.sqrt(x*x+y*y+z*z);}
 public static void main(String[] a){new TrainCheck().verify();}
}

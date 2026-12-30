package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.Level;
import net.minecraftforge.client.event.*;
import java.util.*;

/**
 * The long train in a small world: up and down steps, round the corner of a wall and before a throne. It is not turned over, not torn, does not stay
 * inside a block, and nothing jumps between two frames.
 */
public class StepCheck extends TrainCheck {
 static final String[] PLACES={"up","up fast","down","down fast","corner","throne","float"};
 static Level.Ground land(String m){return switch(m.split(" ")[0]){
  case "float"->(x,z)->0;
  case "up"->(x,z)->z<5?0:Math.min(3,Math.floor((z-5)*2)/2+.5);
  case "down"->(x,z)->z<1?3:Math.max(0,3-Math.floor((z-1)*2)/2-.5);
  case "corner"->(x,z)->x<-1&&x>-9&&z<4&&z>-12?3:0;
  default->(x,z)->Math.abs(x)<1.5&&z<-.55&&z>-1.55?6:Math.abs(x)<3.5&&z<2.45&&z>-2.55?2:Math.abs(x)<4.5&&z<4.45&&z>-2.55?1:0;};}
 @Override void verify(){
  com.mojang.blaze3d.vertex.PoseStack.real=true;Atelier.on=true;Setup.layers(new EntityRenderersEvent.AddLayers());d=Events.active.get(EntityRenderersEvent.AddLayers.current);step();
  int outfits=0,turn=0;var bad=new ArrayList<String>();
  for(String id:Catalog.ids()){
   Look l=Look.preset(id);Avatar.self.look=l;Avatar.self.shown=null;Avatar.self.change(true);var cut=Train.worn(Wardrobe.current);if(cut==null)continue;outfits++;
   for(String m:PLACES){
    if(turn++%Integer.getInteger("of",1)!=Integer.getInteger("share",0))continue;
    var g=land(m);Entity.world=new Level(g);boolean sits=m.equals("throne"),quick=m.endsWith("fast");double v=sits?0:quick?.215:.05;boolean floats=m.equals("float");if(floats)v=0;int time=sits||floats?160:quick?70:m.equals("corner")?260:300;
    p.f_20883_=0;p.x=p.z=0;p.y=g.top(0,0);p.ground=!floats;p.run=false;p.ride=sits;Avatar.self.court=v==.05?1:0;Events.motion.reset(p);Avatar.self.gait.reset();Avatar.self.train.reset();sizes=new int[0];stride=0;
    double u=.9375/16*Wardrobe.current.build.tall,step=cut.step*u,longest=0,fast=0,calm=0;int over=0,overEnd=0,in=0,inEnd=0;String where="",trace="";
    for(int t=0;t<time+140;t++){
     double go=t<time?v:0;if(m.equals("corner")&&t>=110&&t<146)p.f_20883_+=2.5f;
     double a=Math.toRadians(p.f_20883_),nx=p.x-go*Math.sin(a),nz=p.z+go*Math.cos(a);p.x=nx;p.z=nz;if(!sits&&!floats)p.y=Math.max(g.top(nx,nz),g.top(nx-.3*Math.sin(a),nz+.3*Math.cos(a)));stride+=Math.min(1,go*4);
     if(floats)p.y=Math.min(4,t*.08);
     double[] was=net().clone();step();double[] q=net();calm=0;for(int i=0;i<q.length;i++)calm=Math.max(calm,Math.abs(q[i]-was[i]));
     int o=0,n=0;
     for(int r=1;r<Train.ROWS;r++)for(int k=0;k<Train.COLS;k++){
      int i=(r*Train.COLS+k)*3,b=i-Train.COLS*3;if(t>10&&r>(sits?6:1))longest=Math.max(longest,far(q,i,b)/step);
      if(r>2&&k<Train.COLS-1){double rx=q[i]-q[b],ry=q[i+1]-q[b+1],rz=q[i+2]-q[b+2],cx=q[i+3]-q[i],cy=q[i+4]-q[i+1],cz=q[i+5]-q[i+2],x=ry*cz-rz*cy,y=rz*cx-rx*cz,z=rx*cy-ry*cx;if(y>.25*Math.sqrt(x*x+y*y+z*z))o++;}
      if(r>2&&k<Train.COLS-1){double x=(q[i]+q[i+3]+q[b]+q[b+3])/4,y=(q[i+1]+q[i+4]+q[b+1]+q[b+4])/4,z=(q[i+2]+q[i+5]+q[b+2]+q[b+5])/4;if(y<g.top(x,z)-.08)n++;}
      if(r>2)for(double f:new double[]{.33,.67,1}){double x=q[b]+(q[i]-q[b])*f,y=q[b+1]+(q[i+1]-q[b+1])*f,z=q[b+2]+(q[i+2]-q[b+2])*f;if(y<g.top(x,z)-.08)n++;}
     }
     if(floats&&t%50==49&&Boolean.getBoolean("tell")){StringBuilder w=new StringBuilder();for(int r=0;r<Train.ROWS;r+=2)w.append(String.format("%.1f/%.1f/%.1f ",q[r*15+6]-p.x,q[r*15+7]-p.y,q[r*15+8]-p.z));System.out.println("FLOAT "+t+" "+Avatar.self.gait.floating()+": "+w);}
     if(t>10){over=Math.max(over,o);in=Math.max(in,n);}overEnd=o;inEnd=n;if(Boolean.getBoolean("tell")&&m.equals("up")&&o>14&&t%6==0){StringBuilder b=new StringBuilder();for(int r=0;r<Train.ROWS;r++)b.append(String.format("%.2f/%.2f ",q[r*15+8]-p.z,q[r*15+7]));System.out.println("  "+t+" "+o+" at "+p.z+": "+b);}if(t%40==39)trace+=" "+o+"/"+n;
     for(int h=0;h<2;h++){show(h*.5f,(float)Math.min(1,go*4));double j=jump();if(t>2&&j>fast){fast=j;where=spot;}}
    }
    String s=String.format("%s %-9s longest %.2f turned over %d, at last %d of 68, inside blocks %d, at last %d of 323, at rest %.4f fastest %.2f px (%s)",id,m,longest,over,overEnd,in,inEnd,calm,fast,where);System.out.println(s+(Boolean.getBoolean("tell")?" |"+trace:""));
    // Before a throne the first rows lie in the seat itself.
    if(longest>1.6||overEnd>1||!floats&&over>(sits?6:3)||inEnd>(sits?36:3)||in>40||!floats&&calm>.01||fast>9)bad.add(s);
   }
  }
  for(String s:bad)System.out.println("BAD "+s);assert bad.isEmpty():bad.size()+" places out of bounds";
  System.out.println("Trains in a world: "+outfits+" outfits");
 }
 public static void main(String[] a){new StepCheck().verify();}
}

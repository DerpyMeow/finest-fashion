package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import net.minecraftforge.client.event.*;
import net.minecraft.client.*;
import net.minecraftforge.event.TickEvent;
import com.mojang.blaze3d.vertex.PoseStack;
public class WardrobeCheck {
 static final Scenario state=new Scenario();
 static class Scenario {
  final net.minecraft.client.player.LocalPlayer p=Minecraft.m_91087_().f_91074_;
  final PoseStack stack=new PoseStack();
  int sparks;double brilliance;
  int tick,count,alpha,foreign,openFace,closedFace;double sum;
  Dress d;
  void step(){tick++;Events.tick(new TickEvent.ClientTickEvent());}
  void press(Events.Press key){key.clicks++;step();}
  int frame(){
   brilliance=0;sparks=foreign=openFace=closedFace=count=alpha=0;sum=0;
   Events.before(new RenderLivingEvent.Pre<>());assert d.masked;
   d.m_6494_(stack,type->(x,y,z,r,g,b,a,u,v,overlay,light,nx,ny,nz)->{
    assert Float.isFinite(x+y+z+u+v+nx+ny+nz);
    assert Math.abs(nx*nx+ny*ny+nz*nz-1)<.002;
    assert u>=0&&u<=1&&v>=0&&v<=1;
    assert overlay==655360;
    if(light!=137){
     assert Wardrobe.current!=null&&Wardrobe.ids[Wardrobe.index].equals("celestial");
     assert (light&65535)>=137&&(light&65535)<=240&&(light>>>16)<=240&&a==1;
     assert r>=.54f&&r<=1&&b>=r&&b<=1;
     sparks++;brilliance+=r;
    }
    if(Wardrobe.current!=null&&Wardrobe.current.replaces(0)){
     if(type!=Wardrobe.current.transparent&&type!=Wardrobe.current.solid){if(foreign++==0&&Boolean.getBoolean("tell"))System.err.println("FOREIGN silk="+(type==FinestFashion.Dress.silk)+" "+Wardrobe.current.id+" replace "+Integer.toBinaryString(Wardrobe.current.replace)+" tick "+tick);}
     else if(u<.25f&&v<.25f)openFace++;
     else if(u>.75f&&v>.75f)closedFace++;
    }
    count++;sum+=x+y+z;
    if(Wardrobe.current!=null&&type==Wardrobe.current.transparent)alpha++;
   },137,p,tick,p.run?1:0,.5f,tick,0,0);
   assert stack.depth==0&&count>0&&count%4==0;
   Events.after(new RenderLivingEvent.Post<>());assert !d.masked;
   return count;
  }
  void check(){
   Setup.layers(new EntityRenderersEvent.AddLayers());d=Events.active.get(EntityRenderersEvent.AddLayers.current);
   step();press(Events.toggle);frame();press(Events.outfitKey);assert Events.crimson;
   press(Events.stoleKey);press(Events.gloveKey);frame();
   boolean probe=Boolean.getBoolean("probe");
   for(int i=0;i<Wardrobe.ids.length;i++){
    press(Events.outfitKey);assert Wardrobe.index==i;
    int start=frame();
    // Couture has no fan. ObsidianCheck covers its settings and poses.
    if(Couture.active()){System.out.println("Exercised "+Wardrobe.ids[i]+" with "+start/4+" default quads");continue;}
    if(!probe&&i==0){
     assert alpha==0;
     press(Wardrobe.veil);assert frame()>start&&alpha>0;
     int veiled=alpha;press(Events.hairKey);frame();assert alpha==veiled;press(Events.hairKey);
     press(Events.stoleKey);frame();assert alpha==veiled;press(Events.stoleKey);frame();
     int cloth=count;press(Wardrobe.hat);assert frame()>cloth;
     int hats=count;press(Events.stoleKey);assert frame()<hats;
     int noCape=count;press(Events.gloveKey);assert frame()!=noCape;
     double sum0=sum;press(Events.styleKey);frame();assert Math.abs(sum-sum0)>20;
     press(Events.stoleKey);press(Events.hairKey);frame();press(Events.hairKey);
    }
    press(Events.fanKey);
    for(int j=0;j<20;j++){step();frame();}
    assert d.carry==1;
    for(int j=0;j<4;j++){press(Events.poseKey);for(int k=0;k<9;k++)step();frame();}
    p.run=true;
    for(int k=0;k<22;k++){p.z+=.287;p.f_20883_+=1;step();frame();}
    if(!probe&&i==1)assert d.furOn()&&d.furGrip[0]>0;
    p.run=false;p.crouch=true;step();frame();p.crouch=false;
    p.main.empty=false;for(int k=0;k<15;k++)step();frame();assert d.arm==1;
    p.using=true;step();frame();assert d.carry==0;p.using=false;p.main.empty=true;
    System.out.println("Exercised "+Wardrobe.ids[i]+" with "+start/4+" default quads");
   }
   press(Events.outfitKey);assert !Events.crimson&&Wardrobe.current==null;frame();
   press(Events.outfitKey);assert Events.crimson&&Events.crimsonStole&&!Events.gloves;frame();
   if(!probe){press(Events.outfitKey);assert Events.crimsonGrand&&Events.crimsonFan&&(Wardrobe.state()&48)==48;frame();}
  }
 }
 public static void main(String[] args){state.check();}
}

package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import net.minecraftforge.client.event.*;
import net.minecraftforge.event.TickEvent;
import net.minecraft.client.Minecraft;
import com.mojang.blaze3d.vertex.PoseStack;
import java.io.*;
public class VVCheck{
 /** The frozen JAR leaves the shoes out while she crouches. Since 2.1 they are drawn. */
 static final boolean OLD=VVCheck.class.getName().startsWith("dev.ruby");
 static Minecraft mc=Minecraft.m_91087_();
 static net.minecraft.client.player.LocalPlayer p=mc.f_91074_;
 static Dress d;static PoseStack stack=new PoseStack();
 static int tick,emitted;static float[] data=new float[2000000];static int[] material=new int[250000];
 static void step(){tick++;Events.tick(new TickEvent.ClientTickEvent());}
 static int count(int slot){return Dress.outfitMesh(slot).index.length;}
 static void render(String id)throws Exception{
  Events.before(new RenderLivingEvent.Pre<>());assert d.masked;emitted=0;
  d.m_6494_(stack,type->(x,y,z,r,g,b,a,u,v,overlay,light,nx,ny,nz)->{
   assert Float.isFinite(x+y+z+nx+ny+nz);
   assert Math.abs(nx*nx+ny*ny+nz*nz-1)<.001;
   assert u>=0&&u<=1&&v>=0&&v<=1;
   int i=emitted*8;data[i]=x*16;data[i+1]=y*16;data[i+2]=z*16;data[i+3]=u;data[i+4]=v;data[i+5]=nx;data[i+6]=ny;data[i+7]=nz;
   material[emitted++]=type==Dress.crimsonFabric?3:type==Dress.silk?1:type==Dress.veilLayer?0:2;
  },137,p,tick,p.run?1:0,.78f,tick,0,0);
  if(Events.crimson){
   int expected=(Events.wearingCurls()?Dress.crimsonMeshes[15].index.length:0)+count(2)+count(5)+count(8)+count(0)+count(1)+count(6)+count(7)+count(3)+count(4)+(OLD&&p.crouch?0:2*count(12));
   if(Events.wearingStole())expected+=Dress.crimsonMeshes[18].index.length;
   if(d.carry>.02f)expected+=Dress.crimsonMeshes[16].index.length+Dress.crimsonMeshes[17].index.length;
   for(int h=0;h<2;h++){
    if(!Events.wearingStole()||!d.relax[h]||busy(p))assert d.furGrip[h]==0;
    if(d.carry==1&&d.arm==(h==0?1:-1))assert d.furGrip[h]==0;
   }
   for(float hand:d.furGrip)if(hand>.001f)expected+=Dress.curl.length/6;
   assert emitted==expected:"count "+emitted+" expected "+expected;
   assert !Events.wearingGrand();

  }
  assert stack.depth==0;
  Events.after(new RenderLivingEvent.Post<>());assert !d.masked;
  if(id!=null){
   try(var f=new DataOutputStream(new BufferedOutputStream(new FileOutputStream(id+".bin")))){
    int start=0;
    while(start<emitted){
     int end=start+4;while(end<emitted&&material[start]==material[end])end+=4;
     f.writeInt(end-start);f.writeInt((end-start)/4);f.writeInt(material[start]);
     for(int j=8*start;j<8*end;j++)f.writeFloat(data[j]);
     for(int j=0;j<end-start;j++)f.writeInt(j);
     start=end;
    }
   }
  }
 }
 public static void main(String[] args)throws Exception{
  Setup.layers(new EntityRenderersEvent.AddLayers());d=Events.active.get(EntityRenderersEvent.AddLayers.current);
  step();Events.toggle.clicks++;step();
  assert !Events.crimson;Events.fanKey.clicks++;Events.stoleKey.clicks++;Events.styleKey.clicks++;step();
  for(int i=0;i<15;i++){step();render(null);}
  assert Events.wearingGrand()&&Events.wearingFan()&&Events.wearingStole();
  Events.outfitKey.clicks++;step();assert Events.crimson;assert Events.gloves&&Events.wearingCurls()&&!Events.crimsonGrand;
  render("redstill");
  System.out.println("Classic vertices "+emitted);
  var first=Dress.outfitMesh(1);var hand=Dress.outfitMesh(3);
  Events.gloveKey.clicks++;step();assert !Events.gloves&&Dress.outfitMesh(3)!=hand;render("bare");
  Events.hairKey.clicks++;step();assert !Events.wearingCurls()&&Dress.outfitMesh(1)==Dress.meshes[1];render("oldhair");
  Events.hairKey.clicks++;Events.gloveKey.clicks++;step();assert Events.gloves&&Dress.outfitMesh(1)==first;
  assert !Events.wearingStole()&&!Events.wearingFan();
  Events.stoleKey.clicks++;step();render("stoleonly");
  Events.fanKey.clicks++;
  for(int j=0;j<15;j++){step();render(null);}
  assert d.carry==1&&Events.wearingPose()==0;
  for(int i=0;i<4;i++){
   for(int j=0;j<12;j++){step();render(null);}
   assert Events.wearingPose()==i;render("velvet"+i);
   Events.poseKey.clicks++;
  }
  step();Events.poseKey.clicks++;step();
  Events.styleKey.clicks++;
  for(int j=0;j<14;j++){step();render(null);}
  assert d.open==1;
  
  step();render("redgrand");assert Events.crimsonGrand&&Events.grand&&Events.fan&&Events.stole;
  p.run=true;
  for(int j=0;j<30;j++){p.z+=.287;step();render(j==29?"redrun":null);}
  assert d.grips[0]+d.grips[1]==1&&d.carry==1;
  p.off.empty=false;p.main.empty=false;step();render(null);assert d.carry==0;p.off.empty=true;p.main.empty=true;
  p.main.empty=false;step();render("reditem");p.main.empty=true;
  p.run=false;for(int j=0;j<36;j++){step();render(null);}
  for(int j=0;j<5;j++){p.f_20883_+=25;step();render(j==4?"redturn":null);}
  for(int j=0;j<24;j++){step();render(null);}
  p.crouch=true;step();render("redcrouch");p.crouch=false;
  p.ride=true;step();render(null);p.ride=false;
  Events.outfitKey.clicks++;step();
  assert Events.wearingPose()==0;assert !Events.wearingCurls();Events.hairKey.clicks++;step();assert Events.wearingCurls();render("firstcurls");Events.hairKey.clicks++;step();assert !Events.wearingCurls();assert !Events.crimson&&Events.wearingGrand()&&Events.wearingStole()&&Events.wearingFan();
  for(int j=0;j<16;j++){step();render(null);}
  assert d.carry==1;
  Events.outfitKey.clicks++;step();assert Events.crimson&&Events.crimsonGrand&&Events.gloves;render(null);
  assert Events.wearingPose()==1&&Events.wearingFan()&&Events.wearingStole();
  Events.stoleKey.clicks++;step();
  for(int j=0;j<15;j++){step();render(null);}render("fanonly");
  Events.fanKey.clicks++;step();for(int j=0;j<12;j++){step();render(null);}
  assert !Events.wearingFan()&&!Events.wearingStole()&&d.carry==0;
  Events.styleKey.clicks++;step();assert !Events.crimsonGrand;
  p.run=true;for(int j=0;j<30;j++){p.z+=.287;step();render(j==29?"classicrun":null);}
  Events.gloveKey.clicks++;step();render("barerun");
  p.run=false;
  for(int i=0;i<18;i++){step();render(null);}
  Events.hairKey.clicks++;Events.stoleKey.clicks++;Events.fanKey.clicks++;step();
  for(int j=0;j<16;j++){step();render(null);}
  assert d.carry==1&&!Events.gloves&&!Events.wearingCurls()&&Events.wearingStole();
  p.main.empty=false;for(int j=0;j<20;j++){step();render(null);}
  assert d.carry==1&&d.arm==1;
  p.using=true;step();render(null);assert d.carry==0;
  p.using=false;p.main.empty=true;
  Events.fanKey.clicks++;Events.gloveKey.clicks++;Events.hairKey.clicks++;step();
  for(int j=0;j<20;j++){step();render(null);}
  assert Events.wearingStole()&&!Events.wearingFan()&&Events.wearingCurls();
  p.run=true;for(int j=0;j<30;j++){p.z+=.287;step();render(j==29?"bothrun13":null);}
  assert d.grips[0]==1&&d.grips[1]==1;
  p.run=false;for(int j=0;j<30;j++){step();render(null);}
  p.crouch=true;step();render("bothcrouch13");p.crouch=false;
  Events.gloveKey.clicks++;step();render("palm");
  assert d.furGrip[0]==1&&d.furGrip[1]==1;
  p.main.empty=false;step();render(null);assert d.furGrip[0]+d.furGrip[1]==1;
  p.main.empty=true;Events.stoleKey.clicks++;step();render(null);assert d.furGrip[0]+d.furGrip[1]==0;
  Events.toggle.clicks++;step();Events.before(new RenderLivingEvent.Pre<>());assert !d.masked;
  System.out.println("VV1 switching, outfit isolation, sprint, item, turn, crouch, ride and return passed");
 }
}

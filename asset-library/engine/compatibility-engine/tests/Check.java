package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import net.minecraftforge.client.event.*;
import net.minecraftforge.event.TickEvent;
import net.minecraft.client.Minecraft;
import com.mojang.blaze3d.vertex.PoseStack;
import java.io.*;
public class Check{
 /** The frozen JAR leaves the shoes out while she crouches. Since 2.1 they are drawn. */
 static final boolean OLD=Check.class.getName().startsWith("dev.ruby");
 static int tick,emitted,total,base,blink,extra; static boolean grand=Boolean.getBoolean("grand");
 static Minecraft mc=Minecraft.m_91087_();
 static net.minecraft.client.player.LocalPlayer p=mc.f_91074_;
 static Dress d;
 static float[] data;
 static PoseStack stack=new PoseStack();
 static void step(){tick++;Events.tick(new TickEvent.ClientTickEvent());}
 static void render(boolean fan){
  Events.before(new RenderLivingEvent.Pre<>());assert d.masked;
  emitted=0;
  d.m_6494_(stack,type->(x,y,z,r,g,b,a,u,v,overlay,light,nx,ny,nz)->{
   assert Float.isFinite(x+y+z+nx+ny+nz);
   assert Math.abs(nx*nx+ny*ny+nz*nz-1)<.001;
   assert u>=0&&u<=1&&v>=0&&v<=1;
   assert overlay==655360 && light==137;
   if(emitted==Dress.meshes[2].index.length+Dress.meshes[5].index.length+(Events.grand?0:Dress.meshes[8].index.length)&&u>.75)blink++;
   int i=emitted*8;data[i]=x*16;data[i+1]=y*16;data[i+2]=z*16;data[i+3]=u;data[i+4]=v;data[i+5]=nx;data[i+6]=ny;data[i+7]=nz;
   emitted++;
  },137,p,tick,p.run?1:0,.78f,tick,0,0);
  assert emitted==(fan?total:base)-(OLD&&p.crouch&&!p.ride?2*Dress.meshes[12].index.length:0)+(Events.grand?extra:0)+(Events.stole?Dress.meshes[11].index.length:0):"tick "+tick+" counts "+emitted+" "+fan;
  assert stack.depth==0;
  Events.after(new RenderLivingEvent.Post<>());assert !d.masked&&d.parts[2].f_233556_&&!d.parts[0].f_233556_;
 }
 static void shot(String id)throws Exception{
  if(System.getProperty("inspect")==null)return;
  try(var f=new DataOutputStream(new BufferedOutputStream(new FileOutputStream(id+".bin")))){
   f.writeInt(emitted);f.writeInt(emitted/4);f.writeInt(Events.stole?1536:0);
   for(int i=13;i<16;i++)f.writeInt(Events.grand?Dress.meshes[i].index.length/4:0);
   for(int i=0;i<emitted*8;i++)f.writeFloat(data[i]);
   for(int i=0;i<emitted;i++)f.writeInt(i);
  }
 }
 static void off(){Events.before(new RenderLivingEvent.Pre<>());assert !d.masked;}
 public static void main(String[] args)throws Exception{
  assert FinestFashion.class.getAnnotation(net.minecraftforge.fml.common.Mod.class)!=null;
  for(var c:new Class<?>[]{Setup.class,Events.class}){
   assert c.getAnnotation(net.minecraftforge.fml.common.Mod.EventBusSubscriber.class)!=null;
   for(var m:c.getDeclaredMethods())if(!m.getName().startsWith("wearing"))assert m.getAnnotation(net.minecraftforge.eventbus.api.SubscribeEvent.class)!=null;
  }
  Setup.layers(new EntityRenderersEvent.AddLayers());
  d=Events.active.get(EntityRenderersEvent.AddLayers.current);d.parts[2].f_233556_=true;
  for(int k=0;k<11;k++){int n=Dress.meshes[k].index.length;total+=n;if(k<9)base+=n;}
  total+=2*Dress.meshes[12].index.length;base+=2*Dress.meshes[12].index.length;
  extra=-Dress.meshes[8].index.length;
  for(int i=13;i<=15;i++)extra+=Dress.meshes[i].index.length;
  data=new float[(total+extra+Dress.meshes[11].index.length)*8];System.out.println(base+" base vertices, "+total+" with fan");
  step();off();assert !Events.worn&&!Events.stole&&!Events.fan;
  Events.toggle.clicks=1;step();assert !Events.grand;
  if(grand){Events.styleKey.clicks++;step();assert Events.grand;}
  for(int i=0;i<191;i++){step();render(false);}
  assert blink==4;shot("still");
  Events.fanKey.clicks=1;
  for(int i=0;i<4;i++){
   if(i>0)Events.poseKey.clicks=1;
   for(int j=0;j<12;j++){step();render(true);}
   assert Events.pose==i;
   shot("pose"+i);
   float[] upright=data.clone();
   int end=emitted-(Events.grand?extra+Dress.meshes[8].index.length:0)-2*Dress.meshes[12].index.length;
   p.crouch=true;render(true);
   int hairStart=0;
   for(int k:new int[]{2,5,8,0,1})if(k!=8||!grand)hairStart+=Dress.meshes[k].index.length;
   int tips=0;
   for(int j=hairStart;j<hairStart+Dress.meshes[6].index.length;j++){
    if(upright[8*j+1]>7){
     assert data[8*j+1]-upright[8*j+1]>3.2f;
     assert data[8*j+2]>upright[8*j+2];
     tips++;
    }
   }
   assert tips>0;
   assert Math.abs(d.shoulderDrop-3.2f)<.001f;
   for(int j=end-Dress.meshes[9].index.length-Dress.meshes[10].index.length;j<end;j++){
    assert Math.abs(data[j*8+1]-upright[j*8+1]-3.2f)<.001f;
   }
   Events.stole=true;render(true);Events.stole=false;
   p.crouch=false;render(true);assert d.shoulderDrop==0;
   assert java.util.Arrays.equals(data,0,8*emitted,upright,0,8*emitted);
  }
  int prev=Events.pose;Events.styleKey.clicks++;step();render(true);
  assert Events.grand!=grand&&Events.fan&&Events.pose==prev;
  Events.styleKey.clicks++;step();render(true);assert Events.grand==grand;
  p.f_20911_=true;step();render(false);p.f_20911_=false;
  for(int i=0;i<12;i++)step();render(true);
  mc.f_91066_.f_92096_.down=true;step();render(false);mc.f_91066_.f_92096_.down=false;
  p.using=true;step();render(false);p.using=false;
  p.main.empty=false;for(int i=0;i<16;i++)step();render(true);assert d.arm==1;
  p.off.empty=false;step();render(false);
  p.main.empty=true;p.off.empty=true;for(int i=0;i<15;i++)step();render(true);
  Events.fanKey.clicks=1;for(int i=0;i<8;i++)step();render(false);
  for(int i=0;i<20;i++){p.z+=.216;step();render(false);}
  assert d.trail>.19&&d.trail<.25;shot("walk");
  p.run=true;for(int i=0;i<21;i++){p.z+=.287;step();render(false);}
  assert d.trail>.30;shot("run");
  assert d.grips[0]==1&&d.grips[1]==1&&d.run==1;
  Events.stoleKey.clicks++;
  for(int i=0;i<12;i++){p.z+=.283;step();render(false);}
  assert Events.stole;shot("both");
  Events.fanKey.clicks++;
  for(int i=0;i<14;i++){p.z+=.29;step();render(true);}
  assert d.arm==-1&&d.grips[0]==1&&d.grips[1]==0&&d.open==0;
  shot("fanrun");
  p.run=false;
  for(int i=0;i<18;i++){step();render(true);}
  assert d.open==1&&d.wave==1&&d.grips[0]==0&&d.grips[1]==0;
  shot("stolefan");
  Events.poseKey.clicks=3;
  for(int i=0;i<14;i++){step();render(true);}
  assert d.veil==1;
  shot("stolecover");
  Events.fanKey.clicks++;
  for(int i=0;i<14;i++)step();
  render(false);shot("stole");
  p.run=true;p.main.empty=false;
  for(int i=0;i<16;i++){p.z+=.287;step();render(false);}
  assert d.grips[1]==0&&d.grips[0]==1;
  shot("item");
  p.off.empty=false;step();render(false);
  assert d.grips[0]==0&&d.grips[1]==0;
  p.main.empty=true;p.off.empty=true;
  Events.stoleKey.clicks++;for(int i=0;i<16;i++){p.z+=.287;step();render(false);}
  assert !Events.stole;
  if(System.getProperty("stride")!=null){
   for(int config=0;config<3;config++){
    p.main.empty=config!=1;p.off.empty=config!=2;
    for(int frame=0;frame<56;frame++){
     p.z+=.287;step();render(false);
     if(frame>=16){
      try(var f=new DataOutputStream(new BufferedOutputStream(new FileOutputStream("stride/"+config+"-"+frame)))){
       int start=Dress.meshes[2].index.length, skirt=Dress.meshes[5].index.length+Dress.meshes[8].index.length;
       for(int i=start;i<start+skirt;i++)for(int k=0;k<3;k++)f.writeFloat(data[8*i+k]);
       for(int i=base-2*Dress.meshes[12].index.length;i<base;i++)for(int k=0;k<3;k++)f.writeFloat(data[8*i+k]);
      }
     }
    }
   }
   p.main.empty=p.off.empty=true;
  }
  p.run=false;float lo=0;
  for(int i=0;i<30;i++){step();render(false);lo=Math.min(lo,d.trail);}
  assert lo<0&&Math.abs(d.trail)<.002;
  if(grand){
   assert Math.abs(d.trainLag)<.005;
   for(int i=0;i<5;i++){p.f_20883_+=23;step();render(false);}
   assert d.sweepLag>0&&d.hemTurn>d.midTurn&&d.midTurn>d.topTurn&&d.topTurn>0;shot("turn");
   for(int i=0;i<42;i++){step();render(false);}
   assert Math.abs(d.sweepLag)<.002&&Math.abs(d.hemTurn)<.002;
  }
  p.f_20883_=179;step();p.f_20883_=-176;step();render(false);assert d.twist>0;
  p.ride=true;step();render(false);p.ride=false;p.crouch=true;step();render(false);p.crouch=false;
  p.hidden=true;off();p.hidden=false;
  Events.toggle.clicks=1;step();off();
  Events.toggle.clicks=1;Events.fanKey.clicks=1;step();assert Events.worn&&Events.fan&&!Events.grand;
  mc.f_91074_=null;step();mc.f_91074_=p;step();off();assert !Events.fan&&!Events.worn&&!Events.grand;
  System.out.println("Grand "+grand+" base count="+(base+(grand?extra:0)));
  System.out.println("PASS: "+tick+" ticks. Default, toggle, poses, hand switching, item use, attack, mining, motion and restoration.");
 }
}

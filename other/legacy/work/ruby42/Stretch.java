package dev.rubydress;
import static dev.rubydress.Rudbeckia.*;
import net.minecraftforge.client.event.*;
import net.minecraftforge.event.TickEvent;
import net.minecraft.client.Minecraft;
import com.mojang.blaze3d.vertex.PoseStack;
import java.io.*;
class Stretch{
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
  assert emitted==(fan?total:base)+(Events.grand?extra:0)+(Events.stole?Dress.meshes[11].index.length:0):"tick "+tick+" counts "+emitted+" "+fan;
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
 static float[] rest;
 static double peak=0;static int frames;
 static void measure(boolean idle) {
  if(idle){rest=data.clone();return;}
  int start=base+extra;
  for(int i=13;i<16;i++)start-=Dress.meshes[i].index.length;
  double err=0,sum=0;
  for(int i=start;i<base+extra;i++) {
   int a=i*8,b=((i&~3)+((i+1)&3))*8;
   if(rest[a+2]<4||rest[b+2]<4)continue;
   double initial=0,now=0;
   for(int j=0;j<3;j++){
    double r=rest[a+j]-rest[b+j],m=data[a+j]-data[b+j];
    initial+=r*r;now+=m*m;
   }
   if(initial<.18*.18)continue;
   err+=Math.abs(Math.sqrt(now)-Math.sqrt(initial));sum+=Math.sqrt(initial);
  }
  frames++;
  peak=Math.max(peak,err/sum);
 }
 public static void main(String[] args)throws Exception{
  assert Rudbeckia.class.getAnnotation(net.minecraftforge.fml.common.Mod.class)!=null;
  for(var c:new Class<?>[]{Setup.class,Events.class}){
   assert c.getAnnotation(net.minecraftforge.fml.common.Mod.EventBusSubscriber.class)!=null;
   for(var m:c.getDeclaredMethods())assert m.getAnnotation(net.minecraftforge.eventbus.api.SubscribeEvent.class)!=null;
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
  assert blink==4;shot("still");measure(true);
  p.run=true;
  for(int j=0;j<82;j++){p.z+=.287;step();render(false);if(j>=12)measure(false);}
  System.out.println("Max weighted mean absolute edge length change over "+frames+" consecutive sprint frames behind waist: "+peak);
 }
}
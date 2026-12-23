package dev.rubydress;
import static dev.rubydress.Rudbeckia.*;
import net.minecraftforge.client.event.*;
import net.minecraftforge.event.TickEvent;
import net.minecraft.client.Minecraft;
import com.mojang.blaze3d.vertex.PoseStack;
import java.io.*;
public class WinterCheck{
 static Minecraft mc=Minecraft.m_91087_();
 static net.minecraft.client.player.LocalPlayer p=mc.f_91074_;
 static Dress d;static PoseStack stack=new PoseStack();
 static int tick,emitted;static float[] data=new float[4000000];static int[] material=new int[500000];
 static void step(){tick++;Events.tick(new TickEvent.ClientTickEvent());}
 static int count(int slot){return Dress.outfitMesh(slot).index.length;}
 static void render(String id)throws Exception{
  Events.before(new RenderLivingEvent.Pre<>());assert d.masked;emitted=0;
  d.m_6494_(stack,type->(x,y,z,r,g,b,a,u,v,overlay,light,nx,ny,nz)->{
   assert Float.isFinite(x+y+z+nx+ny+nz);
   assert Math.abs(nx*nx+ny*ny+nz*nz-1)<.001;
   assert u>=0&&u<=1&&v>=0&&v<=1;
   int i=emitted*8;data[i]=x*16;data[i+1]=y*16;data[i+2]=z*16;data[i+3]=u;data[i+4]=v;data[i+5]=nx;data[i+6]=ny;data[i+7]=nz;
   material[emitted++]=(type==Wardrobe.current.solid||type==Wardrobe.current.transparent)?4:type==Dress.crimsonFabric?3:type==Dress.silk?1:type==Dress.veilLayer?0:2;
  },137,p,tick,p.run?1:0,.78f,tick,0,0);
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

  step();Events.toggle.clicks++;step(); Events.outfitKey.clicks+=args.length==0?3:2;step();render("start");
  Wardrobe.veil.clicks++;step();render("indoor");
  Wardrobe.veil.clicks++;step();
  p.run=true;for(int i=0;i<20;i++){p.z+=.27;step();}render("run");
  p.run=false;Events.fanKey.clicks++;Events.poseKey.clicks++;for(int i=0;i<35;i++)step();render("fan");
  Events.styleKey.clicks++;step();render("grand");
  p.crouch=true;step();render("low");p.crouch=false;Events.hairKey.clicks++;step();render("alt");
 }
}

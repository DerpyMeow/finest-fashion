package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import net.minecraftforge.client.event.*;
import net.minecraftforge.event.TickEvent;
import net.minecraft.client.Minecraft;
import com.mojang.blaze3d.vertex.PoseStack;
import java.io.*;
public class Compare{
 /** The frozen JAR leaves the shoes out while she crouches. Since 2.1 they are drawn. */
 static final boolean OLD=Compare.class.getName().startsWith("dev.ruby");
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
  Events.hairKey.clicks++;step();render("alt");
 }
}

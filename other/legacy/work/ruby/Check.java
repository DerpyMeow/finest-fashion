package dev.rubydress;
import static dev.rubydress.Rudbeckia.*;
import net.minecraftforge.client.event.*;
import net.minecraftforge.event.TickEvent;
import net.minecraft.client.Minecraft;
import com.mojang.blaze3d.vertex.PoseStack;
public class Check {
 static int emitted,blink;
 public static void main(String[]args)throws Exception{
  assert Rudbeckia.class.getAnnotation(net.minecraftforge.fml.common.Mod.class)!=null;
  for(var c:new Class<?>[]{Setup.class,Events.class}){
   assert c.getAnnotation(net.minecraftforge.fml.common.Mod.EventBusSubscriber.class)!=null;
   for(var m:c.getDeclaredMethods())assert m.getAnnotation(net.minecraftforge.eventbus.api.SubscribeEvent.class)!=null;
  }
  Setup.layers(new EntityRenderersEvent.AddLayers());
  var d=Events.active.get(EntityRenderersEvent.AddLayers.current);assert d!=null;
  var player=Minecraft.m_91087_().f_91074_;
  var pre=new RenderLivingEvent.Pre<>();var post=new RenderLivingEvent.Post<>();
  var stack=new PoseStack();d.parts[2].f_233556_=true;
  int total=0;for(var m:Dress.meshes)total+=m.index.length;
  System.out.println(total+" vertices sent per frame");
  for(int tick=0;tick<195;tick++){
   player.ride=tick>150;player.crouch=tick>=100&&tick<=149;
   Events.before(pre);assert d.masked;
   for(var p:d.parts)assert p.f_233556_;
   emitted=0;
   d.m_6494_(stack,type->(x,y,z,r,g,b,a,u,v,overlay,light,nx,ny,nz)->{
    assert Float.isFinite(x+y+z+nx+ny+nz);
    assert Math.abs(nx*nx+ny*ny+nz*nz-1)<.001;
    assert u>=0&&u<=1&&v>=0&&v<=1;
    assert overlay==655360 && light==137;
    if(emitted==Dress.meshes[2].index.length+Dress.meshes[5].index.length&&u>.75)blink++;
    emitted++;
   },137,player,tick,tick<42?0:.84f,0,tick,0,0);
   assert emitted==total && stack.depth==0;
   Events.after(post);assert !d.masked&&d.parts[2].f_233556_&&!d.parts[0].f_233556_;
  }
  assert blink==4;
  Events.toggle.clicks=1;Events.tick(new TickEvent.ClientTickEvent());Events.before(pre);assert !d.masked;
  Events.toggle.clicks=1;Events.tick(new TickEvent.ClientTickEvent());player.hidden=true;Events.before(pre);assert !d.masked;
  player.hidden=false;Events.before(pre);assert d.masked;Events.after(post);assert !d.masked;
  System.out.println("PASS 195 simulated frames, pose balance, blink, toggle, invisibility, restored mask, events");
 }
}

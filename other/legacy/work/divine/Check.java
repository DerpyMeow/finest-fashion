package dev.mian.ronova.client.look;
import dev.mian.ronova.port.*;
import dev.mian.ronova.client.fx.Sfx;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.world.entity.player.Player;
import net.minecraft.client.model.PlayerModel;
import java.io.*;
public class Check {
 public static void main(String[] args)throws Exception{
  float[][] meshes=new float[5][];
  try(var in=new DataInputStream(new BufferedInputStream(new FileInputStream("parts.bin")))){
   for(int i=0;i<5;i++){var m=meshes[i]=new float[in.readInt()];for(int j=0;j<m.length;j++)m[j]=in.readFloat();System.out.println("mesh size "+m.length);}
  }
  var a=new AvatarRenderState();var player=new Player(); player.id=a.id=7;
  var out=new SubmitNodeCollector(){};
  for(int i=0;i<1201;i++){
   a.ageInTicks=i/3f; player.ground=i<540||i>=750;
   player.powers.f_35935_=!player.ground;
   if(i>=360&&i<750)a.x+=player.ground?.062:.14;
   a.bodyRot=(i>480&&i<720)?i%360:0;a.isCrouching=i>=900&&i<960;
   a.isVisuallySwimming=i>=960&&i<1020;a.isPassenger=i>=1020&&i<1080;
   if(i==1150)RonovaStyle.selected=RonovaStyle.CLASSIC;
   var ps=new PoseStack();var model=new PlayerModel<>();Presence.start(a,player,ps);
   Presence.pose(player,model);Presence.casting(i==812,player);CelestialMotion.frame(a.ageInTicks);
   Presence.layer(a,RonovaStyle.selected,ps,out);var p=Presence.active;
   if(i==350)assert ps.height>.098&&ps.height<.19;
   if(i==510)assert ps.height<.005&&p.foot>0;
   if(i==740)assert p.air>.95&&p.move>.95;
   if(i==751)assert p.landing<.05;
   if(i==850)assert p.power>.85;
   if(i>=900&&i<1080||i>=1150)assert ps.height==0&&model.f_102811_.f_104205_==0;
   if(i>=1150){assert p==Presence.neutral;continue;}
   var again=new PoseStack();Presence.start(a,player,again);assert again.height==ps.height;
   if(i%15==0)for(int k=0;k<5;k++){
    float[] m=k<3?CelestialMotion.ornament(meshes[k],new String[]{"wing","wing_glow","eye_core"}[k]):CelestialMotion.cloth(new float[][]{meshes[k].clone()},k==3)[0];
    assert m!=meshes[k];
    for(float f:m)assert Float.isFinite(f)&&Math.abs(f)<130;
    if(k==0)for(int j=0;j<m.length/8;j++){int l=CelestialMotion.surfaceLight(0x600000,m,j);assert l>0x600000&&l<=0x6000f0;}
   }
  }
  assert Sfx.plays==1;
  System.out.println("1201 frames and 5 mesh groups, all assertions passed; chimes="+Sfx.plays);
 }
}

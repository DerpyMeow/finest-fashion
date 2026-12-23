package dev.mian.ronova.client.look;
import dev.mian.ronova.net.*;
import dev.mian.ronova.port.*;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;
public class GestureTest{
 static ClientLevel world=new ClientLevel();
 static class Actor extends LivingEntity {public ClientLevel m_9236_(){return world;}}
 static Actor actor=new Actor();
 static void send(int phase){DecreePose.signal(world,new AbilityFxPayload(null,22,null,new Vec3(phase,0,0)));}
 public static void main(String[] args){
  Presence p=new Presence(); Presence.actors.put(22,p);p.enabled=true;p.ground=true;
  var a=new AvatarRenderState();a.id=22;
  for(int outcome:new int[]{1,2,0}){
   world.time=0;send(0);double prev=0;
   int end=outcome==1?30:60;
   for(int i=0;i<=340;i++){
    float age=i*.25f;world.time=(int)age;
    if(i==end*4&&outcome!=0)send(outcome);
    p.last=a.ageInTicks=age;p.spread=p.lift=p.burst=p.cast=0;
    DecreePose.body(p,a);PlayerModel<?> model=new PlayerModel<>();
    DecreePose.pose(false,actor,model,age);
    float x=model.f_102811_.f_104203_;
    assert Math.abs(prev-x)<.24:age+" "+prev+" "+x;
    assert p.lift<2&&p.lift>=0;
    if(age==22)assert x< -1.5&&p.lift>.5;
    if(age==36&&outcome==1)assert model.f_102811_.f_104205_>.34;
    if(age==64&&outcome==2)assert x> -1.35&&x<-.5;
    if(age==85)assert x==0&&DecreePose.poses.isEmpty();
    prev=x;
    var original=new PlayerModel<>();DecreePose.pose(true,actor,original,age);assert original.f_102811_.f_104203_==0;
   }
  }
  System.out.println("Casting, reprieve, execution, timeout, priority and recovery passed");
 }
}

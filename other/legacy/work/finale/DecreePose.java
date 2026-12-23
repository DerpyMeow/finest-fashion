package dev.mian.ronova.client.look;
import dev.mian.ronova.ability.Verdict;
import dev.mian.ronova.net.AbilityFxPayload;
import dev.mian.ronova.port.AvatarRenderState;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.world.entity.LivingEntity;
import java.util.*;
import java.util.function.BiConsumer;
import static java.lang.Math.*;

public final class DecreePose {
 static final Map<Integer,DecreePose> poses=new LinkedHashMap<>();
 static ClientLevel world;
 long start,end;
 int outcome;
 double weight,raise,tension,cut,open;
 public static void install(Map<ResourceLocation,BiConsumer<ClientLevel,AbilityFxPayload>> handlers){
  Threads.install(handlers);
  handlers.put(Verdict.GESTURE,DecreePose::signal);
 }
 public static void clear(){Threads.clear();poses.clear();world=null;}
 static void signal(ClientLevel level,AbilityFxPayload packet){
  if(level!=world){poses.clear();world=level;}
  long now=level.m_46467_();
  int id=packet.entityId(),phase=(int)packet.aux().f_82479_;
  if(phase==0){
   if(poses.size()>=80)poses.remove(poses.keySet().iterator().next());
   var a=new DecreePose();a.start=now;a.end=now+65;poses.put(id,a);
  }else{
   var a=poses.get(id);
   if(a!=null){a.end=now;a.outcome=phase;}
  }
 }
 static double ease(double d){d=max(0,min(1,d));return d*d*(3-2*d);}
 void frame(double t){
  double age=max(0,min(t,end)-start);
  double after=max(0,t-end);
  double finish=outcome==2?1:0;
  // A brief outward sweep precedes the upward reach. Hold the pose reached at cancellation.
  raise=ease((age-1)/13);
  tension=ease((age-38)/21);
  weight=ease(age/8)*(1-ease((after-3*finish)/(finish==1?13:15)));
  cut=finish*ease(after/3.7);
  open=(1-finish)*sin(PI*min(1,after/15));
 }
 public static void body(Presence p,AvatarRenderState a){
  if(poses.isEmpty())return;
  var g=poses.get(a.id);if(g==null)return;
  double t=world.m_46467_()+a.ageInTicks-floor(a.ageInTicks);
  if(t>=g.end+16||t<g.start){poses.remove(a.id);return;}
  g.frame(t);
  if(!p.enabled||p.restraint)return;
  double drive=g.weight*(.38+.41*g.raise+.21*g.tension);
  p.spread+=drive*(.22+.08*g.cut);
  p.burst=max(p.burst,drive*(.45+.32*g.tension+.18*g.cut));
  p.cast=max(p.cast,drive*.43);
  p.lift+=drive*(p.ground?1-p.move:.42)*(.95+.42*g.tension-.62*g.cut);
 }
 static void arm(ModelPart arm,double strength,double x,double y,double z){
  arm.f_104203_+=(float)((x-arm.f_104203_)*strength);
  arm.f_104204_+=(float)((y-arm.f_104204_)*strength);
  arm.f_104205_+=(float)((z-arm.f_104205_)*strength);
 }
 public static void pose(boolean otherCast,LivingEntity who,PlayerModel<?> model,float age){
  if(otherCast||poses.isEmpty()||who.m_9236_()!=world)return;
  int id=who.m_19879_();DecreePose g=poses.get(id);if(g==null||g.weight<=0)return;
  Presence p=Presence.actors.get(id);
  if(p==null||!p.enabled||p.restraint||abs(p.last-age)>.12)return;
  boolean left=CastArmPose.leftHanded(who);
  ModelPart main=left?model.f_102812_:model.f_102811_,off=left?model.f_102811_:model.f_102812_,head=model.f_102808_;
  double sign=left?-1:1,w=g.weight,u=g.raise,h=g.tension,r=g.open,k=g.cut;
  double pitch=max(-.7,min(.7,head.f_104203_)),yaw=max(-.9,min(.9,head.f_104204_));
  double reach=-.56-1.13*u-.32*h+.89*k+.24*r+pitch*u*.68;
  double sweep=.16+.42*(1-u)+.51*r-.14*k;
  arm(main,w,reach,sign*(.09+.12*h-.34*r)+yaw*u*.69,sign*sweep);
  arm(off,w*.87,-.19-.27*u+.15*k-.13*r,-sign*.09,-sign*(.24+.18*h+.22*r));
  head.f_104203_+=(float)(w*(-.068*u+.14*k+.055*r));
  model.f_103374_.m_104315_(model.f_102812_);
 }
}

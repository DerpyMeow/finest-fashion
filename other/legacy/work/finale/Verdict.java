package dev.mian.ronova.ability;
import dev.mian.ronova.*;
import dev.mian.ronova.config.RonovaConfig;
import dev.mian.ronova.platform.Services;
import dev.mian.ronova.net.*;
import dev.mian.ronova.port.Port;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.phys.*;
import org.joml.Vector3f;
import java.util.*;

public final class Verdict implements Ability {
 public static final ResourceLocation ID=Ronova.id("celestial_decree");
 private static final DustParticleOptions GOLD=new DustParticleOptions(new Vector3f(1,.77f,.24f),1.05f);
 static final int LIMIT=40, WAIT=60;
 static long clock;
 public static final ResourceLocation THREAD=Ronova.id("mortality_thread"),LIGHT=Ronova.id("verdict_light");
 final boolean weaving;
 public Verdict(){this(false);}
 private Verdict(boolean b){weaving=b;}
 record Sentence(ServerPlayer caster,ServerLevel level,List<Mob> targets,long due){}
 static final Map<UUID,Sentence> chosen=new HashMap<>();
 static final Map<UUID,Long> tap=new HashMap<>();
 static void light(ServerPlayer p,int op,Mob m){
  if(p.m_213877_())return;
  RonovaNetworking.sendFxAround(p,p,new AbilityFxPayload(LIGHT,p.m_19879_(),m==null?p.m_20182_():m.m_20182_(),new Vec3(op,m==null?0:m.m_19879_(),0)));
 }
 static final Map<UUID,Sentence> pending=new HashMap<>();
 static final Map<UUID,Long> ready=new HashMap<>();
 public static final ResourceLocation GESTURE=Ronova.id("decree_gesture");
 static void signal(ServerPlayer p,int phase){
  if(!p.m_213877_())RonovaNetworking.sendFxAround(p,p,new AbilityFxPayload(GESTURE,p.m_19879_(),p.m_20182_(),new Vec3(phase,0,0)));
 }
 public ResourceLocation id(){return weaving?THREAD:ID;}
 public static void install(){Abilities.register(new Verdict());Abilities.register(new Verdict(true));Abilities.register(new Harvest());Abilities.register(new Silence());Abilities.register(new Reversal(true));Abilities.register(new Reversal(false));}
 public static void events(){
  var bus=Services.SERVER;Harvest.register();Silence.register();
  bus.onServerTick(s->tick());
  bus.onPlayerDisconnect(Verdict::forget);
  bus.onPlayerChangeLevel(Verdict::forget);
  bus.onPlayerRespawn(Verdict::forget);
  bus.onServerStopped(s->{Harvest.reset();Silence.clear();chosen.clear();tap.clear();pending.clear();ready.clear();clock=0;});
 }
 static void forget(ServerPlayer p){Harvest.forget(p);Silence.forget(p);chosen.remove(p.m_20148_());tap.remove(p.m_20148_());pending.remove(p.m_20148_());ready.remove(p.m_20148_());}
 static boolean enabled(ServerPlayer p,ServerLevel level){
  return p.m_6084_()&&!p.m_213877_()&&!p.m_5833_()&&p.m_284548_()==level&&RonovaStatus.is(p)
   &&RonovaConfig.allows(ID)&&RonovaConfig.allows(DeathAuthorityAbility.ID)&&RonovaConfig.allows(DeathWaveAbility.ID)
   &&!RonovaRealm.isIn(p)&&!RealmPeekAbility.isPeeking(p)&&!DoppelgangerAbility.disguised(p);
 }
 static boolean eligible(ServerPlayer p,ServerLevel level,Mob m){
  return m!=null&&m instanceof Enemy&&!(m instanceof OwnableEntity)&&!m.m_213877_()&&m.m_9236_()==level
   &&!m.m_20147_()&&!m.m_7307_(p)&&!p.m_7307_(m)&&AbilityUtil.isMortal(m)&&!RonovaDeath.isAshen(m)
   &&p.m_20270_(m)<=LIMIT&&p.m_142582_(m);
 }
 static void message(ServerPlayer p,String text){p.m_240418_(Component.m_237113_("§6✧ §r"+text),true);}
 static double hit(Vec3 eye,Vec3 dir,AABB box,double limit){
  double lo=0,hi=limit;
  for(int axis=0;axis<3;axis++){
   double o=axis==0?eye.f_82479_:axis==1?eye.f_82480_:eye.f_82481_;
   double d=axis==0?dir.f_82479_:axis==1?dir.f_82480_:dir.f_82481_;
   double a=(axis==0?box.f_82288_:axis==1?box.f_82289_:box.f_82290_)-o;
   double b=(axis==0?box.f_82291_:axis==1?box.f_82292_:box.f_82293_)-o;
   if(Math.abs(d)<1e-9){if(a>0||b<0)return Double.POSITIVE_INFINITY;continue;}
   double u=a/d,v=b/d;
   lo=Math.max(lo,Math.min(u,v));hi=Math.min(hi,Math.max(u,v));
   if(lo>hi)return Double.POSITIVE_INFINITY;
  }
  return lo;
 }
 static Mob aim(ServerPlayer p,ServerLevel l){
  Vec3 eye=p.m_146892_(),dir=p.m_20154_(),end=p.m_19907_(LIMIT,1f,false).m_82450_();
  double x=end.f_82479_-eye.f_82479_,y=end.f_82480_-eye.f_82480_,z=end.f_82481_-eye.f_82481_;
  double limit=Math.min(LIMIT,Math.sqrt(x*x+y*y+z*z));
  LivingEntity first=null;
  for(LivingEntity e:l.m_6443_(LivingEntity.class,p.m_20191_().m_82400_(LIMIT),v->v!=p&&v.m_6084_()&&!v.m_5833_())){
   double d=hit(eye,dir,e.m_20191_(),limit);
   if(d<limit){limit=d;first=e;}
  }
  return first instanceof Mob m&&eligible(p,l,m)?m:null;
 }
 static boolean reserved(Mob m){
  for(var other:pending.values())if(other.targets.contains(m))return true;
  return false;
 }
 static void weave(ServerPlayer p,ServerLevel l,UUID id){
  if(pending.containsKey(id)){message(p,"§7Press Decree again to spare");return;}
  if(clock<tap.getOrDefault(id,0L))return;
  tap.put(id,clock+3);
  if(p.m_6144_()){chosen.remove(id);light(p,0,null);message(p,"§bAll threads released");return;}
  Mob m=aim(p,l);
  if(m==null){message(p,"§7Aim at a visible hostile to bind a thread");return;}
  var list=chosen.containsKey(id)?chosen.get(id).targets:new ArrayList<Mob>();
  if(!list.remove(m)){
   if(list.size()>=6){message(p,"§7Six threads bound  ·  Decree to judge");return;}
   if(reserved(m)||Silence.bound.contains(m)){message(p,"§7Already under judgment");return;}
   list.add(m);
  }else light(p,4,m);
  if(list.isEmpty()){chosen.remove(id);message(p,"§bThread released");return;}
  chosen.put(id,new Sentence(p,l,list,clock+240));
  for(var target:list)light(p,1,target);
  message(p,"§eThreads  "+list.size()+"/6  §7·  Decree to judge  ·  Sneak + bind to clear");
 }
 public void cast(ServerPlayer p,ServerLevel l){
  UUID id=p.m_20148_();
  if(!weaving&&pending.remove(id)!=null){
   light(p,0,null);signal(p,1);ready.put(id,clock+6);message(p,"§bReprieve  §7·  Sentence lifted");return;
  }
  if(!enabled(p,l)){message(p,"§7Death authority is unavailable");return;}
  if(!Silence.prepare(p,weaving))return;
  if(weaving){weave(p,l,id);return;}
  if(clock<ready.getOrDefault(id,0L)){message(p,"§7Decree is recovering");return;}
  ready.put(id,clock+4);
  var selected=chosen.remove(id);List<Mob> list;
  if(selected!=null){
   list=selected.targets;
   list.removeIf(m->!eligible(p,l,m)||reserved(m)||Silence.bound.contains(m));
   light(p,0,null);
   if(list.isEmpty()){message(p,"§7No valid threads remain");return;}
  }else{
   Mob target=aim(p,l);
   if(target==null){message(p,"§7Aim at a visible hostile within 40 blocks");return;}
   if(reserved(target)||Silence.bound.contains(target)){message(p,"§7Already under judgment");return;}
   list=new ArrayList<>();list.add(target);
  }
  var mark=new Sentence(p,l,list,clock+WAIT);
  pending.put(id,mark);signal(p,0);count(mark,WAIT);
  for(var m:list)light(p,2,m);
 }
 static void count(Sentence a,long remaining){
  String name=a.targets.size()==1?a.targets.get(0).m_5446_().getString():a.targets.size()+" threads";
  message(a.caster,"§e"+name+"  §6✧  §f"+((remaining+19)/20)+"s  §7·  Press again to spare");
 }
 static void tick(){
  clock++;Harvest.tick();Silence.tick();
  if((clock&63)==0){ready.values().removeIf(t->t<=clock);tap.values().removeIf(t->t<=clock);}
  if(!chosen.isEmpty()&&clock%5==0)for(var a:List.copyOf(chosen.values())){
   var p=a.caster;
   if(clock>=a.due||!enabled(p,a.level))a.targets.clear();
   else a.targets.removeIf(m->{
    if(eligible(p,a.level,m)&&!reserved(m))return false;
    light(p,4,m);return true;
   });
   if(a.targets.isEmpty()){chosen.remove(p.m_20148_());light(p,0,null);if(!p.m_213877_())message(p,"§7Threads faded");}
  }
  if(pending.isEmpty())return;
  for(var a:List.copyOf(pending.values())){
   ServerPlayer p=a.caster;UUID id=p.m_20148_();
   if(pending.get(id)!=a)continue;
   long left=a.due-clock;
   if(!enabled(p,a.level))a.targets.clear();
   else a.targets.removeIf(m->{if(eligible(p,a.level,m))return false;light(p,4,m);return true;});
   if(a.targets.isEmpty()){
    pending.remove(id);light(p,0,null);signal(p,1);if(p.m_6084_()&&!p.m_213877_())message(p,"§7Sentence dissolved");continue;
   }
   if(left>0){if(left%20==0)count(a,left);continue;}
   pending.remove(id);ready.put(id,clock+20);
   int deaths=0;
   for(var m:a.targets){
    if(!enabled(p,a.level)||!eligible(p,a.level,m)){light(p,4,m);continue;}
    RonovaDeath.slay(m,a.level,Port.damage(a.level,RonovaDamageTypes.DOOM,p),RonovaConfig.DMG_DEATH_WAVE);
    if(!m.m_6084_()){deaths++;Harvest.notice(p,m);light(p,3,m);}else light(p,4,m);
   }
   signal(p,deaths==0?1:2);
   message(p,deaths==0?"§7Judgment endured":a.targets.size()==1?"§eSentence fulfilled":"§eJudgment  ·  "+deaths+" of "+a.targets.size()+" fell");
  }
 }
}

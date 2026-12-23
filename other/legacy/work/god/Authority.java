package dev.mian.ronova.ability;

import dev.mian.ronova.*;
import dev.mian.ronova.config.RonovaConfig;
import dev.mian.ronova.net.*;
import dev.mian.ronova.platform.Services;
import dev.mian.ronova.port.Port;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.animal.*;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.*;
import java.util.*;
import static dev.mian.ronova.ability.Rite.*;
import static java.lang.Math.*;

public final class Authority {
 static final String ECHO_TAG="ronova.celestial.echo",REMADE="ronova.celestial.reborn";
 static final Map<UUID,State> states=new HashMap<>();
 static final Set<String> SAFE=Set.of("zombie","skeleton","spider","cave_spider","husk","stray","drowned","creeper","enderman","blaze","wither_skeleton","phantom","silverfish","endermite","witch","pillager","vindicator","ravager","guardian","zombified_piglin","piglin","piglin_brute","hoglin","zoglin","ghast","breeze");
 static final Set<String> ENV=Set.of("fall","onFire","inFire","lava","hotFloor","drown","freeze","cactus","sweetBerryBush","lightningBolt","inWall","starve","stalagmite","fallingBlock","flyIntoWall");
 static long now;
 record Soul(EntityType<?> type,Vec3 at,long until,String name){}
 record Mark(Mob mob,Vec3 at,int delay){}
 static final class State{
  final ServerPlayer p;final ServerLevel world;
  final EnumSet<Rite> toggles=EnumSet.noneOf(Rite.class);
  final ArrayList<Mark> marks=new ArrayList<>();
  final ArrayList<Soul> traces=new ArrayList<>();
  final long[] ready=new long[Rite.values().length];
  long until,started,next,save,echoEnd;Rite pending;Vec3 origin;Soul soul; Mob echo;
  State(ServerPlayer p){this.p=p;world=p.m_284548_();}
  void drop(){if(echo!=null){echo.m_146870_();echo=null;}}
  void stop(){pending=null;marks.clear();}
 }
 static final Map<UUID,Mob> fallen=new LinkedHashMap<>();
 static boolean allowed(ServerPlayer p){
  return RonovaStatus.is(p)&&!p.m_5833_()&&!p.m_213877_()&&RonovaConfig.allows(DeathWaveAbility.ID)&&!RonovaRealm.isIn(p);
 }
 static boolean valid(State s){return s.p.m_6084_()&&s.p.m_284548_()==s.world&&allowed(s.p);}
 static void remove(ServerPlayer p){State s=states.remove(p.m_20148_());if(s!=null)s.drop();}
 public static void events(){
  var e=Services.SERVER;
  e.onPlayerDisconnect(Authority::remove);e.onPlayerChangeLevel(Authority::remove);e.onPlayerRespawn(Authority::remove);
  e.onServerStopping(server->{for(var s:states.values())s.drop();states.clear();fallen.clear();now=0;});
  e.onServerTick(server->tick());
  e.onAllowDamage(Authority::damage);
  e.onAllowDeath(Authority::death);
  e.onEntityLoad((entity,world)->{
   if(entity instanceof Mob m&&tag(m,ECHO_TAG)&&states.values().stream().noneMatch(s->s.echo==m))m.m_146870_();
  });
 }
 static boolean tag(Entity m,String t){return m.m_19880_().contains(t);}
 static boolean hostile(ServerPlayer p,Mob m){
  return m instanceof Enemy && !(m instanceof TamableAnimal)&&!(m instanceof OwnableEntity)&&!m.m_20147_()&&!m.m_7307_(p)&&!p.m_7307_(m)&&!tag(m,ECHO_TAG)&&AbilityUtil.isMortal(m);
 }
 static boolean undead(Mob m){return m.m_6336_()==MobType.f_21641_;}
 static boolean damage(LivingEntity e,DamageSource src,float amount){
  if(e instanceof Mob&&tag(e,ECHO_TAG))return false;
  if(states.isEmpty())return true;
  if(src.m_7639_() instanceof Mob attacker){
   for(var s:states.values())if(s.pending!=null)for(var m:s.marks)if(m.mob==attacker)return false;
  }
  if(e instanceof ServerPlayer p){
   State s=states.get(p.m_20148_());if(s==null||!valid(s))return true;
   if(s.toggles.contains(SOVEREIGN)&&ENV.contains(src.m_19385_()))return false;
   if(s.toggles.contains(UNDEAD)&&src.m_7639_() instanceof Mob mob&&undead(mob))return false;
  }
  return true;
 }
 static boolean death(LivingEntity e,DamageSource src,float amount){
  if(states.isEmpty())return true;
  if(e instanceof ServerPlayer p){
   State s=states.get(p.m_20148_());
   if(s!=null&&allowed(p)&&s.toggles.contains(IMMORTAL)&&now>=s.save&&!Set.of("outOfWorld","genericKill","fellOutOfWorld").contains(src.m_19385_())){
    s.save=now+600;p.m_21153_(max(1,p.m_21233_()*.5f));fx(s,24,p.m_20182_(),38,0);msg(p,"Death refused  ·  30s recovery");return false;
   }
  }else if(e instanceof Mob m&&m instanceof Enemy&&!tag(m,ECHO_TAG)&&!tag(m,REMADE)&&fallen.size()<48)fallen.put(m.m_20148_(),m);
  return true;
 }
 static void fx(State s,int code,Vec3 pos,int life,int id){
  var packet=new AbilityFxPayload(Rite.FX,s.p.m_19879_(),pos,new Vec3(code,life,id));
  RonovaNetworking.sendFxNear(s.world,pos,48,s.p,packet);
 }
 static void msg(ServerPlayer p,String line){p.m_240418_(Component.m_237113_("§6✧ §e"+line),true);}
 static double dist(Vec3 a,Vec3 b){double x=a.f_82479_-b.f_82479_,y=a.f_82480_-b.f_82480_,z=a.f_82481_-b.f_82481_;return sqrt(x*x+y*y+z*z);}
 static List<Mob> area(State s,int radius,boolean enemies){
  ServerPlayer p=s.p;
  var mobs=s.world.m_6443_(Mob.class,p.m_20191_().m_82400_(radius),m->m.m_6084_()&&!tag(m,ECHO_TAG)&&m.m_20270_(p)<=radius&&(!enemies||hostile(p,m)));
  var result=new ArrayList<Mob>(mobs);result.sort(Comparator.comparingDouble(m->m.m_20270_(p)));return result;
 }
 static void glow(Mob m,int ticks){m.m_7292_(new MobEffectInstance(MobEffects.f_19619_,ticks,0,false,false,false));}
 static void cancel(State s){
  if(s.pending!=null){fx(s,20,s.origin,16,0);s.stop();msg(s.p,"Reprieve  ·  judgment lifted");}
  else msg(s.p,"No active sentence");
 }
 static void cast(Rite r,ServerPlayer p,ServerLevel l){
  if(!allowed(p)||!p.m_6084_()||l!=p.m_284548_())return;
  var s=states.computeIfAbsent(p.m_20148_(),k->new State(p));
  if(s.p!=p||s.world!=l){remove(p);return;}
  if(r==REPRIEVE){if(s.pending!=null||now>=s.next){cancel(s);s.next=now+4;}return;}
  if(now<s.next)return;
  s.next=now+4;
  if(r.ordinal()>=10){
   if(!s.toggles.remove(r))s.toggles.add(r);
   msg(p,r.title+(s.toggles.contains(r)?"  §aON":"  §7OFF"));return;
  }
  if(s.pending!=null){
   if(s.pending==r&&(r==DOMAIN||r==JUDGMENT)&&now-s.started>=10){resolve(s);return;}
   msg(p,"Sentence active  ·  sneak + cast to spare");return;
  }
  long left=s.ready[r.ordinal()]-now;if(left>0){msg(p,r.title+"  ·  "+((left+19)/20)+"s");return;}
  if(r.ordinal()>=6){souls(s,r);return;}
  int radius=switch(r){case DECREE->40;case THREADS->24;case JUDGMENT->10;case DOMAIN->14;case END->18;default->28;};
  var mobs=area(s,radius,true);
  Vec3 eye=p.m_146892_(),look=p.m_20154_();
  if(r==EYE){
   for(int i=0;i<min(24,mobs.size());i++)glow(mobs.get(i),160);
   fx(s,5,p.m_20182_(),160,0);s.ready[5]=now+240;msg(p,"The All-Seeing Eye  ·  "+mobs.size()+" hostiles");return;
  }
  int cap=switch(r){case DECREE->1;case THREADS->6;case JUDGMENT->8;case DOMAIN->16;default->20;};
  for(var m:mobs){
   if(!p.m_142582_(m))continue;
   Vec3 pos=m.m_20182_();
   if(r==DECREE||r==THREADS){
    double dx=pos.f_82479_-eye.f_82479_,dy=pos.f_82480_+m.m_20206_()*.5-eye.f_82480_,dz=pos.f_82481_-eye.f_82481_;
    double dot=dx*look.f_82479_+dy*look.f_82480_+dz*look.f_82481_;
    double tol=m.m_20205_()*.55+.19+dot*(r==THREADS?.47:.012);
    if(dot<0||hypot(dx-dot*look.f_82479_,dz-dot*look.f_82481_)>tol||abs(dy-dot*look.f_82480_)>tol+m.m_20206_()*.47)continue;
   }
   s.marks.add(new Mark(m,pos,13+(int)(m.m_20270_(p)*1.7)));
   if(s.marks.size()>=cap)break;
  }
  if(s.marks.isEmpty()&&r!=DOMAIN){msg(p,"No visible hostile in reach");return;}
  int duration=switch(r){case DECREE->40;case THREADS->46;case JUDGMENT->120;case DOMAIN->200;default->48;};
  s.pending=r;s.origin=p.m_20182_();s.started=now;s.until=now+duration;
  s.ready[r.ordinal()]=now+switch(r){case DOMAIN->500;case END->320;case JUDGMENT->180;case THREADS->90;default->48;};
  fx(s,r.ordinal(),s.origin,duration,0);
  for(var mark:s.marks)fx(s,17,mark.at,r==END?mark.delay:duration,mark.mob.m_19879_());
  msg(p,r.title+"  ·  "+s.marks.size()+((r==DOMAIN||r==JUDGMENT)?"  ·  cast again to judge":"  ·  sneak + cast to spare"));
 }
 static void strike(State s,Mark a){
  Mob m=a.mob;
  if(m.m_9236_()!=s.world||m.m_213877_()||!hostile(s.p,m)||dist(a.at,m.m_20182_())>6||m.m_20270_(s.p)>44)return;
  fx(s,18,m.m_20182_(),19,m.m_19879_());
  RonovaDeath.slay(m,s.world,Port.damage(s.world,RonovaDamageTypes.DOOM,s.p),RonovaConfig.DMG_DEATH_WAVE);
  if(!m.m_6084_()&&fallen.size()<48&&!tag(m,REMADE))fallen.put(m.m_20148_(),m);
 }
 static void resolve(State s){
  fx(s,19,s.origin,24,0);for(var m:s.marks)strike(s,m);s.stop();msg(s.p,"Judgment delivered");
 }
 static void trace(Mob m){
  if(m.m_6084_()||tag(m,REMADE)||tag(m,ECHO_TAG))return;
  String type=m.m_6095_().m_20675_();State nearest=null;double range=45;
  for(State s:states.values()){
   if(!valid(s)||m.m_9236_()!=s.world)continue;
   double d=m.m_20270_(s.p);boolean own=s.p==m.m_21232_();
   if((own||s.toggles.contains(PERCEPTION)&&d<=18)&&d<range){nearest=s;range=d;if(own)break;}
  }
  if(nearest==null)return;
  State s=nearest;
  if(!type.startsWith("entity.minecraft.")||!SAFE.contains(type.substring(17))){fx(s,21,m.m_20182_(),32,0);return;}
  while(s.traces.size()>=6)s.traces.remove(0);
  s.traces.add(new Soul(m.m_6095_(),m.m_20182_(),now+300,type.substring(17).replace('_',' ')));
  fx(s,21,m.m_20182_(),300,0);
 }
 static void souls(State s,Rite r){
  ServerPlayer p=s.p;
  if(r==CLAIM){
   if(s.soul!=null){msg(p,"Already holding a "+s.soul.name+" soul");return;}
   var it=s.traces.stream().filter(a->a.until>now&&dist(a.at,p.m_20182_())<=12).min(Comparator.comparingDouble(a->dist(a.at,p.m_20182_())));
   if(it.isEmpty()){msg(p,"No soul within 12 blocks");return;}
   s.soul=it.get();s.traces.remove(s.soul);fx(s,6,s.soul.at,24,0);msg(p,"Claimed  ·  "+s.soul.name);return;
  }
  if(s.soul==null){msg(p,"Claim a soul first");return;}
  if(r==RELEASE){s.drop();s.soul=null;fx(s,9,p.m_20182_(),36,0);msg(p,"Soul released");return;}
  boolean echo=r==ECHO;
  if(echo&&s.echo!=null){msg(p,"Your echo is already present");return;}
  if(!(s.soul.type.m_20615_(s.world) instanceof Mob mob))return;
  Vec3 a=p.m_20182_(),v=p.m_20154_();
  mob.m_6034_(a.f_82479_+v.f_82479_*2.6,a.f_82480_+(echo?.65:0),a.f_82481_+v.f_82481_*2.6);
  if(!s.world.m_45756_(mob,mob.m_20191_())||!RonovaConfig.canHit(mob)){msg(p,"Find an open space in front of you");return;}
  mob.m_20049_(REMADE);
  if(echo){mob.m_20049_(ECHO_TAG);mob.m_21557_(true);mob.m_20242_(true);mob.m_146915_(true);s.echo=mob;}
  if(!s.world.m_7967_(mob)){if(echo)s.echo=null;return;}
  fx(s,r.ordinal(),mob.m_20182_(),echo?240:50,mob.m_19879_());
  if(echo){s.echoEnd=now+240;s.ready[8]=now+260;msg(p,"Echo summoned  ·  12s");}
  else{s.drop();msg(p,"Restored  ·  "+s.soul.name);s.soul=null;}
 }

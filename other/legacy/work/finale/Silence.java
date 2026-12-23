package dev.mian.ronova.ability;
import dev.mian.ronova.Ronova;
import dev.mian.ronova.platform.Services;
import dev.mian.ronova.config.RonovaConfig;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.*;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.entity.*;
import net.minecraft.world.effect.*;
import java.util.*;
import static dev.mian.ronova.ability.Verdict.*;

public final class Silence implements Ability {
 public static final ResourceLocation SEAL=Ronova.id("final_silence");
 static final Map<UUID,Silence> fields=new HashMap<>();
 static final Map<UUID,Long> cooldown=new HashMap<>();
 static final Set<Mob> bound=new HashSet<>();
 ServerPlayer owner;ServerLevel world;Vec3 center;long end;
 final List<Mob> targets=new ArrayList<>(6);
 public ResourceLocation id(){return SEAL;}
 static void register(){
  Services.SERVER.onAllowDamage((victim,source,amount)->bound.isEmpty()||!bound.contains(source.m_7639_()));
 }
 static void clear(){fields.clear();cooldown.clear();bound.clear();}
 static void forget(ServerPlayer p){
  var field=fields.remove(p.m_20148_());cooldown.remove(p.m_20148_());
  if(field!=null)bound.removeAll(field.targets);
 }
 boolean inside(Entity e){
  Vec3 v=e.m_20182_();double x=v.f_82479_-center.f_82479_,y=v.f_82480_-center.f_82480_,z=v.f_82481_-center.f_82481_;
  return x*x+z*z<=144&&Math.abs(y)<=6;
 }
 boolean valid(){return clock<end&&enabled(owner,world)&&inside(owner)&&RonovaConfig.allows(SEAL);}
 boolean keep(Mob m){return inside(m)&&eligible(owner,world,m)&&!reserved(m);}
 void close(boolean judge){
  fields.remove(owner.m_20148_());bound.removeAll(targets);
  light(owner,10,null);
  if(!judge){light(owner,0,null);message(owner,"§bThe Final Silence  §7·  Released");}
 }
 static boolean prepare(ServerPlayer p,boolean weaving){
  var f=fields.get(p.m_20148_());if(f==null)return true;
  if(weaving){message(p,"§7Use Decree to judge or Silence to release");return false;}
  if(!f.valid()){f.close(false);return false;}
  f.close(true);
  f.targets.removeIf(m->!f.keep(m));
  if(f.targets.isEmpty()){light(p,0,null);message(p,"§7No targets remain");return false;}
  chosen.put(p.m_20148_(),new Sentence(p,f.world,f.targets,clock+5));return true;
 }
 public void cast(ServerPlayer p,ServerLevel l){
  UUID id=p.m_20148_();var open=fields.get(id);
  if(open!=null){open.close(false);return;}
  if(!enabled(p,l)||!RonovaConfig.allows(SEAL))return;
  if(pending.containsKey(id)||chosen.containsKey(id)){message(p,"§7Finish or release your current threads first");return;}
  long wait=Math.max(ready.getOrDefault(id,0L),cooldown.getOrDefault(id,0L))-clock;
  if(wait>0){message(p,"§7The Final Silence  ·  "+((wait+19)/20)+"s");return;}
  cooldown.put(id,clock+10);
  Silence f=new Silence();f.owner=p;f.world=l;f.center=p.m_20182_();f.end=clock+160;
  var near=new ArrayList<Mob>(l.m_6443_(Mob.class,p.m_20191_().m_82400_(12),m->m instanceof net.minecraft.world.entity.monster.Enemy&&!bound.contains(m)&&f.inside(m)));
  near.sort(Comparator.comparingDouble(m->p.m_20270_(m)));
  for(var m:near){if(f.keep(m))f.targets.add(m);if(f.targets.size()==6)break;}
  if(f.targets.isEmpty()){message(p,"§7No visible hostiles inside 12 blocks");return;}
  fields.put(id,f);cooldown.put(id,clock+400);bound.addAll(f.targets);
  light(p,9,null);for(var m:f.targets)light(p,1,m);
  f.refresh();f.prompt();
 }
 void prompt(){message(owner,"§eFinal Silence  §f"+targets.size()+" bound  ·  "+((end-clock+19)/20)+"s  §7·  Decree to judge, Silence to spare");}
 void refresh(){for(var m:targets)m.m_7292_(new MobEffectInstance(MobEffects.f_19597_,10,8,false,false,false));}
 static void tick(){
  if(fields.isEmpty())return;
  for(var f:List.copyOf(fields.values())){
   if(!f.valid()){f.close(false);continue;}
   if(clock%4==0)f.targets.removeIf(m->{
    if(f.keep(m))return false;
    bound.remove(m);light(f.owner,4,m);return true;
   });
   if(f.targets.isEmpty()){f.close(false);continue;}
   if((f.end-clock)%8==0)f.refresh();
   if((f.end-clock)%20==0)f.prompt();
  }
 }
}

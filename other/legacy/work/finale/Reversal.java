package dev.mian.ronova.ability;

import dev.mian.ronova.Ronova;
import dev.mian.ronova.config.RonovaConfig;
import dev.mian.ronova.platform.Services;
import dev.mian.ronova.port.Port;
import net.minecraft.server.level.*;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;
import java.util.*;
import static dev.mian.ronova.ability.Verdict.*;

public final class Reversal implements Ability {
 public static final ResourceLocation ECHO=Ronova.id("celestial_echo"),RESTORE=Ronova.id("celestial_reversal");
 static final String GHOST="ronova.celestial.echo",RETURNED="ronova.celestial.restored";
 static final Set<String> KINDS=Set.of("zombie","skeleton","creeper","spider","cave_spider","husk","stray","drowned","enderman","blaze","wither_skeleton","phantom","witch","pillager","vindicator","ravager","guardian","zombified_piglin","piglin","piglin_brute","hoglin","zoglin","ghast","silverfish","endermite","evoker","vex");
 static final DustParticleOptions ICE=new DustParticleOptions(new Vector3f(.34f,.82f,1f),.92f);
 static final DustParticleOptions GOLD=new DustParticleOptions(new Vector3f(1f,.77f,.3f),1.1f);
 record Shade(ServerPlayer owner,ServerLevel level,Mob body,long until){}
 static final Map<UUID,Shade> shades=new HashMap<>();
 static final Set<Entity> orphaned=new HashSet<>();
 final boolean echo;
 public Reversal(boolean echo){this.echo=echo;}
 public ResourceLocation id(){return echo?ECHO:RESTORE;}
 static boolean marked(Entity m){return m.m_19880_().contains(GHOST);}
 static boolean returned(Entity m){return m.m_19880_().contains(RETURNED)||marked(m);}
 static void events(){
  var bus=Services.SERVER;
  bus.onEntityLoad((e,l)->{if(e instanceof Mob&&marked(e)&&shades.values().stream().noneMatch(s->s.body==e))orphaned.add(e);});
  bus.onAllowDamage((e,src,n)->!marked(e)&&!(src.m_7639_() instanceof Mob mob&&marked(mob)));
 }
 static void forget(ServerPlayer p){
  Shade s=shades.remove(p.m_20148_());if(s!=null&&!s.body.m_213877_())s.body.m_146870_();
 }
 static void reset(){
  for(var s:shades.values())s.body.m_146870_();
  shades.clear();orphaned.clear();
 }
 static void tick(){
  if(!orphaned.isEmpty()){for(var m:orphaned)m.m_146870_();orphaned.clear();}
  if(shades.isEmpty())return;
  for(var it=shades.values().iterator();it.hasNext();){
   var s=it.next();Mob m=s.body;
   if(clock>=s.until||m.m_213877_()||!m.m_6084_()||m.m_9236_()!=s.level||!enabled(s.owner,s.level)||!RonovaConfig.allows(ECHO)||s.owner.m_20270_(m)>32){
    it.remove();if(!m.m_213877_())m.m_146870_();continue;
   }
   if(clock%5==0){
    Vec3 v=m.m_20182_();double t=clock*.13;
    Port.particles(s.level,ICE,false,false,v.f_82479_+.5*Math.sin(t),v.f_82480_+m.m_20206_()*(.45+.36*Math.cos(t*.6)),v.f_82481_+.5*Math.cos(t),2,.065,.07,.065,.01);
   }
  }
 }
 static boolean place(ServerPlayer p,ServerLevel l,Mob m,boolean echo){
  Vec3 pos=p.m_20182_(),dir=p.m_20154_();
  double len=Math.hypot(dir.f_82479_,dir.f_82481_);if(len<.025)return false;
  double distance=Math.max(3.0,m.m_20205_()*.5+1.8);
  double x=pos.f_82479_+dir.f_82479_*distance/len,z=pos.f_82481_+dir.f_82481_*distance/len;
  for(double dy:new double[]{0,.5,1,-.5,-1}){
   m.m_6034_(x,pos.f_82480_+dy+(echo?.6:0),z);
   var box=m.m_20191_();
   if(!l.m_45756_(m,box)||!p.m_142582_(m))continue;
   if(echo||!l.m_45756_(m,box.m_82386_(0,-.18,0)))return true;
  }
  return false;
 }
 public void cast(ServerPlayer p,ServerLevel l){
  if(!enabled(p,l)||!RonovaConfig.allows(id())||!RonovaConfig.allows(Harvest.COLLECT))return;
  UUID uid=p.m_20148_();
  if(clock<Harvest.last.getOrDefault(uid,0L))return;
  Harvest.last.put(uid,clock+7);
  if(echo&&shades.containsKey(uid)){forget(p);message(p,"§bEcho dismissed  ·  Soul retained");return;}
  var data=p.getPersistentData();var bucket=data.m_128469_(Harvest.ROOT);var items=Harvest.inventory(bucket);
  if(items.isEmpty()){message(p,"§7Claim a soul first");return;}
  String key=items.get(items.size()-1);
  if(!key.startsWith("entity.minecraft.")||!KINDS.contains(key.substring(17))){
   message(p,"§7This soul cannot take form  ·  Soul retained");return;
  }
  var type=EntityType.m_20632_("minecraft:"+key.substring(17)).orElse(null);
  if(type==null||!key.equals(type.m_20675_())||!(type.m_20615_(l) instanceof Mob m)||!(m instanceof Enemy)||!RonovaConfig.canHit(m)){
   message(p,"§7Form unavailable  ·  Soul retained");return;
  }
  if(!place(p,l,m,echo)){
   message(p,"§7Face open, level ground  ·  Soul retained");return;
  }
  if(!m.m_20049_(echo?GHOST:RETURNED))return;
  if(echo){
   m.m_21557_(true);m.m_20242_(true);m.m_20331_(true);m.m_20225_(true);m.m_6842_(true);m.m_146915_(true);
   shades.put(uid,new Shade(p,l,m,clock+240));
  }
  if(!l.m_7967_(m)||m.m_213877_()){
   if(echo)shades.remove(uid);
   message(p,"§7Summoning blocked  ·  Soul retained");return;
  }
  if(!echo){
   forget(p);items.remove(items.size()-1);Harvest.store(data,bucket,items);
  }
  Harvest.last.put(uid,clock+14);
  Vec3 v=m.m_20182_();
  Port.particles(l,echo?ICE:GOLD,false,false,v.f_82479_,v.f_82480_+m.m_20206_()*.46,v.f_82481_,24,.34,.64,.34,.025);
  message(p,echo?"§bEcho  ·  "+Harvest.label(key)+"  ·  12 seconds":"§eRestored  ·  "+Harvest.label(key)+"  §7·  "+items.size()+"/6 souls");
 }
}

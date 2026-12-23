package dev.mian.ronova.ability;
import dev.mian.ronova.Ronova;
import dev.mian.ronova.config.RonovaConfig;
import dev.mian.ronova.net.AbilityFxPayload;
import dev.mian.ronova.platform.Services;
import net.minecraft.server.level.*;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.phys.Vec3;
import net.minecraft.nbt.CompoundTag;
import java.util.*;
import static dev.mian.ronova.ability.Verdict.*;

public final class Harvest implements Ability {
 public static final ResourceLocation COLLECT=Ronova.id("celestial_harvest");
 static final String ROOT="PlayerPersisted",KEY="ronova_celestial_souls";
 static final int MAX=6;
 record Death(ServerPlayer p,Mob m){}
 record Soul(ServerLevel level,Vec3 pos,String kind,int token,long until){}
 static final Map<UUID,Death> deaths=new LinkedHashMap<>();
 static final Map<UUID,Deque<Soul>> free=new HashMap<>();
 static final Map<UUID,Long> last=new HashMap<>();
 static int serial;
 public ResourceLocation id(){return COLLECT;}
 static void register(){Reversal.events();
  Services.SERVER.onAllowDeath((e,d,a)->{
   if(e instanceof Mob m&&m instanceof Enemy&&d.m_7639_() instanceof ServerPlayer p&&enabled(p,p.m_284548_()))notice(p,m);
   return true;
  });
 }
 static void notice(ServerPlayer p,Mob m){
  if(!Reversal.returned(m)&&deaths.size()<96&&m instanceof Enemy&&!(m instanceof OwnableEntity)&&!m.m_7307_(p)&&!p.m_7307_(m)&&RonovaConfig.canHit(m))
   deaths.put(m.m_20148_(),new Death(p,m));
 }
 static void forget(ServerPlayer p){Reversal.forget(p);
  free.remove(p.m_20148_());last.remove(p.m_20148_());deaths.values().removeIf(d->d.p==p);
 }
 static void reset(){Reversal.reset();deaths.clear();free.clear();last.clear();}
 static void fx(ServerPlayer p,int phase,int token,Vec3 pos){
  Services.NETWORK.sendToPlayer(p,new AbilityFxPayload(LIGHT,p.m_19879_(),pos,new Vec3(phase,token,0)));
 }
 static int token(){serial=serial%1000000+1;return -serial;}
 static void tick(){Reversal.tick();
  if(!deaths.isEmpty()){
   var batch=List.copyOf(deaths.values());deaths.clear();
   for(var d:batch){
    var p=d.p;var m=d.m;var l=p.m_284548_();
    if(m.m_6084_()||m.m_9236_()!=l||!enabled(p,l)||!RonovaConfig.allows(COLLECT)||p.m_20270_(m)>44)continue;
    var q=free.computeIfAbsent(p.m_20148_(),k->new ArrayDeque<>());
    if(q.size()>=12){var old=q.removeFirst();fx(p,8,old.token,old.pos);}
    var s=new Soul(l,m.m_20182_(),m.m_6095_().m_20675_(),token(),clock+300);
    q.addLast(s);fx(p,5,s.token,s.pos);
   }
  }
  if(!free.isEmpty()&&clock%10==0)free.values().removeIf(q->{while(!q.isEmpty()&&q.peekFirst().until<=clock)q.removeFirst();return q.isEmpty();});
 }
 static String label(String id){return id.substring(id.lastIndexOf('.')+1).replace('_',' ');}
 static List<String> inventory(CompoundTag bucket){
  var items=new ArrayList<String>();
  for(String s:bucket.m_128461_(KEY).split("\\|"))if(!s.isEmpty()&&items.size()<MAX)items.add(s);
  return items;
 }
 static void store(CompoundTag data,CompoundTag bucket,List<String> items){
  bucket.m_128359_(KEY,String.join("|",items));data.m_128365_(ROOT,bucket);
 }
 public void cast(ServerPlayer p,ServerLevel l){
  if(!enabled(p,l)||!RonovaConfig.allows(COLLECT))return;
  UUID id=p.m_20148_();
  if(clock<last.getOrDefault(id,0L))return;
  last.put(id,clock+6);
  CompoundTag data=p.getPersistentData(),bucket=data.m_128469_(ROOT);
  var items=inventory(bucket);
  if(p.m_6144_()){
   if(items.isEmpty()){message(p,"§7No souls held");return;}
   Reversal.forget(p);String gone=items.remove(items.size()-1);store(data,bucket,items);
   fx(p,7,token(),p.m_20182_());message(p,"§bReleased "+label(gone)+"  §7·  "+items.size()+"/6");return;
  }
  String status="§eSouls  "+items.size()+"/6"+(items.isEmpty()?"":"  §7·  Last claimed  "+label(items.get(items.size()-1)));
  if(items.size()>=MAX){message(p,status+"  ·  Sneak + collect to release");return;}
  var q=free.get(id);Soul best=null;double nearest=144.000001;
  if(q!=null)for(var s:q){
   if(s.level!=l||s.until<=clock)continue;
   Vec3 v=p.m_20182_();double x=v.f_82479_-s.pos.f_82479_,y=v.f_82480_-s.pos.f_82480_,z=v.f_82481_-s.pos.f_82481_;
   double ds=x*x+y*y+z*z;if(ds<nearest){best=s;nearest=ds;}
  }
  if(best==null){message(p,status+"  §7·  No soul within 12 blocks");return;}
  Reversal.forget(p);items.add(best.kind);store(data,bucket,items);q.remove(best);
  fx(p,6,best.token,best.pos);message(p,"§eClaimed "+label(best.kind)+"  §7·  "+items.size()+"/6");
 }
}

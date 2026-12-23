from pathlib import Path
def put(n,s,path='stub'):
 p=Path(path,n.replace('.','/')+'.java');p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text("package "+n.rsplit('.',1)[0]+"; public "+s)
def mc(n,s):put('net.minecraft.'+n,s)
mc('resources.ResourceLocation','record ResourceLocation(String id) {}')
mc('resources.ResourceKey','class ResourceKey<T> {}')
mc('world.damagesource.DamageType','class DamageType {}')
mc('world.damagesource.DamageSource','class DamageSource {}')
mc('world.phys.Vec3','class Vec3 {public double f_82479_,f_82480_,f_82481_;public Vec3(double x,double y,double z){f_82479_=x;f_82480_=y;f_82481_=z;}}')
mc('world.phys.HitResult','class HitResult {public Vec3 v;public HitResult(Vec3 x){v=x;}public Vec3 m_82450_(){return v;}}')
mc('world.phys.AABB','class AABB {public double f_82288_,f_82289_,f_82290_,f_82291_,f_82292_,f_82293_;public AABB(double x,double z){f_82288_=x-.3;f_82289_=0;f_82290_=z-.3;f_82291_=x+.3;f_82292_=2;f_82293_=z+.3;}public AABB m_82400_(double d){return this;}}')
mc('world.level.Level','class Level {}')
mc('server.MinecraftServer','class MinecraftServer {}')
mc('server.level.ServerLevel','class ServerLevel extends net.minecraft.world.level.Level {public java.util.List<net.minecraft.world.entity.LivingEntity> mobs=new java.util.ArrayList<>(); public <T> java.util.List<T> m_6443_(Class<T> t,net.minecraft.world.phys.AABB b,java.util.function.Predicate<? super T> f){return mobs.stream().filter(t::isInstance).map(t::cast).filter(f).toList();}}')
mc('network.chat.Component','interface Component {static MutableComponent m_237113_(String s){return new MutableComponent(s);} String getString();}')
mc('network.chat.MutableComponent','record MutableComponent(String getString) implements Component {}')
mc('world.entity.Entity','''class Entity {
 public boolean removed,alive=true,immune,allied,spec;public double x,z;public net.minecraft.server.level.ServerLevel level;
 public java.util.UUID uuid=java.util.UUID.randomUUID();
 public boolean m_6084_(){return alive;}public boolean m_213877_(){return removed;}public boolean m_5833_(){return spec;}
 public java.util.UUID m_20148_(){return uuid;}public net.minecraft.world.level.Level m_9236_(){return level;}
 public boolean m_20147_(){return immune;} public boolean m_7307_(Entity e){return allied;}
 public float m_20270_(Entity e){return (float)Math.hypot(x-e.x,z-e.z);}
 public net.minecraft.world.phys.Vec3 m_20182_(){return new net.minecraft.world.phys.Vec3(x,0,z);}
 public net.minecraft.world.phys.AABB m_20191_(){return new net.minecraft.world.phys.AABB(x,z);}
 public net.minecraft.world.phys.Vec3 m_146892_(){return new net.minecraft.world.phys.Vec3(x,1.6,z);}
 public net.minecraft.world.phys.Vec3 m_20154_(){return new net.minecraft.world.phys.Vec3(0,0,1);}
 public net.minecraft.world.phys.HitResult m_19907_(double d,float f,boolean b){return new net.minecraft.world.phys.HitResult(new net.minecraft.world.phys.Vec3(x,1.6,Math.min(d,block)));}
 public double block=99;
 public float m_20206_(){return 2;}public net.minecraft.network.chat.Component m_5446_(){return net.minecraft.network.chat.Component.m_237113_("Target");}
}''')
mc('world.entity.LivingEntity','class LivingEntity extends Entity {public boolean sight=true;public boolean m_142582_(Entity m){return sight;}}')
mc('world.entity.Mob','class Mob extends LivingEntity {}')
mc('world.entity.OwnableEntity','interface OwnableEntity {}')
mc('world.entity.monster.Enemy','interface Enemy {}')
mc('world.entity.player.Player','class Player extends net.minecraft.world.entity.LivingEntity {}')
mc('server.level.ServerPlayer','class ServerPlayer extends net.minecraft.world.entity.player.Player {public boolean authorized=true;public String text;public ServerLevel m_284548_(){return level;} public void m_240418_(net.minecraft.network.chat.Component m,boolean b){text=m.getString();}}')
mc('client.player.LocalPlayer','class LocalPlayer extends net.minecraft.world.entity.player.Player {}')
mc('client.gui.screens.Screen','class Screen {}')
mc('client.Minecraft','class Minecraft {public net.minecraft.client.player.LocalPlayer f_91074_;public net.minecraft.client.gui.screens.Screen f_91080_;}')
put('com.mojang.blaze3d.platform.InputConstants','class InputConstants {public enum Type {KEYSYM}}')
mc('client.KeyMapping','class KeyMapping {public KeyMapping(String name,com.mojang.blaze3d.platform.InputConstants.Type t,int i,String cat){}public int clicks;public boolean down;public boolean m_90859_(){if(clicks>0){clicks--;return true;}return false;}public boolean m_90857_(){return down;}}')
put('org.joml.Vector3f','class Vector3f {public Vector3f(float x,float y,float z){}}')
mc('core.particles.ParticleOptions','interface ParticleOptions {}')
mc('core.particles.DustParticleOptions','class DustParticleOptions implements ParticleOptions {public DustParticleOptions(org.joml.Vector3f v,float f){}}')
mc('client.multiplayer.ClientLevel','class ClientLevel extends net.minecraft.world.level.Level {public long time; public long m_46467_(){return time;}}')
mc('client.model.geom.ModelPart','class ModelPart {public float f_104203_,f_104204_,f_104205_; public void m_104315_(ModelPart other){f_104203_=other.f_104203_;f_104204_=other.f_104204_;f_104205_=other.f_104205_;}}')
mc('client.model.PlayerModel','class PlayerModel<T> { '+''.join(f'public final net.minecraft.client.model.geom.ModelPart f_{i}_=new net.minecraft.client.model.geom.ModelPart();' for i in [102808,102811,102812,103374])+'}')
p=Path("stub/net/minecraft/world/entity/Entity.java")
p.write_text(p.read_text().replace("public boolean removed","public int m_19879_(){return 22;}public boolean removed"))
p.write_text(p.read_text().replace('public int m_19879_', 'public double f_19790_,f_19791_,f_19792_;public double m_20185_(){return x;}public double m_20186_(){return 0;}public double m_20189_(){return z;}public boolean sneak;public boolean m_6144_(){return sneak;}public int m_19879_'))
p=Path("stub/net/minecraft/client/multiplayer/ClientLevel.java")
p.write_text(p.read_text().replace('public long time;', 'public java.util.Map<Integer,net.minecraft.world.entity.Entity> map=new java.util.HashMap<>();public net.minecraft.world.entity.Entity m_6815_(int i){return map.get(i);}public long time;'))
put('com.mojang.blaze3d.vertex.PoseStack','class PoseStack {public static class Pose{}}')
mc('client.renderer.RenderType','class RenderType {}')
mc('nbt.Tag','interface Tag {}')
mc('nbt.CompoundTag','class CompoundTag implements Tag { public java.util.Map<String,Object> entries=new java.util.HashMap<>(); public CompoundTag m_128469_(String k){return (CompoundTag)entries.getOrDefault(k,new CompoundTag());} public String m_128461_(String k){return (String)entries.getOrDefault(k,"");}public void m_128359_(String k,String v){entries.put(k,v);}public Tag m_128365_(String k,Tag v){entries.put(k,v);return null;}}')
mc('world.entity.EntityType','class EntityType<T> {public String m_20675_(){return "entity.minecraft.zombie";}}')
mc('world.damagesource.DamageSource','class DamageSource {public net.minecraft.world.entity.Entity m_7639_(){return null;}}')
p=Path("stub/net/minecraft/world/entity/Entity.java")
p.write_text(p.read_text().replace("public boolean removed","public EntityType<?> m_6095_(){return new EntityType<>();}public net.minecraft.nbt.CompoundTag data=new net.minecraft.nbt.CompoundTag(); public net.minecraft.nbt.CompoundTag getPersistentData(){return data;} public boolean removed"))
def extend(n,body):
 p=Path('stub/net/minecraft',n.replace('.','/')+'.java')
 p.write_text(p.read_text().rstrip()[:-1]+body+'}')
extend("world.entity.Entity",''' public java.util.Set<String> tags=new java.util.HashSet<>();public java.util.Set<String> m_19880_(){return tags;}public boolean m_20049_(String s){return tags.add(s);} public void m_146870_(){removed=true;alive=false;}public void m_6034_(double a,double b,double c){x=a;z=c;}public float m_20205_(){return .6f;}
public boolean glow,hidden;public void m_146915_(boolean v){glow=v;}public void m_6842_(boolean v){hidden=v;}
public void m_20331_(boolean v){immune=v;}public void m_20225_(boolean v){}public void m_20242_(boolean v){}''')
extend("world.entity.Mob","public boolean noAI;public void m_21557_(boolean b){noAI=b;}")
extend("world.phys.AABB","public boolean down;public AABB m_82386_(double a,double b,double c){down=b<0;return this;}")
mc("world.entity.EntityType",'''class EntityType<T extends Entity>{public static class Zombie extends Mob implements net.minecraft.world.entity.monster.Enemy{}
 public String m_20675_(){return "entity.minecraft.zombie";}
 public static java.util.Optional<EntityType<?>> m_20632_(String s){return java.util.Optional.of(new EntityType<>());}
 public Entity m_20615_(net.minecraft.world.level.Level l){var m=new Zombie();m.level=(net.minecraft.server.level.ServerLevel)l;return m;}
}''')
extend("server.level.ServerLevel",'''public boolean reject,blocked,voidFloor;
public boolean m_45756_(net.minecraft.world.entity.Entity e,net.minecraft.world.phys.AABB b){return !blocked&&(!b.down||voidFloor);}
public boolean m_7967_(net.minecraft.world.entity.Entity e){if(reject)return false;mobs.add((net.minecraft.world.entity.LivingEntity)e);return true;}''')
mc('world.effect.MobEffect','class MobEffect {}')
mc('world.effect.MobEffects','class MobEffects {public static MobEffect f_19597_=new MobEffect();}')
mc('world.effect.MobEffectInstance','class MobEffectInstance {public MobEffectInstance(MobEffect m,int t,int a,boolean b,boolean c,boolean d){}}')
extend("world.entity.LivingEntity","public boolean m_7292_(net.minecraft.world.effect.MobEffectInstance d){return true;}")

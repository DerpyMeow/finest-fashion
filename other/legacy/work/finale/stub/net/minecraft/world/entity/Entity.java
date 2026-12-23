package net.minecraft.world.entity; public class Entity {
 public double f_19790_,f_19791_,f_19792_;public double m_20185_(){return x;}public double m_20186_(){return 0;}public double m_20189_(){return z;}public boolean sneak;public boolean m_6144_(){return sneak;}public int m_19879_(){return 22;}public EntityType<?> m_6095_(){return new EntityType<>();}public net.minecraft.nbt.CompoundTag data=new net.minecraft.nbt.CompoundTag(); public net.minecraft.nbt.CompoundTag getPersistentData(){return data;} public boolean removed,alive=true,immune,allied,spec;public double x,z;public net.minecraft.server.level.ServerLevel level;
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
 public java.util.Set<String> tags=new java.util.HashSet<>();public java.util.Set<String> m_19880_(){return tags;}public boolean m_20049_(String s){return tags.add(s);} public void m_146870_(){removed=true;alive=false;}public void m_6034_(double a,double b,double c){x=a;z=c;}public float m_20205_(){return .6f;}
public boolean glow,hidden;public void m_146915_(boolean v){glow=v;}public void m_6842_(boolean v){hidden=v;}
public void m_20331_(boolean v){immune=v;}public void m_20225_(boolean v){}public void m_20242_(boolean v){}}
package net.minecraft.world.entity; public class LivingEntity extends Entity{public boolean f_20911_,using,run,climb;public float f_20883_;public int f_20916_;public boolean block;public java.util.Map<EquipmentSlot,net.minecraft.world.item.ItemStack> worn=new java.util.HashMap<>();public double x,y,z;
 public double m_20185_(){return x;}public double m_20186_(){return y;}public double m_20189_(){return z;}
 public boolean m_20142_(){return run;} public boolean swim,glide;public boolean m_6067_(){return swim;}public boolean m_21255_(){return glide;}
 public boolean m_6147_(){return climb;}public boolean m_6117_(){return using;}public HumanoidArm m_5737_(){return HumanoidArm.RIGHT;}
 public net.minecraft.world.item.ItemStack main=new net.minecraft.world.item.ItemStack(),off=new net.minecraft.world.item.ItemStack();
 public boolean m_21254_(){return block;}public net.minecraft.world.item.ItemStack m_6844_(EquipmentSlot s){return worn.getOrDefault(s,new net.minecraft.world.item.ItemStack());}
 public net.minecraft.world.item.ItemStack m_21205_(){return main;}public net.minecraft.world.item.ItemStack m_21206_(){return off;}}
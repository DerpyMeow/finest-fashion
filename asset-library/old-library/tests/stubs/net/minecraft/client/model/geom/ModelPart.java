package net.minecraft.client.model.geom;
public class ModelPart{
 public boolean f_233556_;public float f_104200_,f_104201_,f_104202_,f_104203_,f_104204_,f_104205_;
 public void m_104299_(com.mojang.blaze3d.vertex.PoseStack s){
  if(!com.mojang.blaze3d.vertex.PoseStack.real)return;
  s.m_252880_(f_104200_/16,f_104201_/16,f_104202_/16);var q=new org.joml.Quaternionf().rotationZ(f_104205_);q.mul(new org.joml.Quaternionf().rotationY(f_104204_));q.mul(new org.joml.Quaternionf().rotationX(f_104203_));s.m_252781_(q);
 }
}

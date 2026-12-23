package net.minecraft.client.model.geom;
public class ModelPart{
    String name;
    public ModelPart(String n){name=n;}
    public void m_104299_(com.mojang.blaze3d.vertex.PoseStack ps){ps.part=new com.mojang.blaze3d.vertex.PoseStack.Pose(name);}
}
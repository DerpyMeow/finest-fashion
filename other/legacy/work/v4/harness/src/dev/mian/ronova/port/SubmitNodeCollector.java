package dev.mian.ronova.port;
public interface SubmitNodeCollector{
    interface CustomGeometryRenderer { void render(com.mojang.blaze3d.vertex.PoseStack.Pose p,VertexConsumer v); }
    void submitCustomGeometry(com.mojang.blaze3d.vertex.PoseStack ps,net.minecraft.client.renderer.RenderType type, CustomGeometryRenderer cb);
}
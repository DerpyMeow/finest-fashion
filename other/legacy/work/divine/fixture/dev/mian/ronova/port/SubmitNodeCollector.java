package dev.mian.ronova.port; public interface SubmitNodeCollector{
 interface CustomGeometryRenderer {void render(com.mojang.blaze3d.vertex.PoseStack.Pose ps,VertexConsumer v);}
 default SubmitNodeCollector order(int i){return this;}
 default void submitCustomGeometry(com.mojang.blaze3d.vertex.PoseStack p,net.minecraft.client.renderer.RenderType t,CustomGeometryRenderer r){r.render(null,new VertexConsumer(){});}
}
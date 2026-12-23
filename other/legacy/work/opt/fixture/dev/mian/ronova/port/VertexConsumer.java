package dev.mian.ronova.port; public interface VertexConsumer {
 default VertexConsumer addVertex(com.mojang.blaze3d.vertex.PoseStack.Pose p,float x,float y,float z){if(!(Math.abs(x)+Math.abs(y)+Math.abs(z)<30))throw new AssertionError("coordinates");return this;}
 default VertexConsumer setLight(int l){return this;} default VertexConsumer setOverlay(int o){return this;}
 default VertexConsumer setUv(float u,float v){return this;} default VertexConsumer setColor(int r,int g,int b,int a){if(a<0||a>255)throw new Error();return this;}
 default VertexConsumer setNormal(com.mojang.blaze3d.vertex.PoseStack.Pose p,float x,float y,float z){return this;}
}
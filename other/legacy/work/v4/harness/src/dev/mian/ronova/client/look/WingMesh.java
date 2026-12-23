package dev.mian.ronova.client.look;
public class WingMesh{
    public static int calls;
    public static WingMesh customWings(){return new WingMesh();}
    public void render(String group,com.mojang.blaze3d.vertex.PoseStack.Pose ps,dev.mian.ronova.port.VertexConsumer v,int light,int ov,int tint,boolean mirror){
        if(!ps.key.equals(group)||light!=122||ov!=123||tint!=124||mirror)throw new AssertionError(group);
        calls++;
    }
}
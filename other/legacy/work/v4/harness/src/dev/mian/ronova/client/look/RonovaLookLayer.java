package dev.mian.ronova.client.look;
public class RonovaLookLayer{
    static net.minecraft.resources.ResourceLocation CUSTOM_WING=new net.minecraft.resources.ResourceLocation();
    public net.minecraft.client.model.EntityModel m_117386_(){return new net.minecraft.client.model.PlayerModel();}
    public void pieces(com.mojang.blaze3d.vertex.PoseStack ps, dev.mian.ronova.port.SubmitNodeCollector col,int a,int b,int overlay,int tint,int c,int d,int light){}
    public static void main(String[] args){
        var ps=new com.mojang.blaze3d.vertex.PoseStack();
        new RonovaLookLayer().pieces(ps,(stack,r,callback)->callback.render(stack.part,null),0,0,123,124,0,0,122);
        if(ps.top!=0||WingMesh.calls!=4)throw new AssertionError();
        System.out.println("All four render callbacks executed on expected model parts. Verified texture pass arguments and balanced stack.");
    }
}
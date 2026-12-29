package dev.finestfashion;

import com.mojang.blaze3d.vertex.PoseStack;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.layers.*;
import net.minecraft.client.renderer.entity.player.PlayerRenderer;
import net.minecraftforge.fml.util.ObfuscationReflectionHelper;

/**
 * The game's own layers beside an outfit. Its armor rests, because the armor is then cut for the gown.
 * Things in the hands, wings and capes follow the frame of the upper body. Without an outfit all of them draw as ever.
 */
final class Plain extends RenderLayer<AbstractClientPlayer,PlayerModel<AbstractClientPlayer>> {
    private final RenderLayer<AbstractClientPlayer,PlayerModel<AbstractClientPlayer>> layer;private final boolean rests;
    private Plain(PlayerRenderer r,RenderLayer<AbstractClientPlayer,PlayerModel<AbstractClientPlayer>> layer,boolean rests){super(r);this.layer=layer;this.rests=rests;}
    static void guard(PlayerRenderer renderer){
        try{
            List<RenderLayer<AbstractClientPlayer,PlayerModel<AbstractClientPlayer>>> all=ObfuscationReflectionHelper.getPrivateValue(LivingEntityRenderer.class,renderer,"f_115291_");
            for(int i=0;i<all.size();i++){
                var l=all.get(i);
                if(l instanceof HumanoidArmorLayer)all.set(i,new Plain(renderer,l,true));
                else if(l instanceof ItemInHandLayer||l instanceof ElytraLayer||l instanceof CapeLayer||l instanceof CustomHeadLayer||l instanceof ParrotOnShoulderLayer)all.set(i,new Plain(renderer,l,false));
            }
        }catch(RuntimeException e){System.err.println("Finest Fashion: the vanilla armor stays visible, "+e);}
    }
    @Override public void m_6494_(PoseStack stack,MultiBufferSource buffers,int light,AbstractClientPlayer who,float stride,float speed,float partial,float time,float yaw,float pitch){
        Avatar a=Avatar.of(who);
        if(a==null||!a.dressed()||who.m_5833_()){layer.m_6494_(stack,buffers,light,who,stride,speed,partial,time,yaw,pitch);return;}
        if(rests)return;
        a.actor.of(who);a.gait.sample(a,partial,time);
        if(!a.gait.live){layer.m_6494_(stack,buffers,light,who,stride,speed,partial,time,yaw,pitch);return;}
        PlayerModel<AbstractClientPlayer> m=m_117386_();
        stack.m_85836_();Gait.grow(stack,a);a.gait.body(stack);
        if(layer instanceof CustomHeadLayer)a.gait.head(stack,m.f_102808_.f_104200_,m.f_102808_.f_104201_,m.f_102808_.f_104202_);
        // Both arms at once, so each needs a place to keep its own angles.
        float lx=m.f_102812_.f_104203_,ly=m.f_102812_.f_104204_,lz=m.f_102812_.f_104205_,rx=m.f_102811_.f_104203_,ry=m.f_102811_.f_104204_,rz=m.f_102811_.f_104205_;
        try{
            a.gait.carry(m.f_102812_,0);a.gait.carry(m.f_102811_,1);
            if((layer instanceof ElytraLayer||layer instanceof CapeLayer)&&a.gait.wings>0){
                float k=a.gait.wings;stack.m_252880_(0,0,(2+k*(a.gait.wingsFrom-1))/16);stack.m_252781_(new org.joml.Quaternionf().rotationX(k*(a.gait.wingsTurn-(layer instanceof ElytraLayer?who.f_108542_:.10f))));stack.m_252880_(0,0,-2/16f);
            }
            layer.m_6494_(stack,buffers,light,who,stride,speed,partial,time,yaw,pitch);
        }finally{
            m.f_102812_.f_104203_=lx;m.f_102812_.f_104204_=ly;m.f_102812_.f_104205_=lz;m.f_102811_.f_104203_=rx;m.f_102811_.f_104204_=ry;m.f_102811_.f_104205_=rz;stack.m_85849_();
        }
    }
}

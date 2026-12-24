package dev.finestfashion;

import com.mojang.blaze3d.vertex.PoseStack;
import java.util.List;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.layers.*;
import net.minecraft.client.renderer.entity.player.PlayerRenderer;
import net.minecraftforge.fml.util.ObfuscationReflectionHelper;

/** The game's own armor layer. It rests while somebody wears an outfit, because the armor is then cut for the gown. */
final class Plain extends RenderLayer<AbstractClientPlayer,PlayerModel<AbstractClientPlayer>> {
    private final RenderLayer<AbstractClientPlayer,PlayerModel<AbstractClientPlayer>> armor;
    private Plain(PlayerRenderer r,RenderLayer<AbstractClientPlayer,PlayerModel<AbstractClientPlayer>> armor){super(r);this.armor=armor;}
    static void guard(PlayerRenderer renderer){
        try{
            List<RenderLayer<AbstractClientPlayer,PlayerModel<AbstractClientPlayer>>> all=ObfuscationReflectionHelper.getPrivateValue(LivingEntityRenderer.class,renderer,"f_115291_");
            for(int i=0;i<all.size();i++)if(all.get(i) instanceof HumanoidArmorLayer)all.set(i,new Plain(renderer,all.get(i)));
        }catch(RuntimeException e){System.err.println("Finest Fashion: the vanilla armor stays visible, "+e);}
    }
    @Override public void m_6494_(PoseStack stack,MultiBufferSource buffers,int light,AbstractClientPlayer who,float stride,float speed,float partial,float time,float yaw,float pitch){
        Avatar a=Avatar.of(who);
        if(a==null||!a.dressed()||who.m_5833_())armor.m_6494_(stack,buffers,light,who,stride,speed,partial,time,yaw,pitch);
    }
}

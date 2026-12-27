package net.minecraftforge.client.event;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.world.entity.HumanoidArm;
public class RenderArmEvent{
 final PoseStack s;final MultiBufferSource b;final int l;final AbstractClientPlayer p;final HumanoidArm a;boolean c;
 public RenderArmEvent(PoseStack s,MultiBufferSource b,int l,AbstractClientPlayer p,HumanoidArm a){this.s=s;this.b=b;this.l=l;this.p=p;this.a=a;}
 public HumanoidArm getArm(){return a;}public PoseStack getPoseStack(){return s;}public MultiBufferSource getMultiBufferSource(){return b;}
 public int getPackedLight(){return l;}public AbstractClientPlayer getPlayer(){return p;}
 public void setCanceled(boolean v){c=v;}public boolean isCanceled(){return c;}
}

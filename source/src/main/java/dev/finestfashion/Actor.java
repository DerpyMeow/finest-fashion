package dev.finestfashion;

import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.world.entity.HumanoidArm;

/** What the clothes need to know about whoever wears them: a player, a mannequin or the figure in the salon. */
class Actor {
    AbstractClientPlayer player;
    double x,y,z;float yaw;int age;
    boolean riding,mounted,crouching,swimming,gliding,sprinting,ground=true,climbing,right=true,busy,wet,fighting;
    /** Whether the left and the right hand are empty. */
    final boolean[] free={true,true};
    /** An item in use, and whether it is a shield, food, a bow. */
    boolean using;
    /** Folded elytra or a cape on the back. */
    boolean wings;
    /** An empty fist strikes, and how far the blow has come. Only a player strikes; swing is set by hand for a figure. */
    boolean punch;float swing;
    /** The free hand that carries a fan: 1 left, -1 right, 0 none. */
    int hand(){
        int primary=right?-1:1;
        if(free[right?1:0])return primary;
        return free[right?0:1]?-primary:0;
    }
    boolean empty(){return free[0]&&free[1];}
    /** The way her body is drawn. On a living seat that is the way of the seat, as the game does it, and not her own. */
    float drawn(){
        if(player==null||!(player.m_20202_() instanceof net.minecraft.world.entity.LivingEntity seat))return yaw;
        float head=player.f_20885_,off=(head-seat.f_20883_)%360;if(off>180)off-=360;if(off<-180)off+=360;off=Math.max(-85,Math.min(85,off));
        return head-off+(off*off>2500?off*.2f:0);
    }
    Actor of(AbstractClientPlayer p){
        player=p;x=p.m_20185_();y=p.m_20186_();z=p.m_20189_();yaw=p.f_20883_;age=p.f_19797_;
        riding=p.m_20159_();mounted=saddled(p.m_20202_());crouching=p.m_6047_();swimming=p.m_6067_();gliding=p.m_21255_();sprinting=p.m_20142_();ground=p.m_20096_();climbing=p.m_6147_();wet=p.m_20069_();
        right=p.m_5737_()==HumanoidArm.RIGHT;boolean main=p.m_21205_().m_41619_(),off=p.m_21206_().m_41619_();
        free[0]=right?off:main;free[1]=right?main:off;using=p.m_6117_();punch=p.f_20911_&&main&&p.f_20912_==net.minecraft.world.InteractionHand.MAIN_HAND;busy=busy(p);
        wings=p.m_6844_(net.minecraft.world.entity.EquipmentSlot.CHEST).m_41720_() instanceof net.minecraft.world.item.ElytraItem||p.m_108555_()&&p.m_36170_(net.minecraft.world.entity.player.PlayerModelPart.CAPE)&&p.m_108561_()!=null;
        fighting=p.f_20916_>0||p.f_20911_&&armed(p.m_21205_())||p.m_21254_();
        return this;
    }
    /** On the back of an animal rather than on a seat. */
    static boolean saddled(net.minecraft.world.entity.Entity e){return e instanceof net.minecraft.world.entity.LivingEntity&&!(e instanceof net.minecraft.world.entity.player.Player);}
    private static boolean armed(net.minecraft.world.item.ItemStack s){return s.m_41720_() instanceof net.minecraft.world.item.SwordItem||s.m_41720_() instanceof net.minecraft.world.item.AxeItem||s.m_41720_() instanceof net.minecraft.world.item.TridentItem;}
    static boolean busy(AbstractClientPlayer p){
        if(p.f_20911_||p.m_6117_())return true;
        if(p!=Minecraft.m_91087_().f_91074_)return false;
        var o=Minecraft.m_91087_().f_91066_;
        return o.f_92096_.m_90857_()||o.f_92095_.m_90857_();
    }
}

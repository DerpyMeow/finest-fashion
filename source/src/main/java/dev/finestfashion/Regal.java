package dev.finestfashion;

import java.util.UUID;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ComputeFovModifierEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * The regal walk: a slow procession at a pace of its own, in blocks a second. The server keeps whether it is on and how fast it is, and slows the
 * player with one modifier under a number that belongs to nobody else. Only that one is ever taken away again, so potions, armor and other mods
 * keep what they gave. Sprinting ends the walk. Flying, gliding, swimming and riding only pause it.
 */
final class Regal {
    private Regal(){}
    static final UUID ID=UUID.fromString("6f1d2c1a-7b0e-4c55-9a53-2f6c0f0d5e81");
    /** Hundredths of a block a second. */
    static final int LEAST=20,MOST=200,USUAL=68;
    /** Added to the pace in a message while she walks like this. */
    static final int ON=1000;
    /** What a plain walk covers in a second, for each unit of the game's movement speed. */
    static final double UNIT=43.17;
    static int pace(int n){return Math.max(LEAST,Math.min(MOST,n));}
    /** Pace and switch as one number. */
    static int code(Trunk t){return (t.regal?ON:0)+t.pace;}

    /** A wish of a player, or what the others are told. */
    static void set(Trunk t,int code){t.regal=code>=ON;t.pace=pace(code%ON);}
    /** How much slower she has to be, so that everything else that changes her speed together with this gives the pace. */
    static double share(double without,int pace){return without<=1e-6?0:Math.max(-1,Math.min(0,pace/100.0/UNIT/without-1));}
    static boolean paused(ServerPlayer p){return p.m_150110_().f_35935_||p.m_21255_()||p.m_6069_()||p.m_20069_()||p.m_20159_()||p.m_5833_();}

    static void serve(ServerPlayer p){
        Trunk t=Chronicle.of(p.f_8924_).find(p.m_20148_());
        if(t!=null&&t.regal&&p.m_20142_()){t.regal=false;Chronicle.of(p.f_8924_).m_77762_();Mail.regal(p,t,true);}
        var speed=p.m_21051_(Attributes.f_22279_);if(speed==null)return;
        var mine=speed.m_22111_(ID);
        if(t==null||!t.regal||t.worn.isEmpty()||paused(p)){if(mine!=null)speed.m_22120_(ID);return;}
        double now=mine==null?0:mine.m_22218_(),all=speed.m_22135_(),want=share(now<=-1?all:all/(1+now),t.pace);
        if(mine!=null&&Math.abs(want-now)<.002)return;
        if(mine!=null)speed.m_22120_(ID);
        speed.m_22118_(new AttributeModifier(ID,"Finest Fashion regal walk",want,AttributeModifier.Operation.MULTIPLY_TOTAL));
    }
    @Mod.EventBusSubscriber(modid="finest_fashion")
    static final class Court {
        @SubscribeEvent public static void tick(TickEvent.PlayerTickEvent e){if(e.phase==TickEvent.Phase.END&&e.player instanceof ServerPlayer p)serve(p);}
    }
    /** The game narrows the view of a slow player as if she looked through a spyglass. Our share of that is taken out. */
    @Mod.EventBusSubscriber(modid="finest_fashion",value=Dist.CLIENT)
    static final class View {
        @SubscribeEvent public static void open(ComputeFovModifierEvent e){
            var p=e.getPlayer();var speed=((LivingEntity)p).m_21051_(Attributes.f_22279_);var mine=speed==null?null:speed.m_22111_(ID);if(mine==null||mine.m_22218_()<=-1)return;
            float walk=p.m_150110_().m_35947_(),old=e.getFovModifier();if(walk<=0||old<=0)return;double v=speed.m_22135_();
            float now=(float)(old*(v/(1+mine.m_22218_())/walk+1)/(v/walk+1)),effect=Math.abs(old-1)<1e-4f?1:(e.getNewFovModifier()-1)/(old-1);
            e.setNewFovModifier(1+(now-1)*Math.max(0,Math.min(1,effect)));
        }
    }
}

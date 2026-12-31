package dev.finestfashion;

import java.util.*;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.*;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.*;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import org.joml.*;

/**
 * Veils and other sheer cloth in the world. Whatever is drawn after a veil and stands behind it would be missing in the picture: a boat, animals,
 * water, clouds. So sheer cloth waits until all of that is there, the farthest first. Behind a window or under water it has to be drawn before
 * the pane, so there it only waits for the figures and chests.
 */
@Mod.EventBusSubscriber(modid="finest_fashion",value=Dist.CLIENT)
final class Haze {
    private Haze(){}
    private record Cloth(double far,boolean open,Matrix4f from,Runnable draw){}
    private static final ArrayList<Cloth> waiting=new ArrayList<>();
    private static final ArrayDeque<BufferBuilder> shelf=new ArrayDeque<>();
    /** From the sky to the last figure of a frame. Anywhere else, as in a menu, sheer cloth is drawn at once. */
    private static boolean open;
    /** Another mod may leave out the last step of a frame. Then nothing waits for it any more. */
    private static boolean last=true;
    private static final Matrix4f view=new Matrix4f();
    @SubscribeEvent public static void stage(RenderLevelStageEvent e){
        var s=e.getStage();
        if(s==RenderLevelStageEvent.Stage.AFTER_SKY){
            if(!waiting.isEmpty()){last=false;waiting.clear();}
            open=true;view.set(e.getPoseStack().m_85850_().m_252922_()).setTranslation(0,0,0).invert();
        }else if(s==RenderLevelStageEvent.Stage.AFTER_ENTITIES)open=false;
        else if(s==RenderLevelStageEvent.Stage.AFTER_BLOCK_ENTITIES)draw(false);
        else if(s==RenderLevelStageEvent.Stage.AFTER_WEATHER)draw(true);
    }
    private static void draw(boolean all){
        if(waiting.isEmpty())return;
        waiting.sort(Comparator.comparingDouble(c->-c.far));
        for(var i=waiting.iterator();i.hasNext();){Cloth c=i.next();if(!all&&c.open)continue;i.remove();
            // Particles and clouds are drawn with the camera in another place of the calculation.
            var s=RenderSystem.getModelViewStack();s.m_85836_();s.m_166856_();s.m_252931_(c.from);RenderSystem.applyModelViewMatrix();
            try{c.draw.run();}finally{s.m_85849_();RenderSystem.applyModelViewMatrix();}
        }
    }
    static boolean waits(){return open&&Weave.ready();}
    /** Puts something off that hangs at this place, seen from the camera. */
    static void put(Matrix4f at,Runnable draw){Vector3f p=at.getTranslation(new Vector3f());put(p,clear(p),draw);}
    private static void put(Vector3f p,boolean clear,Runnable draw){waiting.add(new Cloth(p.lengthSquared(),clear,new Matrix4f(RenderSystem.getModelViewMatrix()),draw));}
    /** Whether nothing stands between the camera and this place, no water either. */
    private static boolean clear(Vector3f p){
        var mc=Minecraft.m_91087_();if(!last||mc.f_91073_==null||mc.f_91074_==null)return false;
        Vector3f w=view.transformPosition(p,new Vector3f());Vec3 eye=mc.f_91063_.m_109153_().m_90583_();
        return mc.f_91073_.m_45547_(new ClipContext(eye,eye.m_82520_(w.x,w.y,w.z),ClipContext.Block.OUTLINE,ClipContext.Fluid.ANY,mc.f_91074_)).m_6662_()==HitResult.Type.MISS;
    }
    /** The sheer cloth of one figure, or null if it is drawn at once. The glowing outline of a figure has a source of its own and keeps it. */
    static MultiBufferSource of(PoseStack.Pose root,MultiBufferSource buffers){
        if(!waits()||buffers!=Minecraft.m_91087_().m_91269_().m_110104_())return null;
        Vector3f p=root.m_252922_().getTranslation(new Vector3f());boolean clear=clear(p);
        return type->{
            BufferBuilder paper=shelf.isEmpty()?new BufferBuilder(1<<16):shelf.pop();paper.m_166779_(type.m_173186_(),type.m_110508_());
            put(p,clear,()->{type.m_276775_(paper,RenderSystem.getVertexSorting());shelf.push(paper);});return paper;
        };
    }
}

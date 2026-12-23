package dev.mian.ronova.client.look;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.client.model.PlayerModel;
import dev.mian.ronova.port.*;
import dev.mian.ronova.client.fx.FxTypes;
import java.util.*;
import static java.lang.Math.*;

/** Per-player render state. Visual offset only, in sixteenths of a block. */
public final class Presence {
    static final Map<Integer,Presence> actors=new LinkedHashMap<>();
    static final Presence neutral=new Presence();
    static Presence active=neutral;
    static {neutral.age=9; neutral.spread=1; neutral.power=.25;}
    double age,clock,still,move,air,hover,spread,power,cast,turn,bank,lift,burst,landing=9;
    double x,y,z,yaw,vertical,groundTime,stepClock,phase,elapsed;
    boolean first=true,restraint,free,ground,water,glide,sounded,enabled;
    int foot;
    double last=-1;
    final double[] px=new double[5],py=new double[5],pz=new double[5],stamp={-50,-50,-50,-50,-50};
    static double sat(double f){return min(1,max(0,f));}
    static double ease(double f){f=sat(f);return f*f*(3-2*f);}
    static double mix(double a,double b,double dt,double rate){return a+(b-a)*(-expm1(-rate*dt));}
    public static void clear(){ actors.clear();active=neutral;Fast.clear(); }
    public static void grant(int id){actors.remove(id);}
    public static void start(LivingEntityRenderState base,LivingEntity who,PoseStack stack){
        if(!(base instanceof AvatarRenderState a))return;
        if(!RonovaLook.isRonova(a)||!LookMode.full(who)||!RonovaStyle.of(who).celestial()){
            actors.remove(a.id);return;
        }
        Presence p=actors.get(a.id);
        if(p==null||a.ageInTicks+2<p.last){
            if(actors.size()>=96)actors.remove(actors.keySet().iterator().next());
            p=new Presence();actors.put(a.id,p);p.phase=(a.id*.618033989%1)*2*PI;
        }
        boolean flying=who instanceof Player player && player.m_150110_().f_35935_;
        p.sample(a,who.m_20096_(),flying);
        if(p.enabled)stack.m_252880_(0,(float)(p.lift/16),0);
    }
    void sample(AvatarRenderState a,boolean grounded,boolean flying){
        double now=a.ageInTicks;
        if(!first && now<=last && now>=last-1)return;
        double gap=first?0:(now-last)*.05;
        double dt=min(.12,max(0,gap));
        boolean cut=first||gap>.6||abs(x-a.x)+abs(z-a.z)+abs(y-a.y)>6;
        if(cut){Arrays.fill(stamp,-50);turn=bank=vertical=0;landing=9;}
        double speed=cut||dt<.00001?0:hypot(a.x-x,a.z-z)/dt;
        double yawVel=cut||dt<.00001?0:IEEEremainder(a.bodyRot-yaw,360)/dt;
        double vy=cut||dt<.00001?0:(a.y-y)/dt;
        last=now;elapsed=now*.05; clock=elapsed+phase;
        if(!first)age+=max(gap,0);
        boolean onFloor=grounded&&!flying&&!a.isFallFlying;
        boolean landingNow=!cut&&!ground&&onFloor&&air>.24;
        if(landingNow)landing=0;else landing+=max(gap,0);
        ground=onFloor;water=a.isInWater;glide=a.isFallFlying;
        enabled=!(a.isPassenger||a.isVisuallySwimming||a.isAutoSpinAttack||a.isBaby||a.isSpectator||a.isInvisible||a.deathTime>0||a.isUpsideDown||a.isCrouching);
        free=!a.isUsingItem&&!glide&&!water;
        restraint=!free||!enabled;
        double gait=sat(max(a.walkAnimationSpeed*1.55,speed/4.2));
        if(!ground)gait=sat(speed/6);
        move=cut?gait:mix(move,gait,dt,gait>move?9:5.4);
        if(move>.125||!ground||!enabled||water)still=0;else still+=dt;
        groundTime=ground?groundTime+dt:0;
        air=mix(air,ground?0:1,dt,ground?7:4.7);
        turn=mix(turn,max(-1,min(1,yawVel/240)),dt,7.2);
        bank=mix(bank,turn,dt,4.4);
        vertical=mix(vertical,max(-1,min(1,vy/7)),dt,6);
        cast=max(0,cast-dt);
        double surge=ease((age-.38)/1.05)*(1-ease((age-2.34)/1.43));
        double open=ease((age-.65)/1.83);
        burst=surge;
        double hoverGoal=ground?(water?0:max(ease((still-.74)/1.15),surge*(1-move))):0;
        hover=mix(hover,hoverGoal,dt,hoverGoal>hover?3.4:9.3);
        double target=max(surge,max(ease(cast/.45),air*(.53+.47*move)));
        power=mix(power,target,dt,target>power?6.3:2.6);
        spread=open*(.5+.37*max(hover,air)+.24*power+.16*surge+.09*move);
        if(!enabled){hover=0;lift=0;spread=.49;}
        else lift=hover*(2.28+.46*sin(clock*1.38)+.13*sin(clock*2.76+.64)+1.52*surge)
                  +.34*air*(1+sin(clock*1.48))*(ground?0:1)*(glide?0:1);
        if(ground&&water)lift=0;
        x=a.x;y=a.y;z=a.z;yaw=a.bodyRot;
        if(enabled&&ground&&move>.18&&hover<.24){
            stepClock+=dt*(.67+move*2.37);
            if(stepClock>=1){
                stepClock-=1;int k=foot%5;double off=((foot++&1)==0?.119:-.119);
                px[k]=x+cos(toRadians(yaw))*off;pz[k]=z+sin(toRadians(yaw))*off;
                py[k]=y;stamp[k]=elapsed;
            }
        }
        first=false;
    }
    public static void pose(LivingEntity who,PlayerModel<?> m){
        Presence p=actors.get(who.m_19879_());
        if(p==null||!p.enabled||p.restraint)return;
        p.shape(m);
    }
    void shape(PlayerModel<?> m){
        double relax=max(hover,air),b=sin(clock*1.49),s=ease((age-.16)/1.65);
        double opening=.065+.10*relax+.17*burst+.053*power;
        for(int i=0;i<2;i++){
            int sign=i==0?-1:1;
            var arm=i==0?m.f_102811_:m.f_102812_;
            var leg=i==0?m.f_102813_:m.f_102814_;
            // Leave action poses alone, including extended arms and shield use.
            if(abs(arm.f_104203_)<1.26 && abs(arm.f_104204_)<.28 && abs(arm.f_104205_)<.48){
                double swing=.51-.39*relax;
                arm.f_104203_+=(float)(s*((swing-1)*arm.f_104203_+.11*relax+.031*b+.28*air*move-.073*turn*sign));
                arm.f_104205_+=(float)(s*sign*(opening+.025*sin(clock*1.2+.36*sign)));
            }
            if(abs(leg.f_104203_)<1.67){
                leg.f_104203_+=(float)(s*((-.18-.72*relax)*leg.f_104203_+relax*(.06+.095*sign+.027*cos(clock*1.18+sign))+.36*air*move));
                leg.f_104205_+=(float)(s*sign*.024*relax);
            }
        }
        m.f_102810_.f_104203_+=(float)(s*(.012*b+.16*air*move+.061*exp(-landing*5)*sin(landing*9)));
        m.f_102808_.f_104203_+=(float)(s*(.013*cos(clock*1.49)-.026*relax));
    }
    public static void casting(boolean yes,LivingEntity who){
        if(yes){Presence p=actors.get(who.m_19879_());if(p!=null)p.cast=1.27;}
    }
    public static void layer(AvatarRenderState a,RonovaStyle style,PoseStack ps,SubmitNodeCollector out){
        Fast.begin(style.celestial(),a.distanceToCameraSq);
        active=style.celestial()?actors.getOrDefault(a.id,neutral):neutral;
        Presence p=active;
        if(!p.enabled||p==neutral||FxTypes.shadowPass())return;
        if(!p.sounded&&p.age>.54){
            p.sounded=true;
            if(p.age<1.1 && a.distanceToCameraSq<24*24)Aether.chime(a);
        }
        if(!p.glide&&a.distanceToCameraSq<64*64)Aether.emit(p,ps,out,a.distanceToCameraSq);
    }
}

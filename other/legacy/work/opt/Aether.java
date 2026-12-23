package dev.mian.ronova.client.look;

import dev.mian.ronova.Ronova;
import dev.mian.ronova.client.fx.FxTypes;
import dev.mian.ronova.client.fx.Sfx;
import dev.mian.ronova.port.*;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.phys.Vec3;
import static java.lang.Math.*;
import static dev.mian.ronova.client.look.Presence.*;

/** Single additive layer. No world modifications or persistent particles. */
final class Aether {
    private static final ResourceLocation sheet=Ronova.id("textures/entity/celestial/vesper.png");
    private static final SoundEvent note=SoundEvent.m_262824_(Ronova.id("celestial_unfold"));
    static final int SUN=0xffd794,ICE=0xa0ddff,WHITE=0xfff3cd;
    final PoseStack.Pose pose;
    final VertexConsumer pen;
    Aether(PoseStack.Pose ps,VertexConsumer v){pose=ps;pen=v;}
    static void chime(AvatarRenderState a){
        Sfx.at(note,new Vec3(a.x,a.y+1.42,a.z),.31f,1f);
    }
    static void emit(Presence p,PoseStack ps,SubmitNodeCollector out,double d2){
        out.order(3).submitCustomGeometry(ps,FxTypes.glowAdd(sheet),(pose,v)->new Aether(pose,v).draw(p,d2));
    }
    void vertex(double x,double y,double z,double u,double v,int rgb,double a){
        pen.addVertex(pose,(float)(x/16),(float)(y/16),(float)(z/16))
           .setColor((rgb>>16)&255,(rgb>>8)&255,rgb&255,(int)(255*sat(a)))
           .setUv((float)u,(float)v).setOverlay(655360).setLight(15728880).setNormal(pose,0,0,-1);
    }
    void plane(double x,double y,double z,double r,double h,double angle,int slot,int c,double a){
        double dx=cos(angle)*r,dz=sin(angle)*r;
        double l=(slot+.004)/4,u=(slot+.996)/4;
        vertex(x-dx,y-h,z-dz,l,0,c,a);vertex(x-dx,y+h,z-dz,l,1,c,a);
        vertex(x+dx,y+h,z+dz,u,1,c,a);vertex(x+dx,y-h,z+dz,u,0,c,a);
    }
    void star(double x,double y,double z,double scale,int c,double a,boolean sharp){
        if(a<.014)return;
        plane(x,y,z,scale,scale*(sharp?1.31:1),0,sharp?0:1,c,a);
        plane(x,y,z,scale,scale*(sharp?1.31:1),PI/2,sharp?0:1,c,a*.77);
    }
    void floor(double x,double y,double z,double size,double yaw,int slot,int c,double a){
        if(a<.009)return;
        double r=cos(yaw)*size,d=sin(yaw)*size;
        double l=(slot+.004)/4,u=(slot+.996)/4;
        vertex(x-r+d,y,z-d-r,l,0,c,a);vertex(x+r+d,y,z+d-r,u,0,c,a);
        vertex(x+r-d,y,z+d+r,u,1,c,a);vertex(x-r-d,y,z-d+r,l,1,c,a);
    }
    void draw(Presence p,double d2){
        double t=p.clock,pulse=p.power, reveal=ease(p.age/.7),s=p.burst;
        double floorY=24+p.lift-.17;
        boolean close=d2<28*28;
        // Gold dust suspended under the crest and along the outside of the hair.
        int count=Fast.quality==0?(close?17:7):Fast.quality==2?(close?5:0):(close?12:4);
        for(int i=0;i<count;i++){
            double progress=t*(.11+.028*(i%4))+.61803399*i;
            double h=progress-Math.floor(progress),a=sin(h*PI);
            double phi=i*2.39996+.39*t+.29*sin(t*.8+i);
            double radius=9.3+(i%5)*2.22+4*sin(h*PI)+pulse*3;
            double x=radius*cos(phi),z=6+radius*sin(phi);
            double y=-10+33*h;
            if(z<0 && y<1 && abs(x)<8)continue;
            double glint=pow(max(0,cos(t*2.13+4.04*i)),6);
            star(x,y,z,.52+.65*glint+.39*pulse,i%5==1?ICE:SUN,
                reveal*a*a*(.21+.19*pulse+.47*glint),i%3==0);
        }
        for(int i=0;i<3;i++){
            double phi=2.0944*i+.58*t;
            star(8.25*cos(phi),-14.91+1.43*sin(phi),1+4*sin(phi),.98+.57*s,
                 WHITE,reveal*(.31+.25*cos(phi)*cos(phi)+.22*s),true);
        }
        // The corona sweeps outward once. The moving lights trace the opening wings.
        double k=ease((p.age-.6)/1.98);
        if(k>0&&k<1){
            for(int i=0;i<2;i++){
                int side=i==0?1:-1;
                for(int j=0;j<6;j++){
                    double f=max(0,k-j*.035);
                    star(side*(10+33*f),5-11*f+1.5*sin(4*PI*f),5+6*f,
                         j==0?3.8:1.04,SUN,sin(k*PI)*(1-j*.13),j==0);
                }
            }
        }
        if(p.age<4){
            double v=sat((p.age-1.6)/2.16);
            floor(0,8+14*v,2,7+33*ease(v),t*.3,2,SUN,.69*sin(v*PI));
            if(p.ground)floor(0,floorY,0,8+29*ease(v),-t*.3,2,WHITE,.83*sin(PI*v));
        }
        if(close&&p.ground){
            double light=p.hover*(.44+.07*sin(1.51*t))+.28*s;
            floor(0,floorY,0,13.7,0,1,SUN,light*.68);
            floor(0,floorY-.023,0,9+.61*sin(1.51*t),t*.216,2,WHITE,light);
            if(p.landing<1.02){
                double h=p.landing/1.02;
                floor(0,floorY,0,3+13*(1-pow(1-h,2)),t*.05,2,p.water?ICE:SUN,.61*sin(PI*h));
            }
        }
        if(!close)return;
        double ang=toRadians(p.yaw),co=cos(ang),si=sin(ang);
        for(int i=0;i<p.stamp.length;i++){
            double u=(p.elapsed-p.stamp[i])/.91;
            if(u<0||u>1||abs(p.py[i]-p.y)>.38) continue;
            double dx=(p.px[i]-p.x)*16,dz=(p.pz[i]-p.z)*16;
            double x=-co*dx-si*dz,z=si*dx-co*dz,y=floorY+16*(p.y-p.py[i]);
            floor(x,y,z,3.6+u*2.42,ang,3,SUN,.59*pow(1-u,1.4));
            star(x+.6*sin(7*u+i),y-4.2*u,z,.7,WHITE,.48*sin(PI*u),false);
        }
        if(p.water){
            double cycle=t*.52-Math.floor(t*.52);
            floor(0,15,0,6+14*cycle,t*.15,2,ICE,.39*sin(PI*cycle));
        }
        // Short, tapering filaments in the wake of flight.
        if(Fast.quality!=2&&p.air*p.move>.055)for(int side:new int[]{-1,1})for(int j=0;j<8;j++){
            double u=j/7.,drift=sin(2*t-2.7*u+side);
            star(side*(12+6*u)+drift,12+4*u-3*p.air,21+23*u,
                1.68-u*.87,SUN,p.air*p.move*.62*(1-u),false);
        }
    }
}

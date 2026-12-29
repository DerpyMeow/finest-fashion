package dev.finestfashion;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.MultiBufferSource;
import dev.finestfashion.FinestFashion.*;

/** A dressed figure without a player: in the salon, on a portrait, on a wooden stand. She walks on the spot while all of her cloth believes she moves. */
final class Figure {
    static final int IDLE=0,WALK=1,RUN=2,LEAP=3,GUARD=4,LOW=5,TURN=6;
    static final String[] ACTS={"Idle","Walk","Run","Leap","Guard","Crouch","Turn"};
    final Avatar avatar=new Avatar();
    int act;/** Blocks a tick while walking, or below zero for the pace of the game. */float pace=-1;float stride,swing,oldSwing,yaw,oldYaw;private float drop,height,oldHeight;private int rest;
    /** What the head looks at, in degrees. */
    float look,nod;
    /** A fixed pose of Gait while standing, a turned stand under the feet, and pictures of things in the hands. Only wooden figures use them. */
    int pose;boolean stand;Mannequin.Setup show;
    /** From the space of the figure to the place where she was drawn last. */
    final org.joml.Matrix4f frame=new org.joml.Matrix4f();
    /** Back to a living lady. */
    void plain(){pose=0;stand=false;show=null;avatar.palms=null;avatar.gait.pose=0;}
    Figure(){Actor a=avatar.actor;a.player=null;a.ground=true;}

    void tick(){
        avatar.gait.pose=act==IDLE?pose:0;Actor a=avatar.actor;a.age++;oldSwing=swing;oldYaw=yaw;oldHeight=height;
        float v=pace>=0?pace:act==WALK?.2158f:act==RUN||act==LEAP?.2806f:0;
        a.sprinting=act==RUN||act==LEAP;a.crouching=act==LOW;a.fighting=act==GUARD;if(act==TURN)yaw+=4.5f;a.yaw=yaw;
        double t=Math.toRadians(yaw);a.x-=Math.sin(t)*v;a.z+=Math.cos(t)*v;
        // Jumps as high and as long as the game does.
        if(act==LEAP&&height<=0&&++rest>9){drop=.42f;rest=0;}
        if(drop!=0||height>0){height+=drop;drop=(drop-.08f)*.98f;if(height<=0){height=0;drop=0;}}
        a.y=height;a.ground=height<=0;
        float goal=Math.min(1,v*4);stride+=(goal-stride)*.4f;swing+=stride;
        if(avatar.dressed()){avatar.with(()->Events.motion.tick(a));avatar.gait.tick(avatar);}
    }
    boolean ready(){return avatar.dressed()&&avatar.finished();}
    /** The part of the renderer that draws gowns. All players share it, so its model is put back afterwards. */
    static Dress dress(){return Events.active.isEmpty()?null:Events.active.values().iterator().next();}
    /** Stands on the origin, looks towards +z at yaw 0, one unit is one block. */
    void draw(PoseStack s,MultiBufferSource b,int light,float partial){
        Dress d=dress();if(d==null)return;
        avatar.refresh();if(!avatar.dressed())return;
        ModelPart[] m=d.parts;float[] keep=new float[m.length*6];
        for(int i=0,j=0;i<m.length;i++){ModelPart q=m[i];keep[j++]=q.f_104200_;keep[j++]=q.f_104201_;keep[j++]=q.f_104202_;keep[j++]=q.f_104203_;keep[j++]=q.f_104204_;keep[j++]=q.f_104205_;}
        float time=avatar.actor.age+partial,at=oldSwing+(swing-oldSwing)*partial;
        s.m_85836_();
        try{
            pose(m,at,Math.min(1,stride),time);
            s.m_252880_(0,oldHeight+(height-oldHeight)*partial-(avatar.actor.crouching?.125f:0)+(stand?Timber.RISE*.9375f/16:0),0);s.m_252781_(Axis.f_252436_.m_252977_(180-(oldYaw+(yaw-oldYaw)*partial)));s.m_85841_(-.9375f,-.9375f,.9375f);s.m_252880_(0,-1.501f,0);
            if(stand)Timber.pedestal(s.m_85850_(),b,light);
            Gait.grow(s,avatar);frame.set(s.m_85850_().m_252922_());
            Avatar before=Avatar.at;avatar.load();
            try{d.show(s,b,light,avatar.actor,at,Math.min(1,stride),partial,time);}finally{before.load();}
            if(show!=null&&avatar.palms!=null)Vitrine.items(show,avatar.palms,avatar.look,s,b,light,0);
        }finally{
            s.m_85849_();
            for(int i=0,j=0;i<m.length;i++){ModelPart q=m[i];q.f_104200_=keep[j++];q.f_104201_=keep[j++];q.f_104202_=keep[j++];q.f_104203_=keep[j++];q.f_104204_=keep[j++];q.f_104205_=keep[j++];}
        }
    }
    /** The model of the game as it stands, walks and crouches with empty hands. */
    private void pose(ModelPart[] m,float at,float speed,float time){
        for(ModelPart q:m){q.f_104200_=q.f_104201_=q.f_104202_=q.f_104203_=q.f_104204_=q.f_104205_=0;}
        ModelPart head=m[0],body=m[2],left=m[3],right=m[4];left.f_104200_=5;right.f_104200_=-5;left.f_104201_=right.f_104201_=2;
        head.f_104204_=look*.0174533f;head.f_104203_=nod*.0174533f;
        float c=(float)Math.cos(at*.6662)*speed;right.f_104203_=-c;left.f_104203_=c;
        m[5].f_104200_=-1.9f;m[6].f_104200_=1.9f;m[5].f_104201_=m[6].f_104201_=12;
        if(avatar.actor.crouching){body.f_104203_=.5f;right.f_104203_+=.4f;left.f_104203_+=.4f;head.f_104201_=4.2f;body.f_104201_=3.2f;left.f_104201_=right.f_104201_=5.2f;}
        float a=(float)Math.cos(time*.09)*.05f+.05f,b=(float)Math.sin(time*.067)*.05f;right.f_104205_+=a;left.f_104205_-=a;right.f_104203_+=b;left.f_104203_-=b;
    }
}

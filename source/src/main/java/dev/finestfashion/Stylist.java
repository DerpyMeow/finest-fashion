package dev.finestfashion;

import com.mojang.blaze3d.vertex.PoseStack;
import java.util.*;
import net.minecraft.client.renderer.MultiBufferSource;
import org.joml.*;
import java.lang.Math;import java.util.Random;

/**
 * Odette, who works in the salon. She brings gowns from the racks, sees to hair and hems, measures, and otherwise keeps out of the way.
 * She exists only while the salon is open. Nothing ever waits for her for long: a second wish is granted at once.
 */
final class Stylist {
    static final String NAME="Odette";
    /** What she wears. All of it comes from the wardrobe, so everybody can put the same together. */
    static Look look(){
        Look l=Look.preset("accused");l.name=NAME;
        l.edit("hair").from="verdant";l.edit("hair").dye.putAll(Map.of(1,0x7c3f28,1001,0xc98256,2,0x5f2e1e,1002,0xa8653f));
        for(String s:new String[]{"sleeves","bodice","collar"})l.edit(s).dye.put(6,0xe9e1d3);for(String s:new String[]{"skirt","underskirt","overskirt"}){l.edit(s).dye.put(7,0x4b4258);l.edit(s).dye.put(4,0x4b4258);}
        l.edit("nails").from="natural";l.tidy();return l;
    }
    private final Figure figure=new Figure();
    private float x=1.02f,z=-1.15f,y,oldX=1.02f,oldZ=-1.15f,oldY,speed;
    private Runnable pending;private int waited,rest=200,clock,settled;
    private Chamber.Hook hook,carried;
    private enum Stage {CALM,FETCH,TAKE,BRING,TEND,TIDY}
    private Stage stage=Stage.CALM;private String kind="";private int color=-1;private float viewYaw,homeYaw;
    private float goalX=1.02f,goalZ=-1.15f;private final Random dice=new Random();
    /** Places nobody walks through: x, z, radius. */
    private static final float[][] BLOCKS={{0,0,1.02f},{-1.52f,-2.15f,.62f},{1.62f,-2.35f,.52f},{-4.55f,.55f,.52f},{3.05f,3.6f,.52f}};

    Stylist(){figure.avatar.palms=new Matrix4f[2];figure.pace=0;figure.yaw=figure.oldYaw=60;}
    boolean present(){return Taste.stylist&&figure.ready();}
    void leave(){hurry();figure.avatar.wear(null);stage=Stage.CALM;carried=null;}

    // ------------------------------------------------------------------ what she is asked to do
    /** Brings a gown. wear is called when it is there, or at once if she is away, busy or the hook is empty. */
    void bring(String outfit,Runnable wear){
        boolean busy=pending!=null||settled<45;settled=0;pending=null;carried=null;Chamber.Hook found=null;
        for(var h:Chamber.hooks)if(h.outfit().equals(outfit))found=h;
        if(!present()||busy||found==null){wear.run();tend("gown",-1);return;}
        hook=found;pending=wear;waited=0;stage=Stage.FETCH;quiet();float[] p=reach(found);goalX=p[0];goalZ=p[1];
    }
    /** Something small was changed already. She steps up and sets it right. */
    void tend(String kind,int color){
        if(!present())return;this.color=color;
        if(stage==Stage.TEND&&this.kind.equals(kind)){clock=Math.min(clock,12);return;}
        this.kind=kind;stage=Stage.TEND;clock=0;quiet();
        // Beside her, a little farther away than she is, so the view stays free.
        float[] s=switch(kind){case "hair"->new float[]{.74f,-.74f};case "hem"->new float[]{.98f,-.62f};case "armor"->new float[]{-.88f,-.66f};case "jewel"->new float[]{.82f,-.66f};default->new float[]{.88f,-.70f};};
        double a=Math.toRadians(viewYaw);goalX=(float)(s[0]*Math.cos(a)+s[1]*Math.sin(a));goalZ=(float)(-s[0]*Math.sin(a)+s[1]*Math.cos(a));
    }
    /** The change is wanted now. */
    void hurry(){if(pending!=null){var p=pending;pending=null;carried=null;if(stage!=Stage.TEND){stage=Stage.CALM;home();}p.run();}}
    /** Something else was put on meanwhile. */
    void forget(){pending=null;if(stage==Stage.FETCH||stage==Stage.TAKE||stage==Stage.BRING){stage=Stage.CALM;home();}carried=null;}
    static boolean taken(Stylist maid,Figure lady,Chamber.Hook h){
        if(h.outfit().isEmpty())return false;if(maid!=null&&maid.carried!=null&&maid.carried.outfit().equals(h.outfit())&&maid.present())return true;
        Look l=lady.avatar.shown;return l!=null&&l.wood!=2&&l.base.equals(h.outfit());
    }
    private void quiet(){var g=figure.avatar.gait;g.ask(0,null);g.ask(1,null);g.stoop=0;figure.act=Figure.IDLE;}
    private void home(){double a=Math.toRadians(viewYaw);homeYaw=viewYaw;goalX=(float)(1.02*Math.cos(a)-1.15*Math.sin(a));goalZ=(float)(-1.02*Math.sin(a)-1.15*Math.cos(a));}
    /** Where she stands to reach a hook. */
    private static float[] reach(Chamber.Hook h){
        double a=Math.toRadians(h.yaw());float dx=(float)Math.sin(a),dz=(float)Math.cos(a),far=h.prop()==0?1.02f:.66f;
        if(h.prop()>=1&&h.prop()<=3){float t=dx;dx=dz;dz=-t;if(dx*h.x()+dz*h.z()>0){dx=-dx;dz=-dz;}}
        return new float[]{h.x()+dx*far,h.z()+dz*far};
    }

    // ------------------------------------------------------------------ once a tick
    void tick(float yaw){
        viewYaw=yaw;settled++;if(!Taste.stylist){hurry();return;}
        if(figure.avatar.look==null)figure.avatar.wear(look());
        if(!figure.ready()){figure.avatar.refresh();return;}
        oldX=x;oldZ=z;oldY=y;clock++;var g=figure.avatar.gait;
        if(pending!=null&&++waited>58)hurry();
        switch(stage){
            case FETCH->{if(walk(.205f)){stage=Stage.TAKE;clock=0;}}
            case TAKE->{turn(hook.x(),hook.z());g.ask(1,new float[]{-3.2f,-1.6f,-8.4f,.5f,0});if(clock>5){carried=hook;double a=Math.toRadians(viewYaw);goalX=(float)(.88*Math.cos(a)-.70*Math.sin(a));goalZ=(float)(-.88*Math.sin(a)-.70*Math.cos(a));stage=Stage.BRING;}}
            case BRING->{g.ask(1,new float[]{-8.4f,-1.7f,-4.6f,.9f,.1f});if(walk(.205f)){var p=pending;pending=null;carried=null;if(p!=null)p.run();stage=Stage.CALM;tend("gown",-1);}}
            case TEND->{
                if(walk(.17f)){
                    turn(0,0);float s=(float)Math.sin(clock*.33)*.7f;
                    if(clock<46)switch(kind){
                        case "hair"->{g.ask(0,new float[]{3.6f+s,-2.8f,-8.2f,.9f,0});g.ask(1,new float[]{-3.6f-s*.6f,-2.2f+s*.5f,-8.2f,.9f,0});g.stoop=.03f;}
                        case "hem"->{figure.act=Figure.LOW;g.ask(0,new float[]{3.4f+s,7.2f,-7.4f,.6f,.1f});g.ask(1,new float[]{-3.4f,7.8f-s*.5f,-7.2f,.6f,.1f});g.stoop=.10f;}
                        case "armor"->{g.ask(0,new float[]{3.8f,3.0f+s,-8.4f,.8f,0});g.ask(1,new float[]{-3.8f,4.6f-s,-8.4f,.8f,0});g.stoop=.05f;}
                        case "jewel"->{g.ask(0,new float[]{2.6f,4.6f,-5.6f,.6f,.1f});g.ask(1,new float[]{-2.2f+s*.5f,-1.2f,-8.8f,.9f,0});}
                        case "tape"->{g.ask(0,new float[]{6.6f+s,1.4f,-7.0f,.8f,0});g.ask(1,new float[]{-6.4f,3.4f+s*.6f,-7.0f,.8f,0});}
                        case "color"->{g.ask(0,new float[]{3.4f,1.6f+s*.4f,-8.0f,.8f,0});g.ask(1,new float[]{-3.4f,1.6f-s*.4f,-8.0f,.8f,0});}
                        default->{g.ask(0,new float[]{3.9f+s*.5f,4.0f+s,-8.2f,.7f,0});g.ask(1,new float[]{-3.9f,5.0f-s,-8.2f,.7f,0});g.stoop=.08f;}
                    }else if(clock<54)quiet();else{stage=Stage.CALM;home();rest=220+dice.nextInt(260);}
                }else clock=Math.min(clock,20);
            }
            case TIDY->{if(walk(.10f)){turn(hook.x(),hook.z());if(clock<60){float s=(float)Math.sin(clock*.2);g.ask(0,new float[]{3.2f,1.8f+s,-8.4f,.6f,0});g.ask(1,new float[]{-3.4f,3.0f-s,-8.2f,.6f,0});}else if(clock<66)quiet();else{stage=Stage.CALM;home();rest=300+dice.nextInt(300);}}else clock=0;}
            default->{
                float d=Math.abs(net.minecraft.util.Mth.m_14177_(viewYaw-homeYaw));if(d>40&&settled>10)home();
                if(walk(.11f)){turn(0,0);if(--rest<0&&settled>120&&!Chamber.hooks.isEmpty()){hook=Chamber.hooks.get(dice.nextInt(Chamber.hooks.size()));float[] p=reach(hook);goalX=p[0];goalZ=p[1];stage=Stage.TIDY;clock=0;}}
            }
        }
        float r=(float)Math.sqrt(x*x+z*z);y=r<1.50f?0:r<1.62f?-.1f*(r-1.50f)/.12f:r<1.76f?-.1f:r<1.88f?-.1f-.1f*(r-1.76f)/.12f:-.2f;
        figure.pace=speed;if(figure.act==Figure.IDLE&&speed>.004f)figure.act=Figure.WALK;else if(figure.act==Figure.WALK&&speed<=.004f)figure.act=Figure.IDLE;
        // Her eyes are on the lady whenever that is no strain.
        float want=(float)Math.toDegrees(Math.atan2(x,-z)),off=net.minecraft.util.Mth.m_14177_(want-figure.yaw);figure.look+=((Math.abs(off)<100?Math.max(-48,Math.min(48,off)):0)-figure.look)*.18f;
        figure.tick();
    }
    /** One step towards the goal, round everything that stands there. True once she has arrived. */
    private boolean walk(float most){
        float dx=goalX-x,dz=goalZ-z,d=(float)Math.sqrt(dx*dx+dz*dz);
        if(d<.07f){speed*=.4f;if(speed<.01f)speed=0;return true;}
        dx/=d;dz/=d;float sx=dx,sz=dz;
        for(int i=0;i<BLOCKS.length;i++)push(BLOCKS[i][0],BLOCKS[i][1],BLOCKS[i][2],d,dx,dz);
        for(var r:RAILS)push(r[0],r[1],.36f,d,dx,dz);
        sx+=pushX;sz+=pushZ;pushX=pushZ=0;
        float to=(float)Math.toDegrees(Math.atan2(-sx,sz)),off=net.minecraft.util.Mth.m_14177_(to-figure.yaw),step=Math.max(-26,Math.min(26,off));figure.yaw+=step;
        float turned=Math.max(0,1-Math.abs(off-step)/70);speed+=(Math.min(most*turned,d*.30f+.012f)-speed)*.42f;
        double a=Math.toRadians(figure.yaw);float f=Math.min(1,d*3);
        // The last steps are placed exactly.
        x+=(float)(-Math.sin(a)*f+dx*(1-f))*speed;z+=(float)(Math.cos(a)*f+dz*(1-f))*speed;return false;
    }
    private float pushX,pushZ;
    private static final float[][] RAILS=new float[9][];
    static{float[][] racks={{-2.72f,-2.95f,62},{2.78f,-3.05f,-62},{-3.05f,3.35f,118}};for(int i=0;i<9;i++){double a=Math.toRadians(racks[i/3][2]);float t=(i%3-1)*.80f;RAILS[i]=new float[]{racks[i/3][0]+t*(float)Math.cos(a),racks[i/3][1]-t*(float)Math.sin(a)};}}
    private void push(float bx,float bz,float r,float left,float dx,float dz){
        float ox=x-bx,oz=z-bz,o=(float)Math.sqrt(ox*ox+oz*oz)+1e-4f,gap=o-r;if(gap>.55f)return;
        // Only what lies ahead matters, and nothing that she wants to stand beside.
        float ahead=-(ox*dx+oz*dz);if(ahead<0||ahead-r*.4f>left)return;float w=Math.max(0,1-gap/.55f)*1.5f;ox/=o;oz/=o;float side=ox*dz-oz*dx>=0?1:-1;
        pushX+=w*(ox*.75f+side*dz*1.1f);pushZ+=w*(oz*.75f-side*dx*1.1f);
    }
    private void turn(float tx,float tz){float to=(float)Math.toDegrees(Math.atan2(-(tx-x),tz-z)),off=net.minecraft.util.Mth.m_14177_(to-figure.yaw);figure.yaw+=Math.max(-20,Math.min(20,off*.35f));}

    // ------------------------------------------------------------------ in the picture
    boolean before(float[] clip){return clip[0]*x+clip[2]*z+clip[3]>.45f;}
    void draw(PoseStack s,MultiBufferSource b,float partial){s.m_85836_();s.m_252880_(oldX+(x-oldX)*partial,oldY+(y-oldY)*partial,oldZ+(z-oldZ)*partial);try{figure.draw(s,b,15728880,partial);}finally{s.m_85849_();}}
    private Vector3f palm(int i){return new Matrix4f(figure.frame).mul(figure.avatar.palms[i]).getTranslation(new Vector3f());}
    /** What she holds: a gown, the tape, a piece of cloth. */
    void extras(float partial){
        var p=figure.avatar.palms;if(p==null||p[0]==null||p[1]==null)return;
        if(carried!=null)Chamber.carried(carried,palm(1),-(float)Math.toRadians(figure.oldYaw+(figure.yaw-figure.oldYaw)*partial));
        if(stage==Stage.TEND&&clock>5&&clock<48){if(kind.equals("tape"))Chamber.tape(palm(0),palm(1));else if(kind.equals("color")&&color>=0)Chamber.sample(palm(0),palm(1),color);}
    }
}

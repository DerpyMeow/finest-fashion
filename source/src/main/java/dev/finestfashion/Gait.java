package dev.finestfashion;

import com.google.gson.*;
import com.mojang.blaze3d.vertex.PoseStack;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.*;
import org.joml.Quaternionf;
import static java.lang.Math.*;

/**
 * How a figure carries herself. Every tick it is decided how strongly each way of moving applies, every frame the poses are
 * mixed: the frame of the upper body above the hips, two hands, two feet, and what the gown answers.
 * Skirt hem and feet stay with the ground. Speed, reach and hit box of the player are never touched.
 * With the classic movements chosen all weights are zero and nothing here changes a pose.
 */
final class Gait {
    /** The ways of moving. */
    static final int REST=0,STROLL=1,GATHER=2,RUNWAY=3,AIR=4,COMBAT=5,LAP=6,CLIMB=7,CURTSY=8,LOW=9,STREAM=10,STATES=11;
    static final int SALUTE=1;
    /** How long a curtsy takes, in ticks. */
    static final int LENGTH=62;

    // ------------------------------------------------------------------ authored per outfit
    /**
     * weight: how heavily the cloth answers. spread, lift: how wide and high the skirt is carried in the runway run. ruffle: depth of the
     * travelling folds. train: how far the back sweeps. lean: of the run. stride: length of the steps. arms: distance of the hands from the
     * skirt. clasp: walks with folded hands rather than swinging arms. sway: of the hips. hair: how far it swings.
     */
    record Style(float weight,float spread,float lift,float ruffle,float train,float lean,float stride,float arms,float clasp,float sway,float hair){}
    private static final Style PLAIN=new Style(.5f,1,1,1,1,1,1,1,0,1,1);
    private static Map<String,Style> styles;
    static Style style(String id){
        if(styles==null){
            var m=new HashMap<String,Style>();
            try(var in=new InputStreamReader(Gait.class.getResourceAsStream("/assets/finest_fashion/motion/styles.json"),StandardCharsets.UTF_8)){
                for(var e:JsonParser.parseReader(in).getAsJsonObject().entrySet()){
                    var o=e.getValue().getAsJsonObject();float[] f=new float[11];String[] k={"weight","spread","lift","ruffle","train","lean","stride","arms","clasp","sway","hair"};
                    for(int i=0;i<k.length;i++)f[i]=o.get(k[i]).getAsFloat();
                    m.put(e.getKey(),new Style(f[0],f[1],f[2],f[3],f[4],f[5],f[6],f[7],f[8],f[9],f[10]));
                }
            }catch(Exception e){System.err.println("Finest Fashion: plain movements, "+e);}
            styles=m;
        }
        return styles.getOrDefault(id,PLAIN);
    }

    /** A close skirt keeps its own steps on every outfit, and a wide one its folds. Everything else belongs to the person. */
    /** Whether there is a wide skirt to carry. Everything else runs with arms that swing. */
    static boolean carries(Look l){return l!=null&&style(l).spread>=.2f;}
    private static Style style(Look l){
        Style s=style(l.moves());String skirt=l.source("skirt");if(skirt==null&&l.base!=null&&!Couturier.CLOSE.contains(l.moves()))return new Style(s.weight,0,0,s.ruffle,s.train,s.lean,s.stride,s.arms,s.clasp,s.sway,s.hair);
        if(skirt==null||Couturier.CLOSE.contains(skirt)==Couturier.CLOSE.contains(l.moves()))return s;
        Style k=style(skirt);return new Style(k.weight,k.spread,k.lift,k.ruffle,k.train,s.lean,min(s.stride,k.stride),s.arms,s.clasp,s.sway,s.hair);
    }

    // ------------------------------------------------------------------ advanced once per tick
    private float visor,oldVisor;
    /** Ticks since the last blow, given or taken. */
    int calm=999;
    private final float[] now=new float[STATES],was=new float[STATES];
    /** Free for the pose, per hand. */
    private final float[] able=new float[2],wasAble=new float[2];
    /** Steps taken, in full cycles of two. */
    private double beat,oldBeat;
    private float pace,oldPace,rise,oldRise,dip,oldDip,dipRate,turn,oldTurn,height,oldHeight;
    private double x,y,z;private float yaw;private int airborne,gesture,clock;private boolean known;
    /** The leg that goes first in a leap. */
    int lead=1;private boolean ready;
    private float fall,stair,oldStair;
    /** The cloth of the skirt, and what a frame reads of it. */
    final Sway cloth=new Sway();float[] net;private boolean aloft;
    /** How far the walk is the slow one. */
    private float grave,oldGrave;
    /** The regal walk: its pace in blocks a second or 0, how far she is in it, and how long her steps are for that pace. */
    private float hover,oldHover;
    private float court,stately,oldStately,span=1,oldSpan=1;
    /** How far a foot reaches forwards and back in the regal walk, pixels. A planted foot stays where it is, because a whole step covers just that. */
    private static final float REACH=3.4f,BACK=2.9f;
    /** A fixed pose for a figure that stands still, or 0. */
    int pose;
    /** Something a hand is asked to do: a goal like those of the poses, and how far the hand has turned to it. */
    private final float[][] errand={null,null},reached=new float[2][5];private final float[] duty=new float[2],wasDuty=new float[2];
    /** Leaning over something, in the unit of the pitch. */
    float stoop;private float bent,wasBent;
    void ask(int i,float... goal){if(duty[i]<=0&&goal!=null)reached[i]=goal.clone();errand[i]=goal;}
    private void serve(){for(int i=0;i<2;i++){wasDuty[i]=duty[i];duty[i]=go(duty[i],errand[i]!=null,.17f,.14f);if(errand[i]!=null)for(int k=0;k<5;k++)reached[i][k]+=(errand[i][k]-reached[i][k])*.32f;}wasBent=bent;bent+=(stoop-bent)*.22f;}
    void play(int g){if(g==SALUTE){gesture=g;clock=0;}}
    boolean busy(){return gesture!=0;}
    private static float go(float a,boolean on,float up,float down){return max(0,min(1,a+(on?up:-down)));}
    /** How much she floats, 0 to 1. */
    float floating(){return hover;}
    void reset(){known=false;hover=oldHover=stately=oldStately=0;Arrays.fill(now,0);Arrays.fill(was,0);beat=oldBeat=0;pace=oldPace=rise=oldRise=dip=oldDip=dipRate=turn=oldTurn=0;gesture=0;airborne=0;cloth.reset();net=null;aloft=false;}
    /** Whether a hand is free for a pose, softly. */
    float able(int i){return ease(mix(wasAble[i],able[i],part));}private float part;
    void tick(Avatar a){
        Actor who=a.actor;Look l=a.look;
        if(who.player!=null)who.of(who.player);
        calm=who.fighting?0:min(999,calm+1);
        oldVisor=visor;
        boolean closed=l!=null&&(l.visor==1||l.visor==2&&calm<100);
        visor=max(0,min(1,visor+(closed?.13f:-.11f)));
        court=a.court;serve();advance(who,l,l==null||!Atelier.on?0:Shape.of(a).airy);a.parasol.tick(a);a.purse.tick(a);a.train.tick(a);a.motion.runway=l!=null&&Atelier.on&&l.sprint==0;
    }
    private float keepX,keepY,keepZ;
    /** Holds an arm of the model with its small change, for the arm itself and for the thing in its hand. */
    void carry(net.minecraft.client.model.geom.ModelPart arm,int i){keepX=arm.f_104203_;keepY=arm.f_104204_;keepZ=arm.f_104205_;if(live){arm.f_104203_+=armX[i];arm.f_104204_+=armY[i];arm.f_104205_+=armZ[i];}}
    void release(net.minecraft.client.model.geom.ModelPart arm,int i){arm.f_104203_=keepX;arm.f_104204_=keepY;arm.f_104205_=keepZ;}
    private void advance(Actor p,Look l,float airy){
        if(!known){x=p.x;y=p.y;z=p.z;yaw=p.yaw;known=true;}
        double dx=p.x-x,dy=p.y-y,dz=p.z-z;x=p.x;y=p.y;z=p.z;
        float spin=(p.yaw-yaw)%360;if(spin>180)spin-=360;if(spin<-180)spin+=360;yaw=p.yaw;
        if(dx*dx+dz*dz>2.25||abs(dy)>2.6){dx=dy=dz=0;spin=0;cloth.reset();}
        double angle=toRadians(yaw);
        float forward=(float)(dz*cos(angle)-dx*sin(angle)),across=(float)(dx*cos(angle)+dz*sin(angle)),speed=(float)sqrt(dx*dx+dz*dz);
        System.arraycopy(now,0,was,0,STATES);System.arraycopy(able,0,wasAble,0,2);
        oldBeat=beat;oldPace=pace;oldRise=rise;oldDip=dip;oldTurn=turn;oldHeight=height;oldStair=stair;
        boolean fresh=l!=null&&Atelier.on;Style s=l==null?PLAIN:style(l);
        boolean special=p.riding||p.swimming||p.gliding;
        boolean climb=p.climbing&&!p.ground&&!special;
        if(!p.ground&&!special&&!climb&&!p.wet)airborne++;
        else{
            // The knees take up the landing. Longer falls go deeper.
            if(airborne>2&&p.ground)dipRate+=min(1.5f,.35f+fall*2.1f);
            airborne=0;fall=0;
        }
        if(dy<0)fall=max(fall,(float)-dy);
        dipRate=dipRate*.62f-dip*.30f;dip+=dipRate;if(abs(dip)+abs(dipRate)<.002f)dip=dipRate=0;
        boolean air=airborne>2||airborne>0&&dy>.2;
        float still=court>0?.004f:.02f;boolean move=speed>still&&!special&&!climb,run=p.sprinting&&speed>.06f&&!special&&!climb&&!p.crouching&&!p.wet;
        if(gesture!=0){
            clock++;
            if(clock>=LENGTH||speed>.05f||court>0&&move||special||air||climb||p.crouching||p.fighting)gesture=0;
        }
        boolean runway=run&&fresh&&l.sprint==0,gather=run&&fresh&&l.sprint==1,upright=!special&&!p.crouching&&!climb;
        boolean stroll=move&&!run&&upright&&!air&&fresh&&(l.walk!=1||court>0),fight=fresh&&Taste.combat&&calm<70&&upright&&!run;
        now[REST]=go(now[REST],fresh&&l.idle==0&&upright&&!move&&!air&&!fight&&gesture==0,.10f,.17f);
        now[STROLL]=go(now[STROLL],stroll&&!fight,.13f,.14f);
        now[GATHER]=go(now[GATHER],gather&&!air,.12f,.12f);
        now[RUNWAY]=go(now[RUNWAY],runway,.10f,.13f);
        now[AIR]=go(now[AIR],air&&fresh&&l.walk!=1&&!p.wet,.22f,.20f);
        // Whoever stays in the air without falling floats: in flight, by magic, or by the powers of another mod.
        oldHover=hover;hover=go(hover,airborne>12&&fall<.32f&&abs(dy)<.6&&fresh&&l.walk!=1&&!p.wet&&!run,.045f,.10f);
        now[COMBAT]=go(now[COMBAT],fight,.20f,.07f);
        now[LAP]=go(now[LAP],p.riding&&fresh,.11f,.2f);
        if(p.ground&&now[AIR]<.05f)ready=true;else if(!p.ground&&ready){lead=-lead;ready=false;}
        now[STREAM]=go(now[STREAM],(p.swimming||p.gliding)&&fresh,.12f,.16f);
        float step=p.ground&&move&&abs(dy)>.18?(float)signum(dy):0;stair+=(step-stair)*(step!=0?.34f:.13f);if(abs(stair)<.01f)stair=0;
        now[CLIMB]=go(now[CLIMB],climb&&fresh&&l.walk!=1,.17f,.2f);
        now[LOW]=go(now[LOW],p.crouching&&!special&&fresh&&l.walk!=1,.2f,.2f);
        now[CURTSY]=gesture!=0?1:go(now[CURTSY],false,0,.16f);
        for(int i=0;i<2;i++){
            // The hand that carries a thing, strikes or uses something belongs to the game.
            boolean free=p.free[i]&&!p.busy;able[i]=go(able[i],free,.14f,.34f);if(!p.free[i])able[i]=wasAble[i]=0;
        }
        // Long steps for a gown. The feet land when the body has really come that far.
        oldGrave=grave;grave+=((l!=null&&(l.walk==2||court>0)?1:0)-grave)*.16f;
        oldStately=stately;oldSpan=span;stately+=((court>0&&!run?1:0)-stately)*.16f;if(stately<.002f)stately=0;if(court>0)span+=(max(.62f,min(1.35f,.55f+.66f*court))-span)*.16f;if(grave<.002f)grave=0;
        float length=(run?runway?4.75f:3.35f:p.crouching?1.9f:mix(2.95f,4.3f,grave))*(.6f+.4f*s.stride)*build.tall;length=mix(length,(REACH+BACK)*span*build.tall/8,stately);
        beat+=(forward<-.02f?-1:1)*speed/length;if(speed<still&&!special)settle();
        {float to=min(1,speed*mix(4.6f,60,stately));pace+=(to-pace)*(to<pace?.24f:.30f);}if(pace<.002f)pace=0;
        rise+=((float)max(-.8,min(.6,dy))-rise)*.45f;
        turn+=(max(-.5f,min(.5f,spin*.0174f))-turn)*.34f;
        if(climb)height+=(float)dy;
        boolean landed=aloft&&p.ground;aloft=!p.ground&&!special&&!climb&&!p.wet;
        if(fresh)cloth.tick(forward,across,spin*.0174533f,special||climb||p.wet?0:(float)dy,landed,max(0,min(1,s.weight+airy)),beat,pace,1-max(now[LAP],now[STREAM]),1);else cloth.reset();
    }
    /** Standing still the feet come together at the nearest half step. */
    private void settle(){double to=round(beat*2-.5)/2.0+.25;double d=to-beat;beat+=d*.18;}
    /** 0 open, 1 closed. */
    float visor(float f){float v=oldVisor+(visor-oldVisor)*max(0,min(1,f));return v*v*(3-2*v);}

    // ------------------------------------------------------------------ the pose of one frame
    /** Middle of the hips, which everything above turns round. Model pixels. */
    static final float HIP=10.4f;
    /** Place and turning of the upper body against the ground frame. */
    float px,py,pz,pitch,yawing,roll;
    /** Nodding and turning of the head beyond level. */
    float nod,glance,tip;
    /** The figure whose limbs are led. */
    Stature build=Stature.CLASSIC;
    /** Goal of each hand in the frame of the upper body, how much it holds, and where the elbow points. */
    final float[] hx=new float[2],hy=new float[2],hz=new float[2],hold=new float[2],pole=new float[2],poleBack=new float[2];
    /** Small changes to an arm that carries something. */
    final float[] armX=new float[2],armY=new float[2],armZ=new float[2];
    /** Steps: phase in the unit of the game, strength, reach forward and back, lift of the heel. */
    float stride,move,reach,reachBack,heel;
    /** The gown in the runway run: carried left and right, front lifted, ruffles, sweep of the back, and the ticks. */
    final float[] spread=new float[2];
    /** Half the width of the skirt where a fold is taken. */
    float brim;
    /** How far down the skirt reaches, in pixels of the model. */
    float hem;
    /** Folded wings lie on the gown: where they begin behind the back, in pixels, and how far they go out for each pixel down. weight: 0 while they are spread. */
    float wingsFrom,wingsOut,wings;
    /** The angle of the folded wings, in radians, whatever the game does with them meanwhile. */
    float wingsTurn;
    /** Where in the ground frame each hand holds the cloth, and how firmly. */
    final float[] pinch=new float[2],gripX=new float[2],gripY=new float[2],gripZ=new float[2];
    private final org.joml.Vector3f at=new org.joml.Vector3f();
    float front,ruffle,train,sweep,time,swing,knee,sink,back,puff;
    /** line: how far each step lands towards the middle. hang: legs that trail in the air. heels: how high the shoes lift her, in pixels. */
    float line,hang,heels,split,stairs;
    /** How she sits: beside the horse, across it, on a seat. stream: cloth and legs trail in water or in the wind. */
    float side,ride,chair,stream,glide;
    /** How far a crouch lets the figure down into the ground, in pixels. Hem and train are taken up by as much. */
    float sunk;
    /** Leads a hand from where it rests to something it does. */
    private void touch(float e,float x,float y,float z,float out,float behind){if(sumW<=0)return;float k=1/sumW;sumX+=(x-sumX*k)*sumW*e;sumY+=(y-sumY*k)*sumW*e;sumZ+=(z-sumZ*k)*sumW*e;sumP+=(out-sumP*k)*sumW*e;sumB+=(behind-sumB*k)*sumW*e;}
    private static final float[][] SEATS={
        // Beside the saddle: the left leg hangs at the flank, the right one lies over it.
        {7.4f,18.0f,-1.6f,.20f,-.18f,.9f,-.35f,-.75f},{7.3f,14.9f,-4.6f,.45f,-.30f,.35f,-.9f,-.8f},
        {6.9f,18.2f,-1.0f,.05f,-.22f,1,-.30f,-.8f},{-6.9f,18.2f,-1.0f,.05f,.22f,-1,-.30f,-.8f},
        {1.7f,15.7f,-8.3f,.10f,-.05f,.1f,-1,-.3f},{-1.7f,15.7f,-8.3f,.10f,.05f,-.1f,-1,-.3f}};
    /** Where a leg rests while riding: ankle, turning of the foot, and the direction of the knee. */
    float[] seat(int s,boolean mounted){return SEATS[(!mounted?4:live&&side>0?0:2)+(s>0?0:1)];}
    /** Whether anything differs from the classic movements. steps: the feet follow the cycle here. */
    boolean live,steps;
    private final Quaternionf q=new Quaternionf(),inverse=new Quaternionf();
    private static float ease(float a){a=max(0,min(1,a));return a*a*(3-2*a);}
    private static float mix(float a,float b,float f){return a+(b-a)*f;}
    private static float slow(double t,double a,double b){return (float)(.62*sin(t*a)+.38*sin(t*b+1.7));}
    int salt=new Random().nextInt(9000);
    private float left,sumX,sumY,sumZ,sumP,sumB,sumW;
    private void hand(float w,float x,float y,float z,float out,float behind){sumX+=w*x;sumY+=w*y;sumZ+=w*z;sumP+=w*out;sumB+=w*behind;sumW+=w;}

    void sample(Avatar a,float f,float time){
        f=max(0,min(1,f));this.time=time;part=f;a.purse.sample(a,f);a.parasol.sample(a,f);Look l=a.look;Actor who=a.actor;
        float[] w=new float[STATES];float all=0;for(int i=0;i<STATES;i++){w[i]=ease(mix(was[i],now[i],f));all+=w[i];}
        float jolt=mix(oldDip,dip,f);
        if(l==null||!Atelier.on||pose==0&&all<=0){still();return;}
        Style s=style(l);Shape body=Shape.of(a);build=a.outfit()==null?Stature.CLASSIC:a.outfit().build;
        brim=body.brim;hem=body.hem;live=true;boolean carried=s.spread>=.2f;
        wingsFrom=body.wingsFrom;wingsOut=body.wingsOut+.10f*w[RUNWAY]+.05f*w[GATHER];wingsFrom+=2.2f*w[LOW];wingsTurn=(float)atan(wingsOut)+.30f*w[LOW];wingsOut=(float)tan(wingsTurn-.08f*w[LOW]);wings=who.wings?1-w[STREAM]:0;float noble=ease(mix(oldStately,stately,f));steps=l.walk!=1||noble>0||w[GATHER]+w[RUNWAY]>0;
        double turnCycle=mix((float)(oldBeat-floor(oldBeat)),(float)(beat-floor(oldBeat)),f)*2*PI;
        float c=(float)cos(turnCycle),n=(float)sin(turnCycle),c2=(float)cos(2*turnCycle),pc=ease(mix(oldPace,pace,f));
        stride=(float)(turnCycle/.6662);move=pc;
        // Ways that exclude each other share the figure.
        float calm=ease(mix(oldGrave,grave,f)),rest=w[REST],walk=w[STROLL],run=w[RUNWAY]*(1-.62f*w[AIR]),gather=w[GATHER],air=w[AIR],fight=w[COMBAT],lap=w[LAP],climb=w[CLIMB],low=w[LOW],bow=curtsy(f)*w[CURTSY];
        float leap=w[RUNWAY]*w[AIR],flow=w[STREAM];stairs=mix(oldStair,stair,f);
        side=chair=ride=0;if(who.mounted){if(l.ride==0)side=lap;else ride=lap;}else chair=lap;stream=flow;glide=who.gliding?flow:0;sunk=who.crouching?2.1f*low:0;
        float up=mix(oldRise,rise,f),spin=mix(oldTurn,turn,f),soft=.75f+.5f*(1-s.weight);
        float longer=mix(oldSpan,span,f),glideOn=noble*walk;
        // Breath, and weight that wanders from one foot to the other.
        float breath=(float)sin(time*.083),lean=slow(time,.0171,.0293),look=slow(time,.0113,.0237);
        px=rest*.46f*lean+pc*(walk*(.42f+.20f*calm)*s.sway*n+run*.70f*n+gather*.30f*n);
        py=-rest*.055f*breath-pc*(walk*(.20f-.05f*calm)*c2*-1+run*(.36f*(-c2)+.15f)+gather*.36f*-c2)*1f+jolt*1.25f+bow*3.3f;
        pz=-rest*.03f*breath-run*pc*.35f+bow*.7f;
        pitch=rest*(.006f*breath-.012f)+pc*(walk*(.018f-.020f*calm+.008f*c2)+run*s.lean*(.074f+.010f*c2)+gather*(.052f+.012f*c2))+air*(.05f-.10f*max(-.4f,min(.4f,up)))+jolt*.05f+fight*.055f+bow*.20f+climb*.04f+.05f*max(0,stairs)*walk;
        yawing=rest*.022f*look+side*.07f-pc*c*(walk*(.082f+.020f*calm)*s.sway+run*.120f+gather*.070f)-spin*.16f*(rest+walk+run)+fight*.13f*(who.right?-1:1);
        roll=rest*.018f*lean-pc*n*(walk*(.020f+.014f*calm)*s.sway+run*.034f)-spin*(.05f*walk+.11f*run);
        pitch+=mix(wasBent,bent,f);
        // In procession the body floats: hardly a bob, a long back and a raised chin.
        px*=1-.35f*glideOn;py*=1-.70f*glideOn;roll*=1-.40f*glideOn;yawing*=1-.30f*glideOn;pitch-=.022f*glideOn;
        nod=.35f*mix(wasBent,bent,f)+rest*(.018f+.010f*(float)sin(time*.083-.6))+run*.012f+bow*.30f+walk*(.012f-.026f*calm);
        nod-=.045f*glideOn;glance=rest*.045f*slow(time,.0131,.0211)+pc*c*(walk*.012f+run*.018f);tip=rest*.025f*look+bow*.05f;
        float floats=ease(mix(oldHover,hover,f))*air;
        // Floating she stands upright on nothing: a slow drift, a raised chin, a back that leans into where she goes.
        if(floats>0){float drift=slow(time,.052,.031);py-=floats*.75f*(float)sin(time*.058f);px+=floats*.35f*drift;pitch+=floats*(-.045f+.16f*pc*mix(.4f,1,min(1,abs(up)+pc)));roll+=floats*.016f*drift;nod-=.05f*floats;tip+=.015f*floats*drift;}
        // Now and then she smooths her skirt, puts a lock back, straightens a glove or looks about.
        int act=0;float e=0,go=0;
        if(rest>.6f&&pose==0&&gesture==0){float at=(time+salt)%310;int turnNo=(int)((time+salt)/310);act=1+floorMod(turnNo*2654435+salt,5);e=ease(at/17)*(1-ease((at-52)/20))*rest;go=ease((at-14)/34);if(e<=0)act=0;}
        if(act==2){tip+=.05f*e;glance-=.06f*e;}else if(act==4){glance+=(salt%2==0?.30f:-.30f)*e;nod-=.03f*e;}else if(act==1||act==3)nod+=.09f*e;
        // Hands. What nobody claims keeps the arm of the game.
        for(int i=0;i<2;i++){
            float hand=i==0?1:-1,swingZ=hand*c,late=hand*(float)cos(turnCycle-.38);boolean main=who.right?i==1:i==0;
            sumX=sumY=sumZ=sumP=sumB=sumW=0;
            // Folded before the waist, one over the other, just off the cloth.
            float lift=(i==0?.35f:-.15f),before=body.front+(i==0?.15f:1.30f);
            float folded=rest+walk*s.clasp*(1-.0f*calm);
            if(folded>0)hand(folded,(i==0?.72f:-.42f)+.18f*lean*rest+.35f*walk*pc*n,8.55f+lift-.05f*breath+.10f*walk*pc*c2,-min(5.6f,before)+.05f*breath,.42f,.10f);
            if(act==1)touch(e,hand*mix(4.4f,max(5.8f,body.side*.92f),go),mix(8.8f,11.6f,go)-.75f*build.up,-mix(4.2f,3.4f,go),.6f,.25f);
            else if(act==2&&i==1)touch(e,mix(-7.2f,-7.1f,go),mix(-1.2f,.5f,go),mix(-2.4f,-1.3f,go),1.15f,.1f);
            else if(act==3&&i==1)touch(e,mix(.9f,2.5f,go),mix(8.4f,7.3f,go),-min(6.2f,body.front+1.7f),.55f,.1f);
            else if(act==5&&i==1)touch(e,-.9f,5.2f+.3f*go,-4.3f,.8f,.1f);
            // Long quiet arms that swing beside the skirt, wrist leading. Over a wide skirt they glide along its front.
            float open=walk*(1-s.clasp);
            if(open>0){float wide=max(0,min(1,(body.side-5.6f)/2.6f));float slow=hand*(float)cos(turnCycle-.62);late=mix(late,slow,calm);float far=mix(2.75f-.9f*wide,1.75f-.35f*wide,calm);hand(open,hand*(6.15f+.45f*s.arms+.35f*wide+.30f*calm-.35f*pc*max(0,late)),10.05f-.8f*wide+.10f*calm-pc*(late>0?mix(1.35f,.62f,calm)*late*late:.35f*late*late),-.75f-(2.3f-.9f*calm)*wide-far*pc*late,.18f+.14f*wide,.30f);}
            // Without a wide skirt the arms swing from the shoulder, elbows bent, against the opposite leg.
            if(!carried&&gather>0){float on=.9f*gather,fore=max(0,late),aft=max(0,-late),deep=.62f+.38f*run;hand(on,hand*(6.05f-.95f*fore+.30f*aft),9.15f-pc*deep*(2.15f*fore+.85f*aft)+.16f*pc*c2,-1.35f-pc*deep*(3.5f*fore-3.3f*aft),.16f+.12f*aft,1.0f);}
            // The runway: long arms from quiet shoulders, elbows just bent, the wrist a moment behind and the hand open. Beside a wide skirt they pass along it.
            if(run>0){float wide=max(0,min(1,(body.side-5.4f)/2.8f)),fore=max(0,late),aft=max(0,-late);hand(run,hand*(6.10f+.35f*s.arms+.75f*wide-.75f*fore+.35f*aft),9.95f-.55f*wide-pc*(1.75f*fore*fore+.45f*aft*aft),-.95f-1.25f*wide-pc*(3.25f*fore-(2.75f-.7f*wide)*aft),.20f+.16f*wide,.42f);}
            if(air>0)hand(air*1.2f,hand*(max(6.9f,min(8.4f,body.side+.6f))+.9f+.9f*leap),8.4f-1.1f*max(-.5f,min(.5f,up))-leap*(3.1f+1.4f*hand),-1.4f-leap*1.5f*hand,.55f+.3f*leap,.3f);
            // Floating the arms hang open beside the gown, wrists leading, one a little higher.
            if(floats>0){float wide=max(6.9f,min(9.2f,body.side+1.1f)),beat2=(float)sin(time*.058f-.7f-.5f*i);hand(floats*3.2f,hand*(wide+.35f*beat2),9.2f-(i==0?.5f:0)-.45f*beat2,-1.5f-.4f*pc,.50f,.30f);}
            // Gliding the arms lie back along the gown.
            if(glide>0)hand(glide*1.5f,hand*6.9f,10.2f,1.5f,.5f,.6f);
            if(stairs>.05f&&walk>0)hand(.8f*stairs*walk,hand*(max(5.8f,min(7.6f,body.side+.3f))+.5f),9.6f,-2.6f,.4f,.3f);
            if(fight>0)hand(fight,hand*(main?5.2f:6.1f),main?8.3f:7.7f,main?-3.4f:-2.7f,.45f,.35f);
            if(lap>0&&l.idle==0)hand(lap,who.mounted?(i==0?1.7f:-.5f):hand*(i==0?1.05f:.92f),7.75f+lift-lap(body,who.mounted),-4.85f-(i==0?0:.5f),.55f,.1f);
            if(climb>0){float t=(float)sin(mix(oldHeight,height,f)*3.4+(i==0?0:PI));hand(climb,hand*4.7f,2.3f-2.2f*t,-6.6f,.6f,.2f);}
            // Close to the ground the hands lie on the skirt, which stands wider there.
            if(low>0)hand(low,hand*(max(6.4f,min(8.6f,body.side+.3f))+1.1f),8.2f,-2.9f,.55f,.3f);
            // She holds her skirt until she stands again. An arm that let go before would fall through it.
            float dip=min(1,bow*2+w[CURTSY]*(1-min(1,rest*2)));if(dip>0)hand(dip*2,hand*(max(6.6f,min(9.6f,body.side+.4f))+.8f),9.0f-3.6f*bow-.75f*build.up,-1.9f,.40f,.35f);
            float total=min(1,sumW),k=sumW>0?1/sumW:0;
            // Goals are those of the first figure. The other has her shoulders closer together.
            hx[i]=sumX*k-hand*(5.95f-build.axis)*(1-min(1,folded+lap+climb+gather));hy[i]=sumY*k-.95f*build.up*gather*min(1,sumW);hz[i]=sumZ*k;pole[i]=sumP*k;poleBack[i]=sumB*k;
            // Higher hips lift a wide skirt under the hands. Folded hands go up as far as it needs.
            if(folded>0&&build!=Stature.CLASSIC)hy[i]-=min(2.2f,.9f*max(0,body.clear(hx[i],hy[i]+1.2f,hz[i])-(float)sqrt(hx[i]*hx[i]+hz[i]*hz[i])))*folded*(act==2?0:1);
            // Off the cloth, as wide as the gown is there.
            // On another figure the hips are higher, so the hands also go round the skirt when they come back from a curtsy.
            float round=build==Stature.CLASSIC?0:min(1,5*bow+w[CURTSY]);if((folded<.99f||round>0)&&sumW>0){float need=body.clear(hx[i],hy[i]+3*(bow+low),hz[i]),is=(float)sqrt(hx[i]*hx[i]+hz[i]*hz[i])+.001f,push=min(1.5f,max(0,need/is-1))*max(round,1-min(1,folded+climb+lap));hx[i]*=1+push;hz[i]*=1+push;}
            float task=ease(mix(wasDuty[i],duty[i],f));
            if(task>0){float[] t=reached[i];if(total<=0){hx[i]=hand*5.9f;hy[i]=10;hz[i]=-.6f;pole[i]=.3f;poleBack[i]=.3f;}hx[i]=mix(hx[i],t[0],task);hy[i]=mix(hy[i],t[1],task);hz[i]=mix(hz[i],t[2],task);pole[i]=mix(pole[i],t[3],task);poleBack[i]=mix(poleBack[i],t[4],task);total=max(total,task);}
            // Nobody reaches further than the arm.
            float ex=hx[i]-hand*build.joint,ey=hy[i]-1.05f,ez=hz[i],far=(float)sqrt(ex*ex+ey*ey+ez*ez),arm=9.75f*build.limb;
            if(far>arm){float r=arm/far;hx[i]=hand*build.joint+ex*r;hy[i]=1.05f+ey*r;hz[i]=ez*r;}
            hold[i]=ease(mix(wasAble[i],able[i],f))*total;
            // A carried thing swings less than an empty arm, and in a fight it is held ready.
            boolean calmArm=!who.free[i]&&!who.busy;
            armX[i]=calmArm?-.16f*(rest+walk)-.20f*run-.34f*fight*(main?1:.55f):0;armY[i]=calmArm?-hand*(.05f*(rest+walk)+.16f*fight):0;armZ[i]=calmArm?-hand*(.03f+.08f*run):0;
            // An arm that swings has a half closed hand.
            loose[i]=(carried?0:.42f*gather*pc)+.07f*run*pc+.12f*walk*(1-.6f*calm)*pc+.10f*air;
            // The cloth beside the hips rises a moment after the step.
            spread[i]=run*pc*(.40f+.17f*hand*(.55f*c+.83f*n))+bow*.32f+air*.24f;
        }
        reach=mix(1.76f,mix(2.05f,2.75f,calm)*s.stride,walk);reachBack=mix(1.23f,mix(1.5f,2.25f,calm)*s.stride,walk);heel=1.06f;
        reach=mix(reach,REACH*longer,glideOn);reachBack=mix(reachBack,BACK*longer,glideOn);heel=mix(heel,.62f,glideOn);
        reach=mix(reach,2.48f,gather);reachBack=mix(reachBack,1.6f,gather);heel=mix(heel,2.0f,gather);
        reach=mix(reach,4.1f*s.stride,run);reachBack=mix(reachBack,3.5f*s.stride,run);heel=mix(heel,3.1f,run);
        move*=1-.55f*air*(1-run);
        front=(run*pc*(carried?1f:.25f)+air*.35f)*s.lift;ruffle=(run*pc+.35f*air)*s.ruffle;train=run*pc*s.train;swing=run*pc*c*s.hair;line=pc*((.34f+.24f*calm)*walk+.62f*run);hang=air*(1-.62f*floats);move*=1-.92f*floats;split=leap;sweep=run*pc*n;knee=(run+.38f*walk)*pc*c;front+=.45f*max(0,stairs)*walk+.8f*leap;
        sink=bow;back=bow*3.1f;puff=air*soft*max(0,min(1,-up*1.9f));
        // The strength chosen in the settings. The steps stay, only cloth, hair and sway calm down.
        float lively=.25f+.75f*Taste.motion;ruffle*=lively;train*=lively;swing*=lively;sweep*=lively;px*=lively;roll*=lively;
        for(int i=0;i<2;i++)spread[i]*=s.spread;
        // Nobody holds a skirt that does not reach out. High heels lift the whole figure, so the knees stay as they are.
        if(s.spread<.2f)for(int i=0;i<2;i++)hold2[i]=0;else hold2[0]=hold2[1]=1;
        lift(a);if(pose==0){a.purse.hands(a,this,f);a.parasol.hands(a,this,f);}
        q.rotationYXZ(yawing,pitch,roll);inverse.set(q).conjugate();
        for(int i=0;i<2;i++){
            pinch[i]=(1-a.holds(i))*hold2[i]*hold[i]*.25f*bow;at.set(hx[i],hy[i]-HIP,hz[i]);q.transform(at);
            gripX[i]=at.x+px;gripY[i]=at.y+HIP+py;gripZ[i]=at.z+pz;
        }
        net=pose!=0?null:cloth.sample(f,lively*(1-max(lap,flow))*(carried?1:.42f));
        if(pose!=0){figure(body);{a.purse.hands(a,this,f);a.parasol.hands(a,this,f);}lift(a);q.rotationYXZ(yawing,pitch,roll);}
    }
    /** How far a hand that holds nothing is closed. */
    final float[] loose=new float[2];
    private final float[] hold2=new float[2];
    /** Draws a taller figure from the ground up. In a saddle or on a chair she grows from the seat instead, so she neither floats nor sinks. */
    static void grow(com.mojang.blaze3d.vertex.PoseStack s,Avatar a){
        float k=a.outfit()==null?1:a.outfit().build.tall;if(k==1)return;float y=(24-12.5f*min(1,a.gait.side+a.gait.ride+a.gait.chair))/16;
        s.m_252880_(0,y,0);s.m_85841_(k,k,k);s.m_252880_(0,-y,0);
    }
    private void lift(Avatar a){heels=Couturier.heel(a.look,a.gear());if(side+ride+chair<.01f)py-=heels*(1-stream);py+=build.up*(side+ride+chair);}
    void still(){
        live=steps=false;net=null;sunk=0;px=py=pz=pitch=yawing=roll=nod=glance=tip=0;front=ruffle=train=swing=sweep=knee=sink=back=puff=line=hang=split=stairs=side=ride=chair=stream=glide=heels=0;
        for(int i=0;i<2;i++)hold[i]=spread[i]=pinch[i]=loose[i]=armX[i]=armY[i]=armZ[i]=0;
        q.identity();inverse.identity();
    }
    /** Down, a held moment, and slower up again. */
    private float curtsy(float f){
        // Broken off, the last depth fades with the weight of the state.
        if(gesture!=0){float t=min(1,(clock+f)/LENGTH);last=ease(t/.36f)*(1-ease((t-.60f)/.40f));}
        return last;
    }
    private float last;

    // ------------------------------------------------------------------ poses of a wooden figure
    static final String[] POSES={"live","composed","open","presenting","dancing","greeting","striding","guarding"};
    private void set(int i,float x,float y,float z,float out,float behind){hx[i]=x;hy[i]=y;hz[i]=z;pole[i]=out;poleBack[i]=behind;hold[i]=1;}
    /** Stands still for ever. Nothing moves with time, so the finished meshes can be kept. */
    private void figure(Shape body){
        still();live=steps=true;stride=0;move=0;reach=1.76f;reachBack=1.23f;heel=1.06f;float w=max(6.4f,body.side+.4f);
        switch(pose){
            case 1->{set(0,.92f,8.9f,-min(5.1f,body.front+.15f),.42f,.1f);set(1,-.78f,8.4f,-min(5.1f,body.front+.75f),.42f,.1f);}
            case 2->{set(0,w+1.2f,9.3f,-1.4f,.4f,.2f);set(1,-w-1.2f,9.3f,-1.4f,.4f,.2f);}
            case 3->{set(0,w+.3f,9.9f,-.6f,.2f,.1f);set(1,-8.6f,5.4f,-5.2f,.7f,.1f);yawing=-.06f;glance=-.16f;tip=-.04f;}
            case 4->{set(0,9.2f,-1.0f,-4.2f,.8f,.1f);set(1,-w-1.5f,8.4f,-1.6f,.6f,.3f);roll=.05f;yawing=.10f;glance=.18f;tip=.07f;move=.55f;stride=1.2f;}
            case 5->{set(0,w+.3f,9.8f,-.8f,.2f,.1f);set(1,-7.6f,-2.6f,-3.8f,.9f,.1f);tip=-.06f;glance=-.08f;}
            case 6->{set(0,w+.4f,9.7f,1.9f,.2f,.1f);set(1,-w-.4f,9.5f,-2.8f,.2f,.1f);yawing=-.05f;move=.9f;stride=0;reach=2.4f;reachBack=2.0f;pitch=.02f;}
            case 7->{set(0,5.4f,7.0f,-5.0f,.6f,.3f);set(1,-4.6f,7.6f,-4.4f,.5f,.3f);yawing=.10f;pitch=.04f;glance=-.08f;}
            default->{}
        }
        q.rotationYXZ(yawing,pitch,roll);inverse.set(q).conjugate();
    }

    // ------------------------------------------------------------------ applying it
    static final float THIGH=1.05f;
    /** How much higher than on the first figure in a single layer of cloth the hands lie on a lap. Her thighs start higher, and they are rounder. */
    float lap(Shape body,boolean mounted){return THIGH*build.up+(mounted?0:body.crest);}
    /** Turns the ground frame into the frame of the upper body. */
    void body(PoseStack stack){
        if(!live)return;
        stack.m_252880_(px/16,(py+HIP)/16,pz/16);stack.m_252781_(q);stack.m_252880_(0,-HIP/16,0);
    }
    /** Which way things hang in the frame of the upper body. In water and in the air they trail behind the feet. */
    void down(org.joml.Vector3f to){to.set(0,1,0);if(!live)return;inverse.transform(to);to.lerp(new org.joml.Vector3f(0,1,0),stream).normalize();}
    /** Keeps the gaze level while the shoulders work below it. */
    void head(PoseStack stack,float x,float y,float z){
        if(!live)return;
        stack.m_252880_(x/16,y/16,z/16);
        q2.identity().slerp(inverse,.86f);stack.m_252781_(q2);
        q2.rotationYXZ(glance,nod,tip);stack.m_252781_(q2);
        stack.m_252880_(-x/16,-y/16,-z/16);
    }
    private final Quaternionf q2=new Quaternionf();
    /** Everything the picture depends on. */
    void note(float[] to,int n){
        float[] a={px,py,pz,pitch,yawing,roll,nod,glance,tip,stride,move,reach,front,ruffle,train,sweep,swing,knee,sink,puff,hold[0],hold[1],line,hang,heels,split,stairs,side,ride,chair,stream,hx[0],hy[0],hz[0],hx[1],hy[1],hz[1],armX[0],armX[1],spread[0],spread[1]};
        System.arraycopy(a,0,to,n,NOTES);
    }
    static final int NOTES=41;

    /** The outline of a gown where hands pass it: front, and its radius all round at two heights. */
    static final class Shape {
        private static final Map<Object,Shape> known=new WeakHashMap<>();
        private static final int BINS=13;
        static final Shape PLAIN=new Shape();
        float front=3.3f,side=5.9f,brim=8,hem=23;
        private final float[] high=new float[BINS],low=new float[BINS];
        /** Radius of the innermost layer of the skirt in front, for every pixel of height from 10 on. */
        float[] core=new float[16];
        /** How much higher the waist is than on the first figure. Everything is measured down from there. */
        private float up;
        /** How much higher a lap is under this gown than under a single layer of cloth. */
        float crest;
        /** How light the cloth of the skirt is, from its sheer share, and whether a train pulls at it. Added to the weight that the outfit was given. */
        float airy;
        /** Whether another layer lies over the innermost one in front. */
        boolean lined;
        /** How far the innermost layer hangs from the axis at a height. */
        float core(float y){float f=max(0,min(core.length-1.01f,y-10+up));int i=(int)f;return core[i]+(core[i+1]-core[i])*(f-i);}
        private void core(Wardrobe w){
            up=w.build.up;int more=(int)ceil(up);core=new float[16+more];hug=new float[ROUND][DOWN+more];Arrays.fill(core,99);
            for(var p:w.parts){
                if(!(p.slot==5||p.slot==8||p.slot>=13&&p.slot<=15)||!p.visible(w.flags))continue;float[] v=p.mesh.v;
                for(int j=0;j<v.length;j+=8){float x=v[j]*16,y=v[j+1]*16,z=v[j+2]*16;if(z>=0||abs(x)>-z*.9f)continue;int k=(int)round(y-10+up);if(k>=0&&k<core.length)core[k]=min(core[k],(float)sqrt(x*x+z*z));}
            }
            for(int i=0;i<core.length;i++)if(core[i]>98)core[i]=i==0?3.4f:core[i-1]+.3f;
            // A skirt only gets wider. A trim that hangs further in must not count for what is above it.
            for(int i=core.length-2;i>=0;i--)core[i]=min(core[i],core[i+1]+.2f);
            float[] deep=new float[24];int all=0;
            for(var p:w.parts){
                if(!(p.slot==5||p.slot==8||p.slot>=13&&p.slot<=15)||p.component.startsWith("armor")||!p.visible(w.flags))continue;float[] v=p.mesh.v;
                for(int j=0;j<v.length;j+=8){float x=v[j]*16,y=v[j+1]*16,z=v[j+2]*16;if(z>=0||abs(x)>-z*.9f||y<11.5f-up||y>13.5f-up)continue;all++;deep[max(0,min(23,(int)(((float)sqrt(x*x+z*z)-core(y))*6)))]++;}
            }
            // What stands out farthest, like the loop of a bow, does not carry a hand.
            float sum=0;int k=23;for(;k>0&&all>0;k--)if((sum+=deep[k])>.12f*all)break;crest=min(1.9f,.46f*max(0,k/6f-.3f));lined=k>=5;
        }
        private static final int ROUND=9,DOWN=34;private float[][] hug=new float[ROUND][DOWN];
        /** How far the innermost layer hangs from the axis in this direction and at this height, with the train unrolled. */
        float hug(float back,float y){
            float a=(1+back)*.5f*(ROUND-1.001f),f=max(0,min(hug[0].length-1.01f,y-10+up));int i=(int)a,j=(int)f;a-=i;f-=j;float[] u=hug[i],v=hug[i+1];
            return mix(mix(u[j],u[j+1],f),mix(v[j],v[j+1],f),a);
        }
        /** The way down from the waist and the distance from the axis when a train hangs straight. */
        void unroll(float x,float y,float z,float r,float[] to){
            float on=trained&&y>11?ease((z/r-.35f)/.5f)*ease((y-11)/3):0;if(on<=0){to[0]=y;to[1]=r;return;}
            stream(y,z,to);y+=(to[0]-y)*on;z+=(to[1]-z)*on;to[0]=y;to[1]=(float)sqrt(x*x+z*z)+1e-3f;
        }
        private void hug(Wardrobe w){
            int rows=hug[0].length;for(float[] h:hug)Arrays.fill(h,99);float[] to=new float[3];
            for(var p:w.parts){
                if(!(p.slot==5||p.slot==8||p.slot>=13&&p.slot<=15)||p.component.startsWith("armor")||!p.visible(w.flags))continue;float[] v=p.mesh.v;
                for(int k=0;k<v.length;k+=8){
                    float x=v[k]*16,y=v[k+1]*16,z=v[k+2]*16;if(y<10-up)continue;float r=(float)sqrt(x*x+z*z)+1e-3f;int i=(int)round((1+z/r)*.5f*(ROUND-1));
                    unroll(x,y,z,r,to);y=to[0];r=to[1];int j=min(rows-1,(int)round(y-10+up));if(j>=0)hug[i][j]=min(hug[i][j],r);}
            }
            for(float[] h:hug){float last=3.4f;for(int j=0;j<rows;j++)if(h[j]>98)h[j]=last;else last=h[j];}
            for(int n=0;n<2;n++)for(int j=0;j<rows;j++){float a=hug[0][j];for(int i=1;i<ROUND-1;i++){float b=hug[i][j];hug[i][j]=.25f*a+.5f*b+.25f*hug[i+1][j];a=b;}}
        }
        static Shape of(Avatar a){
            Wardrobe w=a.outfit();if(w==null)return PLAIN;
            Shape s=known.get(w.parts);if(s!=null)return s;
            s=new Shape();s.front=2.6f;s.side=4.6f;s.brim=5;s.hem=10;
            for(var p:w.parts){
                if(p.slot!=2&&p.slot!=5&&p.slot!=8||p.component.equals("stole")||!p.visible(w.flags))continue;float[] v=p.mesh.v;
                for(int j=0;j<v.length;j+=8){
                    float x=abs(v[j]*16),y=v[j+1]*16,z=v[j+2]*16;
                    if(p.slot==5)s.hem=max(s.hem,y);
                    if(x<2.6f&&y>7.4f&&y<9.6f)s.front=max(s.front,-z);
                    if(abs(z)<2.4f&&y>8.6f&&y<11)s.side=max(s.side,x);
                    if(abs(z)<2.4f&&y>13.6f&&y<15.6f)s.brim=max(s.brim,x);
                    if(y<7||y>12)continue;
                    int k=(int)round(atan2(x,-z)/PI*(BINS-1));float r=(float)sqrt(x*x+z*z);
                    if(y<9.6f)s.high[k]=max(s.high[k],r);if(y>8.8f)s.low[k]=max(s.low[k],r);
                }
            }
            s.fold(w);s.core(w);s.rail(w);s.hug(w);float all=0,thin=0;for(var p:w.parts)if((p.slot==5||p.slot==8||p.slot>=13&&p.slot<=15)&&p.visible(w.flags)){int n=p.mesh.weight.length;all+=n;if(p.alpha)thin+=n;}s.airy=all==0?0:(s.trained?.10f:0)-.40f*thin/all;known.put(w.parts,s);return s;
        }
        /** The middle of the train behind her as a curve, one point for each pixel of y + z from 12 on, and the same curve when the train streams along her legs. */
        private static final int RAIL=54;private final float[] railY=new float[RAIL],railZ=new float[RAIL],flowY=new float[RAIL],flowZ=new float[RAIL],bend=new float[RAIL];
        /** Whether anything trails at all. */
        boolean trained;
        private void rail(Wardrobe w){
            float[] best=new float[RAIL];Arrays.fill(best,-99);
            for(var p:w.parts){
                if(p.slot!=5&&p.slot!=8||p.component.startsWith("armor")||!p.visible(w.flags))continue;float[] v=p.mesh.v;
                for(int j=0;j<v.length;j+=8){float x=v[j]*16,y=v[j+1]*16,z=v[j+2]*16;if(abs(x)>2.6f||z<0||y<11)continue;int k=(int)round(y+z-12);if(k>=0&&k<RAIL&&z-y>best[k]){best[k]=z-y;railY[k]=y;railZ[k]=z;}}
            }
            int last=-1;for(int k=0;k<RAIL;k++)if(best[k]>-98)last=k;if(last<8)return;trained=railZ[last]>7.5f;
            for(int k=0;k<RAIL;k++)if(best[k]<-98){int a=k-1,b=k+1;while(b<=last&&best[b]<-98)b++;
                if(a<0){int f=0;while(best[f]<-98)f++;railY[k]=12+k-3;railZ[k]=3;}
                else if(b>last){railY[k]=railY[a];railZ[k]=railZ[a]+1;}
                else{float f=1f/(b-a);railY[k]=railY[a]+(railY[b]-railY[a])*f;railZ[k]=railZ[a]+(railZ[b]-railZ[a])*f;}}
            for(int n=0;n<5;n++){float[] y=railY.clone(),z=railZ.clone();for(int k=1;k<RAIL-1;k++){railY[k]=.25f*y[k-1]+.5f*y[k]+.25f*y[k+1];railZ[k]=.25f*z[k-1]+.5f*z[k]+.25f*z[k+1];}}
            flowY[0]=railY[0];flowZ[0]=railZ[0];
            for(int k=0;k<RAIL;k++){
                int a=max(0,k-1),b=min(RAIL-1,k+1);float ty=max(.02f,railY[b]-railY[a]),tz=railZ[b]-railZ[a],is=(float)atan2(tz,ty),to=is<.10f?is:.10f-.05f*(is-.10f);bend[k]=is-to;
                if(k>0){float dy=railY[k]-railY[k-1],dz=railZ[k]-railZ[k-1],l=(float)sqrt(dy*dy+dz*dz),m=.5f*(bend[k]+bend[k-1]),c=(float)cos(m),s=(float)sin(m);flowY[k]=flowY[k-1]+dy*c+dz*s;flowZ[k]=flowZ[k-1]+dz*c-dy*s;}
            }
        }
        /** Where a point of the standing skirt lies when the train streams: y, z, and by how much the cloth has turned. Every layer keeps its distance. */
        void stream(float y,float z,float[] to){
            float f=max(0,min(RAIL-1.01f,y+z-12));int k=(int)f;f-=k;float a=bend[k]+(bend[k+1]-bend[k])*f,c=(float)cos(a),s=(float)sin(a),ry=railY[k]+(railY[k+1]-railY[k])*f,rz=railZ[k]+(railZ[k+1]-railZ[k])*f,oy=y-ry,oz=z-rz;
            to[0]=flowY[k]+(flowY[k+1]-flowY[k])*f+oy*c+oz*s;to[1]=flowZ[k]+(flowZ[k+1]-flowZ[k])*f+oz*c-oy*s;to[2]=a;
        }
        /** Vanilla wings start one pixel behind the back and go out a little more than a quarter. */
        float wingsFrom=1,wingsOut=.268f;
        private void fold(Wardrobe w){
            float[] back=new float[20];
            for(var p:w.parts){
                if(p.slot!=2&&p.slot!=5&&p.slot!=8&&p.slot!=9&&p.slot!=11||p.alpha&&p.slot!=9||!p.visible(w.flags))continue;float[] v=p.mesh.v;
                for(int j=0;j<v.length;j+=8){float x=abs(v[j]*16),y=v[j+1]*16,z=v[j+2]*16;if(x<5+y*.27f&&y>=0&&y<19.5f){int k=(int)y;back[k]=max(back[k],z);}}
            }
            // Off the shoulders first, then as steep as the skirt lets them hang.
            for(int k=0;k<8;k++)wingsFrom=max(wingsFrom,min(4.8f,back[k]+.75f-.268f*k));
            for(int k=8;k<20;k++)wingsOut=max(wingsOut,min(.8f,(back[k]+.5f-wingsFrom)/(k+.3f)));
        }
        /** How far a hand at this place has to be from the middle. */
        float clear(float x,float y,float z){
            double t=atan2(abs(x),-z)/PI*(BINS-1);int k=min(BINS-2,(int)t);float f=(float)(t-k),d=max(0,min(1,(y-8)/2.2f));
            return mix(mix(high[k],high[k+1],f),mix(low[k],low[k+1],f),d)+.85f;
        }
    }
}

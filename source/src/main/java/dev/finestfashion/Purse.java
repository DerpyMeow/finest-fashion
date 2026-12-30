package dev.finestfashion;

import java.io.*;
import java.util.*;
import net.minecraft.client.renderer.MultiBufferSource;
import com.mojang.blaze3d.vertex.PoseStack;
import org.joml.*;
import dev.finestfashion.FinestFashion.*;
import dev.finestfashion.Wardrobe.Part;
import static java.lang.Math.*;

/**
 * The handbag of one figure: which way it is carried, how it swings and where the strap runs.
 * It is worn over any outfit and belongs to none. Hand, shoulder and gown decide its place in every frame, so it needs no pose of its own.
 * All lengths are pixels of the model in the frame of the upper body: x to her left, y down, z back.
 */
final class Purse {
    static final int SLOT=20;
    /** Ways to carry. The first six are the names in Look.CARRIES. In a lap and on show nobody chooses them. */
    static final int USUAL=0,HAND=1,ELBOW=2,SHOULDER=3,CROSS=4,CLUTCH=5,LAP=6,SHOW=7,/** On her lap while her hands do something else. */ASIDE=8;
    /**
     * wide, high, deep: size of the body. eyeX, eyeY, eyeZ: where the strap leaves it. grip: how high its own handles reach, or 0.
     * usual: the way it is carried unless something else is chosen. ways: all of them. charm: where its pendant hangs from.
     */
    record Kind(String id,String house,String title,float wide,float high,float deep,float eyeX,float eyeY,float eyeZ,float grip,int usual,List<Integer> ways,float[] charm,String says){
        /** What the salon says about it. */
        String words(){return "House of "+house+". "+(says!=null?says:switch(id){
            case "chandelle"->"Diamond quilting in burgundy leather, gold chain laced with leather, and a flame between two crescents.";
            case "coquelle"->"Hand-set beads and roses on lagoon blue inside a braided border, closed with a scallop shell.";
            case "channoir"->"A great bow in black patent leather with two short handles, a slender chain and a cat that watches over it.";
            case "chenille"->"Ivory bouclé quilted into diamonds, a soft gold chain and a butterfly for a clasp.";
            default->"A rose garden painted on blush leather, with belt, padlock, key bell and two rolled handles.";});}
    }
    static final Map<String,Kind> KINDS=new LinkedHashMap<>();
    private static void kind(String id,String house,String title,float w,float h,float d,float ex,float ey,float ez,float grip,int usual,Integer... ways){KINDS.put(id,new Kind(id,house,title,w,h,d,ex,ey,ez,grip,usual,List.of(ways),PENDANT,null));}
    private static final float[] PENDANT={-.98f,.36f,-.86f};
    /** A bag that is an asset by itself. m: the seven measures of Kind. It is only offered if the library brought it. */
    private static void single(String id,String house,String title,float[] m,float[] charm,int usual,String says,Integer... ways){if(Catalog.OPTIONS.get("handbag").contains(id))KINDS.put(id,new Kind(id,house,title,m[0],m[1],m[2],m[3],m[4],m[5],m[6],usual,List.of(ways),charm==null?PENDANT:charm,says));}
    static{
        kind("chandelle","Chandelle","The Vesper Flap",5.7f,3.6f,1.9f,2.18f,-.10f,.24f,0,SHOULDER,SHOULDER,CROSS,HAND,ELBOW,CLUTCH);
        kind("coquelle","Coquelle","The Lagoon Flap",5.3f,3.5f,1.9f,1.98f,-.10f,.26f,0,CROSS,CROSS,SHOULDER,HAND,ELBOW,CLUTCH);
        kind("channoir","Channoir","The Minou Bow",5.9f,3.4f,1.7f,2.86f,.32f,0,1.20f,HAND,HAND,ELBOW,SHOULDER,CROSS,CLUTCH);
        kind("chenille","Chenille","The Bouclé Flap",5.4f,3.5f,2.2f,2.00f,-.10f,.28f,0,SHOULDER,SHOULDER,CROSS,HAND,ELBOW,CLUTCH);
        kind("birdkin","Hermine","The Birdkin Jardin",5.9f,4.6f,2.6f,0,0,0,2.74f,ELBOW,ELBOW,HAND);
        // Twelve of 3.0, one for each picture its owner chose. Rings at the sides or eyelets in the flap decide where the strap leaves.
        single("a8_3_6","Vauclair","The Polestar Velvet",new float[]{5.80f,3.40f,1.90f,2.23f,-.10f,.24f,.00f},null,SHOULDER,"Midnight velvet in padded chevrons, a heavy gold chain with a velvet shoulder strap, and a star for a clasp.",SHOULDER,CROSS,HAND,ELBOW,CLUTCH);
        single("a8_3_7","Lunette","The Acorn Crescent",new float[]{6.20f,3.60f,1.80f,2.98f,-.24f,.00f,.00f},new float[]{-2.72f,.20f,-.22f},SHOULDER,"A crescent of coated canvas with oak leaves and acorns, closed with a zip, on a chain and a leather strap.",SHOULDER,CROSS,HAND,ELBOW);
        single("a8_3_8","Marlowe","The Harbour Denim",new float[]{6.00f,3.20f,1.90f,2.46f,-.18f,.00f,2.55f},new float[]{-2.42f,.10f,-.30f},SHOULDER,"Indigo denim woven with tendrils and buds, a belt with a great buckle, a short handle on clips and a long strap.",SHOULDER,CROSS,HAND,ELBOW);
        single("a8_3_9","Serenade","The Lyre Baguette",new float[]{6.00f,2.70f,1.80f,2.62f,.04f,.00f,.00f},new float[]{.00f,2.12f,-1.08f},SHOULDER,"A slender baguette in mirror-bright burgundy, with a golden lyre that carries a drop of ruby glass.",SHOULDER,HAND,ELBOW,CROSS,CLUTCH);
        single("a8_3_10","Palatine","The Palatine Croco",new float[]{6.00f,4.60f,2.60f,.00f,.00f,.00f,2.70f},new float[]{-.93f,.36f,-.90f},ELBOW,"Fuchsia crocodile with two rolled handles, a belt with a sunburst lock, padlock, key bell and golden feet.",ELBOW,HAND);
        single("a8_3_11","Violaine","The Lavender Matelassé",new float[]{5.90f,3.60f,1.90f,2.33f,-.10f,.24f,.00f},null,SHOULDER,"Lavender leather in puffed diamonds under a double flap, a chain laced with leather and a sprig for a clasp.",SHOULDER,CROSS,HAND,ELBOW,CLUTCH);
        single("a8_3_12","Noctelle","The Night Owl Tote",new float[]{6.00f,4.20f,2.40f,.00f,.00f,.00f,2.72f},new float[]{-1.62f,.24f,-1.10f},ELBOW,"An open tote in black diamonds, two pairs of chain handles in great rings, and an owl that keeps watch.",ELBOW,HAND);
        single("a8_3_13","Belrive","The Regatta",new float[]{5.40f,3.50f,1.90f,2.65f,.12f,.00f,1.16f},null,HAND,"Cream leather in slanting channels, navy piping, handle and strap, and a ship's wheel to close it.",HAND,ELBOW,SHOULDER,CROSS);
        single("a8_3_14","Paravent","The Folding Screen",new float[]{5.70f,3.60f,2.40f,2.77f,.20f,.00f,1.24f},null,HAND,"Rose leather that folds like a screen, every edge in black, with two crossed squares set with pearls.",HAND,ELBOW,SHOULDER,CROSS);
        single("a8_3_15","Rosepalais","The Rose Palace Duet",new float[]{6.00f,4.40f,2.60f,.00f,.00f,.00f,2.55f},new float[]{-.92f,.36f,-.88f},ELBOW,"Rose and cream leather in two tones, rolled handles, a belt with a rose window, padlock and key bell.",ELBOW,HAND);
        single("a8_3_16","Amirale","The Admiral",new float[]{6.00f,4.20f,2.50f,2.85f,.28f,.00f,2.30f},new float[]{-1.08f,.36f,-.96f},ELBOW,"Navy pebbled leather with a compass rose, two rolled handles, a long strap and a padlock on its fob.",ELBOW,HAND,SHOULDER,CROSS);
        single("a8_3_17","Cachet","The Sealed Letter",new float[]{6.10f,3.30f,1.70f,2.43f,-.10f,.24f,.00f},null,SHOULDER,"A burgundy envelope in glossy chevrons, sealed with red wax and a quill, on two chains with a leather rest.",SHOULDER,CROSS,HAND,ELBOW,CLUTCH);
    }
    static Kind kind(Look l){Look.Piece p=l==null?null:l.piece("handbag");return p==null||p.from==null?null:KINDS.get(p.from);}
    static int way(Look l,Kind k){return k.ways.contains(l.carry)?l.carry:k.usual;}

    // ------------------------------------------------------------------ the meshes
    static final Atelier.Sheet SHEET=Atelier.sheet("wardrobe/handbags.png",Atelier.letters("handbags"));
    static final int BODY=0,HANDLE=1,CHARM=2,STRAP=3;
    private static Map<String,List<Part>> shelf;private static final Map<String,List<Part>> alone=new HashMap<>();
    static final List<String> LIMBS=List.of("body","handle","charm","strap");
    /** The pieces of a bag as they were made. */
    static synchronized List<Part> parts(String id){
        if(Catalog.single(id))return alone.computeIfAbsent(id,k->{
            var out=new ArrayList<Part>();var names=Catalog.entry(k).panels;int i=0;
            for(Part p:Composer.whole(k)){Part q=new Part(p,p.mesh,p.cloth,true);q.component="handbag";q.limb=LIMBS.indexOf(names.get(i++).piece());out.add(q);}
            return out;
        });
        if(shelf==null){
            var m=new HashMap<String,List<Part>>();
            try(var in=new DataInputStream(Wardrobe.read("handbags.bin"))){
                int format=in.readInt();in.readInt();in.readUnsignedShort();int n=in.readUnsignedShort();var names=Catalog.entry("handbags").panels;
                for(int i=0;i<n;i++){
                    Part p=new Part(in,format==0x52573032);String[] a=names.get(i).piece().split("_");p.cloth=SHEET.solid;p.component="handbag";
                    p.limb=LIMBS.indexOf(a[1]);m.computeIfAbsent(a[0],k->new ArrayList<>()).add(p);
                }
            }catch(IOException e){throw new UncheckedIOException(e);}
            shelf=m;
        }
        return shelf.getOrDefault(id,List.of());
    }

    // ------------------------------------------------------------------ advanced once per tick
    private int way,side,oldWay,oldSide,since=999;private float turned=1,wasTurned=1,blow,wasBlow;private boolean known;private String carried;
    private final Spring fore=new Spring(),out=new Spring(),yaw=new Spring(),charm=new Spring();
    private double x,y,z;private float facing,speed;
    /** How long she keeps the bag ready in her hand after a blow, in ticks. */
    private static final int READY=46;
    void reset(){known=false;}
    void tick(Avatar a){
        Look l=a.look;Kind k=kind(l);wasTurned=turned;wasBlow=blow;
        if(k==null){known=false;carried=null;return;}
        Actor p=a.actor;boolean punch=p.punch;since=punch?0:min(999,since+1);
        choose(a,l,k);
        boolean fixed=a.gait.pose!=0||l.wood==3;
        if(!known||!k.id.equals(carried)||fixed){way=oldWay=nextWay;side=oldSide=nextSide;turned=wasTurned=1;carried=k.id;if(!known){fore.reset();out.reset();yaw.reset();charm.reset();x=p.x;y=p.y;z=p.z;facing=p.yaw;blow=wasBlow=0;}known=true;}
        else{
            // One change is finished before the next one begins.
            if(turned>=1&&(way!=nextWay||side!=nextSide)){oldWay=way;oldSide=side;way=nextWay;side=nextSide;turned=wasTurned=0;}
            turned=min(1,turned+(striking?.34f:.14f));
        }
        blow=max(0,min(1,blow+(striking&&since<7?.5f:-.2f)));
        // It hangs on a thread: it stays behind when she starts, and goes on when she stops.
        double dx=p.x-x,dy=p.y-y,dz=p.z-z;x=p.x;y=p.y;z=p.z;float spin=(p.yaw-facing)%360;if(spin>180)spin-=360;if(spin<-180)spin+=360;facing=p.yaw;
        if(fixed||dx*dx+dz*dz>2.25||abs(dy)>2.6){dx=dy=dz=0;spin=0;}
        double t=toRadians(p.yaw);float ahead=(float)(dz*cos(t)-dx*sin(t)),across=(float)(dx*cos(t)+dz*sin(t));
        float now=(float)sqrt(dx*dx+dz*dz);speed+=(min(1,now*4.6f)-speed)*.3f;
        boolean still=p.riding||fixed;
        fore.advance(still?0:FinestFashion.clamp(ahead*1.15f,-.34f,.42f),.20f,.74f);
        out.advance(still?0:FinestFashion.clamp(-across*1.0f+spin*.006f,-.30f,.30f),.20f,.72f);
        yaw.advance(still?0:FinestFashion.clamp(-spin*.022f,-.55f,.55f),.16f,.74f);
        charm.advance(still?0:FinestFashion.clamp(ahead*1.5f+(float)dy*.8f,-.4f,.5f),.26f,.80f);
    }
    private int nextWay,nextSide;private boolean striking;
    private void choose(Avatar a,Look l,Kind k){
        Actor p=a.actor;Wardrobe w=a.outfit();int main=p.right?-1:1;
        if(l.wood==3){nextWay=SHOW;nextSide=1;striking=false;return;}
        // Both hands are in a muff, round flowers or in the fur.
        boolean both=w!=null&&(w.flags&Look.OUTER)!=0&&(w.rope!=null||w.fur&&!w.lace);
        int fan=l.on(Look.FAN)?p.hand():0,shade=a.parasol.hand(),s=l.arm==1?1:l.arm==2?-1:fan!=0?-fan:shade!=0?-shade:-main,m=way(l,k);
        striking=l.strike&&since<READY&&free(p,main)&&!p.riding&&!p.swimming&&!p.gliding&&!p.climbing;
        if(striking){nextWay=HAND;nextSide=main;return;}
        // An empty fist that strikes without the bag has to be free of it.
        if(!l.strike&&since<24&&s==main&&m!=SHOULDER&&m!=CROSS&&free(p,-s))s=-s;
        if(m!=SHOULDER&&m!=CROSS){
            if((!free(p,s)||shade==s)&&free(p,-s)&&fan!=-s&&shade!=-s)s=-s;
            boolean hand=free(p,s)&&!both&&fan!=s&&shade!=s;
            if(p.riding)m=hand?LAP:ASIDE;else if(!hand||p.climbing)m=ELBOW;else if((p.swimming||p.gliding)&&m!=HAND)m=HAND;
        }
        nextWay=m;nextSide=s;
    }
    private static boolean free(Actor p,int s){return p.free[s>0?0:1];}

    // ------------------------------------------------------------------ one frame
    /** Share of the new way in this frame, the strike, and the swinging. */
    private float share,strike,swing,a,b,c,d;
    /** How much each hand belongs to the bag, and how far it closes round it. */
    final float[] holds=new float[2],clasps=new float[2];
    private static float ease(float a){a=max(0,min(1,a));return a*a*(3-2*a);}
    private static float mix(float a,float b,float f){return a+(b-a)*f;}
    boolean worn(){return known;}
    void sample(Avatar v,float f){
        holds[0]=holds[1]=clasps[0]=clasps[1]=0;if(!known)return;
        share=ease(mix(wasTurned,turned,f));strike=ease(mix(wasBlow,blow,f));Actor p=v.actor;
        swing=p.player!=null?p.player.m_21324_(f):p.swing;
        float lively=.35f+.65f*Taste.motion;a=fore.at(f)*lively;b=out.at(f)*lively;c=yaw.at(f)*lively;d=charm.at(f)*lively;
    }
    /** Leads the hands to the bag. Called when the pose of the figure is complete. */
    void hands(Avatar v,Gait g,float f){
        if(!known)return;
        Contour body=Contour.of(v.outfit());
        if(share<1)goal(v,g,body,oldWay,oldSide,1-share);goal(v,g,body,way,side,share);
        if(strike>0){
            // Back and out, then forward across the body with a straight arm, and home again.
            int s=v.actor.right?-1:1,i=s>0?0:1;float t=swing>0?swing:1,go=ease((t-.10f)/.48f),angle=mix(1.75f,-.62f,go),far=mix(6.6f,8.7f,go*(1-ease((t-.6f)/.4f)));
            float x=s*(1.7f+(float)sin(angle)*far),z=-(float)cos(angle)*far,y=mix(5.6f,4.1f,go);to(g,i,x,y,z,.7f,.4f,strike*(1-.6f*ease((t-.72f)/.28f)));clasps[i]=max(clasps[i],strike);
        }
    }
    private void to(Gait g,int i,float x,float y,float z,float pole,float behind,float w){reach(g,i,x,y,z,pole,behind,w);}
    /** Leads a hand to a place as far as the arm goes. */
    static void reach(Gait g,int i,float x,float y,float z,float pole,float behind,float w){
        if(w<=0)return;float h=g.hold[i],k=h<=.001f?1:w/(w+h*(1-w));
        g.hx[i]=mix(g.hx[i],x,k);g.hy[i]=mix(g.hy[i],y,k);g.hz[i]=mix(g.hz[i],z,k);g.pole[i]=mix(g.pole[i],pole,k);g.poleBack[i]=mix(g.poleBack[i],behind,k);g.hold[i]=h+(1-h)*w;
        float sx=i==0?g.build.joint:-g.build.joint,arm=9.8f*g.build.limb,ex=g.hx[i]-sx,ey=g.hy[i]-1.05f,ez=g.hz[i],far=(float)sqrt(ex*ex+ey*ey+ez*ez);
        if(far>arm){float r=arm/far;g.hx[i]=sx+ex*r;g.hy[i]=1.05f+ey*r;g.hz[i]=ez*r;}
    }
    private void goal(Avatar v,Gait g,Contour body,int m,int s,float w){
        int i=s>0?0:1;Actor p=v.actor;Kind k=kind(v.look);if(k==null||m==SHOW||!p.free[i])return;
        w*=g.pose!=0?1:g.able(i);if(w<=0)return;
        float step=(float)cos(g.stride*.6662f)*s*speed,run=max(g.spread[0],g.spread[1])>.2f&&p.sprinting?1:0;
        switch(m){
            case HAND->{
                // Beside a wide skirt she holds it higher and further out, so it hangs before the cloth and not on it.
                float full=body.radius(1.5f,11,15),lift=ease((full-6.2f)/3.6f),wide=mix(6.4f,9.2f,lift);
                if(p.swimming||p.gliding)to(g,i,s*mix(6.6f,8.2f,lift),mix(10.4f,7.2f,lift),mix(.6f,-4.6f,lift),.35f+.3f*lift,.4f,w);
                // In a figure with a set pose the hand that hangs down takes the bag.
                else to(g,i,s*(wide+.5f*run*(1-lift)),10.05f-.5f*run*(1-lift)-3.0f*lift,-.6f-1.9f*lift-1.25f*step,.16f+.3f*run+.45f*lift,.35f,w*(g.pose!=0?.85f:1));
                holds[i]=max(holds[i],w);clasps[i]=max(clasps[i],w);
            }
            case ELBOW->{
                // Under a muff or with a thing in the hand the arm stays as it is.
                if(busy(v,s)||p.climbing)return;
                float wide=min(8.6f,max(7.1f,body.radius(1.2f,8,13)+1.5f));
                to(g,i,s*wide,5.7f+.25f*step,-4.9f-.45f*step,.55f,.55f,w);holds[i]=max(holds[i],w);clasps[i]=max(clasps[i],.45f*w);
            }
            case SHOULDER->{
                if(busy(v,s)||p.climbing||p.swimming||p.gliding)return;
                float[] q=beside(k,v.look,body);q[1]=raised(g,v,q[1],k.high);
                to(g,i,s*(q[0]+.35f),min(10.2f,q[1]+2.5f),-3.5f-.2f*step,1.05f,.75f,w*(p.riding?.7f:1));holds[i]=max(holds[i],w);clasps[i]=max(clasps[i],.30f*w);
            }
            case CROSS->{
                if(busy(v,s)||p.climbing||p.swimming||p.gliding||p.riding)return;
                float[] q=before(k,v.look,body);float r=q[0]+.55f*k.deep+.75f,on=w*(1-.8f*run);
                to(g,i,s*(float)sin(q[2]+.10f)*r,q[1]+.75f,-(float)cos(q[2]+.10f)*r,.75f,.30f,on);holds[i]=max(holds[i],on);clasps[i]=max(clasps[i],.15f*w);
            }
            case CLUTCH->{
                float r=body.radius(.60f,7,11)+k.deep+.80f,low=knees(g);to(g,i,s*(float)sin(.52f)*r,9.35f+.12f*step-2.2f*low,-(float)cos(.52f)*r-1.2f*low,.80f,.25f,w);holds[i]=max(holds[i],w);clasps[i]=max(clasps[i],.35f*w);
            }
            case LAP->{
                float top=LAPS-lap(g,v)-k.high;boolean own=k.grip>0;to(g,i,s*(own?1.3f:2.4f),own?top-k.grip+.25f:top-.35f,own?-6.0f:-6.3f,.75f,.25f,w);holds[i]=max(holds[i],w);clasps[i]=max(clasps[i],(own?1:.25f)*w);
            }
            default->{}
        }
    }
    /** Both hands together, a fan or an umbrella: the hand on this side has something else to do. */
    private static boolean busy(Avatar v,int s){
        Wardrobe w=v.outfit();return w!=null&&(w.flags&Look.OUTER)!=0&&(w.rope!=null||w.fur&&!w.lace)||v.look.on(Look.FAN)&&v.actor.hand()==s||v.parasol.hand()==s;
    }
    /** Height of a lap. */
    private static final float LAPS=11.0f;
    /** How far the knees of the slender figure come up before her in a crouch, from 0 to 1. */
    private static float knees(Gait g){return g.sunk/2.1f*min(1,g.build.up/2);}
    /** What a lap lies higher under several layers and a wide skirt, and with a waist that sits higher. */
    private static float lap(Gait g,Avatar v){return max(g.chair,.85f*max(g.side,g.ride))*(Gait.Shape.of(v).crest+puff(v))+Gait.THIGH*g.build.up*max(g.chair,max(g.side,g.ride));}
    /** A full skirt bulges over the knees. A bag stands on the cloth, not in it. */
    private static float puff(Avatar v){return 1.35f*ease((Contour.of(v.outfit()).radius(1.5f,11,15)-6.2f)/2.4f);}
    /** Under the arm: distance of the middle from the body, height of the upper edge, how much further out the lower edge is. */
    private static float[] beside(Kind k,Look l,Contour body){
        float top=body.shoulder(4.3f),y=max(4.4f,min(12.5f,top+6.9f*l.strap)),r=body.radius(1.55f,y,y+1.6f),low=max(r,body.radius(1.55f,y+k.high-1.4f,y+k.high));return new float[]{r+.5f*k.deep+.10f,y,low-r};
    }
    /** Seated, the skirt comes up round her hips, and in the water it streams along them. A bag under the arm stays above it, and in the water below a wide sleeve. */
    private static float raised(Gait g,Avatar v,float y,float high){
        y=mix(y,min(y,LAPS-lap(g,v)-high+1.3f),ease(min(1,g.side+g.ride+g.chair)));return max(2.6f,mix(y,max(8f,min(y,12f-high)),g.stream));
    }
    /** Before the hip: distance of the back, height of the upper edge, and where round the body, from the front. */
    private static float[] before(Kind k,Look l,Contour body){
        float y=max(5.2f,min(13.5f,9.0f+12.5f*(l.strap-1))),t=.86f;float r=max(body.radius(t-.42f,y,y+k.high*.5f)*(float)cos(.30f),max(body.radius(t,y,y+k.high*.6f),body.radius(t+.42f,y,y+k.high*.5f)*(float)cos(.30f)));return new float[]{r,y,t};
    }

    // ------------------------------------------------------------------ where everything is
    private static final int N=96;
    /** The place of a bag: its frame, and the strap as points with the direction it faces. */
    private static final class Hang {
        final Vector3f at=new Vector3f();final Quaternionf turn=new Quaternionf();
        final float[] p=new float[N*3],o=new float[N*3];float length;boolean strap;
        // Collected points before they are spread evenly.
        private final float[] q=new float[600],w=new float[600];private int n;
        void begin(){n=0;strap=false;}
        void add(float x,float y,float z,Vector3f out){if(n>=200)return;q[n*3]=x;q[n*3+1]=y;q[n*3+2]=z;w[n*3]=out.x;w[n*3+1]=out.y;w[n*3+2]=out.z;n++;}
        void add(Vector3f a,Vector3f out){add(a.x,a.y,a.z,out);}
        void end(){
            strap=n>1;if(!strap){length=0;return;}
            float[] far=new float[n];for(int i=1;i<n;i++){float x=q[i*3]-q[i*3-3],y=q[i*3+1]-q[i*3-2],z=q[i*3+2]-q[i*3-1];far[i]=far[i-1]+(float)sqrt(x*x+y*y+z*z);}
            length=far[n-1];int j=0;
            for(int i=0;i<N;i++){float s=length*i/(N-1);while(j<n-2&&far[j+1]<s)j++;float f=far[j+1]>far[j]?max(0,min(1,(s-far[j])/(far[j+1]-far[j]))):0;for(int k=0;k<3;k++){p[i*3+k]=mix(q[j*3+k],q[j*3+3+k],f);o[i*3+k]=mix(w[j*3+k],w[j*3+3+k],f);}}
        }
    }
    private final Hang now=new Hang(),was=new Hang();
    /** Points of both arms in this frame: fore-arm, wrist, palm. */
    private final Vector3f[][] arms={{new Vector3f(),new Vector3f(),new Vector3f()},{new Vector3f(),new Vector3f(),new Vector3f()}};
    private final Matrix4f inverse=new Matrix4f(),torso=new Matrix4f();
    void begin(PoseStack.Pose chest,PoseStack.Pose body){chest.m_252922_().invert(inverse);inverse.mul(body.m_252922_(),torso);}
    /** A point of an arm, given in the space of the camera. */
    void arm(int i,int k,Vector3f world){inverse.transformPosition(world.x,world.y,world.z,arms[i][k]).mul(16);}
    private final Vector3f down=new Vector3f(),t0=new Vector3f(),t1=new Vector3f(),t2=new Vector3f(),t3=new Vector3f(),e0=new Vector3f(),e1=new Vector3f(),face=new Vector3f();
    private final Quaternionf r0=new Quaternionf();

    /** Turns the bag: its own down becomes dir, and it is turned round that by angle first. */
    private void orient(Hang h,Look.Piece piece,Vector3f dir,float angle,int s){
        h.turn.identity().rotationTo(0,1,0,dir.x,dir.y,dir.z).rotateY(angle);
        if(piece!=null&&(piece.pitch!=0||piece.yaw!=0||piece.roll!=0))h.turn.rotateY((float)toRadians(piece.yaw*s)).rotateX((float)toRadians(piece.pitch)).rotateZ((float)toRadians(piece.roll*s));
    }
    /** An eyelet, or any other point of the bag, in the frame of the upper body. */
    private static Vector3f on(Hang h,float x,float y,float z,float size,Vector3f to){return h.turn.transform(to.set(x*size,y*size,z*size)).add(h.at);}
    /** The strap from both eyelets over something round at a point. laps: once or twice. */
    private void loops(Hang h,Kind k,float size,Vector3f top,float radius,int laps){
        h.turn.transform(face.set(0,0,-1));Vector3f x=h.turn.transform(new Vector3f(1,0,0)),up=h.turn.transform(new Vector3f(0,-1,0));h.begin();
        for(int j=0;j<laps;j++){
            float z=laps==1?0:(j==0?-.14f:.14f);on(h,-k.eyeX,k.eyeY,k.eyeZ,size,e0);on(h,k.eyeX,k.eyeY,k.eyeZ,size,e1);
            if(j>0){on(h,-k.eyeX*.96f,.45f,0,size,t3);h.add(t3,face);}
            h.add(e0,face);
            for(int i=0;i<=8;i++){double t=PI*i/8;float u=-(float)cos(t)*radius,v=(float)sin(t)*radius;h.add(top.x+x.x*u+up.x*v-face.x*z,top.y+x.y*u+up.y*v-face.y*z,top.z+x.z*u+up.z*v-face.z*z,face);}
            h.add(e1,face);if(j<laps-1){on(h,k.eyeX*.96f,.45f,0,size,t3);h.add(t3,face);}
        }
        h.end();
    }
    /** Leans a hanging bag outwards until it lies on the skirt. at: where it hangs from, reach: from there to its middle. */
    private void rest(Vector3f at,Vector3f dir,float reach,float half,Contour body,float limit){
        for(int i=0;i<2;i++){
            float x=at.x+dir.x*reach,y=at.y+dir.y*reach,z=at.z+dir.z*reach,r=(float)sqrt(x*x+z*z)+1e-3f,need=min(limit,body.radius((float)atan2(abs(x),-z),y-1.6f,y+1.9f))+half;
            if(need<=r)return;float g=min(.60f,(need-r)/reach);dir.add(x/r*g,0,z/r*g).normalize();
        }
    }
    private void place(Hang h,Avatar v,Kind k,int m,int s,Contour body){
        Look l=v.look;Look.Piece piece=l.piece("handbag");float size=piece==null?1:piece.size,high=k.high*size,deep=k.deep*size;Gait g=v.gait;Actor p=v.actor;int i=s>0?0:1;h.begin();
        g.down(down);float pace=speed*(.35f+.65f*Taste.motion)*(g.pose!=0?0:1),beat=g.stride*.6662f,limit=p.riding?6.2f:p.swimming||p.gliding?5.2f:99;
        Vector3f[] arm=arms[i];
        switch(m){
            case HAND,ELBOW->{
                boolean own=k.grip>0&&(m==HAND||k.eyeX==0);Vector3f at=t0,dir=t1;float turn,radius;
                if(m==HAND){at.set(arm[2]);radius=.34f;turn=-s*(1.40f-.35f*g.pose*0);}
                else{
                    // On a level fore-arm it lies in the bend of the elbow. The steeper the arm, the nearer it is to the wrist.
                    t2.set(arm[1]).sub(arm[0]).normalize();float steep=ease((t2.y-.45f)/.40f);at.set(arm[0]).lerp(arm[1],mix(.30f,.92f,steep));radius=1.12f;
                    float flat=(float)atan2(s*t2.x,-t2.z);turn=-s*mix(max(-.2f,min(1.2f,flat))+.55f,1.40f,steep);
                }
                float drop=own?k.grip*size:(m==HAND?4.2f:4.5f)*l.strap;
                float floor=23.2f-g.py-g.sunk-at.y-high;if(!own)drop=max(1.6f,min(drop,floor));
                float beatLag=(float)sin(beat-(m==HAND?.9f:.6f))*s*pace*(m==HAND?.15f:.10f);
                dir.set(down.x+b,down.y,down.z+a+beatLag).normalize();
                if(strike>0&&m==HAND&&s==(p.right?-1:1)){
                    // Thrown outwards by the blow, and a little behind the hand.
                    float t=swing>0?swing:1,go=ease((t-.20f)/.50f),angle=mix(2.05f,-.75f,go),f=strike*(float)sin(PI*min(1,max(0,(t-.02f)/.86f)));
                    dir.lerp(t3.set(s*(float)sin(angle),.30f,-(float)cos(angle)).normalize(),f).normalize();
                }else rest(at,dir,drop+high*.45f,deep*.42f,body,limit);
                orient(h,piece,dir,turn+c,s);
                if(own&&m==ELBOW)drop+=-1.02f;else if(own)drop-=.05f;
                h.at.set(at).add(dir.x*drop,dir.y*drop,dir.z*drop);shift(h,piece,s);
                if(k.eyeX>0){if(own)hangingLoop(h,k,size,l.strap);else loops(h,k,size,at,radius,2);}else h.end();
            }
            case SHOULDER->{
                float[] q=beside(k,l,body);q[1]=raised(g,v,q[1],high);float x=min(q[0],limit+deep*.5f),lean=limit<99?0:min(.42f,max(0,q[2])/k.high);
                torso.transformPosition(t0.set(s*x/16,q[1]/16,.35f/16)).mul(16);t1.set(down.x+s*lean+b*.35f,down.y,down.z+.45f*a+.05f*pace*(float)sin(beat+.5)).normalize();
                orient(h,piece,t1,-s*((float)PI/2+.04f)+.35f*c,s);h.at.set(t0);shift(h,piece,s);over(h,k,size,body,s,limit,2);
            }
            case CROSS->{
                float[] q=before(k,l,body);q[1]=mix(q[1],min(q[1],10.4f-high),g.stream);float r=min(q[0],limit)+deep*.5f+.05f,low=body.radius(q[2],q[1]+k.high-1,q[1]+k.high),lean=limit<99?0:min(.45f,max(0,low-q[0])/k.high),sx=s*(float)sin(q[2]),sz=-(float)cos(q[2]);
                torso.transformPosition(t0.set(sx*r/16,q[1]/16,sz*r/16)).mul(16);float beatLag=.06f*pace*(float)sin(beat+.4);t1.set(down.x+sx*(lean+max(0,.4f*b*s)),down.y,down.z+sz*(lean+max(0,.4f*beatLag-.3f*a))).normalize();
                // Seated it stands on her lap, beyond the hands.
                float sit=ease(min(1,g.side+g.ride+g.chair));
                if(sit>0){t0.lerp(t3.set(s*2.6f,LAPS-Gait.Shape.of(v).crest-puff(v)-high,-7.1f-.5f*deep),sit);t1.lerp(t3.set(0,1,-.12f),sit).normalize();}
                orient(h,piece,t1,-s*mix(q[2],.22f,sit)+.3f*c*(1-sit),s);h.at.set(t0);shift(h,piece,s);across(h,k,size,body,s,limit,l.strap);
            }
            case CLUTCH->{
                float t=.50f,y=6.9f,r=body.radius(t,y,y+k.high)+deep*.5f+.05f;torso.transformPosition(t0.set(s*(float)sin(t)*r/16,y/16,-(float)cos(t)*r/16)).mul(16);
                // It goes with the hand that presses it to the waist.
                if(!busy(v,s)){float full=body.radius(.60f,7,11)+k.deep+.80f;t0.add((arm[2].x-s*(float)sin(.52f)*full)*.6f,(arm[2].y-9.35f)*.6f,0);}
                t0.add(0,-1.5f*knees(g),-1.5f*knees(g));
                t1.set(down).normalize();orient(h,piece,t1,-s*t,s);h.turn.rotateZ(-s*.10f);h.at.set(t0);shift(h,piece,s);h.end();
            }
            case LAP,ASIDE->{
                boolean aside=m==ASIDE;t1.set(0,1,-.10f).normalize();orient(h,piece,t1,-s*(aside?.30f:.16f),s);h.at.set(s*(aside?2.9f:1.3f),LAPS-lap(g,v)-high,aside?-7.1f-.4f*deep:-5.7f);shift(h,piece,s);
                if(k.eyeX>0){
                    // The strap has sunk behind the bag.
                    h.turn.transform(face.set(0,0,-1));h.begin();
                    for(int j=0;j<=20;j++){double t=PI*j/20;on(h,-(float)cos(t)*k.eyeX,k.eyeY-(float)sin(t)*1.0f,k.eyeZ+.9f*(float)sin(t)*(.4f+(float)sin(t)),size,t2);h.add(t2,face);}
                    h.end();
                }else h.end();
            }
            default->{
                // On show: from the front, a little turned.
                float tall=k.grip>0&&k.eyeX==0?k.grip:5.4f;t1.set(0,1,0);orient(h,piece,t1,.30f,1);h.at.set(0,6.6f+(tall-high)*.5f,0);shift(h,piece,1);
                if(k.eyeX>0){
                    h.turn.transform(face.set(0,0,-1));h.begin();boolean two=k.grip==0;
                    for(int n=0;n<(two?2:1);n++)for(int j=0;j<=24;j++){double t=PI*j/24;float lean=n==0?0:.55f,wide=k.eyeX*(1+.12f*(float)sin(2*t));on(h,-(float)cos(t)*wide*(1-.10f*n)+lean*(float)sin(t),k.eyeY-(float)pow(sin(t),.72)*(two?5.2f:4.4f)*(1-.10f*n),k.eyeZ+.25f*n,size,t2);if(n>0&&j==0){on(h,k.eyeX,.45f,0,size,t3);h.add(t3,face);on(h,-k.eyeX,.45f,0,size,t3);h.add(t3,face);}h.add(t2,face);}
                    h.end();
                }else h.end();
            }
        }
    }
    private static void shift(Hang h,Look.Piece p,int s){if(p!=null)h.at.add(s*p.x,p.y,p.z);}
    /** The thin chain of a bag that is held by short handles hangs below it in one long loop. */
    private void hangingLoop(Hang h,Kind k,float size,float strap){
        h.turn.transform(face.set(0,0,-1));h.begin();float low=k.high+3.4f*strap;
        for(int j=0;j<=28;j++){double t=PI*j/28;float u=-(float)cos(t),w=(float)pow(sin(t),.55),n=.5f+.5f*(float)cos(2*t);on(h,u*k.eyeX*(1-.34f*w),k.eyeY,k.eyeZ+(.5f*k.deep+.12f)*min(1,3*w),size,t2);t2.add(t1.x*0+down.x*0,(low-k.eyeY)*w*size,0);h.add(t2,face);}
        h.end();
    }
    /** Lays points on the clothes of the upper body and brings them into the frame everything is drawn in. */
    private void lie(Hang h,Contour body,float limit,float lift,Vector3f from,Vector3f to,boolean first,float[]... way){
        int m=way.length;
        for(int seg=0;seg+1<m;seg++){
            float[] a=way[max(0,seg-1)],b=way[seg],c=way[seg+1],d=way[min(m-1,seg+2)];
            for(int j=seg==0?0:1;j<=9;j++){
                float f=j/9f,g=f*f,e=g*f;float[] q=new float[3];for(int n=0;n<3;n++)q[n]=.5f*(2*b[n]+(c[n]-a[n])*f+(2*a[n]-5*b[n]+4*c[n]-d[n])*g+(3*b[n]-a[n]-3*c[n]+d[n])*e);
                float r=(float)sqrt(q[0]*q[0]+q[2]*q[2])+1e-3f,top=body.shoulder(abs(q[0]));
                // Round the body it lies on the bodice, over the shoulder on its upper side.
                float side=ease((q[1]-top-.4f)/1.6f),need=min(limit,body.radius((float)atan2(abs(q[0]),-q[2]),q[1]-.5f,q[1]+.5f))+lift;
                if(need>r&&side>0){float k=1+(need/r-1)*side;q[0]*=k;q[2]*=k;}
                if(side<1&&abs(q[2])<2.2f)q[1]=min(q[1],mix(top-lift,q[1],ease(abs(q[2])/2.2f)));
                e0.set(q[0]*side,-(1-side)*1.6f,q[2]*side);if(e0.lengthSquared()<1e-4f)e0.set(0,-1,0);e0.normalize();torso.transformDirection(e0).normalize();
                torso.transformPosition(e1.set(q[0]/16,q[1]/16,q[2]/16)).mul(16);h.add(e1,e0);
            }
        }
    }
    private final Vector3f h0=new Vector3f(),h1=new Vector3f();
    private void over(Hang h,Kind k,float size,Contour body,int s,float limit,int laps){
        boolean flip=on(h,k.eyeX,k.eyeY,k.eyeZ,size,h0).z>h.at.z;float u=flip?-1:1;h.turn.transform(face.set(0,0,-1));Vector3f out=new Vector3f(face);h.begin();float top=body.shoulder(4.3f);
        for(int j=0;j<laps;j++){
            float in=j*.36f;
            if(j>0){h.add(on(h,-u*k.eyeX,.45f,0,size,h1),out);h.add(on(h,u*k.eyeX,.45f,0,size,h1),out);}
            h.add(on(h,u*k.eyeX,k.eyeY,k.eyeZ,size,h1),out);
            lie(h,body,limit,.17f,null,null,j==0,new float[]{s*(4.75f-in),top+4.4f,-2.7f},new float[]{s*(4.55f-in),top+2.2f,-2.1f},new float[]{s*(4.35f-in),top-.16f,0},new float[]{s*(4.55f-in),top+2.2f,2.1f},new float[]{s*(4.75f-in),top+4.4f,2.7f});
            h.add(on(h,-u*k.eyeX,k.eyeY,k.eyeZ,size,h1),out);
        }
        h.end();
    }
    private void across(Hang h,Kind k,float size,Contour body,int s,float limit,float strap){
        // The eyelet nearer to the middle takes the strand that crosses the front.
        float u=on(h,k.eyeX,k.eyeY,k.eyeZ,size,h0).x*s<h.at.x*s?1:-1;h.turn.transform(face.set(0,0,-1));Vector3f out=new Vector3f(face);h.begin();float top=body.shoulder(3.7f);
        h.add(on(h,u*k.eyeX,k.eyeY,k.eyeZ,size,h1),out);
        lie(h,body,limit,.17f,null,null,true,new float[]{s*1.1f,6.3f,-3.2f},new float[]{-s*1.0f,3.7f,-3.4f},new float[]{-s*2.9f,1.3f,-2.4f},new float[]{-s*3.7f,top-.16f,0},new float[]{-s*2.7f,1.6f,2.3f},new float[]{s*.2f,5.0f,2.6f},new float[]{s*3.4f,8.0f,2.6f},new float[]{s*5.6f,9.2f,.2f});
        h.add(on(h,-u*k.eyeX,k.eyeY,k.eyeZ,size,h1),out);h.end();
    }

    // ------------------------------------------------------------------ drawing
    private final Map<Part,Mesh> cut=new IdentityHashMap<>();private float measured=-1;
    /** Puts the bag into the picture after both arms are posed. */
    void draw(Avatar v,Part[] parts,PoseStack.Pose chest,MultiBufferSource buffers,int light,Dress dress){
        Kind k=kind(v.shown!=null?v.shown:v.look);if(!known||k==null||parts==null||v.look==null||kind(v.look)==null)return;
        Contour body=Contour.of(v.outfit());place(now,v,k,way,side,body);
        if(share<1){
            place(was,v,k,oldWay,oldSide,body);was.turn.slerp(now.turn,share,r0);now.at.set(was.at.lerp(now.at,share,t0));
            // It passes before the body, not through it.
            float arc=(float)sin(PI*share);if(oldSide!=side||way!=oldWay){float r=(float)sqrt(now.at.x*now.at.x+now.at.z*now.at.z)+.01f,need=body.radius((float)atan2(abs(now.at.x),-now.at.z),now.at.y,now.at.y+k.high)+k.deep*.6f;if(oldSide!=side)now.at.z=mix(now.at.z,min(now.at.z,-need),arc);else if(need>r){now.at.x*=mix(1,need/r,arc);now.at.z*=mix(1,need/r,arc);}}
            now.turn.set(r0);
            if(now.strap&&was.strap){for(int i=0;i<N*3;i++){now.p[i]=mix(was.p[i],now.p[i],share);now.o[i]=mix(was.o[i],now.o[i],share);}now.length=mix(was.length,now.length,share);}
            else if(was.strap&&share<.5f){now.strap=true;System.arraycopy(was.p,0,now.p,0,N*3);System.arraycopy(was.o,0,now.o,0,N*3);now.length=was.length;}
        }
        Look.Piece piece=v.look.piece("handbag");emit(parts,k,now,piece,chest.m_252922_(),chest.m_252943_(),buffers,light,dress);
    }
    private void emit(Part[] parts,Kind k,Hang h,Look.Piece q,Matrix4f base,Matrix3f normal,MultiBufferSource buffers,int light,Dress dress){
        float size=q==null?1:q.size,sx=size*(q==null?1:q.wide),sy=size*(q==null?1:q.high),sz=size*(q==null?1:q.deep);
        Matrix4f mat=new Matrix4f(base).translate(h.at.x/16,h.at.y/16,h.at.z/16).rotate(h.turn).scale(sx,sy,sz);Matrix3f nm=new Matrix3f(normal).rotate(h.turn).scale(1/sx,1/sy,1/sz);
        if(h.strap&&abs(h.length-measured)>.9f){cut.clear();measured=h.length;}
        for(Part p:parts){
            if(p.limb==STRAP&&!h.strap)continue;
            Mesh m=p.limb==STRAP?cut.computeIfAbsent(p,w->trim(w.mesh,measured/16)):p.mesh;if(m.index.length==0)continue;
            Matrix4f to=mat;Matrix3f tn=nm;
            if(p.limb==CHARM){float t=max(-.10f,min(.5f,-.9f*d+.5f*abs(b)));float[] o=k.charm;to=new Matrix4f(mat).translate(o[0]/16,o[1]/16,o[2]/16).rotateX(-t).rotateZ(.6f*b).translate(-o[0]/16,-o[1]/16,-o[2]/16);tn=new Matrix3f(nm).rotateX(-t).rotateZ(.6f*b);}
            var out=buffers.m_6299_(p.cloth);Matrix4f f=to;Matrix3f fn=tn;boolean strap=p.limb==STRAP;Matrix4f world=strap?new Matrix4f(base):null;Matrix3f wn=strap?new Matrix3f(normal):null;
            if(out instanceof Loom.Strand s){
                s.slot(SLOT);var bolt=s.reserve(m,light,0);
                s.later(()->{if(strap)bend(m,h,size,world,wn,bolt.data);else fill(m,f,fn,bolt.data);});
            }else{float[] data=dress.room(m.weight.length*6);if(strap)bend(m,h,size,world,wn,data);else fill(m,f,fn,data);dress.emit(m,out,light,0);}
        }
    }
    /** The strap up to a length. */
    private static Mesh trim(Mesh m,float length){
        var keep=new ArrayList<Integer>();for(int f=0;f<m.index.length;f+=4){boolean in=true;for(int j=0;j<4;j++)in&=m.v[m.index[f+j]*8+1]<=length+.012f;if(in)keep.add(f);}
        return m.only(keep);
    }
    private static void fill(Mesh m,Matrix4f mat,Matrix3f nm,float[] out){
        float[] v=m.v;Vector3f q=new Vector3f();
        for(int j=0,t=0;j<v.length;j+=8,t+=6){mat.transformPosition(v[j],v[j+1],v[j+2],q);out[t]=q.x;out[t+1]=q.y;out[t+2]=q.z;nm.transform(v[j+5],v[j+6],v[j+7],q).normalize();out[t+3]=q.x;out[t+4]=q.y;out[t+5]=q.z;}
    }
    private static final int F=12;
    /** Bends the straight strap along its curve. */
    private void bend(Mesh m,Hang h,float size,Matrix4f mat,Matrix3f nm,float[] out){
        // The frame at every point: across, along, out.
        float[] c=new float[N*F];Vector3f t=new Vector3f(),n=new Vector3f(),x=new Vector3f();
        for(int i=0;i<N;i++){
            int a=max(0,i-1)*3,b=min(N-1,i+1)*3;t.set(h.p[b]-h.p[a],h.p[b+1]-h.p[a+1],h.p[b+2]-h.p[a+2]);if(t.lengthSquared()<1e-8f)t.set(0,1,0);t.normalize();
            n.set(h.o[i*3],h.o[i*3+1],h.o[i*3+2]);float d=n.dot(t);n.sub(t.x*d,t.y*d,t.z*d);if(n.lengthSquared()<1e-5f)n.set(abs(t.y)<.9f?0:1,abs(t.y)<.9f?1:0,0).sub(t.x*(abs(t.y)<.9f?t.y:t.x),t.y*(abs(t.y)<.9f?t.y:t.x),t.z*(abs(t.y)<.9f?t.y:t.x));n.normalize();t.cross(n,x);
            float[] q={h.p[i*3],h.p[i*3+1],h.p[i*3+2],x.x,x.y,x.z,t.x,t.y,t.z,n.x,n.y,n.z};System.arraycopy(q,0,c,i*F,F);
        }
        float[] v=m.v;float full=0;for(int j=1;j<v.length;j+=8)full=max(full,v[j]);full=max(full,.01f);Vector3f q=new Vector3f();float[] g=new float[F];
        for(int j=0,o=0;j<v.length;j+=8,o+=6){
            float s=max(0,min(1,v[j+1]/full))*(N-1);int i=min(N-2,(int)s);s-=i;for(int k=0;k<F;k++)g[k]=c[i*F+k]+(c[i*F+F+k]-c[i*F+k])*s;
            float px=v[j]*16*size,pz=v[j+2]*16*size;mat.transformPosition((g[0]+g[3]*px+g[9]*pz)/16,(g[1]+g[4]*px+g[10]*pz)/16,(g[2]+g[5]*px+g[11]*pz)/16,q);out[o]=q.x;out[o+1]=q.y;out[o+2]=q.z;
            float a=v[j+5],b=v[j+6],e=v[j+7];nm.transform(g[3]*a+g[6]*b+g[9]*e,g[4]*a+g[7]*b+g[10]*e,g[5]*a+g[8]*b+g[11]*e,q).normalize();out[o+3]=q.x;out[o+4]=q.y;out[o+5]=q.z;
        }
    }
    /** Before the camera, in the fist of the arm that is shown. */
    void first(Avatar v,Part[] parts,PoseStack.Pose arm,int s,MultiBufferSource buffers,int light,float partial,Dress dress){
        sample(v,partial);Kind k=kind(v.look);if(!known||k==null||parts==null||share<.5f||side!=s||way!=HAND)return;
        Look.Piece piece=v.look.piece("handbag");float size=piece==null?1:piece.size;Hang h=now;
        arm.m_252922_().transformPosition(s*5.75f/16,11.2f/16,-.1f/16,t0);arm.m_252922_().transformDirection(0,1,0,t1);float scale=t1.length();
        Matrix4f base=new Matrix4f().translation(t0).rotateX((float)PI).scale(scale);Matrix3f nm=new Matrix3f().rotationX((float)PI);
        boolean own=k.grip>0;float drop=own?k.grip*size-.05f:min(3.0f,2.6f*v.look.strap),f=(float)sin(PI*swing);t1.set(b+s*.35f*f,1,-.55f*f+a*.5f).normalize();orient(h,piece,t1,s*(.50f-.35f*f)+c,s);h.at.set(t1).mul(drop);
        if(k.eyeX>0){if(own)hangingLoop(h,k,size,.5f);else loops(h,k,size,t2.set(0,0,0),.34f,2);}else{h.begin();h.end();}
        emit(parts,k,h,piece,base,nm,buffers,light,dress);
    }
    /** What the picture of a frame depends on. */
    List<Object> note(Look l){return known&&l!=null?List.of(way,side,oldWay,oldSide,share,strike,swing,a,b,c,d,l.strap):List.of();}

    // ------------------------------------------------------------------ hair beside it
    /** The room a bag takes, so that long locks fall before it or behind it and never through it. */
    static final class Fence {
        private final Vector3f behind=new Vector3f();private final Matrix4f into,rest,out;private final float half,high,deep,share;
        private Fence(Matrix4f into,Matrix4f rest,Matrix4f out,float half,float high,float deep,float share){this.into=into;this.rest=rest;this.out=out;this.half=half;this.high=high;this.deep=deep;this.share=share;}
        /** Moves a point of the hair, given where it is drawn. own: middle and radius of its lock, i: the point, y: its height at rest, a, b: room for the work. */
        void part(float[] own,int i,float y,Vector3f p,Vector3f a,Vector3f b){
            // Down the back the hair lies over the strap.
            if(own[i*3+1]>1){float k=ease((y-.8f)/2.2f)*share;p.add(behind.x*k,behind.y*k,behind.z*k);}
            into.transformPosition(p.x,p.y,p.z,a);if(a.y<-3.4f||a.y>high+6)return;
            float r=own[i*3+2],to;boolean small=r<1.7f;
            if(small)rest.transformPosition(own[i*3],y,own[i*3+1],b);else{b.set(a);r=0;}
            // Only a lock that hangs in the depth of the bag has to give way.
            float near=1-ease((abs(b.z)-r-deep)/.9f);if(near<=0)return;
            to=max(0,half+r-abs(b.x));if(to<=0)return;to=min(to,6.5f)*(b.x<0?-1:1)*near*ease((a.y+3.4f)/3.2f)*(1-ease((a.y-high)/6))*share;
            out.transformDirection(b.set(to,0,0));p.add(b);
        }
    }
    /** Before the hair is drawn: where the bag will be, as far as it lies against the body. Null if no lock comes near it. */
    Fence fence(Avatar v,PoseStack.Pose chest){
        Kind k=kind(v.shown!=null?v.shown:v.look);if(!known||k==null||v.look==null||kind(v.look)==null||way!=SHOULDER&&way!=CROSS&&way!=CLUTCH||share<.02f)return null;
        place(ahead,v,k,way,side,Contour.of(v.outfit()));Look.Piece q=v.look.piece("handbag");float size=q==null?1:q.size;
        Matrix4f rest=new Matrix4f().translation(ahead.at).rotate(ahead.turn),out=new Matrix4f(chest.m_252922_()).scale(1/16f).mul(rest);
        Fence made=new Fence(out.invert(new Matrix4f()),rest.invert(new Matrix4f()),out,k.wide*size*(q==null?1:q.wide)*.5f+.30f,k.high*size*(q==null?1:q.high),k.deep*size*(q==null?1:q.deep)*.5f+.25f,share);
        if(way!=CLUTCH)chest.m_252922_().transformDirection(0,0,.42f/16,made.behind);return made;
    }
    private final Hang ahead=new Hang();
    private static final Map<Mesh,float[]> locks=Collections.synchronizedMap(new WeakHashMap<>());
    /** For every point of a head of hair the middle of its lock, in x and z, and how thick the lock is. */
    static float[] locks(Mesh m){
        float[] known=locks.get(m);if(known!=null)return known;int n=m.weight.length;int[] up=new int[n];for(int i=0;i<n;i++)up[i]=i;
        for(int f=0;f<m.index.length;f+=4)for(int c=1;c<4;c++){int a=m.index[f],b=m.index[f+c];while(up[a]!=a)a=up[a]=up[up[a]];while(up[b]!=b)b=up[b]=up[up[b]];if(a!=b)up[b]=a;}
        float[] lo=new float[n*2],hi=new float[n*2],out=new float[n*3];Arrays.fill(lo,99);Arrays.fill(hi,-99);
        // Above the shoulders nothing is in the way, so only the hanging length counts.
        for(int i=0;i<n;i++){int r=i;while(up[r]!=r)r=up[r]=up[up[r]];up[i]=r;if(m.v[i*8+1]*16<1.5f)continue;for(int c=0;c<2;c++){float q=m.v[i*8+c*2]*16;lo[r*2+c]=min(lo[r*2+c],q);hi[r*2+c]=max(hi[r*2+c],q);}}
        for(int i=0;i<n;i++){int r=up[i];if(hi[r*2]<lo[r*2]){out[i*3+2]=9;continue;}out[i*3]=(lo[r*2]+hi[r*2])/2;out[i*3+1]=(lo[r*2+1]+hi[r*2+1])/2;out[i*3+2]=max(hi[r*2]-lo[r*2],hi[r*2+1]-lo[r*2+1])/2;}
        locks.put(m,out);return out;
    }

    // ------------------------------------------------------------------ the gown it lies on
    /** The outline of the clothes: their radius all round at every height, and how high they are on the shoulder. */
    static final class Contour {
        private static final int TURNS=17,ROWS=27;private static final Map<Object,Contour> known=Collections.synchronizedMap(new WeakHashMap<>());
        private static final Contour PLAIN=new Contour();
        private final float[] far=new float[TURNS*ROWS],top=new float[8];
        {Arrays.fill(top,-.1f);for(int i=0;i<far.length;i++){double t=PI*(i%TURNS)/(TURNS-1);far[i]=(float)(1/sqrt(pow(sin(t)/4.3,2)+pow(cos(t)/2.4,2)));}}
        static Contour of(Wardrobe w){
            if(w==null)return PLAIN;Object key=w.pattern();Contour c=known.get(key);if(c!=null)return c;c=new Contour();
            for(var p:w.parts){
                if(!(p.slot==2||p.slot==5||p.slot==8||p.slot==9||p.slot==11||p.slot>=13&&p.slot<=15)||p.slot!=9&&!p.visible(w.flags)||p.slot==9&&!p.hangs&&(w.flags&Look.OUTER)==0)continue;float[] v=p.mesh.v;
                for(int j=0;j<v.length;j+=8)c.take(v[j]*16,v[j+1]*16,v[j+2]*16);
                for(int f=0;f<p.mesh.index.length;f+=4){int a=p.mesh.index[f]*8,b=p.mesh.index[f+2]*8;c.take((v[a]+v[b])*8,(v[a+1]+v[b+1])*8,(v[a+2]+v[b+2])*8);}
            }
            if(w.fur&&!w.lace)for(int i=0;i<8;i++)c.top[i]-=1.3f;
            known.put(key,c);return c;
        }
        private void take(float x,float y,float z){
            x=abs(x);int row=(int)floor(y)+1;if(abs(z)<1.8f&&y<3.5f){int k=min(7,(int)x);if(x<6)top[k]=min(top[k],y);}
            if(row<0||row>=ROWS)return;int k=(int)round(atan2(x,-z)/PI*(TURNS-1));far[row*TURNS+k]=max(far[row*TURNS+k],(float)sqrt(x*x+z*z));
        }
        /** Upper side of the clothes at a distance from the neck. */
        float shoulder(float x){float f=max(0,min(6.99f,x-.5f));int i=(int)f;return mix(top[i],top[min(7,i+1)],f-i);}
        /** Largest radius between two heights. turn: from the front, 0 to pi. */
        float radius(float turn,float y0,float y1){
            float t=max(0,min(TURNS-1.001f,(float)(turn/PI)*(TURNS-1)));int k=(int)t,a=max(0,min(ROWS-1,(int)floor(y0)+1)),b=max(a,min(ROWS-1,(int)floor(y1)+1));float r=0;
            for(int i=a;i<=b;i++)r=max(r,mix(far[i*TURNS+k],far[i*TURNS+k+1],t-k));return r;
        }
    }
}

package dev.finestfashion;

import java.util.*;
import net.minecraft.client.renderer.MultiBufferSource;
import com.mojang.blaze3d.vertex.PoseStack;
import org.joml.*;
import dev.finestfashion.FinestFashion.*;
import dev.finestfashion.Wardrobe.Part;
import static java.lang.Math.*;

/**
 * The umbrella of one figure: open over the shoulder, open above the head, or closed at her side.
 * It is an asset like any other, and a look only names it. Which umbrella it is does not matter here: the grip is the origin of its mesh and the tip points up.
 * What the hands really hold comes first, then an open fan, then the umbrella, then a handbag. Where there is no safe way to hold it, it is put away and comes back by itself.
 * It changes nothing but the picture. All lengths are pixels of the model in the frame of the upper body: x to her left, y down, z back.
 */
final class Parasol {
    static final int SLOT=21;
    /** Ways to carry, as in Look.SHADES. */
    static final int SHOULDER=0,OVERHEAD=1,CLOSED=2;
    static final List<String> LIMBS=List.of("stick","open","closed","tie");
    private static final int STICK=0,OPEN=1,SHUT=2,TIE=3;
    /** How long it is put away after a blow, in ticks. */
    private static final int AWAY=50;

    static boolean worn(Look l){if(l==null)return false;var p=l.piece("umbrella");String from=p==null?null:l.source("umbrella");return p==null?!Composer.pick(l,"umbrella").isEmpty():from!=null&&Catalog.has(from,"umbrella");}

    // ------------------------------------------------------------------ advanced once per tick
    private boolean known;private int side=1,since=999,mode;
    /** Share of the umbrella that is there, how far it is open, and how far it is above the head. */
    private boolean settle;private float shown,wasShown,open,wasOpen,over,wasOver,lean,wasLean,need;
    /** Above the head: where the hand is, and how far the middle of the cloth stays beside the middle of her head. Hair and hat decide. */
    private float handSide=6.4f,wasSide=6.4f,goalSide=6.4f,handHigh=1.5f,wasHigh=1.5f,goalHigh=1.5f,off,wasOff,goalOff;private Crown fitCrown;private Cut fitCut;private int fitSide;
    private final Spring fore=new Spring(),out=new Spring(),twirl=new Spring();
    private double x,y,z;private float facing;
    void reset(){known=false;shown=wasShown=0;}
    /** The hand that has it, 1 left, -1 right. 0: she carries none now, so a handbag may use both. */
    int hand(){return known&&shown>0?side:0;}
    boolean away(){return known&&shown<=0;}
    /** The hand it should be in, or 0 if there is no safe way to hold it. */
    static int seat(Look l,Actor p,boolean both,int since){
        if(both||p.swimming||p.gliding||p.climbing||since<AWAY||p.riding&&l.shade==CLOSED)return 0;
        int main=p.right?-1:1,fan=l.on(Look.FAN)?p.hand():0,s=l.grasp==1?1:l.grasp==2?-1:fan!=0?-fan:-main;
        if(free(p,s)&&fan!=s)return s;
        return free(p,-s)&&fan!=-s?-s:0;
    }
    private static boolean free(Actor p,int s){return p.free[s>0?0:1];}
    void tick(Avatar a){
        Look l=a.look;Actor p=a.actor;wasShown=shown;wasOpen=open;wasOver=over;wasLean=lean;
        if(!worn(l)){known=false;shown=wasShown=0;return;}
        since=p.punch||p.fighting||p.using&&!p.empty()?0:min(999,since+1);Wardrobe w=a.outfit();mode=l.shade;
        // Both hands are in a muff, round flowers or in the fur.
        boolean both=w!=null&&(w.flags&Look.OUTER)!=0&&(w.rope!=null||w.fur&&!w.lace),fixed=a.gait.pose!=0||l.wood==3;
        int to=l.wood==3?1:seat(l,p,both,since);boolean fresh=!known;known=true;
        if(fresh||fixed){
            side=to==0?side:to;shown=wasShown=to==0?0:1;open=wasOpen=mode==CLOSED?0:1;over=wasOver=mode==OVERHEAD?1:0;
            if(fresh){settle=true;fore.reset();out.reset();twirl.reset();x=p.x;y=p.y;z=p.z;facing=p.yaw;lean=wasLean=need=0;}
        }else{
            // It is closed and put away before it changes the hand, and opens again in the other.
            boolean here=to!=0&&to==side;if(to!=0&&shown<=0){side=to;here=true;}
            shown=max(0,min(1,shown+(here?.20f:-.25f)));
            open=max(0,min(1,open+(here&&mode!=CLOSED&&shown>.5f?.13f:-.20f)));over=max(0,min(1,over+(mode==OVERHEAD?.12f:-.12f)));
        }
        // A new hat or another umbrella asks for another height of the hand. It goes there smoothly.
        wasSide=handSide;wasHigh=handHigh;wasOff=off;
        if(mode==OVERHEAD)fit(w);if(fresh||fixed){handSide=wasSide=goalSide;handHigh=wasHigh=goalHigh;off=wasOff=goalOff;}
        else{handSide+=(goalSide-handSide)*.25f;handHigh+=(goalHigh-handHigh)*.25f;off+=(goalOff-off)*.25f;}
        lean+=need>lean?(min(1,need+.04f)-lean)*.55f:(need-lean)*.05f;
        double dx=p.x-x,dy=p.y-y,dz=p.z-z;x=p.x;y=p.y;z=p.z;float spin=(p.yaw-facing)%360;if(spin>180)spin-=360;if(spin<-180)spin+=360;facing=p.yaw;
        if(fixed||dx*dx+dz*dz>2.25||abs(dy)>2.6){dx=dy=dz=0;spin=0;}
        double t=toRadians(p.yaw);float ahead=(float)(dz*cos(t)-dx*sin(t)),across=(float)(dx*cos(t)+dz*sin(t));boolean still=p.riding||fixed;
        fore.advance(still?0:FinestFashion.clamp(ahead*.42f+(float)dy*.10f,-.10f,.13f),.18f,.72f);out.advance(still?0:FinestFashion.clamp(-across*.35f,-.09f,.09f),.18f,.72f);
        twirl.advance(still?0:FinestFashion.clamp(spin*.030f+ahead*.9f,-.7f,.7f),.10f,.80f);
    }

    // ------------------------------------------------------------------ one frame
    final float[] holds=new float[2],clasps=new float[2];
    private float share,fold,above,extra,a,b,c,handX=6.4f,handY=1.5f,beside;
    private static float ease(float a){a=max(0,min(1,a));return a*a*(3-2*a);}
    private static float mix(float a,float b,float f){return a+(b-a)*f;}
    void sample(Avatar v,float f){
        holds[0]=holds[1]=clasps[0]=clasps[1]=0;if(!known)return;
        share=ease(mix(wasShown,shown,f));fold=1-ease(mix(wasOpen,open,f));above=ease(mix(wasOver,over,f));extra=mix(wasLean,lean,f);handX=mix(wasSide,handSide,f);handY=mix(wasHigh,handHigh,f);beside=mix(wasOff,off,f);
        float lively=.35f+.65f*Taste.motion;a=fore.at(f)*lively;b=out.at(f)*lively;c=twirl.at(f)*lively;
    }
    /** Leads the hand to the grip. Called when the pose of the figure is complete. */
    void hands(Avatar v,Gait g,float f){
        if(!known||share<=0||v.look==null||v.look.wood==3)return;
        int i=side>0?0:1;Actor p=v.actor;if(!p.free[i])return;float w=share*(g.pose!=0?1:g.able(i));if(w<=0)return;
        float step=(float)cos(g.stride*.6662f)*side*g.move;Contour3 q=grip(v,g,step);
        Purse.reach(g,i,q.x,q.y,q.z,q.pole,q.behind,w);holds[i]=w;clasps[i]=w;
    }
    private record Contour3(float x,float y,float z,float pole,float behind){}
    /** Where the hand is. */
    private Contour3 grip(Avatar v,Gait g,float step){
        Purse.Contour body=Purse.Contour.of(v.outfit());
        // Open it rests on the shoulder, or stands beside the face. Closed it hangs from a quiet arm, further out beside a wide skirt.
        float ox=mix(5.15f,handX,above),oy=mix(3.15f,handY,above)-.05f*abs(step),oz=mix(-5.1f,FRONT,above)-.15f*step;
        float lift=ease((body.radius(1.5f,11,15)-6.2f)/3.6f),cx=mix(6.7f,9.3f,lift),cy=mix(9.7f,6.9f,lift)-.9f*g.sunk/2.1f,cz=mix(-1.4f,-2.7f,lift)-.8f*step,k=mode==CLOSED?1:0;
        if(mode==CLOSED&&fold<1)k=fold;
        return new Contour3(side*mix(ox,cx,k),mix(oy,cy,k),mix(oz,cz,k),mix(mix(.30f,.75f,above),.30f+.35f*lift,k),mix(.55f,.35f,k));
    }

    private final Vector3f[] arm={new Vector3f(),new Vector3f()};private final Matrix4f inverse=new Matrix4f(),torso=new Matrix4f(),face=new Matrix4f(),earth=new Matrix4f(),sky=new Matrix4f();
    void begin(PoseStack.Pose chest,PoseStack.Pose body,PoseStack.Pose root){chest.m_252922_().invert(inverse);inverse.mul(body.m_252922_(),torso);inverse.mul(root.m_252922_(),earth);earth.invert(sky);}
    void head(PoseStack.Pose head){inverse.mul(head.m_252922_(),face);}
    /** The palm of an arm, given in the space of the camera. */
    void palm(int i,Vector3f world){inverse.transformPosition(world.x,world.y,world.z,arm[i]).mul(16);}

    // ------------------------------------------------------------------ the room it needs
    /** Measures of an umbrella, read from its mesh. low: how much further than a plain dome the cloth, its ribs and trims hang, for each pixel from the stick. A pagoda or a bell needs more room than a dome. */
    private record Cut(float hub,float wide,float deep,float tip,float[] low){}
    private static final Map<Part[],Cut> cuts=Collections.synchronizedMap(new WeakHashMap<>());
    private static Cut cut(Part[] parts){
        Cut known=cuts.get(parts);if(known!=null)return known;Part[] k=parts;{
            float tip=0,wide=0,rim=0,top=0;
            for(Part p:k){float[] v=p.mesh.v;for(int j=0;j<v.length;j+=8){float y=v[j+1]*16,r=(float)hypot(v[j],v[j+2])*16;if(p.limb==STICK)tip=min(tip,y);if(p.limb==OPEN){top=min(top,y);if(r>wide){wide=r;rim=y;}}}}
            float deep=max(.5f,rim-top);float[] low=new float[(int)wide+2];
            // Close to the stick are only the runner and its struts, which no head reaches.
            if(wide>3)for(Part p:k)if(p.limb==OPEN){float[] v=p.mesh.v;for(int j=0;j<v.length;j+=8){float r=(float)hypot(v[j],v[j+2])*16;if(r>=3)low[(int)r]=max(low[(int)r],v[j+1]*16-top-deep*(r/wide)*(r/wide));}}
            for(int j=0;j<3&&j<low.length;j++)low[j]=low.length>3?low[3]:0;
            cuts.put(parts,known=new Cut(top,wide,deep,tip,low));return known;
        }
    }
    /** The outermost points of hair, hat and shoulders. */
    private record Crown(float[] head,float[] body){}
    private static final Map<Object,Crown> crowns=Collections.synchronizedMap(new WeakHashMap<>());
    private static Crown crown(Wardrobe w){
        if(w==null)return BARE;Object key=w.pattern();Crown k=crowns.get(key);if(k!=null)return k;
        var head=new Hull();var body=new Hull();head.box(4.35f,-8.9f,-.2f,-3.9f,4.1f);
        for(Part p:w.parts){
            if(p.alpha||!p.visible(w.flags))continue;boolean h=p.slot==1||p.slot==6||p.slot==7,s=p.slot==2||p.slot==9||p.slot>=13&&p.slot<=15;if(!h&&!s)continue;float[] v=p.mesh.v;
            for(int j=0;j<v.length;j+=8){float y=v[j+1]*16;if(h&&y<.5f)head.take(v[j]*16,y,v[j+2]*16);else if(s&&y<2.2f)body.take(v[j]*16,y,v[j+2]*16);}
        }
        crowns.put(key,k=new Crown(solid(head.points()),body.points()));return k;
    }
    /** Measures everything beside the game, before it is carried. */
    static void measure(Wardrobe w){crown(w);cut(w.parasol);}
    /** Points that lie furthest out, one for each of many directions. */
    private static final class Hull {
        private static final int N=96;private static final float[] TO=new float[N*3];
        static{for(int i=0;i<N;i++){double y=1-2*(i+.5)/N,r=sqrt(1-y*y),t=i*2.399963;TO[i*3]=(float)(r*cos(t));TO[i*3+1]=(float)y;TO[i*3+2]=(float)(r*sin(t));}}
        private final float[] far=new float[N],p=new float[N*3];{Arrays.fill(far,-99);}
        void take(float x,float y,float z){for(int i=0;i<N;i++){float d=x*TO[i*3]+(y+4)*TO[i*3+1]+z*TO[i*3+2];if(d>far[i]){far[i]=d;p[i*3]=x;p[i*3+1]=y;p[i*3+2]=z;}}}
        void box(float x,float y0,float y1,float z0,float z1){for(int i=0;i<8;i++)take((i&1)==0?-x:x,(i&2)==0?y0:y1,(i&4)==0?z0:z1);}
        float[] points(){if(far[0]<-90)return new float[0];return p;}
    }
    private static final Crown BARE;static{var h=new Hull();h.box(4.35f,-8.9f,-.2f,-3.9f,4.1f);BARE=new Crown(solid(h.points()),new float[0]);}
    /** The head is a block. A rim could reach in between its corners, so the middles of its edges and sides count as well. */
    private static float[] solid(float[] p){
        float[] q=Arrays.copyOf(p,p.length+294);int n=p.length;
        for(int i=0;i<125;i++){int a=i%5-2,b=i/5%5-2,c=i/25-2;if(max(abs(a),max(abs(b),abs(c)))<2)continue;q[n++]=a*2.1f;q[n++]=-4.5f+b*2.1f;q[n++]=c*2f;}
        return q;
    }

    /** How far before her the hand is, how far down the handle it holds, and how steep the stick may lean. */
    private static final float FRONT=-4.6f,SLIDE=2f,STEEP=.5f;private float pad,size=1,hub=17;
    /** Looks for the place of the hand from which the cloth comes closest to the middle of her head, while the stick passes beside hair and hat. Once for each look. */
    private void fit(Wardrobe w){
        if(w==null||w.parasol==null||w.parasol.length==0)return;Crown c=crown(w);Cut k=cut(w.parasol);if(c==fitCrown&&k==fitCut&&side==fitSide)return;fitCrown=c;fitCut=k;fitSide=side;
        float was=fold,best=99,r=SLIDE-k.hub;fold=0;Matrix4f still=new Matrix4f();
        // Free room all round first. Only tall feathers and wide brims leave less.
        for(pad=.55f;pad>-.1f&&best>=99;pad-=.27f)for(float hx=5.8f;hx<10.7f;hx+=.6f)for(float hy=2.9f;hy>-3.2f;hy-=.75f)for(float o=0;o<10;o+=.25f){
            float cost=o+.45f*(hx-5.8f)+.40f*(2.9f-hy);if(cost>=best)break;
            over(t0,side*(o-hx),-FRONT,r);at.set(side*hx+t0.x*SLIDE,hy+t0.y*SLIDE,FRONT+t0.z*SLIDE);if(touches(c.head,still,t0,k)||touches(c.body,still,t0,k))continue;
            best=cost;goalSide=hx;goalHigh=hy;goalOff=o;
        }
        if(best>=99){goalSide=7.6f;goalHigh=-3.1f;goalOff=6;}
        fold=was;pad=0;
    }
    /** The direction that ends so far to the side and behind when it is r long. */
    private static void over(Vector3f to,float x,float z,float r){x/=r;z/=r;float h=(float)hypot(x,z);if(h>STEEP){x*=STEEP/h;z*=STEEP/h;h=STEEP;}to.set(x,-(float)sqrt(1-h*h),z);}

    private final Vector3f neck=new Vector3f();
    private float length=18.7f;private final Vector3f stand=new Vector3f(),down=new Vector3f(),at=new Vector3f(),dir=new Vector3f(),t0=new Vector3f(),t1=new Vector3f();
    /** The direction from the grip to the tip, and where the grip is. e: how far it gives way, from 0 to 1. */
    private void aim(Gait g,float e,float closed,Vector3f to){
        Vector3f palm=arm[side>0?0:1];
        t0.set(side*(.25f+.95f*e),-.67f+.16f*e,.70f-.16f*e).normalize();
        // Above the head the stick points to a place over her neck, wherever the hand is. To give way it goes outwards.
        if(above>0){face.transformPosition(0,0,0,neck).mul(16).sub(palm);sky.transformDirection(neck);over(t1,neck.x+side*(beside+10*e),neck.z,SLIDE+hub);}else t1.set(t0);t1.x+=b*.5f;t1.z+=a*.5f;earth.transformDirection(t1);t0.x+=b;t0.z+=a;torso.transformDirection(t0);to.set(t0).lerp(t1,above);
        to.normalize();
        if(closed>0){
            // Forward and down, and never through the ground.
            sky.transformPosition(palm.x/16,palm.y/16,palm.z/16,t1);float room=(22.4f-g.sunk-t1.y*16)/max(18.7f,length+.2f),down=max(-.2f,min(.80f,room)),flat=(float)sqrt(1-down*down),turn=.10f+1.25f*e;t0.set(side*(float)sin(turn)*flat,down,-(float)cos(turn)*flat);t0.z+=.5f*a;earth.transformDirection(t0);
            to.lerp(t0,closed);if(to.lengthSquared()<.04f)to.set(side*.8f,-.2f,-.5f);
        }
        // Under a tall hat it is also held a little higher, further down the handle.
        to.normalize();float up=(SLIDE+.8f*e)*above*(1-closed);at.set(palm.x+to.x*up,palm.y+to.y*up,palm.z+to.z*up);
    }
    /** Whether it touches her head, her shoulders or, closed, the skirt. */
    private boolean hits(Vector3f d,Cut k,Crown w,Purse.Contour body,float closed){
        if(closed>.5f){
            sky.transformPosition(at.x/16,at.y/16,at.z/16,stand).mul(16);sky.transformDirection(d.x,d.y,d.z,down);
            for(int j=2;j<=9;j++){float s=j/9f*-k.tip,x=stand.x+down.x*s,y=stand.y+down.y*s,z=stand.z+down.z*s;if(y>1&&y<24&&hypot(x,z)<body.radius((float)atan2(abs(x),-z),y-.6f,y+.6f)+(s>7?1.25f:.45f))return true;}
            return false;
        }
        return touches(w.head,face,d,k)||touches(w.body,torso,d,k);
    }
    private boolean touches(float[] p,Matrix4f m,Vector3f d,Cut k){
        for(int j=0;j<p.length;j+=3){
            m.transformPosition(p[j]/16,p[j+1]/16,p[j+2]/16,t1).mul(16).sub(at);float along=t1.dot(d);if(along<0)continue;t1.sub(d.x*along,d.y*along,d.z*along);float r=t1.length();
            if(along<-k.hub&&r<.45f+pad)return true;
            // Below the cloth it is a dome. fold draws it in.
            float wide=k.wide*(1-.85f*fold)+.5f,below=-k.hub-along;if(r<wide&&below>-2.5f&&below<k.deep*(r/wide)*(r/wide)*(1+1.6f*fold)+.45f+pad*.5f+k.low[min(k.low.length-1,(int)(r*k.wide/wide))])return true;
        }
        return false;
    }
    private void place(Avatar v,Cut k){
        Gait g=v.gait;float closed=mode==CLOSED?ease(fold*1.4f):0;Crown w=crown(v.outfit());Purse.Contour body=Purse.Contour.of(v.outfit());
        float e=0;length=-k.tip;hub=-k.hub*size;aim(g,0,closed,dir);
        if(hits(dir,k,w,body,closed)){float lo=0,hi=1;for(int i=0;i<7;i++){float m=(lo+hi)/2;aim(g,m,closed,dir);if(hits(dir,k,w,body,closed))lo=m;else hi=m;}e=hi;}
        // It gives way within three ticks and comes back slowly, so neither a turning head nor a swinging skirt makes it tremble.
        need=e;tight=e>=1&&hits(dir,k,w,body,closed);if(settle||g.pose!=0){extra=lean=wasLean=e;settle=false;}aim(g,extra,closed,dir);
    }

    // ------------------------------------------------------------------ drawing
    private final Quaternionf turn=new Quaternionf();
    /** Puts it into the picture after both arms are posed. */
    void draw(Avatar v,Part[] parts,PoseStack.Pose chest,MultiBufferSource buffers,int light,Dress dress){
        if(!known||parts==null||parts.length==0||v.look==null||share<=.01f)return;
        Cut k=cut(parts);Look.Piece q=v.look.piece("umbrella");float size=q==null?1:q.size,grow=.35f+.65f*share;boolean show=v.look.wood==3;
        if(show){dir.set(.34f,-.86f,-.38f).normalize();size*=.45f;fold=v.look.shade==CLOSED?1:0;at.set(-dir.x*8*size,8-dir.y*8*size,-dir.z*8*size);side=1;}else{this.size=q==null?1:q.size*q.high;place(v,k);}
        turn.identity().rotationTo(0,-1,0,dir.x,dir.y,dir.z).rotateY(show?.3f:c-side*.35f);
        if(q!=null){if(q.pitch!=0||q.yaw!=0||q.roll!=0)turn.rotateY((float)toRadians(q.yaw*side)).rotateX((float)toRadians(q.pitch)).rotateZ((float)toRadians(q.roll*side));at.add(side*q.x,q.y,q.z);}
        float sx=size*grow*(q==null?1:q.wide),sy=size*grow*(q==null?1:q.high),sz=size*grow*(q==null?1:q.deep);
        Matrix4f mat=new Matrix4f(chest.m_252922_()).translate(at.x/16,at.y/16,at.z/16).rotate(turn).scale(sx,sy,sz);Matrix3f nm=new Matrix3f(chest.m_252943_()).rotate(turn).scale(1/sx,1/sy,1/sz);
        var shut=new ArrayList<Part>();for(Part p:parts)if(p.limb==SHUT)shut.add(p);int n=0;float t=fold,hub=k.hub/16;
        for(Part p:parts){
            Mesh m=p.mesh,to=null;float f=0;
            if(p.limb==OPEN){
                Part o=n<shut.size()?shut.get(n):null;n++;boolean pair=o!=null&&o.mesh.v.length==m.v.length;if(t>=.999f||!pair&&t>.5f)continue;if(pair&&t>.001f){to=o.mesh;f=t;}
            }else if(p.limb==SHUT){if(t<.999f&&(t<=.5f||paired(parts,shut)))continue;}
            else if(p.limb==TIE&&t<.96f)continue;
            if(m.index.length==0)continue;var out=buffers.m_6299_(p.cloth);Mesh into=to;float part=f;
            if(out instanceof Loom.Strand s){s.slot(SLOT);var bolt=s.reserve(m,light,0);s.later(()->fill(m,into,part,hub,mat,nm,bolt.data));}
            else{float[] data=dress.room(m.weight.length*6);fill(m,into,part,hub,mat,nm,data);dress.emit(m,out,light,0);}
        }
    }
    private static boolean paired(Part[] parts,List<Part> shut){int n=0;for(Part p:parts)if(p.limb==OPEN){if(n>=shut.size()||shut.get(n).mesh.v.length!=p.mesh.v.length)return false;n++;}return n==shut.size();}
    /** Every point goes from its open to its closed place on an arc round the crown, as the ribs do. */
    private static void fill(Mesh m,Mesh to,float f,float hub,Matrix4f mat,Matrix3f nm,float[] out){
        float[] v=m.v,w=to==null?null:to.v;Vector3f q=new Vector3f();
        for(int j=0,t=0;j<v.length;j+=8,t+=6){
            float x=v[j],y=v[j+1],z=v[j+2],a=v[j+5],b=v[j+6],c=v[j+7];
            if(w!=null){
                double r0=hypot(x,z),r1=hypot(w[j],w[j+2]),y0=y-hub,y1=w[j+1]-hub,l0=hypot(r0,y0),l1=hypot(r1,y1),a0=atan2(r0,y0),a1=atan2(r1,y1),p0=atan2(x,-z),p1=atan2(w[j],-w[j+2])-p0;p1-=2*PI*rint(p1/(2*PI));
                double l=l0+(l1-l0)*f,g=a0+(a1-a0)*f,p=p0+p1*f,r=l*sin(g);x=(float)(r*sin(p));z=(float)(-r*cos(p));y=(float)(hub+l*cos(g));a+=(w[j+5]-a)*f;b+=(w[j+6]-b)*f;c+=(w[j+7]-c)*f;
            }
            mat.transformPosition(x,y,z,q);out[t]=q.x;out[t+1]=q.y;out[t+2]=q.z;nm.transform(a,b,c,q);float n=q.length();if(n<1e-6f)q.set(0,-1,0);else q.mul(1/n);out[t+3]=q.x;out[t+4]=q.y;out[t+5]=q.z;
        }
    }
    /** What the picture of a frame depends on. */
    List<Object> note(Look l){return known&&l!=null?List.of(side,mode,share,fold,above,extra,a,b,c):List.of();}
    /** How far it is leaned away from her in this frame, for the checks. */
    float yields(){return need;}
    /** Whether it found no free place in this frame. */
    boolean tight(){return tight;}private boolean tight;
}

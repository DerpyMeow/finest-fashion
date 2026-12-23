package dev.finestfashion;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.player.AbstractClientPlayer;
import org.joml.Vector3f;
import static dev.finestfashion.FinestFashion.*;
import static dev.finestfashion.FinestFashion.clamp;
import static java.lang.Math.*;

/**
 * Settings, train, hood and poses of the AV couture entries. Nothing here runs for another outfit.
 * One instance lives in Motion and keeps the smoothed state between ticks.
 */
final class Couture {
    /** Geometry mask of a couture entry. Train and hood are two-bit selectors with three valid values. */
    static final int EXTENDED=1,RUNWAY=2,LOWERED=4,REMOVED=8,GLOVES=16,TEARS=32,NECKLACE=64,EARRINGS=128;
    /** Hood panels blend from the head to the shoulders. */
    static final int HOOD=19;
    static boolean active(){return Events.crimson&&Wardrobe.current!=null&&Wardrobe.current.couture;}

    // ------------------------------------------------------------ settings
    static int train(int flags){return flags&3;}
    static int hood(int flags){return flags>>2&3;}
    /** An impossible selector value falls back to the practical train or the raised hood. */
    static int valid(int flags){
        if(train(flags)==3)flags&=~3;
        if(hood(flags)==3)flags&=~12;
        return flags&255;
    }
    static void flip(Wardrobe w,int key){
        switch(key){
            case Wardrobe.GRAND->w.flags=w.flags&~3|(train(w.flags)+1)%3;
            case Wardrobe.HAT->w.flags=w.flags&~12|(hood(w.flags)+1)%3<<2;
            case Wardrobe.GLOVES->w.flags^=GLOVES;
            case Wardrobe.HAIR->w.flags^=TEARS;
            case Wardrobe.VEIL->w.flags^=NECKLACE;
            case Wardrobe.OUTER->w.flags^=EARRINGS;
            case Wardrobe.FAN->w.walk=!w.walk;
            default->{}
        }
        w.flags=valid(w.flags);
    }
    static boolean on(Wardrobe w,int key){
        return switch(key){
            case Wardrobe.GRAND->train(w.flags)!=0;
            case Wardrobe.HAT->hood(w.flags)!=2;
            case Wardrobe.GLOVES->(w.flags&GLOVES)!=0;
            case Wardrobe.HAIR->(w.flags&TEARS)!=0;
            case Wardrobe.VEIL->(w.flags&NECKLACE)!=0;
            case Wardrobe.OUTER->(w.flags&EARRINGS)!=0;
            case Wardrobe.FAN->w.walk;
            default->false;
        };
    }

    // ------------------------------------------------------------ fitting data
    /** Per-vertex weights, prepared once when the outfit loads. */
    static float[] weights(Wardrobe.Part part){
        float[] v=part.mesh.v;int n=v.length/8;
        if(part.slot==HOOD){
            boolean raised=(part.off&(LOWERED|REMOVED))!=0,throat=part.on==0&&part.off==0;
            float[] a=new float[n*2];
            for(int i=0;i<n;i++){
                float x=abs(v[8*i]*16),y=v[8*i+1]*16;
                // The throat bends between chest and jaw and never follows the arms.
                if(throat){a[2*i]=ease((.30f-y)/2.7f);continue;}
                a[2*i]=raised?ease((1.2f-y)/4.6f):0;
                a[2*i+1]=.38f*ease((x-5)/3.4f)*ease((y+.4f)/3.2f);
            }
            return a;
        }
        if(part.slot!=5)return null;
        float[] a=new float[n*6];
        for(int i=0;i<n;i++){
            float x=v[8*i]*16,y=v[8*i+1]*16,z=v[8*i+2]*16;
            float turn=(float)atan2(abs(x)*.80f,-z),off=turn-1.12f;
            a[6*i]=ease((y-10.6f)/10.4f);
            // Hands gather the cloth beside each hip, just below the dropped seam.
            a[6*i+1]=(float)exp(-off*off*4.6f)*ease((y-13.05f)/1.7f);
            a[6*i+2]=ease((1.95f-turn)/1.5f)*ease((y-14.2f)/7.8f);
            a[6*i+3]=max(0,z-8.8f)*ease((y-19.8f)/2.6f);
            a[6*i+4]=ease(.5f+x*.13f);
            a[6*i+5]=ease((-z-1)/4)*ease((y-14.5f)/7.4f);
        }
        return a;
    }

    // ------------------------------------------------------------ state advanced once per tick
    /** Successive stretches of the train. Each turns later and settles more slowly than the one before. */
    final Spring[] bend={new Spring(),new Spring(),new Spring(),new Spring()};
    static final float[] SHARE={.27f,.22f,.16f,.11f},LIMIT={.30f,.36f,.38f,.36f},FROM={0,6,14,24},OVER={7,9,11,13};
    float walking,oldWalking,holding,oldHolding,hanging,oldHanging;
    int side,idle;
    void reset(){
        for(Spring s:bend)s.reset();
        walking=oldWalking=holding=oldHolding=hanging=oldHanging=0;side=idle=0;
    }
    void tick(Motion m,AbstractClientPlayer p,float forward,float across,float spin,boolean sprint,boolean busy){
        float speed=(float)sqrt(forward*forward+across*across);
        float slide=clamp(-across*1.7f,-.40f,.40f);
        for(int i=0;i<4;i++){
            Spring b=bend[i];float old=b.value;
            // Friction keeps cloth where it lies. Travel draws it back into line.
            b.value=clamp(old-spin*SHARE[i],-LIMIT[i],LIMIT[i]);
            b.advance(slide*(.5f-.07f*i),.040f-.005f*i+min(.17f,speed*.62f)*(1-.17f*i),.60f+.035f*i);
            b.prev=old;
        }
        boolean special=p.m_20159_()||p.m_6047_()||p.m_6067_()||p.m_21255_()||p.m_20069_()||p.m_6147_();
        oldHanging=hanging;
        hanging=clamp(hanging+(p.m_20159_()||m.airborne>1?.11f:-.30f),0,1);
        Wardrobe w=Wardrobe.current;
        boolean stroll=w.walk&&!special&&!busy&&!sprint&&m.airborne<3&&forward>.035f&&abs(across)<.5f*forward;
        oldWalking=walking;
        walking=clamp(walking+(stroll?.11f:busy||special?-.34f:-.15f),0,1);
        idle=speed<.004f&&!special&&!busy&&m.airborne==0?min(idle+1,20):0;
        int free=freeHand(p);
        boolean pose=w.hold&&hood(w.flags)==0&&idle>5&&free!=0&&(side==free||holding==0)&&m.grip[0]==0&&m.grip[1]==0;
        if(holding==0&&free!=0)side=free;
        oldHolding=holding;
        holding=clamp(holding+(pose?.09f:busy||special||free==0?-.34f:-.15f),0,1);
        if(side!=0&&!(side==free||free!=0&&p.m_21205_().m_41619_()&&p.m_21206_().m_41619_()))holding=0;
    }

    // ------------------------------------------------------------ values for one frame
    float walk,hold,hang,beat,move;
    static final int STEPS=24;static final float STEP=2;
    /** Heading and centre line along the train, by distance from the hem. */
    final float[] turn=new float[STEPS+1],lineX=new float[STEPS+1],lineZ=new float[STEPS+1];
    void sample(float f,float time,float stride,float speed){
        walk=ease(mix(oldWalking,walking,f));hold=ease(mix(oldHolding,holding,f));hang=ease(mix(oldHanging,hanging,f));
        move=min(1,abs(speed));beat=(float)cos(stride*.6662f)*move;
        float x=0,z=0;
        for(int k=0;k<=STEPS;k++){
            float s=k*STEP,a=0;
            for(int i=0;i<4;i++)a+=bend[i].at(f)*ease((s-FROM[i])/OVER[i]);
            a+=ease(s/16)*(.075f*move*(float)sin(.17f*s-time*.24f)+.012f*(float)sin(.13f*s+time*.05f));
            turn[k]=a;
            if(k>0){float mid=(turn[k-1]+a)*.5f;x+=STEP*(float)sin(mid);z+=STEP*(float)cos(mid);}
            lineX[k]=x;lineZ[k]=z;
        }
    }
    /** Editorial rhythm: hips and shoulders answer each step, pivoting at the neck so the head stays level. */
    void sway(Dress d,PoseStack stack){
        if(walk<=0)return;
        stack.m_252781_(d.incline.rotationZ(walk*.034f*beat));
        stack.m_252781_(d.incline.rotationY(walk*.055f*beat));
    }

    // ------------------------------------------------------------ gown
    void gown(Dress d,Wardrobe.Part part,PoseStack.Pose body,PoseStack.Pose root,VertexConsumer out,int light){
        Mesh mesh=part.mesh;float[] v=mesh.v,a=part.fit,temp=d.temp;Vector3f p=d.p,n=d.n,q=d.other,r=d.armNormal;
        var bm=body.m_252922_();var bn=body.m_252943_();var rm=root.m_252922_();var rn=root.m_252943_();
        float base=-.24f*d.topTurn,drive=part.depth*16,shift=part.shift*16;
        float cb=(float)cos(base),sb=(float)sin(base);
        boolean crouch=d.shoulderDrop>0;
        float lean=d.lean*16,raise=crouch?2.1f:d.raise*16,air=d.air*16,run=d.run;
        float floor=23.74f-(crouch?2.1f:0)+22*hang;
        // The sprint pose leans the whole model forward. Undo that along the ground.
        float tilt=d.relax[0]&&d.relax[1]?.047f*run:0;
        float drift=.10f*(float)sin(d.fanTime*.07f);
        for(int i=0,j=0,k=0,t=0;j<v.length;i++,j+=8,k+=6,t+=6){
            float x=v[j]*16,y=v[j+1]*16,z=v[j+2]*16,nx=v[j+5],ny=v[j+6],nz=v[j+7];
            float w=a[k],s=a[k+3];
            float grip=mix(d.grips[1],d.grips[0],a[k+4]);
            if(grip>0){
                // A soft handful rises outside the hip while the front hem clears the shoes.
                float c=a[k+1]*grip,up=a[k+2]*grip;
                y-=2.55f*c+2.45f*up*(1-.45f*c);x+=(x<0?-1:1)*1.05f*c*(1-.5f*w);z-=.80f*c+.30f*up;
            }
            bm.transformPosition(x/16,y/16,z/16,p);bn.transform(nx,ny,nz,n);
            if(w>0){
                float left=2*a[k+4]-1,ex=0;
                float X=x,Z=z,c=cb,h=sb;
                if(s>0){
                    float at=min(s/STEP,STEPS-.001f);int o=(int)at;at-=o;
                    ex=mix(turn[o],turn[o+1],at);
                    float ce=(float)cos(ex),se=(float)sin(ex),narrow=1-.16f*run*ease(s/12);
                    // Bend along the centre line, so folds keep their length and width.
                    X=mix(lineX[o],lineX[o+1],at)+narrow*x*ce;Z=(z-s)+mix(lineZ[o],lineZ[o+1],at)-narrow*x*se;
                    c=cb*ce-sb*se;h=sb*ce+cb*se;
                    float ripple=ease(s/9)*move*(.34f+.22f*run)*(1+(float)sin(.42f*s-d.fanTime*.33f+.12f*x));
                    y-=ripple;y+=hang*.40f*s;Z-=hang*.09f*s;
                }
                float px=cb*X+sb*Z,pz=cb*Z-sb*X;
                float rear=ease((z+3)/8);
                px+=shift*.55f+beat*.32f+drift;
                pz+=lean+drive*mix(.26f,.62f,rear)*(1-ease(s/14))-1.25f*a[k+5]*max(0,beat*left);
                float py=y-raise-.40f*air-.22f*abs(beat)*(1-ease(s/8));
                py=min(py,floor)+tilt*pz;
                rm.transformPosition(px/16,py/16,pz/16,q);
                p.x+=(q.x-p.x)*w;p.y+=(q.y-p.y)*w;p.z+=(q.z-p.z)*w;
                rn.transform(c*nx+h*nz,ny,c*nz-h*nx,r);
                n.x+=(r.x-n.x)*w;n.y+=(r.y-n.y)*w;n.z+=(r.z-n.z)*w;
            }
            n.normalize();
            temp[t]=p.x;temp[t+1]=p.y;temp[t+2]=p.z;temp[t+3]=n.x;temp[t+4]=n.y;temp[t+5]=n.z;
        }
        d.emit(mesh,out,light,0);
    }

    // ------------------------------------------------------------ hood
    /** Rotation and offset of the torso and head in the common root space. */
    final float[] torso=new float[7],head=new float[7],matrix=new float[9];
    static final int LEVELS=10;
    final float[][] blend=new float[LEVELS+1][12];
    final Vector3f o=new Vector3f(),e=new Vector3f(),axisX=new Vector3f(),axisY=new Vector3f(),axisZ=new Vector3f();
    void locate(PoseStack.Pose root,PoseStack.Pose pose,float[] into){
        var r=root.m_252922_();var m=pose.m_252922_();
        r.transformPosition(0,0,0,o);
        r.transformPosition(1,0,0,axisX);r.transformPosition(0,1,0,axisY);r.transformPosition(0,0,1,axisZ);
        less(axisX,o);less(axisY,o);less(axisZ,o);
        float s=1/max(1e-9f,dot(axisX,axisX));
        m.transformPosition(0,0,0,e);
        float ex=e.x,ey=e.y,ez=e.z;
        less(e,o);into[4]=16*s*dot(e,axisX);into[5]=16*s*dot(e,axisY);into[6]=16*s*dot(e,axisZ);
        for(int i=0;i<3;i++){
            m.transformPosition(i==0?1:0,i==1?1:0,i==2?1:0,e);e.x-=ex;e.y-=ey;e.z-=ez;
            matrix[i]=s*dot(e,axisX);matrix[3+i]=s*dot(e,axisY);matrix[6+i]=s*dot(e,axisZ);
        }
        quaternion(matrix,into);
    }
    static void less(Vector3f a,Vector3f b){a.x-=b.x;a.y-=b.y;a.z-=b.z;}
    static float dot(Vector3f a,Vector3f b){return a.x*b.x+a.y*b.y+a.z*b.z;}
    static void quaternion(float[] m,float[] q){
        float t=m[0]+m[4]+m[8];
        if(t>0){float s=2*(float)sqrt(t+1);q[3]=s/4;q[0]=(m[7]-m[5])/s;q[1]=(m[2]-m[6])/s;q[2]=(m[3]-m[1])/s;}
        else if(m[0]>m[4]&&m[0]>m[8]){float s=2*(float)sqrt(1+m[0]-m[4]-m[8]);q[3]=(m[7]-m[5])/s;q[0]=s/4;q[1]=(m[1]+m[3])/s;q[2]=(m[2]+m[6])/s;}
        else if(m[4]>m[8]){float s=2*(float)sqrt(1+m[4]-m[0]-m[8]);q[3]=(m[2]-m[6])/s;q[0]=(m[1]+m[3])/s;q[1]=s/4;q[2]=(m[5]+m[7])/s;}
        else{float s=2*(float)sqrt(1+m[8]-m[0]-m[4]);q[3]=(m[3]-m[1])/s;q[0]=(m[2]+m[6])/s;q[1]=(m[5]+m[7])/s;q[2]=s/4;}
        float l=1/(float)sqrt(q[0]*q[0]+q[1]*q[1]+q[2]*q[2]+q[3]*q[3]);
        for(int i=0;i<4;i++)q[i]*=l;
    }
    /** Even rotation steps from the shoulders to the head. Cloth twists between them without collapsing. */
    void prepareHood(){
        float cos=0;for(int i=0;i<4;i++)cos+=torso[i]*head[i];
        float sign=cos<0?-1:1;cos=min(1,cos*sign);
        float angle=(float)acos(cos),sin=(float)sin(angle);
        for(int k=0;k<=LEVELS;k++){
            float f=k/(float)LEVELS,a=sin<1e-3f?1-f:(float)sin((1-f)*angle)/sin,b=(sin<1e-3f?f:(float)sin(f*angle)/sin)*sign;
            float x=a*torso[0]+b*head[0],y=a*torso[1]+b*head[1],z=a*torso[2]+b*head[2],w=a*torso[3]+b*head[3];
            float l=1/(float)sqrt(x*x+y*y+z*z+w*w);x*=l;y*=l;z*=l;w*=l;
            float[] m=blend[k];
            m[0]=1-2*(y*y+z*z);m[1]=2*(x*y-z*w);m[2]=2*(x*z+y*w);
            m[3]=2*(x*y+z*w);m[4]=1-2*(x*x+z*z);m[5]=2*(y*z-x*w);
            m[6]=2*(x*z-y*w);m[7]=2*(y*z+x*w);m[8]=1-2*(x*x+y*y);
            for(int i=0;i<3;i++)m[9+i]=mix(torso[4+i],head[4+i],f);
        }
    }
    float follow(int row,float f,int k,float x,float y,float z,float move){
        float[] a=blend[k],b=blend[min(k+1,LEVELS)];int r=3*row;
        return mix(a[r]*x+a[r+1]*y+a[r+2]*z+move*a[9+row],b[r]*x+b[r+1]*y+b[r+2]*z+move*b[9+row],f);
    }
    void hood(Dress d,Wardrobe.Part part,PoseStack.Pose root,VertexConsumer out,int light){
        Mesh mesh=part.mesh;float[] v=mesh.v,a=part.fit,temp=d.temp;Vector3f p=d.p,n=d.n;
        var rm=root.m_252922_();var rn=root.m_252943_();
        boolean still=part.on==0&&part.off==0;
        float breath=.035f*(float)sin(d.fanTime*.083f),lag=clamp(d.trail*1.5f,-.25f,.5f),side=clamp(d.lateral*1.6f,-.25f,.25f);
        for(int i=0,j=0,t=0;j<v.length;i++,j+=8,t+=6){
            float x=v[j]*16,y=v[j+1]*16,z=v[j+2]*16,h=a[2*i],arm=a[2*i+1];
            // Loose folds behind the shoulders answer movement slightly. The bust line stays pinned.
            float loose=still?0:(1-h)*ease((z+2)/6);
            x+=loose*side;z+=loose*(lag+breath);
            float at=h*LEVELS;int k=min((int)at,LEVELS-1);at-=k;
            rm.transformPosition(follow(0,at,k,x,y,z,1)/16,follow(1,at,k,x,y,z,1)/16,follow(2,at,k,x,y,z,1)/16,p);
            float nx=v[j+5],ny=v[j+6],nz=v[j+7];
            rn.transform(follow(0,at,k,nx,ny,nz,0),follow(1,at,k,nx,ny,nz,0),follow(2,at,k,nx,ny,nz,0),n).normalize();
            if(arm>0){
                // The rolls ride on the upper sleeves instead of being pierced by them.
                Vector3f[] c=d.anchors[x>0?0:1];
                float ax=x-(x>0?5.95f:-5.95f),ay=y-4.95f;
                p.x+=arm*(c[0].x+ax*c[1].x+ay*c[2].x+z*c[3].x);
                p.y+=arm*(c[0].y+ax*c[1].y+ay*c[2].y+z*c[3].y);
                p.z+=arm*(c[0].z+ax*c[1].z+ay*c[2].z+z*c[3].z);
            }
            temp[t]=p.x;temp[t+1]=p.y;temp[t+2]=p.z;temp[t+3]=n.x;temp[t+4]=n.y;temp[t+5]=n.z;
        }
        d.emit(mesh,out,light,0);
    }

    // ------------------------------------------------------------ arms
    /** A point on the raised rim near the cheek, and the palm that supports it from outside. */
    static final float RIM_X=4.60f,RIM_Y=-.45f,RIM_Z=-3.72f,PALM_X=.70f,PALM_Y=-.55f,PALM_Z=-2.45f;
    float reach;
    void arm(Dress d,int i){
        float s=i==0?1:-1;
        float rx=0,ry=0,rz=0,h=0;
        if(s==side&&hold>0&&d.relax[i]){
            float w=ease((1.2f-RIM_Y)/4.6f)*LEVELS;int k=min((int)w,LEVELS-1);w-=k;
            float x=s*RIM_X;
            rx=follow(0,w,k,x,RIM_Y,RIM_Z,1)+s*PALM_X;ry=follow(1,w,k,x,RIM_Y,RIM_Z,1)+PALM_Y;rz=follow(2,w,k,x,RIM_Y,RIM_Z,1)+PALM_Z;
            // Far head angles carry the rim away. The hand lets go before the arm has to stretch.
            float dx=rx-s*(RIM_X+PALM_X),dy=ry-(RIM_Y+PALM_Y),dz=rz-(RIM_Z+PALM_Z);
            reach=1-ease(((float)sqrt(dx*dx+dy*dy+dz*dz)-1.7f)/1.5f);
            h=hold*reach*d.soft;
        }
        float take=d.grips[i]*(1-h),r=walk*(d.relax[i]?d.soft:0)*(1-h)*(1-take);
        d.furGrip[i]=0;
        d.amount=clamp(h+take+r,0,1);
        if(d.amount<=0)return;
        float total=h+take+r,swing=s*beat;
        // Running: palms just outside the raised handfuls. Walking: long, quiet arms close to the skirt.
        float gx=s*6.05f,gy=10.62f+.35f*swing,gz=-1.95f;
        float wx=s*6.20f,wy=10.78f-.22f*swing*swing,wz=-.35f+1.55f*swing;
        d.hx=(h*rx+take*gx+r*wx)/total;d.hy=(h*ry+take*gy+r*wy)/total;d.hz=(h*rz+take*gz+r*wz)/total;
        d.solve(s,(h*.12f+take*.10f+r*.06f)/total);
    }
}

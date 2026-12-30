package dev.finestfashion;

import org.joml.Matrix4f;
import org.joml.Vector3f;

/**
 * A fan of stiffened lace that stands behind the head. It is sewn to the neckline, so it used to stay upright while the head tipped back, and the
 * hair at the nape went through it. Now its rim leans back with the head and its seam stays where it is. Where the cheek or a corner of the head comes to
 * the lace, as when she looks down to one side, the lace is pressed outwards just so far. Everywhere else it stays as it was sewn.
 * One instance holds one pose and never changes, as several helpers read it.
 */
final class Ruff {
    /** Collars, and mantles with a collar, that stand round the back of the head. */
    static final java.util.Set<String> STANDING=java.util.Set.of("3-2-16","3-2-17","3-2-20","3-2-24","3-2-25","6-1-17");
    /** Capes that reach below the elbows and part from the arms in front. */
    static final java.util.Set<String> FLOWING=java.util.Set.of("6-1-18");
    /** Where the collar starts to lean and where it follows the head entirely, in pixels. */
    static final float SEAM=1.12f,RIM=-.9f;
    private static final int LEVELS=24;
    private final float[][] turn=new float[LEVELS+1][9];
    private final float press;
    private final float gx,gy,gz;
    /** How far the head is tipped back, in radians. */
    final float angle;
    /** From the space of the body to that of the head, as twelve numbers row by row. Scale is left out of it. */
    private final float[] in=new float[12];
    private final Matrix4f to;
    /** While she looks up the hair lies between the head and the lace, which leans back already. Then it is not pressed as well. */
    private final float aside;
    /** Half the width and depth of the head with a little air, in pixels, and how softly the lace meets it. */
    private static final float WIDE=4.27f,SOFT=.09f,FROM=.35f;
    private Ruff(float ax,float az,float angle,Vector3f go,Matrix4f to){
        this.angle=angle;this.to=to;float up=Math.max(0,Math.min(1,(angle-FROM)/.30f));aside=1-up*up*(3-2*up);Matrix4f i=to.invert(new Matrix4f());Vector3f v=new Vector3f();
        for(int k=0;k<4;k++){if(k<3)i.transformDirection(k==0?1:0,k==1?1:0,k==2?1:0,v);else i.transformPosition(0,0,0,v);in[k]=v.x;in[4+k]=v.y;in[8+k]=v.z;}
        gx=go.x;gy=go.y;gz=go.z;press=Math.min(1,angle/.42f);
        for(int k=0;k<=LEVELS;k++){
            // A turn round a level axis (ax, 0, az).
            float t=angle*k/LEVELS,s=(float)Math.sin(t),c=(float)Math.cos(t),q=1-c;float[] m=turn[k];
            m[0]=c+q*ax*ax;m[1]=-s*az;m[2]=q*ax*az;m[3]=s*az;m[4]=c;m[5]=-s*ax;m[6]=q*ax*az;m[7]=s*ax;m[8]=c+q*az*az;
        }
    }
    /** How the head is tipped against the shoulders. Null while it is level and looks ahead, where the collar has nothing to avoid. */
    static Ruff of(Matrix4f body,Matrix4f head){
        Vector3f up=head.transformDirection(0,-1,0,new Vector3f());body.invert(new Matrix4f()).transformDirection(up);up.normalize();
        // In a crouch the shoulders also slide away under the head.
        Vector3f go=head.transformPosition(0,0,0,new Vector3f());new Matrix4f(body.invert(new Matrix4f())).transformPosition(go);
        // The body looks towards -z, so a head that tips back carries its crown towards +z.
        float flat=(float)Math.sqrt(up.x*up.x+up.z*up.z);
        Matrix4f to=new Matrix4f(body.invert(new Matrix4f())).mul(head);Vector3f ahead=to.transformDirection(0,0,-1,new Vector3f()).normalize();
        if(flat<.004f)return Math.abs(ahead.x)<.02f?null:new Ruff(0,0,0,new Vector3f(),to);
        float back=Math.max(0,Math.min(1,(up.z/flat+.35f)/.85f));back=back*back*(3-2*back);if(back<=0)go.set(0,0,0);
        return new Ruff(-up.z/flat,up.x/flat,back*(float)Math.atan2(flat,-up.y),go,to);
    }
    /** Turns a point and what it faces, both in the space of the body. at: x, y, z in blocks, then the normal. */
    void lean(float[] at){
        if(angle>0)tip(at);
        // What would lie in the head is moved straight out of it, away from its middle. Layers keep their order, as a tenth of their distance is left.
        float x=at[0],y=at[1],z=at[2],hx=(in[0]*x+in[1]*y+in[2]*z+in[3])*16,hy=(in[4]*x+in[5]*y+in[6]*z+in[7])*16,hz=(in[8]*x+in[9]*y+in[10]*z+in[11])*16;
        float low=Math.max(0,Math.min(1,(.15f-hy)/.75f))*aside;if(low<=0||hy<-9)return;
        float a=hx/WIDE,b=hz/WIDE;a*=a;b*=b;a*=a*a;b*=b*b;float q=(float)Math.pow(a+b,1/6f);if(q>=1+SOFT||q<.35f)return;
        float d=1-q,out=d<=-SOFT?0:d>=SOFT?d:(d+SOFT)*(d+SOFT)/(4*SOFT),more=1+low*low*(3-2*low)*.92f*out/q;
        Vector3f p=to.transformPosition(hx*more/16,hy/16,hz*more/16,new Vector3f());at[0]=p.x;at[1]=p.y;at[2]=p.z;
    }
    private void tip(float[] at){
        float w=Math.max(0,Math.min(1,(SEAM-at[1]*16)/(SEAM-RIM)));w=w*(2-w);if(w<=0)return;float f=w;w*=LEVELS;
        int k=Math.min(LEVELS-1,(int)w);w-=k;float[] a=turn[k],b=turn[k+1];
        for(int o=0;o<6;o+=3){
            float x=at[o],y=at[o+1],z=at[o+2];
            for(int r=0;r<3;r++)at[o+r]=(a[3*r]+(b[3*r]-a[3*r])*w)*x+(a[3*r+1]+(b[3*r+1]-a[3*r+1])*w)*y+(a[3*r+2]+(b[3*r+2]-a[3*r+2])*w)*z;
        }
        at[0]+=gx*f;at[1]+=gy*f;at[2]+=gz*f;
    }
    /**
     * Hair that lies between the nape and the seam cannot follow the head into the back of the gown. It is pushed up against the head there.
     * x, y, z in blocks and in the space of the head. Returns the new height.
     */
    float nape(float x,float y,float z){
        float low=Math.max(0,Math.min(1,(y*16+2.6f)/1.6f));if(low==0||z<=0)return y;
        float back=Math.max(0,Math.min(1,z*16/2.2f));return y-press*low*low*(3-2*low)*back*back*(3-2*back)*Math.max(0,y*16+1.9f)*.82f/16;
    }
}

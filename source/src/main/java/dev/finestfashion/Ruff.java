package dev.finestfashion;

import org.joml.Matrix4f;
import org.joml.Vector3f;

/**
 * A fan of stiffened lace that stands behind the head. It is sewn to the neckline, so it used to stay upright while the head tipped back, and the
 * hair at the nape went through it. Now its rim leans back with the head and its seam stays where it is. Turning the head from side to side does not move it.
 * One instance holds one pose and never changes, as several helpers read it.
 */
final class Ruff {
    /** Assets of the place "collar" that stand round the back of the head. */
    static final java.util.Set<String> STANDING=java.util.Set.of("3-2-16");
    /** Where the collar starts to lean and where it follows the head entirely, in pixels. */
    static final float SEAM=1.12f,RIM=-.9f;
    private static final int LEVELS=24;
    private final float[][] turn=new float[LEVELS+1][9];
    private final float press;
    private final float gx,gy,gz;
    /** How far the head is tipped back, in radians. */
    final float angle;
    private Ruff(float ax,float az,float angle,Vector3f go){
        this.angle=angle;gx=go.x;gy=go.y;gz=go.z;press=Math.min(1,angle/.42f);
        for(int k=0;k<=LEVELS;k++){
            // A turn round a level axis (ax, 0, az).
            float t=angle*k/LEVELS,s=(float)Math.sin(t),c=(float)Math.cos(t),q=1-c;float[] m=turn[k];
            m[0]=c+q*ax*ax;m[1]=-s*az;m[2]=q*ax*az;m[3]=s*az;m[4]=c;m[5]=-s*ax;m[6]=q*ax*az;m[7]=s*ax;m[8]=c+q*az*az;
        }
    }
    /** How the head is tipped against the shoulders. Null while it is level or bent forward, where the collar has nothing to avoid. */
    static Ruff of(Matrix4f body,Matrix4f head){
        Vector3f up=head.transformDirection(0,-1,0,new Vector3f());body.invert(new Matrix4f()).transformDirection(up);up.normalize();
        // In a crouch the shoulders also slide away under the head.
        Vector3f go=head.transformPosition(0,0,0,new Vector3f());new Matrix4f(body.invert(new Matrix4f())).transformPosition(go);
        // The body looks towards -z, so a head that tips back carries its crown towards +z.
        float flat=(float)Math.sqrt(up.x*up.x+up.z*up.z);if(flat<.004f)return null;
        float back=Math.max(0,Math.min(1,(up.z/flat+.35f)/.85f));back=back*back*(3-2*back);if(back<=0)return null;
        return new Ruff(-up.z/flat,up.x/flat,back*(float)Math.atan2(flat,-up.y),go);
    }
    /** Turns a point and what it faces, both in the space of the body. at: x, y, z in blocks, then the normal. */
    void lean(float[] at){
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

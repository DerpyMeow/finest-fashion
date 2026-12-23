package dev.mian.ronova.client.look;

import static java.lang.Math.*;

/** Model-space animation for the Celestial outfit. Units are player pixels, at 16 px/block. */
public final class CelestialMotion {
    private static final int[] WINGS = {3690,1,4248,2,4404,3,8094,1,8652,2,8808,3,10340,4};
    private static final int[] SPARKS = {432,1,864,1};
    private static final int[] EMBLEMS = {144,1,276,2,324,3,468,1,600,2,648,3,816,4};
    private static float time;
    private static final float[] wingPoints = new float[82720];
    private static final float[] sparklePoints = new float[6912];
    private static final float[] emblemPoints = new float[6528];

    private CelestialMotion() {}

    public static void frame(float ticks) {
        time = ticks / 20f;
    }
    public static int illuminate(String name, int color) {
        if (!"wing_glow".equals(name) && !"eye_core".equals(name)) return color;
        double light = .904 + .096 * sin(time*1.94 - .72);
        int b = (int)((color & 255) * light);
        int g = (int)((color >>> 8 & 255) * light);
        int r = (int)((color >>> 16 & 255) * light);
        return (color & 0xff000000) | (r<<16) | (g<<8) | b;
    }
    public static float[] ornament(float[] src, String name) {
        final int[] ranges;
        final float[] out;
        switch (name) {
            case "wing" -> {ranges = WINGS; out = wingPoints;}
            case "wing_glow" -> {ranges = SPARKS; out = sparklePoints;}
            case "eye_core" -> {ranges = EMBLEMS; out = emblemPoints;}
            default -> {return src;}
        }
        if (src.length != out.length) return src;
        System.arraycopy(src,0,out,0,src.length);
        int start=0;
        for (int part=0;part<ranges.length;part+=2) {
            int end = ranges[part]*8;
            int which = ranges[part+1];
            int side = src[start] < 0 ? -1 : 1;
            double angle=0,yaw=0,x=0,y=0,z=0,dx=0,dy=0,dz=0;
            switch (which) {
                case 1 -> {
                    x=side*13.68; y=6.39; z=8;
                    angle=side*(.052*sin(time*1.31)+.012*sin(time*2.62+.2)-.012);
                    yaw=side*.044*sin(time*1.31-.88);
                    dy=.24*sin(time*1.31-.39);
                }
                case 2 -> {
                    x=side*16.85; y=10.79; z=7.07;
                    angle=side*.094*sin(time*1.51-.86);
                    yaw=side*.12*cos(time*1.51-.57);
                    dy=.38+.54*sin(time*1.31-.84);
                    dx=side*(.54+.36*sin(time*1.31-1.08));
                    dz=.36*sin(time*1.31+.58);
                }
                case 3 -> {
                    x=side*9.96; y=7.41; z=-2.27;
                    dy=.45*sin(time*1.78+.6);
                    angle=.051*side*sin(time*1.78-.3);
                }
                case 4 -> {
                    y=-15.79; z=1.5;
                    dy=-.92+.51*sin(time*1.7+.14);
                    yaw=.115*sin(time*.89);
                    dz=.27*sin(time*1.7-.81);
                }
            }
            double a=cos(angle),b=sin(angle),c=cos(yaw),d=sin(yaw);
            for(int i=start;i<end;i+=8) {
                double px=src[i]*16-x, py=src[i+1]*16-y, pz=src[i+2]*16-z;
                double rx=a*px-b*py;
                out[i]=(float)((rx*c+pz*d+x+dx)/16);
                out[i+1]=(float)((px*b+py*a+y+dy)/16);
                out[i+2]=(float)((pz*c-rx*d+z+dz)/16);
                double nx=src[i+5]*a-src[i+6]*b;
                out[i+5]=(float)(nx*c+src[i+7]*d);
                out[i+6]=(float)(src[i+5]*b+src[i+6]*a);
                out[i+7]=(float)(src[i+7]*c-nx*d);
            }
            start=end;
        }
        return out;
    }

    /** The simulator has already computed the character's travel, contact and turn response.
        Only the per-frame copy sent to the renderer gets the additional breeze. */
    public static float[][] cloth(float[][] result, boolean hair) {
        if (result==null) return null;
        float[] p=result[0];
        double t=time;
        double rate=hair?1.61:1.27;
        for(int i=0;i<p.length;i+=3){
            double x=p[i], y=p[i+1], z=p[i+2];
            double h=hair?(z-5)/29:(y+z-12)/33;
            h=min(1,max(0,h));
            double strength=h*h*(3-2*h);
            if(strength<.0001)continue;
            double wave=sin(t*rate-z*.168-x*.043);
            double ripple=sin(2.73*t-z*.24+x*.31);
            double lift=cos((rate+.17)*t-z*.17+abs(x)*.21);
            double wind=hair?2.22*wave+.64*ripple:.63*wave+.29*ripple;
            double flutter=hair?.89*lift+.32*ripple-1.19:1.02*lift+.31*ripple-1.26;
            p[i]+=(float)(strength*wind);
            p[i+1]+=(float)(strength*flutter);
            p[i+2]+=(float)(strength*(hair?.84:.69)*sin(rate*t-z*.18+x*.14));
        }
        return result;
    }
}

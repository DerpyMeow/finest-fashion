package dev.mian.ronova.client.look;

import static java.lang.Math.*;

/** Model-space animation for the Celestial outfit. Units are player pixels, at 16 px/block. */
public final class CelestialMotion {
    private static final int[] WINGS = {3690,1,4248,2,4404,3,8094,1,8652,2,8808,3,10340,4};
    private static final int[] SPARKS = {432,1,864,1};
    private static final int[] EMBLEMS = {144,1,276,2,324,3,468,1,600,2,648,3,816,4};
    static float time;
    static final float[] waves=new float[8193];
    static { for(int i=0;i<waves.length;i++)waves[i]=(float)sin(i*(2*PI/8192)); }
    static double wave(double angle){
        double t=angle*(8192/(2*PI));
        int n=(int)t;
        if(t<n)n--;
        int index=n&8191;
        return waves[index]+(t-n)*(waves[index+1]-waves[index]);
    }
    private static final float[][] sources=new float[3][];
    private static final Presence[] previous=new Presence[3];
    private static final float[] stamp=new float[3];
    private static final double[] sequence=new double[3];

    private static final float[] wingPoints = new float[82720];
    private static final float[] sparklePoints = new float[6912];
    private static final float[] emblemPoints = new float[6528];

    private CelestialMotion() {}

    public static void frame(float ticks) {
        time = ticks / 20f;
    }
    public static int illuminate(String name, int color) {
        if (!"wing_glow".equals(name) && !"eye_core".equals(name)) return color;
        Presence p=Presence.active;
        double light = (.875+.068*sin(time*1.59-.72)+.13*p.power)*(.45+.55*Presence.ease(p.age/1.5));
        light=min(1,light);
        int b = (int)((color & 255) * light);
        int g = (int)((color >>> 8 & 255) * light);
        int r = (int)((color >>> 16 & 255) * light);
        return (color & 0xff000000) | (r<<16) | (g<<8) | b;
    }
    static final byte[] shine=new byte[10340];
    public static int surfaceLight(int packed,float[] vertices,int index){
        if(vertices!=wingPoints)return packed;
        int level=shine[index]&255;
        return (packed&~255)|max(packed&255,level);
    }
    public static int lamp(int packed,RonovaStyle style,int level){
        if(!style.celestial())return packed;
        return (packed&~255)|max(packed&255,16*(level+(int)(2.8*Presence.active.power)));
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
        Presence p=Presence.active;
        int key=out==wingPoints?0:out==sparklePoints?1:2;
        if(sources[key]==src && previous[key]==p && stamp[key]==time && sequence[key]==p.age)return out;
        if(sources[key]!=src) System.arraycopy(src,0,out,0,src.length);
        sources[key]=src;previous[key]=p;stamp[key]=time;sequence[key]=p.age;
        double beat=time+p.phase, k=p.spread, fold=1-min(1,k);
        double reveal=Presence.ease((p.age-.43)/1.85);
        double focus=Presence.ease((p.age-.03)/.96);
        double flex=.67*sin(beat*1.24-1.12)+.82*p.vertical;
        double sun=10+38*(.5+.5*sin(beat*.72-.92));
        double rush= p.air*p.move, bloom=p.burst;
        int start=0;
        for (int part=0;part<ranges.length;part+=2) {
            int end = ranges[part]*8;
            int which = ranges[part+1];
            int side = src[start] < 0 ? -1 : 1;
            double angle=0,yaw=0,x=0,y=0,z=0,dx=0,dy=0,dz=0;
            switch (which) {
                case 1 -> {
                    x=side*13.68; y=6.39; z=8;
                    // In the folded pose the metal wings nest behind the silhouette.
                    angle=side*(.19*fold-.117*p.power-.060*rush+.047*sin(beat*1.24)+.013*sin(beat*2.48-.68))+.048*p.bank;
                    yaw=-side*(.14+.48*fold+.53*rush+.23*(1-reveal))+.20*p.bank;
                    dy=.37*sin(beat*1.24-.34)+1.08*fold-1.35*p.power;
                    dx=side*(-2.02*fold+.58*p.power);
                    dz=1.95*(1-reveal)+.57*sin(beat*1.24-.88);
                }
                case 2 -> {
                    x=side*16.85; y=10.79; z=7.07;
                    angle=side*(.096*sin(beat*1.37-1.17)-.178*p.power)+.11*p.turn;
                    yaw=side*(.14*cos(beat*1.51-.57)-.68*(1-reveal)-.19*rush);
                    dy=.30+.51*sin(beat*1.24-1.19)-2.35*p.power;
                    dx=side*(.61+.36*sin(beat*1.31-1.08)-1.35*fold+2.54*p.power);
                    dz=.45*sin(beat*1.31+.58)+1.8*rush;
                }
                case 3 -> {
                    x=side*9.96; y=7.41; z=-2.27;
                    dy=.57*sin(beat*1.44+.6)-.84*p.power;
                    dx=side*(1.41*p.power+.13*cos(beat*1.57));
                    angle=side*(.074*sin(beat*1.78-.3)-.092*p.power);
                }
                case 4 -> {
                    y=-15.79; z=1.5;
                    dy=-.94+.34*sin(beat*1.31+.14)+.25*p.lift-.88*p.power-1.12*(1-focus);
                    yaw=.092*sin(beat*.79)-.16*p.bank;
                    dz=.21*sin(beat*1.57-.81);
                }
            }
            double scale=which==4?.026+.974*focus:(which==3?.24+.76*focus:.14+.86*reveal);
            double a=cos(angle),b=sin(angle),c=cos(yaw),d=sin(yaw);
            for(int i=start;i<end;i+=8) {
                double px=src[i]*16-x, py=src[i+1]*16-y, pz=src[i+2]*16-z;
                double u=min(1,max(0,(abs(px)-1)/31));
                if(which==1){
                    // Tip flex and travel lag. All emissive strips share the same deformation.
                    py+=u*u*(flex+side*.63*p.turn);
                    pz+=u*u*(1.38*rush+side*1.59*p.turn);
                }
                px*=scale;py*=scale;pz*=scale;
                double rx=a*px-b*py;
                out[i]=(float)((rx*c+pz*d+x+dx)/16);
                out[i+1]=(float)((px*b+py*a+y+dy)/16);
                out[i+2]=(float)((pz*c-rx*d+z+dz)/16);
                double nx=src[i+5]*a-src[i+6]*b;
                out[i+5]=(float)(nx*c+src[i+7]*d);
                out[i+6]=(float)(src[i+5]*b+src[i+6]*a);
                out[i+7]=(float)(src[i+7]*c-nx*d);
                if(out==wingPoints){
                    int mat=(int)(4*src[i+3])+4*(int)(4*src[i+4]);
                    double dSun=abs(abs(out[i]*16)+out[i+1]*5-sun);
                    double ridge=max(0,1-dSun*.222);
                    double edge=abs(out[i+5])+.59*abs(out[i+6]);
                    double l=(mat==2?6.4:7.7)+2.3*p.power+1.75*edge+ridge*ridge*6+2.3*bloom;
                    if(which==4)l+=1.1;
                    shine[i/8]=(byte)(16*min(15,round(l)));
                }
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
        Presence a=Presence.active;
        double t=time+a.phase;
        double rate=hair?1.38:1.18;
        double speed=a.move,flight=speed*a.air, drift=1+.21*a.power+.17*speed;
        double inertial=(hair?4.6:1.6)*a.bank, up=(hair?4.1:2.25)*flight;
        double landing=exp(-a.landing*4)*sin(a.landing*9);
        for(int i=0;i<p.length;i+=3){
            double x=p[i], y=p[i+1], z=p[i+2];
            double h=hair?(z-5)/29:(y+z-12)/33;
            double strength=Presence.ease(h);
            if(strength<.0001)continue;
            double wave=wave(t*rate-z*.153-x*.046);
            double ripple=wave(2.41*t-z*.22+x*.295);
            double lift=wave(PI/2+(rate+.19)*t-z*.17+abs(x)*.196);
            double wind=(hair?2.01*wave+.68*ripple:.69*wave+.27*ripple)*drift-inertial;
            double flutter=hair?.95*lift+.32*ripple-1.25:1.03*lift+.31*ripple-1.25;
            flutter+=1.16*a.vertical+1.38*landing-up-a.burst*(hair?2.62:1.84);
            double expand=hair?.055:.092;
            p[i]+=(float)(strength*(wind+x*expand*(a.power+.38*a.burst)));
            p[i+1]+=(float)(strength*flutter);
            p[i+2]+=(float)(strength*((hair?.83:.64)*wave(rate*t-z*.18+x*.14)+speed*(hair?1.6:.97)+flight*1.1));
        }
        return result;
    }
}

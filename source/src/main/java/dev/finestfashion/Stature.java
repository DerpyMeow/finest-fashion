package dev.finestfashion;

import java.lang.ref.SoftReference;
import java.util.*;
import dev.finestfashion.FinestFashion.Mesh;
import dev.finestfashion.Wardrobe.Part;

/**
 * The figures the wardrobe is worn by. Every garment is drawn, fitted and layered on the first one. Each of the others is an asset of the library with
 * measures of its own. All cloth goes through one smooth map from the first figure to that one, so layers stay in their order, keep their thickness,
 * and a piece of any outfit fits every figure.
 */
final class Stature {
    /** Distance of an arm from the middle, and of the joint in the shoulder. limb: length of the arms against the first figure. */
    final float axis,joint,limb;
    /** Hip, knee and ankle at rest, how far leg and ankle stand from the middle, in pixels of the model. */
    final float hip,knee,ankle,out,foot;
    /** How much higher the hips are than those of the first figure. */
    final float up;
    /** How wide the shoulders are against the first figure. */
    final float broad;
    /** How much larger the whole figure is drawn, from the ground up. What the game knows of her, such as her hitbox, stays. */
    final float tall;
    private final float[] girth;private final float from;
    /** The map from the first figure. null: this is the first. */
    private final Measures cut;private float[][] fine;
    /** Mean radius of a leg at hip, knee and ankle. */
    final float hipGirth,kneeGirth,ankleGirth;
    private Stature(float axis,float joint,float limb,float hip,float knee,float ankle,float out,float foot,float from,float tall,Measures cut,float a,float b,float c,float... girth){
        this.axis=axis;this.joint=joint;this.limb=limb;this.hip=hip;this.knee=knee;this.ankle=ankle;this.out=out;this.foot=foot;this.girth=girth;this.from=from;this.tall=tall;this.cut=cut;up=11.5f-hip;broad=axis/5.95f;hipGirth=a;kneeGirth=b;ankleGirth=c;
    }
    float girth(float y){float f=Math.max(0,Math.min(girth.length-1.01f,y-from));int i=(int)f;return girth[i]+(girth[i+1]-girth[i])*(f-i);}
    /** Where a point of an arm lies that was this high on the first figure. */
    float arm(float y){return 1.05f+(y-1.05f)*limb;}

    /** The numbers of a figure, as the library has them. body, arm and leg are tables like those below. */
    record Measures(float axis,float limb,float head,float neck,float out,float foot,float tall,float longer,float slim,float jaw,float[][] body,float[][] arm,float[][] leg){}
    private static final Map<String,Stature> made=new HashMap<>();
    /** Whose body a look shows. */
    static Stature of(Look l){
        if(l==null||l.wood==2)return CLASSIC;String id=l.figure();var m=Catalog.measures(id);
        if(m!=null)synchronized(made){return made.computeIfAbsent(id,k->new Stature(m));}
        return l.shape==null&&slender(l)?SLENDER:CLASSIC;
    }
    /** Outfits that rest ask for the slender figure by their skirt. */
    private static boolean slender(Look l){
        String s=l.source("skirt");if(s==null)s=l.source("jacket");if(s==null)s=l.source("bodice");if(s==null)s=l.base;
        return Couturier.SLENDER.contains(s);
    }

    // ------------------------------------------------------------------ the map
    private static final float AXIS=4.45f,LIMB=.95f,HEAD=.90f,NECK=.45f;
    /** Height on the first figure, height on the second, then half width, front and back of the first and of the second. Below the hips both legs together. */
    private static final float[][] BODY={
        {-1.3f,-1.9f, 1.80f,1.60f,1.60f, 1.52f,1.36f,1.40f},{-.35f,-.70f, 1.98f,1.74f,1.76f, 1.56f,1.38f,1.44f},{.10f,-.05f, 2.20f,1.86f,1.90f, 1.66f,1.44f,1.54f},{.42f,.38f, 2.95f,1.98f,2.02f, 2.10f,1.52f,1.66f},
        {.72f,.74f, 4.02f,2.10f,2.12f, 2.90f,1.64f,1.78f},{1.1f,1.10f, 4.62f,2.20f,2.22f, 3.36f,1.76f,1.88f},{1.6f,1.56f, 4.70f,2.30f,2.32f, 3.46f,1.96f,1.98f},{2.2f,2.08f, 4.58f,2.40f,2.42f, 3.42f,2.26f,2.04f},
        {3.0f,2.74f, 4.42f,2.52f,2.50f, 3.34f,2.70f,2.06f},{3.9f,3.46f, 4.16f,2.62f,2.50f, 3.24f,2.98f,2.02f},{4.8f,4.14f, 3.86f,2.56f,2.40f, 3.02f,2.72f,1.88f},{5.6f,4.72f, 3.52f,2.34f,2.26f, 2.74f,2.24f,1.76f},
        {6.6f,5.44f, 3.12f,2.10f,2.10f, 2.42f,1.84f,1.66f},{7.8f,6.34f, 2.92f,2.00f,1.98f, 2.22f,1.68f,1.62f},{8.6f,6.96f, 2.94f,2.00f,2.00f, 2.34f,1.72f,1.76f},{9.6f,7.76f, 3.14f,2.08f,2.14f, 2.78f,1.84f,2.10f},
        {10.8f,8.74f, 3.44f,2.18f,2.36f, 3.34f,1.98f,2.54f},{11.9f,9.68f, 3.60f,2.16f,2.44f, 3.62f,2.00f,2.72f},{12.7f,10.44f, 3.46f,1.98f,2.24f, 3.60f,1.88f,2.50f},{14f,11.86f, 3.24f,1.64f,1.74f, 3.38f,1.62f,1.86f},
        {15.4f,13.52f, 3.00f,1.38f,1.44f, 3.02f,1.36f,1.46f},{17.4f,16.0f, 2.74f,1.20f,1.10f, 2.60f,1.08f,1.02f},{19f,18.1f, 2.70f,1.00f,1.28f, 2.52f,.92f,1.16f},{22.1f,22.1f, 2.24f,.70f,.72f, 2.06f,.62f,.64f},{24f,24f, 2.3f,2f,1.1f, 2.2f,2f,1.1f}};
    /** Radius of an arm on the first figure and on the second, by height on the first. */
    private static final float[][] ARM={{.5f,1.0f,.86f},{1.05f,1.12f,.93f},{2.2f,1.26f,1.00f},{3.2f,1.18f,.96f},{4.3f,1.09f,.88f},{5.75f,1.03f,.82f},{6.5f,1.03f,.83f},{7.3f,.98f,.78f},{8.4f,.87f,.69f},{9.4f,.74f,.59f},{10.25f,.70f,.57f},{11f,.80f,.72f},{13.5f,.8f,.72f}};
    /** The same for a leg. */
    private static final float[][] LEG={{10.9f,1.90f,1.88f},{12.8f,1.80f,1.84f},{14f,1.60f,1.62f},{15.4f,1.37f,1.33f},{16.6f,1.17f,1.05f},{17.4f,1.10f,.96f},{18f,1.06f,.95f},{18.9f,1.10f,1.00f},{19.8f,1.02f,.92f},{20.8f,.81f,.70f},{21.6f,.66f,.56f},{22.1f,.66f,.57f},{23f,1f,.92f},{24f,1f,.92f}};
    private static float at(float[][] t,float y,int k){
        if(y<=t[0][0])return t[0][k];int n=t.length-1;if(y>=t[n][0])return t[n][k];int i=1;while(t[i][0]<y)i++;float[] a=t[i-1],b=t[i];float h=b[0]-a[0],f=(y-a[0])/h;
        // Smooth steps through the rows. A slope never overshoots, so no height is passed twice.
        float m0=slope(t,i-1,k)*h,m1=slope(t,i,k)*h,g=1-f;return a[k]*(1+2*f)*g*g+m0*f*g*g+b[k]*f*f*(3-2*f)-m1*f*f*g;
    }
    private static float slope(float[][] t,int i,int k){
        if(i==0)return (t[1][k]-t[0][k])/(t[1][0]-t[0][0]);int n=t.length-1;if(i==n)return (t[n][k]-t[n-1][k])/(t[n][0]-t[n-1][0]);
        float a=(t[i][k]-t[i-1][k])/(t[i][0]-t[i-1][0]),b=(t[i+1][k]-t[i][k])/(t[i+1][0]-t[i][0]);return a*b<=0?0:2*a*b/(a+b);
    }
    private static float down(float[][] body,float y){return y<body[0][0]?y+body[0][1]-body[0][0]:y>24?y:at(body,y,1);}
    /** Where a point of a leg lies. A figure may hold her legs apart from her skirts, so that a short hem ends higher on a long leg. */
    private static float limb(Measures c,float y){float[][] l=c.leg;return l[0].length<4||y<l[0][0]||y>24?down(c.body,y):at(l,y,3);}
    private static float radius(Measures c,float y){float lo=8,hi=24;for(int i=0;i<30;i++){float m=(lo+hi)/2;if(limb(c,m)<y)lo=m;else hi=m;}return at(c.leg,lo,2);}
    private static float ease(float a){a=Math.max(0,Math.min(1,a));return a*a*(3-2*a);}
    /** Distance of the skin from the axis in a direction, on a rounded section. s, c: parts of the direction to the side and to the front. */
    private static float skin(float w,float f,float b,float s,float c){double p=Math.pow(Math.abs(s)/w,2.45)+Math.pow(Math.abs(c)/(c>0?f:b),2.45);return (float)Math.pow(Math.max(p,1e-6),-1/2.45);}
    /** The heights are looked up once for every cloth point, in tables of a sixteenth of a pixel. */
    private static final int N=16*40;
    private static float[][] fine(Measures c){
        var f=new float[N+2][];float[][] B=c.body,A=c.arm,L=c.leg;
        for(int i=0;i<f.length;i++){float y=-10+i/16f;f[i]=new float[]{down(B,y),at(B,y,2),at(B,y,3),at(B,y,4),at(B,y,5),at(B,y,6),at(B,y,7),at(A,y,1),at(A,y,2),at(L,y,1),at(L,y,2),limb(c,y)};}
        return f;
    }
    private float read(float y,int k){float f=Math.max(0,Math.min(N,(y+10)*16));int i=(int)f;f-=i;return fine[i][k]+(fine[i+1][k]-fine[i][k])*f;}
    static final Stature CLASSIC=new Stature(5.95f,5.62f,1,11.5f,17.4f,22.1f,1.72f,1.38f,10.9f,1,null,2.05f,1.34f,.92f,2.02f,2.05f,2.00f,1.85f,1.66f,1.48f,1.34f,1.24f,1.20f,1.26f,1.16f,.92f,.74f,.8f);
    static final Stature SLENDER=new Stature(new Measures(AXIS,LIMB,HEAD,NECK,1.70f,1.26f,1,1,1,1,BODY,ARM,LEG));
    private Stature(Measures c){
        this(c.axis,c.axis-.33f,c.limb,limb(c,11.5f),limb(c,17.4f),22.1f,c.out,c.foot,8.6f,c.tall,c,radius(c,limb(c,11.9f)),radius(c,limb(c,16.9f)),radius(c,limb(c,21.9f)),around(c));
        fine=fine(c);
    }
    private static float[] around(Measures c){float[] g=new float[16];for(int i=0;i<g.length;i++)g[i]=radius(c,8.6f+i);return g;}
    /** Skin goes to skin, and what lies over it keeps its distance. */
    private static float over(float r,float old,float now){return r<old?r*now/old:now+r-old;}

    private void trunk(float x,float y,float z,float[] to){
        float r=(float)Math.sqrt(x*x+z*z)+1e-5f,s=x/r,c=-z/r,a=skin(read(y,1),read(y,2),read(y,3),s,c),b=skin(read(y,4),read(y,5),read(y,6),s,c),e=r-a;
        // What hangs over the arms goes with the arms. Below the waist wide cloth keeps its width.
        float d=b-a,low=ease((y-7.5f)/3f),far=e<=0?0:e/6;d*=1-low+low/(1+far*far);
        if(e>.7f&&y<10.5f){float k=ease((e-.7f)/1.6f)*(1-ease((y-8f)/2.5f))*s*s;d+=(-(5.95f-axis)*Math.abs(s)-d)*k;}
        float q=e<0?r*b/a:r+d;to[0]=s*q;to[1]=y>-10&&y<30?read(y,0):y;to[2]=-c*q;
    }
    /** Where cloth of the trunk or the skirts lies that was here on the first figure, in x, y, z. Hands that hold it go along. */
    void cloth(float[] at){if(cut!=null)trunk(at[0],at[1],at[2],at);}
    private void arm(float x,float y,float z,int side,float[] to){
        x-=side*5.95f;float r=(float)Math.sqrt(x*x+z*z)+1e-5f,q=over(r,read(y,7),read(y,8))/r;to[0]=side*axis+x*q;to[1]=1.05f+(y-1.05f)*(y<1.05f?1:limb);to[2]=z*q;
    }
    private void leg(float x,float y,float z,float[] to){
        float r=(float)Math.sqrt(x*x+z*z)+1e-5f,q=over(r,read(y,9),read(y,10))/r;to[0]=x*q;to[1]=y>-10&&y<30?read(y,11):y;to[2]=z*q;
    }
    /** Head, hair and everything on them, a little smaller and on a longer neck. Long veils still reach the floor. */
    private void head(float x,float y,float z,float[] to){
        float k=1-ease((y-7f)/15f),f=1-(1-cut.head)*k,w=1-(1-cut.slim)*k;
        // Only the face narrows towards the chin, and what lies on it. The back of the head and the neck keep their width.
        if(cut.jaw!=1)w*=1-(1-cut.jaw)*ease((y+4.4f)/4f)*(1-ease((y-.3f)/2.5f))*ease((1.2f-z)/3.2f);
        to[0]=x*f*w;to[2]=z*f;to[1]=y-((1-cut.head)*y+cut.neck)*k+cut.head*(cut.longer-1)*Math.min(y,0);
    }
    private void map(int slot,float x,float y,float z,float[] to){
        switch(slot){case 0,1,6,7,19->head(x,y,z,to);case 3->arm(x,y,z,1,to);case 4->arm(x,y,z,-1,to);case 12->leg(x,y,z,to);case 16,17,18,20->{to[0]=x;to[1]=y;to[2]=z;}default->trunk(x,y,z,to);}
    }
    private float[] mapped(float[] v,int slot){
        float[] r=v.clone(),p=new float[3],q=new float[3],w=new float[3];final float e=.03f;
        for(int j=0;j<v.length;j+=8){
            float x=v[j]*16,y=v[j+1]*16,z=v[j+2]*16,nx=v[j+5],ny=v[j+6],nz=v[j+7];map(slot,x,y,z,p);r[j]=p[0]/16;r[j+1]=p[1]/16;r[j+2]=p[2]/16;
            // Two short steps along the cloth tell where it faces afterwards.
            boolean flat=Math.abs(ny)<.8f;float ax=flat?-nz:0,ay=flat?0:nz,az=flat?nx:-ny,l=(float)Math.sqrt(ax*ax+ay*ay+az*az);if(l<1e-4f)continue;l=e/l;ax*=l;ay*=l;az*=l;
            float bx=ny*az-nz*ay,by=nz*ax-nx*az,bz=nx*ay-ny*ax;map(slot,x+ax,y+ay,z+az,q);map(slot,x+bx,y+by,z+bz,w);
            for(int k=0;k<3;k++){q[k]-=p[k];w[k]-=p[k];}
            float cx=q[1]*w[2]-q[2]*w[1],cy=q[2]*w[0]-q[0]*w[2],cz=q[0]*w[1]-q[1]*w[0];l=(float)Math.sqrt(cx*cx+cy*cy+cz*cz);if(l<1e-9f)continue;
            r[j+5]=cx/l;r[j+6]=cy/l;r[j+7]=cz/l;
        }
        return r;
    }
    /** Meshes that several looks share are shared here as well. */
    private final Map<Mesh,SoftReference<Mesh>> known=Collections.synchronizedMap(new WeakHashMap<>());
    private Mesh mapped(Mesh m,int slot){
        var r=known.get(m);Mesh n=r==null?null:r.get();if(n!=null)return n;
        n=m.shaped(mapped(m.v,slot));if(m.hold!=null)n.hold=mapped(m.hold,slot);known.put(m,new SoftReference<>(n));return n;
    }
    /** The finished clothes on this figure. Before the camera an arm stays as it was made. */
    List<Part> wear(List<Part> list){
        if(cut==null)return list;
        var out=new ArrayList<Part>(list.size());
        for(Part p:list){
            Part q=new Part(p,mapped(p.mesh,p.slot),p.cloth,true);if(p.shut!=null)q.shut=mapped(p.shut,p.slot);if(p.slot==3||p.slot==4)q.near=p.near!=null?p.near:p.mesh;out.add(q);
        }
        return out;
    }
}

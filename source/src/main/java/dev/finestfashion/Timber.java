package dev.finestfashion;

import java.util.*;
import dev.finestfashion.FinestFashion.Mesh;
import dev.finestfashion.Wardrobe.Part;
import static java.lang.Math.*;

/**
 * The wooden artist's figure: turned limbs with rounded ends, ball joints and an empty face. All of it is shaped here, in model pixels.
 * It uses the slots of a living figure, so every pose and every garment fits it.
 */
final class Timber {
    private Timber(){}
    static final Atelier.Sheet WOOD=Atelier.sheet("armor/wood.png","lllomlllllllllll".replace('o','l'));
    /** Places on the picture. */
    static final int LIMB=0,JOINT=1,END=2,STAND=3,BRASS=4,TRUNK=5;
    private static final float[] RIGID={1,.3f,.32f,0,0};

    /** Collects rings of points. */
    private static final class Block {
        float[] v=new float[8*2048];int[] q=new int[4*2048];int n,m;
        int point(float x,float y,float z,float nx,float ny,float nz,float u,float w){
            if(n*8+8>v.length)v=Arrays.copyOf(v,v.length*2);int i=n*8;float l=1/(float)max(1e-6,sqrt(nx*nx+ny*ny+nz*nz));
            v[i]=x/16;v[i+1]=y/16;v[i+2]=z/16;v[i+3]=u;v[i+4]=w;v[i+5]=nx*l;v[i+6]=ny*l;v[i+7]=nz*l;return n++;
        }
        void quad(int a,int b,int c,int d){
            if(m+4>q.length)q=Arrays.copyOf(q,q.length*2);
            // The front of every quad looks the way its normals do. Shader packs depend on it.
            float x=v[c*8]-v[a*8],y=v[c*8+1]-v[a*8+1],z=v[c*8+2]-v[a*8+2],i=v[d*8]-v[b*8],j=v[d*8+1]-v[b*8+1],k=v[d*8+2]-v[b*8+2],s=0;
            float gx=y*k-z*j,gy=z*i-x*k,gz=x*j-y*i;for(int o:new int[]{a,b,c,d})s+=gx*v[o*8+5]+gy*v[o*8+6]+gz*v[o*8+7];
            if(s<0){int t=b;b=d;d=t;}q[m++]=a;q[m++]=b;q[m++]=c;q[m++]=d;
        }
        Mesh mesh(int slot){return Mesh.made(Arrays.copyOf(v,n*8),Arrays.copyOf(q,m),slot);}
        /** x, z of a ring point for an angle, on a circle that is squarer the higher p is. */
        private static float power(double c,double p){return (float)(signum(c)*pow(abs(c),2/p));}
        /** Turned or carved shape along y. Each ring: y, half width, half depth, middle in z, squareness. */
        void turned(float cx,int sides,int tile,float[]... rings){
            float y0=rings[0][0],y1=rings[rings.length-1][0],wide=0;for(float[] r:rings)wide=max(wide,max(r[1],r[2]));wide=max(2.2f,wide);
            int first=n;
            for(int i=0;i<rings.length;i++){
                float[] r=rings[i],a=rings[max(0,i-1)],b=rings[min(rings.length-1,i+1)];float dy=b[0]-a[0]+1e-4f,sx=(b[1]-a[1])/dy,sz=(b[2]-a[2])/dy;
                for(int k=0;k<sides;k++){
                    double t=2*PI*k/sides,c=cos(t),s=sin(t);float p=s>0&&r.length>5?r[5]:r[4],x=power(c,p)*r[1],z=power(s,p)*r[2];
                    // Normal of the curve, tilted by how fast the shape grows.
                    float nx=(float)(signum(c)*pow(abs(c),2-2/p))/max(.05f,r[1]),nz=(float)(signum(s)*pow(abs(s),2-2/p))/max(.05f,r[2]),l=(float)max(1e-6,sqrt(nx*nx+nz*nz));nx/=l;nz/=l;
                    float ny=-(sx*abs(nx)+sz*abs(nz));if(i==0&&r[1]<.06f){nx=nz=0;ny=-1;}if(i==rings.length-1&&r[1]<.06f){nx=nz=0;ny=1;}
                    float g=.5f+.47f*max(-1,min(1,(x+.6f*z)/(1.62f*wide))),h=.03f+.94f*(r[0]-y0)/max(.01f,y1-y0);
                    point(cx+x,r[0],z+r[3],nx,ny,nz,(tile%4+g)/4,(tile/4+h)/4);
                }
            }
            for(int i=0;i+1<rings.length;i++)for(int k=0;k<sides;k++){int a=first+i*sides+k,b=first+i*sides+(k+1)%sides;quad(a,b,b+sides,a+sides);}
        }
        void ball(float cx,float cy,float cz,float r,float tall,int tile){
            int n=9;float[][] rings=new float[n][];for(int i=0;i<n;i++){double t=PI*i/(n-1);float w=(float)max(.02,sin(t)*r);rings[i]=new float[]{cy-(float)cos(t)*tall,w,w,cz,2};}
            turned(cx,16,tile,rings);
        }
        /** A small brass pin through a joint, seen on both sides. */
        void pin(float cx,float cy,float cz,float r,float half){
            for(int s=-1;s<=1;s+=2){int first=n;float[][] p={{half-.10f,1},{half+.05f,1},{half+.13f,.72f},{half+.16f,.02f}};
                for(int i=0;i<p.length;i++)for(int k=0;k<10;k++){double t=2*PI*k/10;float e=i<2?0:i==2?.8f:1;point(cx+s*p[i][0],cy+r*p[i][1]*(float)cos(t),cz+r*p[i][1]*(float)sin(t),s*e,(1-e)*(float)cos(t),(1-e)*(float)sin(t),(BRASS%4+.5f+.4f*p[i][1]*(float)sin(t))/4,(BRASS/4+.5f+.4f*p[i][1]*(float)cos(t))/4);}
                for(int i=0;i+1<p.length;i++)for(int k=0;k<10;k++){int a=first+i*10+k,b=first+i*10+(k+1)%10;quad(a,b,b+10,a+10);}}
        }
    }
    /** A limb between two joints: slim ends, a little fuller above the middle. */
    private static float[][] limb(float y0,float y1,float a,float b,float swell){
        float[][] r=new float[13][];
        for(int i=0;i<13;i++){float t=i/12f,w=a+(b-a)*t+swell*(float)sin(PI*pow(t,.8)),e=min(1,min(t,1-t)*7.5f);w*=.05f+.95f*(float)sqrt(max(0,1-(1-e)*(1-e)));r[i]=new float[]{y0+(y1-y0)*(.5f-.5f*(float)cos(PI*t)*.55f-.225f*(1-2*t)),w,w*.96f,0,2.1f};}
        return r;
    }

    private static Mesh head,skull,trunk,left,right,leg,stand;private static final Mesh[] elbows=new Mesh[2],wrists=new Mesh[2];
    /** Under hair and hats: as broad in front as the faces they were made for, round behind where the hair lies close. Bare: the plain egg of an artist's figure. */
    static synchronized Mesh head(boolean egg){
        Mesh m=egg?skull:head;if(m!=null)return m;Block b=new Block();int n=23;float[][] r=new float[n][];
        for(int i=0;i<n;i++){
            double t=PI*i/(n-1);float y=(float)(-signum(cos(t))*pow(abs(cos(t)),egg?.86:.62)),w=(float)max(.004,pow(sin(t),egg?.72:.50)),chin=max(0,y)*max(0,y);
            r[i]=egg?new float[]{-4.05f+3.9f*y,3.42f*w*(1-.26f*(y+1)/2-.10f*chin),3.72f*w*(1-.20f*(y+1)/2-.08f*chin),-.22f*(y+1)/2,2.15f,2.05f}
                :new float[]{-4+3.96f*y,3.93f*w*(1-.17f*chin),3.93f*w*(1-.12f*chin),-.10f*chin,3.3f-.5f*chin,2.15f};
        }
        b.turned(0,40,LIMB,r);b.ball(0,.15f,0,1.45f,1.1f,JOINT);m=b.mesh(0);if(egg)skull=m;else head=m;return m;
    }
    private static synchronized Mesh trunk(){
        if(trunk!=null)return trunk;Block b=new Block();
        b.turned(0,32,TRUNK,new float[][]{{.35f,.02f,.02f,0,2.2f},{.38f,1.5f,.9f,0,2.3f},{.62f,2.9f,1.45f,0,2.5f},{1.15f,3.75f,1.78f,-.03f,2.7f},{2.1f,3.98f,2.0f,-.12f,2.7f},{3.4f,3.86f,2.08f,-.20f,2.6f},{4.7f,3.45f,1.92f,-.14f,2.5f},{5.7f,2.95f,1.68f,-.04f,2.4f},{6.3f,2.35f,1.38f,0,2.3f},{6.55f,1.4f,.9f,0,2.2f},{6.58f,.02f,.02f,0,2.2f}});
        b.ball(0,7.1f,0,1.75f,1.25f,JOINT);
        b.turned(0,32,TRUNK,new float[][]{{7.62f,.02f,.02f,0,2.2f},{7.65f,1.5f,.95f,0,2.2f},{7.95f,2.5f,1.5f,0,2.3f},{8.7f,3.1f,1.78f,.02f,2.4f},{9.9f,3.55f,1.98f,.05f,2.5f},{11.0f,3.62f,2.0f,.04f,2.6f},{11.8f,3.2f,1.8f,0,2.6f},{12.25f,2.2f,1.2f,0,2.4f},{12.3f,.02f,.02f,0,2.2f}});
        b.pin(0,7.1f,0,.42f,1.74f);return trunk=b.mesh(2);
    }
    /** Middle line of an arm in its slot. */
    private static final float ARM=5.95f;
    private static synchronized Mesh arm(int side){
        Mesh m=side>0?left:right;if(m!=null)return m;Block b=new Block();float x=side*ARM;
        b.ball(x-side*.92f,1.22f,0,1.40f,1.40f,JOINT);b.turned(x-side*.45f,20,LIMB,limb(1.9f,5.15f,.92f,.80f,.26f));
        b.ball(x-side*.18f,5.72f,0,.98f,.98f,JOINT);b.pin(x-side*.18f,5.72f,0,.30f,.95f);
        b.turned(x,20,LIMB,limb(6.35f,9.75f,.80f,.62f,.24f));b.ball(x,10.02f,0,.70f,.62f,JOINT);palm(b,x,side);
        m=b.mesh(side>0?3:4);if(side>0)left=m;else right=m;return m;
    }
    /** A mitten with a thumb, as simple figures have it. */
    private static void palm(Block b,float x,int side){
        b.turned(x,18,LIMB,new float[][]{{10.42f,.02f,.02f,0,2.2f},{10.45f,.42f,.40f,0,2.2f},{10.72f,.56f,.80f,-.02f,2.5f},{11.15f,.58f,1.02f,-.06f,2.7f},{11.75f,.52f,1.00f,-.12f,2.7f},{12.30f,.43f,.84f,-.20f,2.6f},{12.66f,.28f,.52f,-.26f,2.4f},{12.72f,.02f,.02f,-.28f,2.2f}});
        // The thumb lies in front, a little towards the body.
        int first=b.n,sides=10;float[][] t={{10.75f,-.62f,.05f},{10.80f,-.72f,.24f},{11.15f,-1.12f,.30f},{11.55f,-1.36f,.27f},{11.82f,-1.44f,.17f},{11.90f,-1.46f,.02f}};
        for(int i=0;i<t.length;i++)for(int k=0;k<sides;k++){double a=2*PI*k/sides;float r=t[i][2],c=(float)cos(a),s=(float)sin(a);b.point(x-side*.22f+c*r,t[i][0],t[i][1]+s*r,c,i==0?-1:i>3?.6f:0,s,(.5f+.3f*c)/4,(.1f+.15f*i)/4);}
        for(int i=0;i+1<t.length;i++)for(int k=0;k<sides;k++){int a=first+i*sides+k,c=first+i*sides+(k+1)%sides;b.quad(a,c,c+sides,a+sides);}
    }
    /** One leg round its own middle. It is drawn twice. */
    private static synchronized Mesh leg(){
        if(leg!=null)return leg;Block b=new Block();
        b.ball(0,12.6f,0,1.36f,1.1f,JOINT);b.turned(0,20,LIMB,limb(13.2f,17.15f,1.18f,.92f,.26f));b.ball(0,17.65f,0,1.02f,.95f,JOINT);b.pin(0,17.65f,0,.30f,1.0f);
        b.turned(0,20,LIMB,limb(18.15f,21.75f,.92f,.62f,.26f));b.ball(0,22.05f,0,.70f,.60f,JOINT);
        b.turned(0,20,LIMB,new float[][]{{22.25f,.02f,.02f,.1f,2.2f},{22.28f,.55f,.60f,.1f,2.2f},{22.7f,.80f,1.05f,-.15f,2.3f},{23.2f,.98f,1.70f,-.62f,2.5f},{23.7f,1.06f,2.02f,-.86f,2.7f},{23.98f,1.02f,1.98f,-.88f,2.7f},{24f,.02f,.02f,-.8f,2.4f}});
        return leg=b.mesh(12);
    }
    /** Height of the turned stand in pixels. */
    static final float RISE=2.6f;
    static synchronized Mesh stand(){
        if(stand!=null)return stand;Block b=new Block();
        b.turned(0,56,STAND,new float[][]{{24f,.02f,.02f,0,2},{24f,6.5f,6.5f,0,2},{24f,8.3f,8.3f,0,2},{24.10f,8.62f,8.62f,0,2},{24.38f,8.74f,8.74f,0,2},{24.62f,8.58f,8.58f,0,2},{24.70f,8.22f,8.22f,0,2},{24.95f,8.02f,8.02f,0,2},{25.35f,8.18f,8.18f,0,2},{25.62f,8.72f,8.72f,0,2},{25.72f,9.12f,9.12f,0,2},{26.0f,9.32f,9.32f,0,2},{26.55f,9.36f,9.36f,0,2},{26.6f,9.2f,9.2f,0,2}});
        // A brass line runs round the groove.
        b.turned(0,56,BRASS,new float[][]{{24.88f,8.02f,8.02f,0,2},{24.94f,8.20f,8.20f,0,2},{25.06f,8.24f,8.24f,0,2},{25.18f,8.20f,8.20f,0,2},{25.24f,8.04f,8.04f,0,2}});
        return stand=b.mesh(2);
    }
    /** The stand never moves, so it goes straight into the buffer. */
    static void pedestal(com.mojang.blaze3d.vertex.PoseStack.Pose at,net.minecraft.client.renderer.MultiBufferSource buffers,int light){
        boolean woven=Weave.ready();if(Loom.filtered())Weave.hang(WOOD);
        var out=buffers.m_6299_(woven?Weave.type(WOOD,WOOD.solid):WOOD.solid);Mesh m=stand();float[] v=m.v;var p=new org.joml.Vector3f();var n=new org.joml.Vector3f();
        for(int i:m.index){int j=i*8;at.m_252922_().transformPosition(v[j],v[j+1],v[j+2],p);at.m_252943_().transform(v[j+5],v[j+6],v[j+7],n).normalize();
            out.m_5954_(p.x,p.y,p.z,1,1,1,1,v[j+3],v[j+4],woven?WOOD.cloth(v[j+3],v[j+4]):net.minecraft.client.renderer.texture.OverlayTexture.f_118083_,light,n.x,n.y,n.z);}
    }
    private static Part part(int slot,Mesh m,String name){return new Part(slot,m,0,0,false,WOOD.solid,name,RIGID);}

    /** The figure without clothes. */
    static List<Part> bare(){return List.of(part(0,head(true),"face"),part(2,trunk(),"bodice"),part(3,arm(1),"sleeves"),part(4,arm(-1),"sleeves"),part(12,leg(),"shoes"));}
    static Part face(){return part(0,head(false),"face");}
    static List<Part> body(Look l){
        var out=new ArrayList<Part>();if(l.source("bodice")==null)out.add(part(2,trunk(),"bodice"));if(l.source("sleeves")==null){out.add(part(3,arm(1),"sleeves"));out.add(part(4,arm(-1),"sleeves"));}
        if(l.source("shoes")==null)out.add(part(12,leg(),"shoes"));return out;
    }
    /** Skin becomes wood with one grain that runs along the limb. */
    static Mesh carved(Mesh m,int slot){
        Mesh r=m.retile(1);float cx=slot==3?ARM:slot==4?-ARM:0;boolean arm=slot==3||slot==4;float wide=arm?3.1f:slot==12?3:7,y0=arm?-1:slot==12?12:-1,y1=arm?13:slot==12?24:12.5f;int tile=arm||slot==12?LIMB:TRUNK;
        for(int j=0;j<r.v.length;j+=8){float x=r.v[j]*16-cx,y=r.v[j+1]*16,z=r.v[j+2]*16,g=.5f+.47f*max(-1,min(1,(x+.6f*z)/wide)),h=.03f+.94f*max(0,min(1,(y-y0)/(y1-y0)));r.v[j+3]=(tile%4+g)/4;r.v[j+4]=(tile/4+h)/4;}
        return r;
    }
    /** Ball joints where an arm or a knee is not covered. skin and cloth: how far each reaches from the middle of the arm at a height. */
    static List<Part> joints(List<Part> worn,Map<Part,Boolean> skin){
        var out=new ArrayList<Part>();
        for(int slot:new int[]{3,4,12}){
            float cx=slot==3?ARM:slot==4?-ARM:0;
            for(float at:slot==12?new float[]{17.45f}:new float[]{5.72f,10.0f}){
                float bare=0,cloth=0,sx=0,sz=0;int n=0;
                for(Part p:worn){if(p.slot!=slot)continue;boolean s=skin.getOrDefault(p,false);
                    for(int j=0;j<p.mesh.v.length;j+=8){float y=p.mesh.v[j+1]*16;if(abs(y-at)>.55f)continue;float x=p.mesh.v[j]*16-cx,z=p.mesh.v[j+2]*16;if(s){sx+=x;sz+=z;n++;}else cloth=max(cloth,(float)sqrt(x*x+z*z));}}
                if(n<6||cloth>.3f)continue;sx/=n;sz/=n;
                for(Part p:worn){if(p.slot!=slot||!skin.getOrDefault(p,false))continue;for(int j=0;j<p.mesh.v.length;j+=8){float y=p.mesh.v[j+1]*16;if(abs(y-at)>.35f)continue;float x=p.mesh.v[j]*16-cx-sx,z=p.mesh.v[j+2]*16-sz;bare=max(bare,(float)sqrt(x*x+z*z));}}
                Block b=new Block();b.ball(cx+sx,at,sz,bare*1.10f+.06f,min(1.1f,bare*.95f),JOINT);if(at!=10)b.pin(cx+sx,at,sz,.27f,bare*1.10f+.04f);out.add(part(slot,b.mesh(slot),slot==12?"shoes":"sleeves"));
            }
        }
        return out;
    }
}

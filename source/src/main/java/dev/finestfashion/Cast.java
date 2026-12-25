package dev.finestfashion;

import java.util.*;
import dev.finestfashion.FinestFashion.Mesh;

/**
 * Finds cloth along a short line. Quads lie in a grid of cells, so a question only looks at its neighbourhood.
 * Works on meshes at rest, in model pixels, on the tailor's thread.
 */
final class Cast {
    private static final float CELL=.75f;private static final int W=48,H=64,X0=18,Y0=16;
    private final int[] head=new int[W*W*H];private int[] next=new int[4096],quad=new int[4096];private int n;
    private float[] p=new float[12*1024];private int quads;private int[] seen=new int[1024];private int turn;
    Cast(){Arrays.fill(head,-1);}
    boolean empty(){return quads==0;}
    private static int cell(float a,int o,int most){return Math.max(0,Math.min(most-1,(int)((a+o)/CELL)));}
    void add(Mesh m){
        float[] v=m.v;
        for(int q=0;q<m.index.length;q+=4){
            if(quads*12+12>p.length)p=Arrays.copyOf(p,p.length*2);
            float[] lo={99,99,99},hi={-99,-99,-99};
            for(int k=0;k<4;k++){int j=m.index[q+k]*8;for(int c=0;c<3;c++){float a=v[j+c]*16;p[quads*12+k*3+c]=a;lo[c]=Math.min(lo[c],a);hi[c]=Math.max(hi[c],a);}}
            for(int y=cell(lo[1],Y0,H);y<=cell(hi[1],Y0,H);y++)for(int z=cell(lo[2],X0,W);z<=cell(hi[2],X0,W);z++)for(int x=cell(lo[0],X0,W);x<=cell(hi[0],X0,W);x++){
                if(n==next.length){next=Arrays.copyOf(next,n*2);quad=Arrays.copyOf(quad,n*2);}
                int c=(y*W+z)*W+x;next[n]=head[c];quad[n]=quads;head[c]=n++;
            }
            quads++;
        }
        if(seen.length<quads)seen=new int[Math.max(quads,seen.length*2)];
    }
    /** Distance of the first cloth from a point along a direction, looked for between two distances. MISS if there is none. */
    static final float MISS=99;
    float first(float x,float y,float z,float dx,float dy,float dz,float from,float to){
        float best=MISS;turn++;int last=-1;
        for(float s=from;;s+=CELL*.5f){
            float t=Math.min(s,to);int c=(cell(y+dy*t,Y0,H)*W+cell(z+dz*t,X0,W))*W+cell(x+dx*t,X0,W);
            if(c!=last){last=c;for(int i=head[c];i>=0;i=next[i]){int q=quad[i];if(seen[q]==turn)continue;seen[q]=turn;float d=Math.min(hit(q*12,0,3,6,x,y,z,dx,dy,dz,from,to),hit(q*12,0,6,9,x,y,z,dx,dy,dz,from,to));if(d<best)best=d;}}
            if(best<=t||s>=to)return best;
        }
    }
    private float hit(int o,int a,int b,int c,float x,float y,float z,float dx,float dy,float dz,float from,float to){
        a+=o;b+=o;c+=o;float ax=p[a],ay=p[a+1],az=p[a+2],ex=p[b]-ax,ey=p[b+1]-ay,ez=p[b+2]-az,fx=p[c]-ax,fy=p[c+1]-ay,fz=p[c+2]-az;
        float px=dy*fz-dz*fy,py=dz*fx-dx*fz,pz=dx*fy-dy*fx,det=ex*px+ey*py+ez*pz;if(Math.abs(det)<1e-9f)return MISS;det=1/det;
        float tx=x-ax,ty=y-ay,tz=z-az,u=(tx*px+ty*py+tz*pz)*det;if(u<-1e-4f||u>1.0001f)return MISS;
        float qx=ty*ez-tz*ey,qy=tz*ex-tx*ez,qz=tx*ey-ty*ex,w=(dx*qx+dy*qy+dz*qz)*det;if(w<-1e-4f||u+w>1.0001f)return MISS;
        float t=(fx*qx+fy*qy+fz*qz)*det;return t>=from&&t<=to?t:MISS;
    }
}

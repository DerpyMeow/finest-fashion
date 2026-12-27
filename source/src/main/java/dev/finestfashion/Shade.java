package dev.finestfashion;

import java.util.*;
import java.util.concurrent.*;
import dev.finestfashion.FinestFashion.Mesh;

/**
 * Soft contact shadows: under a hat, below the chin, inside folds and between flounces.
 * They are worked out for whatever is worn together, on a separate thread, once per combination.
 * No outfit file needs to know about them, so a new outfit has them from the start.
 */
final class Shade {
    /** Size of a cell of the finest grid in pixels. */
    static final float CELL=.4f;
    static final int DARKEST=112;
    private static final ExecutorService worker=Executors.newSingleThreadExecutor(r->{
        Thread t=new Thread(r,"Finest Fashion shadows");t.setDaemon(true);t.setPriority(Thread.MIN_PRIORITY);return t;});
    private static final int KEEP=24;
    private static final Map<Set<Mesh>,Future<Map<Mesh,byte[]>>> done=new LinkedHashMap<>(16,.75f,true){
        @Override protected boolean removeEldestEntry(Map.Entry<Set<Mesh>,Future<Map<Mesh,byte[]>>> e){return size()>KEEP;}
    };
    /** When the shadows of a combination were last waited for. Nobody works on those of a gown that was taken off again. */
    private static final Map<Set<Mesh>,Long> asked=new ConcurrentHashMap<>();private static final long PATIENCE=700_000_000L;
    /** Small pictures are drawn once, long before their shadows would be ready, so none are begun for them. */
    static boolean plain;
    static void clear(){synchronized(done){done.clear();}asked.clear();}
    /** One worn mesh. Side 0 is the body with head and gown, 1 and 2 are the arms. */
    record Worn(Mesh mesh,int side,boolean sheer){}

    private final Map<Mesh,Worn> now=new IdentityHashMap<>();
    private Set<Mesh> shown=Set.of();
    private Map<Mesh,byte[]> old=Map.of(),current=Map.of();
    private final Map<Mesh,byte[]> mixed=new IdentityHashMap<>();
    private Future<Map<Mesh,byte[]>> pending;
    private long since;
    private float blend=1;

    void begin(){now.clear();}
    void wear(Mesh m,int slot,boolean sheer){
        // Fan, rope and legs move too freely to share shadows with the rest.
        if(slot<0||slot==12||slot==Purse.SLOT||slot==Parasol.SLOT||slot==Wardrobe.ROPE)return;
        now.putIfAbsent(m,new Worn(m,slot==3?1:slot==4?2:0,sheer));
    }
    /** Called once the outfit is collected. Starts or picks up the shadows of this combination. */
    void finish(){
        if(plain)return;
        if(!now.keySet().equals(shown)){
            Set<Mesh> set=Collections.newSetFromMap(new IdentityHashMap<>());set.addAll(now.keySet());
            if(pending!=null)asked.remove(shown);shown=set;asked.put(set,System.nanoTime());
            List<Worn> list=List.copyOf(now.values());
            synchronized(done){pending=done.computeIfAbsent(set,s->worker.submit(()->{
                Long last=asked.remove(s);if(last==null||System.nanoTime()-last>PATIENCE){synchronized(done){done.remove(s);}return null;}return cast(list);}));}
        }else if(pending!=null&&!pending.isDone())asked.replace(shown,System.nanoTime());
        if(pending!=null&&pending.isDone()){
            try{
                var got=pending.get();if(got==null){pending=null;shown=Set.of();return;}
                old=new IdentityHashMap<>(current);if(blend<1)old.putAll(mixed);current=got;
            }catch(InterruptedException|ExecutionException e){current=Map.of();}
            pending=null;since=System.nanoTime();blend=0;mixed.clear();
        }
        if(blend<1){
            blend=Math.min(1,(System.nanoTime()-since)/3.5e8f);mixed.clear();
        }
    }
    /** Light per vertex from 0 to 255, or null while nothing is known. */
    byte[] of(Mesh m){
        byte[] to=current.get(m);
        if(blend>=1)return to;
        byte[] from=old.get(m);
        if(to==null&&from==null)return null;
        return mixed.computeIfAbsent(m,k->{
            byte[] r=new byte[m.weight.length];
            for(int i=0;i<r.length;i++){
                float a=from==null?255:from[i]&255,b=to==null?255:to[i]&255;
                r[i]=(byte)(int)(a+(b-a)*blend);
            }
            return r;
        });
    }

    // ------------------------------------------------------------------ the shadows themselves
    /** Distance along a ray in pixels and the grid level that is as coarse as the ray is wide there. */
    private static final float[] REACH={.65f,1.15f,1.9f,3f,4.6f,6.8f};
    private static final int[] LEVEL={0,0,1,1,2,2};
    private static final float[][] RAYS=rays(44);
    private static float[][] rays(int n){
        float[][] r=new float[n][];
        for(int i=0;i<n;i++){
            double y=1-(2*i+1.)/n,s=Math.sqrt(1-y*y),a=i*2.399963;
            r[i]=new float[]{(float)(s*Math.cos(a)),(float)y,(float)(s*Math.sin(a))};
        }
        return r;
    }
    private static final class Grid {
        final float x0,y0,z0;final int[][] size=new int[3][];final float[][] cells=new float[3][];
        Grid(List<Worn> list){
            float[] lo={1e9f,1e9f,1e9f},hi={-1e9f,-1e9f,-1e9f};
            for(Worn w:list)for(int j=0;j<w.mesh.v.length;j+=8)for(int k=0;k<3;k++){
                lo[k]=Math.min(lo[k],w.mesh.v[j+k]*16);hi[k]=Math.max(hi[k],w.mesh.v[j+k]*16);}
            x0=lo[0]-CELL*6;y0=lo[1]-CELL*6;z0=lo[2]-CELL*6;
            int[] s=new int[3];
            for(int k=0;k<3;k++)s[k]=((int)((hi[k]-lo[k])/CELL)+17)&~3;
            size[0]=s;cells[0]=new float[s[0]*s[1]*s[2]];
            for(Worn w:list)add(w);
            for(int l=1;l<3;l++){
                int[] a=size[l-1],b={a[0]/2,a[1]/2,a[2]/2};float[] c=cells[l-1],d=new float[b[0]*b[1]*b[2]];
                for(int z=0;z<b[2];z++)for(int y=0;y<b[1];y++)for(int x=0;x<b[0];x++){
                    int i=((2*z)*a[1]+2*y)*a[0]+2*x,j=i+a[0],k=i+a[0]*a[1],m=k+a[0];
                    d[(z*b[1]+y)*b[0]+x]=(c[i]+c[i+1]+c[j]+c[j+1]+c[k]+c[k+1]+c[m]+c[m+1])/8;
                }
                size[l]=b;cells[l]=d;
            }
        }
        private void add(Worn w){
            float[] v=w.mesh.v,c=cells[0];int[] s=size[0],q=w.mesh.index;float weight=w.sheer?.3f:1;
            for(int f=0;f<q.length;f+=4){
                int a=q[f]*8,b=q[f+1]*8,d=q[f+2]*8,e=q[f+3]*8;
                int n=1+(int)(Math.max(length(v,a,b),length(v,e,d))/(CELL*.8f)),m=1+(int)(Math.max(length(v,b,d),length(v,a,e))/(CELL*.8f));
                for(int i=0;i<n;i++)for(int k=0;k<m;k++){
                    float s0=(i+.5f)/n,t0=(k+.5f)/m,p=(1-s0)*(1-t0),r=s0*(1-t0),g=s0*t0,h=(1-s0)*t0;
                    int x=(int)((16*(v[a]*p+v[b]*r+v[d]*g+v[e]*h)-x0)/CELL),y=(int)((16*(v[a+1]*p+v[b+1]*r+v[d+1]*g+v[e+1]*h)-y0)/CELL),
                        z=(int)((16*(v[a+2]*p+v[b+2]*r+v[d+2]*g+v[e+2]*h)-z0)/CELL);
                    int o=(z*s[1]+y)*s[0]+x;if(c[o]<weight)c[o]=weight;
                }
            }
        }
        private static float length(float[] v,int a,int b){
            float x=v[a]-v[b],y=v[a+1]-v[b+1],z=v[a+2]-v[b+2];return 16*(float)Math.sqrt(x*x+y*y+z*z);}
        /** Smoothed share of filled cells around a point. */
        float at(int l,float x,float y,float z){
            float h=CELL*(1<<l);x=(x-x0)/h-.5f;y=(y-y0)/h-.5f;z=(z-z0)/h-.5f;
            int[] s=size[l];int i=(int)Math.floor(x),j=(int)Math.floor(y),k=(int)Math.floor(z);
            if(i<0||j<0||k<0||i>=s[0]-1||j>=s[1]-1||k>=s[2]-1)return 0;
            x-=i;y-=j;z-=k;float[] c=cells[l];int o=(k*s[1]+j)*s[0]+i,p=o+s[0],q=o+s[0]*s[1],r=q+s[0];
            float a=c[o]+(c[o+1]-c[o])*x,b=c[p]+(c[p+1]-c[p])*x,d=c[q]+(c[q+1]-c[q])*x,e=c[r]+(c[r+1]-c[r])*x;
            a+=(b-a)*y;d+=(e-d)*y;return a+(d-a)*z;
        }
    }
    static Map<Mesh,byte[]> cast(List<Worn> list){
        Map<Mesh,byte[]> result=new IdentityHashMap<>();
        for(int side=0;side<3;side++){
            int of=side;
            List<Worn> group=list.stream().filter(w->w.side==of).toList();
            if(group.isEmpty())continue;
            Grid g=new Grid(group);
            for(Worn w:group){
                float[] v=w.mesh.v;byte[] r=new byte[w.mesh.weight.length];
                for(int i=0,j=0;i<r.length;i++,j+=8){
                    float nx=v[j+5],ny=v[j+6],nz=v[j+7],x=v[j]*16+nx*.42f,y=v[j+1]*16+ny*.42f,z=v[j+2]*16+nz*.42f,sum=0,hit=0;
                    for(float[] d:RAYS){
                        float c=nx*d[0]+ny*d[1]+nz*d[2];
                        if(c<.12f)continue;
                        // Most light comes from above. Up is negative here.
                        c*=.75f-.35f*d[1];
                        float most=0;
                        for(int k=0;k<REACH.length;k++){
                            float t=REACH[k],full=Math.min(1,g.at(LEVEL[k],x+d[0]*t,y+d[1]*t,z+d[2]*t)*(1<<LEVEL[k])*.95f)*(1-t/9.5f);
                            if(full>most)most=full;
                        }
                        sum+=c;hit+=c*most;
                    }
                    float open=sum>0?1-hit/sum:1;
                    // An open, gently curved cloth is fully lit. Only real hollows darken.
                    open=Math.min(1,open*1.16f);
                    r[i]=(byte)(int)(DARKEST+(255-DARKEST)*Math.pow(open,1.15));
                }
                result.put(w.mesh,r);
            }
        }
        return result;
    }
}

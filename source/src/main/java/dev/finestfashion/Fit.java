package dev.finestfashion;

import java.util.*;
import dev.finestfashion.FinestFashion.*;
import dev.finestfashion.Wardrobe.Part;

/**
 * Keeps layers clear of each other. Everything is measured round the body: a direction and a height give a distance.
 * A layer is moved by a smooth field, never point by point, so locks keep their thickness and folds their shape.
 */
final class Fit {
    private Fit(){}
    /** Off only while a check compares the two drawing paths. */
    static boolean on=true;
    /** Distances round the upright axis, in model pixels. */
    static final class Field {
        final int turns,rows;final float top,step;final float[] a;
        Field(int turns,int rows,float top,float step){this.turns=turns;this.rows=rows;this.top=top;this.step=step;a=new float[turns*rows];}
        void clear(){Arrays.fill(a,0);}
        /** Column of a direction. A plain polynomial is enough to tell neighbours apart. */
        float turn(float x,float z){
            float ax=Math.abs(x),az=Math.abs(z),q=ax+az<1e-6f?0:ax>az?1-az/ax*.5f:ax/az*.5f;
            // 0 behind, 1 at the side, 2 in front.
            float t=z>=0?q:2-q;t=x>=0?t:4-t;return t*.25f*turns;
        }
        void most(float x,float y,float z,float r){
            int h=(int)((y-top)/step);if(h<0||h>=rows)return;
            int i=h*turns+(int)turn(x,z)%turns;if(a[i]<r)a[i]=r;
        }
        float at(float t,float y){
            float v=Math.max(0,Math.min(rows-1.001f,(y-top)/step-.5f));t-=.5f;if(t<0)t+=turns;
            int h=(int)v,i=(int)t%turns,j=(i+1)%turns;v-=h;t-=(int)t;h*=turns;
            float p=a[h+i]+(a[h+j]-a[h+i])*t,q=a[h+turns+i]+(a[h+turns+j]-a[h+turns+i])*t;return p+(q-p)*v;
        }
        private float[] spare;
        /** Fills small gaps between the points, so the surface is closed. */
        void grow(int rounds){
            if(spare==null)spare=new float[a.length];
            for(;rounds>0;rounds--){
                System.arraycopy(a,0,spare,0,a.length);
                for(int h=0,i=0;h<rows;h++)for(int t=0;t<turns;t++,i++){
                    float m=spare[i],l=spare[h*turns+(t+1)%turns],r=spare[h*turns+(t+turns-1)%turns],u=h>0?spare[i-turns]:0,d=h<rows-1?spare[i+turns]:0;
                    float n=Math.max(Math.max(l,r),Math.max(u,d));if(n>m)a[i]=m==0?n:Math.max(m,n-.45f);
                }
            }
        }
        /** Evens the field out without ever going below what is needed by much. */
        void soften(int rounds){
            if(spare==null)spare=new float[a.length];
            for(;rounds>0;rounds--){
                System.arraycopy(a,0,spare,0,a.length);
                for(int h=0,i=0;h<rows;h++)for(int t=0;t<turns;t++,i++){
                    float m=spare[i],l=spare[h*turns+(t+1)%turns],r=spare[h*turns+(t+turns-1)%turns],u=h>0?spare[i-turns]:m,d=h<rows-1?spare[i+turns]:m;
                    a[i]=Math.max(.86f*m,.4f*m+.15f*(l+r+u+d));
                }
            }
        }
    }

    // ------------------------------------------------------------------ hair over whatever is worn, in every pose
    /** Works on the finished points of one figure. Kept with its loom, so nothing is allocated while the game runs. */
    static final class Comb {
        final Field cloth=new Field(80,68,-1,.4f),push=new Field(80,68,-1,.4f);
        /** Between hair and cloth, in pixels. */
        static final float GAP=.55f;
        private boolean any;
        /** Measures cloth. data: six floats a point, blocks. Every third point is enough, the gaps are closed afterwards. */
        void garment(float[] d,int points){
            for(int i=0;i<points;i+=3){
                int j=i*6;float y=d[j+1]*16;
                if(y<-1||y>26)continue;
                float x=d[j]*16,z=d[j+2]*16-axis(y);cloth.most(x,y,z,(float)Math.sqrt(x*x+z*z));
            }
        }
        private final float[] mid=new float[28];
        /** The upper body leans in a run, and in a crouch the hips swing far back. The axis follows, one value for each pixel from -1 down. */
        private float axis(float y){float f=Math.max(0,Math.min(25.99f,y+1));int i=(int)f;f-=i;return mid[i]*(1-f)+mid[i+1]*f;}
        void begin(float lean,float tilt){cloth.clear();push.clear();any=false;reach=9;for(int i=0;i<28;i++){float y=i-1;mid[i]=(y>=12?0:-lean*(12-y)/12)-(y<Gait.HIP?(Gait.HIP-y)*tilt:0);}}
        /** How deep a point may lie inside and still belong to the hair behind. */
        private float reach;
        void crouch(){Arrays.fill(mid,99);reach=14;}
        /** In a crouch the front of the clothes tells where the body is. */
        void front(float[] d,int points){for(int j=0;j<points*6;j+=6){float x=d[j]*16;if(x>1.8f||x<-1.8f)continue;int i=Math.round(d[j+1]*16+1);if(i<0||i>27)continue;float z=d[j+2]*16;for(int k=Math.max(0,i-1);k<Math.min(28,i+2);k++)if(z<mid[k])mid[k]=z;}}
        void found(){
            float last=0;for(int i=0;i<28;i++){if(mid[i]<90)last=mid[i]+4.5f;mid[i]=last;}
            for(int n=0;n<2;n++){float before=mid[0];for(int i=1;i<27;i++){float now=mid[i];mid[i]=(before+2*now+mid[i+1])/4;before=now;}}
        }
        void ready(){cloth.grow(2);cloth.soften(1);}
        /** The hair is measured first, then moved as a whole. */
        void measure(float[] d,int points){
            for(int i=0,j=0;i<points;i++,j+=6){
                float y=d[j+1]*16;if(y<.6f||y>25.8f)continue;
                float x=d[j]*16,z=d[j+2]*16-axis(y),r=(float)Math.sqrt(x*x+z*z),t=push.turn(x,z),need=cloth.at(t,y);
                // Points far inside the body are roots or the far side of a lock that lies in front.
                if(need<=0||r>=need+GAP||r<need-(z>-1?reach:5.5f))continue;
                float k=need+GAP-r;push.most(x,y,z,k*ease((y-.6f)/2.6f));any=true;
            }
        }
        void settle(){if(any){push.grow(1);push.soften(3);}}
        void again(){push.clear();any=false;}
        void move(float[] d,int points){
            if(!any)return;
            for(int i=0,j=0;i<points;i++,j+=6){
                float y=d[j+1]*16;if(y<.2f||y>26.4f)continue;
                float x=d[j]*16,z=d[j+2]*16-axis(y),k=push.at(push.turn(x,z),y);
                if(k<=.001f)continue;
                float r=(float)Math.sqrt(x*x+z*z);if(r<.05f)continue;
                k/=r*16;d[j]+=x*k;d[j+2]+=z*k;
            }
        }
    }
    static float ease(float a){a=Math.max(0,Math.min(1,a));return a*a*(3-2*a);}

    // ------------------------------------------------------------------ layers of different outfits
    /** From the body outwards. Pieces of one outfit already fit each other. */
    private static final List<List<String>> LAYERS=List.of(List.of("bodice","collar"),List.of("waist"),List.of("ornament","necklace"),
        List.of("underskirt"),List.of("skirt"),List.of("overskirt"),List.of("drapery"),List.of("flourish"),List.of("bow"),List.of("stole"),List.of("ribbons"));
    private static boolean round(Part p){return p.slot==2||p.slot==5||p.slot==8||p.slot==9;}
    private static void trace(Field f,Mesh m){
        float[] v=m.v;
        for(int q=0;q<m.index.length;q+=4){
            // Corners and middles, so large quads leave no holes.
            float x=0,y=0,z=0;
            for(int k=0;k<4;k++){int j=m.index[q+k]*8;float a=v[j]*16,b=v[j+1]*16,c=v[j+2]*16;f.most(a,b,c,(float)Math.sqrt(a*a+c*c));x+=a/4;y+=b/4;z+=c/4;}
            f.most(x,y,z,(float)Math.sqrt(x*x+z*z));
        }
    }
    static List<Part> adapt(Look l,List<Part> list,Map<Part,String> origin){
        var all=new HashSet<String>();
        for(Part p:list)if(round(p))all.add(origin.get(p));
        var out=new ArrayList<>(list);
        if(all.size()>1){
            tuck(out,origin,list);
            var below=new ArrayList<Part>();
            for(var layer:LAYERS){
                var mine=new ArrayList<Integer>();
                for(int i=0;i<out.size();i++)if(round(out.get(i))&&layer.contains(out.get(i).component))mine.add(i);
                if(mine.isEmpty())continue;
                var own=new HashSet<String>();for(int i:mine)own.add(from(out.get(i),origin,list));
                var foreign=below.stream().filter(p->!own.contains(from(p,origin,list))).toList();
                if(!foreign.isEmpty()){
                    Field under=new Field(120,110,-3,.3f),inner=new Field(120,110,-3,.3f),push=new Field(120,110,-3,.3f);
                    for(Part p:foreign)trace(under,p.mesh);
                    under.grow(2);under.soften(1);
                    // The inside of this layer, as the smallest distance.
                    Arrays.fill(inner.a,-99);
                    for(int i:mine){Mesh m=out.get(i).mesh;for(int j=0;j<m.v.length;j+=8){float x=m.v[j]*16,y=m.v[j+1]*16,z=m.v[j+2]*16;inner.most(x,y,z,-(float)Math.sqrt(x*x+z*z));}}
                    for(int i=0;i<push.a.length;i++)if(inner.a[i]>-99&&under.a[i]>0)push.a[i]=Math.max(0,Math.min(5,under.a[i]+.22f+inner.a[i]));
                    push.grow(2);push.soften(5);
                    for(int i:mine){Part p=out.get(i);Part q=new Part(p,pushed(p.mesh,push),p.cloth,true);q.component=p.component;moved.put(q,origin.containsKey(p)?origin.get(p):moved.get(p));out.set(i,q);}
                }
                for(int i:mine)below.add(out.get(i));
            }
        }
        hat(l,out,origin);
        moved.clear();
        return out;
    }
    /** The tails of a bodice go under a skirt of another outfit. */
    private static void tuck(List<Part> out,Map<Part,String> origin,List<Part> list){
        Field skirt=null;String of=null;
        for(Part p:out)if(p.component.equals("skirt")&&round(p)){if(skirt==null)skirt=new Field(120,110,-3,.3f);trace(skirt,p.mesh);of=origin.get(p);}
        if(skirt==null)return;
        skirt.grow(1);
        for(int i=0;i<out.size();i++){
            Part p=out.get(i);if(p.slot!=2||!List.of("bodice","waist","ornament").contains(p.component)||of.equals(origin.get(p)))continue;
            Mesh r=p.mesh.retile(1);boolean any=false;
            for(int j=0;j<r.v.length;j+=8){
                float x=r.v[j]*16,y=r.v[j+1]*16,z=r.v[j+2]*16;if(y<10.3f)continue;
                float d=(float)Math.sqrt(x*x+z*z),most=skirt.at(skirt.turn(x,z),y)-1.1f;if(most<=0||d<=most)continue;
                float k=1-(1-most/d)*ease((y-10.3f)/.9f);r.v[j]*=k;r.v[j+2]*=k;any=true;
            }
            if(any){Part q=new Part(p,r,p.cloth,true);moved.put(q,origin.get(p));out.set(i,q);}
        }
    }
    private static final Map<Part,String> moved=new IdentityHashMap<>();
    private static String from(Part p,Map<Part,String> origin,List<Part> list){String s=origin.get(p);return s!=null?s:moved.get(p);}
    private static Mesh pushed(Mesh m,Field push){
        Mesh r=m.retile(1);
        for(int j=0;j<r.v.length;j+=8){
            float x=r.v[j]*16,y=r.v[j+1]*16,z=r.v[j+2]*16,d=(float)Math.sqrt(x*x+z*z);if(d<.05f)continue;
            float k=push.at(push.turn(x,z),y)/d/16;r.v[j]+=x*k;r.v[j+2]+=z*k;
        }
        return r;
    }
    /** A hat made for one hairstyle sits as high on another as that hair is full. */
    private static void hat(Look l,List<Part> list,Map<Part,String> origin){
        String hat=l.source("headwear"),hair=l.source("hair");
        if(hat==null||hair==null)return;
        var hats=list.stream().filter(p->p.component.equals("headwear")).toList();
        if(hats.isEmpty()||hat.equals(hair)&&Composer.style(l)==1)return;
        // Only what rests on top of the head. Combs and clips at the back keep their place.
        float low=99;for(Part p:hats)for(int j=1;j<p.mesh.v.length;j+=8)low=Math.min(low,p.mesh.v[j]*16);
        if(low>-9.2f)return;
        float a=crown(Composer.hair(hat,1,true,false,0),hats),b=crown(list.stream().filter(p->p.component.equals("hair")).toList(),hats);
        float lift=Math.max(-1.1f,Math.min(1.4f,b-a));
        if(Math.abs(lift)<.06f)return;
        for(int i=0;i<list.size();i++){
            Part p=list.get(i);if(!p.component.equals("headwear")||p.slot!=1)continue;
            Mesh m=p.mesh.retile(1);for(int j=1;j<m.v.length;j+=8)m.v[j]-=lift/16;
            Part q=new Part(p,m,p.cloth,true);list.set(i,q);
        }
    }
    /** How high hair stands under a hat, in pixels above the scalp line. */
    private static float crown(List<Part> hair,List<Part> hats){
        float[] top=new float[81];Arrays.fill(top,-99);
        for(Part p:hair)if(p.slot==1)for(int j=0;j<p.mesh.v.length;j+=8){
            int x=(int)(p.mesh.v[j]*16+4.5f),z=(int)(p.mesh.v[j+2]*16+4.5f);
            if(x>=1&&x<8&&z>=1&&z<8)top[z*9+x]=Math.max(top[z*9+x],-p.mesh.v[j+1]*16);}
        float s=0;int n=0;for(float t:top)if(t>4){s+=t;n++;}
        return n==0?8:s/n;
    }
}

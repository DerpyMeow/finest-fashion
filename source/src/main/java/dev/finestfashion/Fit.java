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
            float ax=Math.abs(x),az=Math.abs(z),q=Math.min(ax,az)/Math.max(1e-6f,Math.max(ax,az))*.5f;if(ax>az)q=1-q;
            // 0 behind, 1 at the side, 2 in front.
            float t=z>=0?q:2-q;t=x>=0?t:4-t;return t*.25f*turns;
        }
        void most(float x,float y,float z,float r){
            int h=(int)((y-top)/step);if(h<0||h>=rows)return;
            int t=(int)turn(x,z);if(t>=turns)t-=turns;int i=h*turns+t;if(a[i]<r)a[i]=r;
        }
        float at(float t,float y){
            float v=Math.max(0,Math.min(rows-1.001f,(y-top)/step-.5f));t-=.5f;if(t<0)t+=turns;
            int h=(int)v,i=(int)t;if(i>=turns)i-=turns;int j=i+1;if(j>=turns)j=0;v-=h;t-=(int)t;h*=turns;
            float p=a[h+i]+(a[h+j]-a[h+i])*t,q=a[h+turns+i]+(a[h+turns+j]-a[h+turns+i])*t;return p+(q-p)*v;
        }
        void join(Field f){float[] b=f.a;for(int i=0;i<a.length;i++)a[i]=Math.max(a[i],b[i]);}
        /** The highest value near each height, for points that need no closer look. */
        private float[] peak;
        boolean peaks(){
            if(peak==null)peak=new float[rows];float all=0;
            for(int h=0;h<rows;h++){float m=0;for(int i=h*turns,e=i+turns;i<e;i++)m=Math.max(m,a[i]);peak[h]=m;all=Math.max(all,m);}
            for(int h=0;h<rows-1;h++)peak[h]=Math.max(peak[h],peak[h+1]);return all>0;
        }
        float peak(float y){return peak[(int)Math.max(0,Math.min(rows-1.001f,(y-top)/step-.5f))];}
        private float[] spare;
        /** Fills small gaps between the points, so the surface is closed. */
        void grow(int rounds){
            if(spare==null)spare=new float[a.length];
            for(;rounds>0;rounds--){
                System.arraycopy(a,0,spare,0,a.length);
                for(int h=0;h<rows;h++){
                    int o=h*turns,up=h>0?turns:0,down=h<rows-1?turns:0;
                    // Without branches, because which neighbour is higher cannot be guessed. No value is below zero.
                    for(int t=0;t<turns;t++){
                        int i=o+t;float m=spare[i],l=spare[t+1<turns?i+1:o],r=spare[t>0?i-1:o+turns-1];
                        a[i]=Math.max(m,Math.max(Math.max(l,r),Math.max(spare[i-up],spare[i+down]))-(m==0?0:.45f));
                    }
                }
            }
        }
        /** Lets every value run out upwards and downwards, by so much for each row, and a little to both sides. */
        void fall(float up,float down){
            grow(2);
            for(int h=1;h<rows;h++)run(h,-turns,down);
            for(int h=rows-2;h>=0;h--)run(h,turns,up);
        }
        private void run(int h,int from,float less){for(int i=h*turns,e=i+turns;i<e;i++)a[i]=Math.max(a[i],a[i+from]-less);}
        /** Lays a smooth sheet over the field. It rests on every peak and spans what lies between. */
        void cover(int rounds){
            float[] need=a.clone();
            for(;rounds>0;rounds--){
                float[] s=a.clone();
                for(int h=0;h<rows;h++){int o=h*turns,up=h>0?turns:0,down=h<rows-1?turns:0;
                    for(int t=0;t<turns;t++){int i=o+t;a[i]=Math.max(need[i],.3f*s[i]+.175f*(s[t+1<turns?i+1:o]+s[t>0?i-1:o+turns-1]+s[i-up]+s[i+down]));}}
            }
        }
        /** Evens the field out without ever going below what is needed by much. */
        void soften(int rounds){
            if(spare==null)spare=new float[a.length];
            for(;rounds>0;rounds--){System.arraycopy(a,0,spare,0,a.length);for(int h=0;h<rows;h++)even(h);}
        }
        private void even(int h){
            int o=h*turns,up=h>0?turns:0,down=h<rows-1?turns:0;
            for(int t=0;t<turns;t++){
                int i=o+t;float m=spare[i],l=spare[t+1<turns?i+1:o],r=spare[t>0?i-1:o+turns-1];
                a[i]=Math.max(.86f*m,.4f*m+.15f*(l+r+spare[i-up]+spare[i+down]));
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
        private void garment(Field cloth,float[] d,int from,int points){
            for(int i=from;i<points;i+=3){
                int j=i*6;float y=d[j+1]*16;
                if(y<-1||y>26)continue;
                float x=d[j]*16,z=d[j+2]*16-axis(y);cloth.most(x,y,z,(float)Math.sqrt(x*x+z*z));
            }
        }
        private final float[] mid=new float[28];
        /** The upper body leans in a run, and in a crouch the hips swing far back. The axis follows, one value for each pixel from -1 down. */
        private float axis(float y){float f=Math.max(0,Math.min(25.99f,y+1));int i=(int)f;f-=i;return mid[i]*(1-f)+mid[i+1]*f;}
        void begin(float lean,float tilt){cloth.clear();push.clear();any=false;reach=11f;front=5.5f;for(int i=0;i<28;i++){float y=i-1;mid[i]=(y>=12?0:-lean*(12-y)/12)-(y<Gait.HIP?(Gait.HIP-y)*tilt:0);}}
        /** How deep a point may lie inside and still belong to the hair behind. */
        private float reach,front;
        /** On higher hips a seated gown stands higher against the hair. Then hair that starts deep inside still comes out, and what lies too deep is let go little by little. */
        void seated(float up){if(up>0){reach+=1.7f*up;front+=1.7f*up;}}
        void crouch(){Arrays.fill(mid,99);reach=14;}
        /** In a crouch the front of the clothes tells where the body is. */
        void front(float[] d,int points){for(int j=0;j<points*6;j+=6){float x=d[j]*16;if(x>1.8f||x<-1.8f)continue;int i=Math.round(d[j+1]*16+1);if(i<0||i>27)continue;float z=d[j+2]*16;for(int k=Math.max(0,i-1);k<Math.min(28,i+2);k++)if(z<mid[k])mid[k]=z;}}
        void found(){
            float last=0;for(int i=0;i<28;i++){if(mid[i]<90)last=mid[i]+4.5f;mid[i]=last;}
            for(int n=0;n<2;n++){float before=mid[0];for(int i=1;i<27;i++){float now=mid[i];mid[i]=(before+2*now+mid[i+1])/4;before=now;}}
        }
        void ready(){cloth.grow(2);cloth.soften(1);}
        /** The hair is measured first, then moved as a whole. */
        private boolean measure(Field push,float[] d,int from,int points){
            boolean any=false;
            for(int i=from,j=from*6;i<points;i++,j+=6){
                float y=d[j+1]*16;if(y<.6f||y>25.8f)continue;
                float x=d[j]*16,z=d[j+2]*16-axis(y),r=(float)Math.sqrt(x*x+z*z),t=push.turn(x,z),need=cloth.at(t,y);
                if(rest>0&&z>-1){need*=1-rest*ease((y-7.5f)/2);}
                // Points far inside the body are roots or the far side of a lock that lies in front. They are let go little by little, or a lock would jump when an arm lifts the cape above it.
                if(need<=0||r>=need+GAP||r<need-(z>-1?reach:front))continue;
                float k=need+GAP-r;k*=Math.min(1,(r-need+(z>-1?reach:front))/(front>5.5f?2.5f:z>-1?2.5f:1.5f));push.most(x,y,z,k*ease((y-.6f)/2.6f));any=true;
            }
            return any;
        }
        // ---- the same work, shared by the helpers of this frame. The highest value counts, so the order does not matter.
        /** Points in one portion, a multiple of three so that every third point stays the same one. */
        private static final int PORTION=3072;
        private static final class Lane {final Field field=new Field(80,68,-1,.4f);boolean used,any;}
        private final Lane[] lanes=new Lane[Hands.COUNT+1];
        private final List<float[]> cloths=new ArrayList<>(),hairs=new ArrayList<>();private final List<int[]> clothSpans=new ArrayList<>(),hairSpans=new ArrayList<>();
        void add(boolean hair,float[] d,int points){for(int i=0;i<points;i+=PORTION){(hair?hairs:cloths).add(d);(hair?hairSpans:clothSpans).add(new int[]{i,Math.min(points,i+PORTION)});}}
        void finish(){cloths.clear();hairs.clear();clothSpans.clear();hairSpans.clear();}
        private interface Job {void run(Lane l,float[] d,int from,int to);}
        private void share(List<float[]> data,List<int[]> spans,Field into,Job job){
            var next=new java.util.concurrent.atomic.AtomicInteger();var tasks=new ArrayList<Runnable>(lanes.length);
            for(int n=0;n<Math.min(lanes.length,data.size());n++){
                if(lanes[n]==null)lanes[n]=new Lane();Lane l=lanes[n];l.used=l.any=false;
                tasks.add(()->{for(int i;(i=next.getAndIncrement())<data.size();){if(!l.used){l.used=true;if(into!=null)l.field.clear();}int[] s=spans.get(i);job.run(l,data.get(i),s[0],s[1]);}});
            }
            Hands.all(tasks);
            if(into!=null)for(int n=0;n<tasks.size();n++)if(lanes[n].used){into.join(lanes[n].field);any|=lanes[n].any;}
        }
        void garments(){share(cloths,clothSpans,cloth,(l,d,from,to)->garment(l.field,d,from,to));}
        void measure(){share(hairs,hairSpans,push,(l,d,from,to)->l.any|=measure(l.field,d,from,to));}
        void move(){if(any)share(hairs,hairSpans,null,(l,d,from,to)->move(d,from,to));}
        void settle(){if(any){push.grow(1);push.soften(3);}}
        void again(){push.clear();any=false;}
        // ---- hair behind her in a side saddle: it falls down her back, bends on the skirt and lies there
        /** How far she sits so, from 0 to 1. */
        float rest;
        private static final int WIDE=44;private static final float CELL=.75f,BARE=11.2f;
        private float[] top,spare;
        /** The upper side of the skirts behind her, seen from above. */
        void bed(List<float[]> skirts,List<Integer> points){
            if(top==null){top=new float[WIDE*WIDE];spare=new float[WIDE*WIDE];}
            Arrays.fill(top,99);
            for(int k=0;k<skirts.size();k++){float[] d=skirts.get(k);for(int j=0,n=points.get(k)*6;j<n;j+=6){
                float y=d[j+1]*16;if(y<7.5f||y>24)continue;
                int a=Math.round(d[j]*16/CELL+WIDE/2f),b=Math.round((d[j+2]*16+6)/CELL);if(a<0||b<0||a>=WIDE||b>=WIDE)continue;
                if(y<top[b*WIDE+a])top[b*WIDE+a]=y;}}
            // Neighbours close the gaps between the points of the cloth, then the folds are evened out.
            for(int turn=0;turn<5;turn++){
                for(int b=0;b<WIDE;b++)for(int a=0;a<WIDE;a++){
                    float m=top[b*WIDE+a],s=0,w=0;
                    for(int v=Math.max(0,b-1);v<Math.min(WIDE,b+2);v++)for(int u=Math.max(0,a-1);u<Math.min(WIDE,a+2);u++){float q=top[v*WIDE+u];if(turn<2){if(q<90&&(m>90||turn==0))m=Math.min(m,q);}else{s+=q>90?BARE:q;w++;}}
                    spare[b*WIDE+a]=turn<2?m:s/w;}
                float[] t=top;top=spare;spare=t;
            }
        }
        private float bed(float x,float z){
            float u=Math.max(0,Math.min(WIDE-1.01f,x/CELL+WIDE/2f)),v=Math.max(0,Math.min(WIDE-1.01f,(z+6)/CELL));int a=(int)u,b=(int)v;u-=a;v-=b;int i=b*WIDE+a;
            return (top[i]*(1-u)+top[i+1]*u)*(1-v)+(top[i+WIDE]*(1-u)+top[i+WIDE+1]*u)*v;
        }
        /** What would hang below the cloth goes on over it, a little gathered. Locks that lay further out come to lie on top. */
        void lay(float[] d,int points){
            for(int j=0;j<points*6;j+=6){
                float y=d[j+1]*16,z=d[j+2]*16;if(y<6.5f||z<-1)continue;
                float x=d[j]*16,over=y-bed(x,z)+GAP+1.6f;if(over<=0)continue;
                float side=rest*ease((z+1)/2.5f),more=(over<3.2f?over*over/6.4f:over-1.6f)*side,far=.62f*more,on=ease(more/1.6f);
                float nx=x*(1+.045f*far),nz=z+far,ny=y-more;ny+=(bed(nx,nz)-GAP-.25f-.30f*Math.max(0,Math.min(4,z-3.2f))-ny)*on;
                d[j]=nx/16;d[j+1]=ny/16;d[j+2]=nz/16;
                float turn=1.2f*on,c=(float)Math.cos(turn),s=(float)Math.sin(turn),a=d[j+4],b=d[j+5];d[j+4]=a*c-b*s;d[j+5]=b*c+a*s;
            }
        }
        private void move(float[] d,int from,int points){
            for(int i=from,j=from*6;i<points;i++,j+=6){
                float y=d[j+1]*16;if(y<.2f||y>26.4f)continue;
                float x=d[j]*16,z=d[j+2]*16-axis(y),k=push.at(push.turn(x,z),y);
                if(k<=.001f)continue;
                float r=(float)Math.sqrt(x*x+z*z);if(r<.05f)continue;
                k/=r*16;d[j]+=x*k;d[j+2]+=z*k;
            }
        }
        // ---- loose hair over a collar that stands behind the head
        private Field lace,over;
        /** Between the outside of the collar and the innermost hair. All the hair moves by the same amount, so its locks keep their order. */
        private static final float OVER=.80f;
        /** Where the upper body begins, and how far it leans forward for each pixel. In a crouch the collar is lower than the ground plan says. */
        private float seat,back,slope;
        void seat(float down,float back,float slope){seat=down;this.back=back;this.slope=slope;}
        private float neck(float y){return back+y*slope;}
        /** Hair that ends inside a standing collar is taken in where it would come through it. much: 1 while the head is upright, less when it tips back. */
        void tuck(float much,List<float[]> collar,List<Integer> rims,List<float[]> hair,List<Integer> points){
            collar(collar,rims);in.clear();
            spread(hair,points,in,(f,d,from,to)->{for(int j=from*6;j<to*6;j+=12){
                float y=d[j+1]*16-seat;if(y<-7||y>1.6f)continue;float x=d[j]*16,z=d[j+2]*16-neck(y),r=x*x+z*z,near=Math.max(3,13.4f-inner.peak(y));if(r<near*near)continue;
                float c=inner.at(inner.turn(x,z),y);if(c<=5)continue;float k=(float)Math.sqrt(r)-(14-c-.60f);if(k>0&&k<5)f.most(x,y,z,k);}});
            if(!in.peaks())return;
            in.fall(.22f,.3f);in.soften(3);in.peaks();
            spread(hair,points,null,(f,d,from,to)->{for(int j=from*6;j<to*6;j+=6){
                float y=d[j+1]*16-seat;if(y<-7||y>1.6f||in.peak(y)<=.01f)continue;float x=d[j]*16,z=d[j+2]*16-neck(y),t=in.turn(x,z),k=in.at(t,y);if(k<=.01f)continue;float r=(float)Math.sqrt(x*x+z*z);if(r<3)continue;
                // Not into the head, unless the collar itself is closer than that. The locks beneath give way less, so their order stays.
                float skull=y<.4f?Math.min(5.5f,4.45f*r/Math.max(Math.abs(x),Math.abs(d[j+2]*16))):3,c=inner.at(t,y);if(c>5)skull=Math.min(skull,14-c-.75f);
                k=Math.min(k,Math.max(0,r-Math.max(3,skull))*.9f)*much;k/=r*16;d[j]-=x*k;d[j+2]-=z*k;}});
        }
        /** Inside and outside of the collar. They are measured again only when it moved against the body by more than a twentieth of a pixel. */
        private void collar(List<float[]> collar,List<Integer> rims){
            if(inner==null){inner=new Field(80,52,-7.2f,.4f);in=new Field(80,52,-7.2f,.4f);lace=new Field(80,52,-7.2f,.4f);over=new Field(80,52,-7.2f,.4f);}
            boolean same=true;int k=0;
            for(int n=0;n<collar.size();n++){float[] d=collar.get(n);for(int j=0;j<rims.get(n)*6;j+=1530,k+=3){
                if(k+3>was.length)was=Arrays.copyOf(was,k+48);
                float y=d[j+1]*16-seat,x=d[j]*16,z=d[j+2]*16-neck(y);
                if(!(Math.abs(was[k]-x)<.05f&&Math.abs(was[k+1]-y)<.05f&&Math.abs(was[k+2]-z)<.05f))same=false;
                keep(k,x,y,z);}}
            if(same&&k==samples)return;
            samples=k;System.arraycopy(fresh,0,was,0,k);inner.clear();lace.clear();
            spread(collar,rims,inner,(f,d,from,to)->{for(int j=from*6;j<to*6;j+=6){float y=d[j+1]*16-seat;if(y>1.2f)continue;float x=d[j]*16,z=d[j+2]*16-neck(y);f.most(x,y,z,Math.max(0,14-(float)Math.sqrt(x*x+z*z)));}});
            spread(collar,rims,lace,(f,d,from,to)->{for(int j=from*6;j<to*6;j+=6){float y=d[j+1]*16-seat,x=d[j]*16,z=d[j+2]*16-neck(y);if(y<9)f.most(x,y,z,(float)Math.sqrt(x*x+z*z));}});
            inner.grow(1);lace.grow(1);inner.peaks();lace.peaks();
        }
        private float[] was=new float[96],fresh=new float[96];private int samples;
        private void keep(int k,float x,float y,float z){if(k+3>fresh.length)fresh=Arrays.copyOf(fresh,k+48);fresh[k]=x;fresh[k+1]=y;fresh[k+2]=z;}
        private interface Span {void run(Field f,float[] d,int from,int to);}
        /** Not shared by the helpers: the work is short, and one that is held up by something else on the computer would hold up the frame.
         *  In small portions, because Java compiles what is called often. One long loop ran uncompiled for the first fifteen frames in such a collar, 45 ms each. */
        private static void spread(List<float[]> data,List<Integer> sizes,Field into,Span job){for(int n=0;n<data.size();n++){float[] d=data.get(n);for(int i=0,e=sizes.get(n);i<e;i+=SMALL)job.run(into,d,i,Math.min(e,i+SMALL));}}
        private static final int SMALL=48;
        private Field inner,in;
        /**
         * Hair that reaches below the seam cannot fall through a standing collar. It rises a little above the rim, is laid over it and falls outside of it,
         * nearer to the back again the further down it gets. Hair that ends inside the collar stays there.
         */
        void drape(List<float[]> collar,List<Integer> rims,List<float[]> hair,List<Integer> points){
            collar(collar,rims);over.clear();
            spread(hair,points,over,(f,d,from,to)->{for(int j=from*6;j<to*6;j+=6){
                float y=d[j+1]*16-seat;if(y<-7||y>13||lace.peak(y)<=2)continue;float x=d[j]*16,z=d[j+2]*16-neck(y),need=lace.at(lace.turn(x,z),y);if(need<=2)continue;
                float r=(float)Math.sqrt(x*x+z*z);if(r<need-5.5f||r>=need+OVER)continue;f.most(x,y,z,need+OVER-r);
            }});
            over.fall(.38f,.13f);over.soften(6);over.peaks();
            spread(hair,points,null,(f,d,from,to)->{for(int j=from*6;j<to*6;j+=6){
                float y=d[j+1]*16-seat;if(y<-7||y>13||over.peak(y)<=.01f)continue;float x=d[j]*16,z=d[j+2]*16-neck(y),t=over.turn(x,z),k=over.at(t,y);if(k<=.01f)continue;
                float r=(float)Math.sqrt(x*x+z*z);if(r<.6f)continue;k*=k/(k+.5f);k/=r*16;d[j]+=x*k;d[j+2]+=z*k;
            }});
        }
    }
    static float ease(float a){a=Math.max(0,Math.min(1,a));return a*a*(3-2*a);}

    // ------------------------------------------------------------------ layers of different outfits
    /** From the body outwards. Pieces of one outfit already fit each other. */
    private static final List<List<String>> LAYERS=List.of(List.of("bodice","collar"),List.of("waist"),List.of("ornament","necklace"),List.of("jacket"),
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
    /** Between layers at rest. Folds swing a little differently, so they need some air. A veil needs more, for the least contact stands out as a patch. */
    private static final float ROOM=.35f,VEIL=.45f;
    /** Between its corners a face runs straight and lies deeper than they do. */
    private static void within(Field f,Mesh m){
        float[] v=m.v;
        for(int q=0;q<m.index.length;q+=4){
            float x=0,y=0,z=0;for(int k=0;k<4;k++){int j=m.index[q+k]*8;x+=v[j]*4;y+=v[j+1]*4;z+=v[j+2]*4;}
            f.most(x,y,z,-(float)Math.sqrt(x*x+z*z));
        }
    }
    static List<Part> adapt(Look l,List<Part> list,Map<Part,String> origin){
        var all=new HashSet<String>();
        for(Part p:list)if(round(p))all.add(origin.get(p));
        var out=new ArrayList<>(list);
        if(all.size()>1||l.measured){
            if(all.size()>1)hung(out,origin);
            tuck(out,origin,list);
            var below=new ArrayList<Part>();
            // How far each outfit was let out so far. What lies on a piece that moves goes with it, or its own drapes and bows would sink into it.
            var carried=new HashMap<String,Field>();
            for(var layer:LAYERS){
                var mine=new ArrayList<Integer>();
                for(int i=0;i<out.size();i++)if(round(out.get(i))&&layer.contains(out.get(i).component)&&!locked(l,out.get(i)))mine.add(i);
                if(mine.isEmpty())continue;
                var own=new HashSet<String>();for(int i:mine)own.add(from(out.get(i),origin,list));
                var foreign=below.stream().filter(p->!own.contains(from(p,origin,list))).toList();
                if(!foreign.isEmpty()){
                    Field under=new Field(120,110,-3,.3f),inner=new Field(120,110,-3,.3f),push=new Field(120,110,-3,.3f);
                    for(Part p:foreign)trace(under,p.mesh);
                    under.grow(2);
                    // The inside of this layer, as the smallest distance.
                    Arrays.fill(inner.a,-99);
                    boolean sheer=false;for(int i:mine){Mesh m=out.get(i).mesh;sheer|=out.get(i).alpha;for(int j=0;j<m.v.length;j+=8){float x=m.v[j]*16,y=m.v[j+1]*16,z=m.v[j+2]*16;inner.most(x,y,z,-(float)Math.sqrt(x*x+z*z));}within(inner,m);}
                    for(int i=0;i<push.a.length;i++)if(inner.a[i]>-99&&under.a[i]>0)push.a[i]=Math.max(0,Math.min(12,under.a[i]+(sheer?VEIL:ROOM)+inner.a[i]));
                    // Near the floor a train runs away from the body, and distances from it say nothing. There the measure from above its bend goes on.
                    // A hem that merely flares a little more than the one over it is no train. It came through in jags.
                    int bend=(int)((21.6f+3)/.3f)*120;for(int i=bend+120;i<push.a.length;i++){float b=push.a[bend+i%120],d=push.a[i]-b;push.a[i]=b+(d>0?d*(1-ease((d-3)/3)):0);}
                    push.grow(2);push.cover(9);
                    var mixed=new HashMap<String,Field>();
                    for(String o:own){Field f=push,c=carried.get(o);if(c!=null){f=new Field(120,110,-3,.3f);f.join(push);f.join(c);}mixed.put(o,f);}
                    carried.putAll(mixed);
                    for(int i:mine){Part p=out.get(i);Part q=new Part(p,pushed(p.mesh,mixed.get(from(p,origin,list)),layer.contains("jacket"),p.alpha,p.component.equals("necklace")),p.cloth,true);q.component=p.component;moved.put(q,origin.containsKey(p)?origin.get(p):moved.get(p));out.set(i,q);}
                }
                for(Part p:out)if(round(p)&&layer.contains(p.component))below.add(p);
            }
        }
        cover(out,origin,list);for(int side=3;side<5;side++)sleeve(out,origin,list,side,side==3?5.95f:-5.95f);
        level(l,out,origin,list);
        hat(l,out,origin);
        if(l.measured)measure(l,out);else if(!Objects.equals(l.source("headwear"),l.source("hair")))settle(l,out);
        if(!l.measured)jewels(l,out);
        moved.clear();
        return out;
    }
    /**
     * How much of the upper body's lean a point of a skirt takes along. The first gowns have it a little higher up than the later ones.
     * Alone that is their own, but between two of them the layers crossed over the knees in a crouch. In a mixture all have one measure.
     */
    private static void hung(List<Part> out,Map<Part,String> origin){
        for(int i=0;i<out.size();i++){
            Part p=out.get(i);if(p.slot!=5&&p.slot!=8||p.flex==0)continue;
            Mesh m=p.mesh;float[] w=new float[m.weight.length];float most=0;
            for(int k=0;k<w.length;k++){w[k]=ease((m.v[k*8+1]*16-9.8f)/13.9f);most=Math.max(most,Math.abs(w[k]-m.weight[k]));}
            if(most<.004f)continue;
            Part q=new Part(p,m.hung(w),p.cloth,true);q.component=p.component;origin.put(q,origin.get(p));out.set(i,q);
        }
    }
    /** A train cut for high heels would lie in the ground on a wide gown. There it is taken up along its whole length, as a tailor would. */
    private static void level(Look l,List<Part> list,Map<Part,String> origin,List<Part> old){
        String skirt=l.source("skirt");if(skirt!=null&&Couturier.COLUMNS.contains(skirt))return;
        for(int i=0;i<list.size();i++){
            Part p=list.get(i);if(p.slot!=5&&p.slot!=8)continue;String s=from(p,origin,old);if(s==null||!Couturier.COLUMNS.contains(s))continue;
            Mesh r=p.mesh.retile(1);float up=Couturier.HEELS.getOrDefault(s,0f)/16;
            for(int j=1;j<r.v.length;j+=8)r.v[j]-=up*ease((r.v[j]*16-10.4f)/13.2f);
            replace(list,i,r);
        }
    }
    static boolean locked(Look l,Part p){var c=l.piece(p.component);return c!=null&&c.locked;}
    /** What lies over what on each part of the body, in the thorough fit. */
    private static final List<List<String>> TRUNK=List.of(List.of("body"),List.of("bodice"),List.of("collar","waist"),List.of("necklace","ornament"),List.of("jacket")),
        ARM=List.of(List.of("body"),List.of("gloves"),List.of("sleeves"),List.of("jacket"),List.of("ribbons","handpiece"));
    /**
     * Measure to Fit. Each layer is compared with everything below it, point by point. Where it would be pierced it is let out, where it floats
     * it is taken in, both only there and with soft edges. The same look always gives the same result and no source is touched.
     */
    private static void measure(Look l,List<Part> list){
        layers(l,list,TRUNK,0,p->p.slot==2,.9f);
        for(int s=3;s<=4;s++){int slot=s;layers(l,list,ARM,s==3?5.95f:-5.95f,p->p.slot==slot,.35f);}
        settle(l,list);
        jewels(l,list);
    }
    private static void layers(Look l,List<Part> list,List<List<String>> order,float cx,java.util.function.Predicate<Part> here,float slack){
        Field under=new Field(120,150,-2,.12f);boolean any=false;
        for(var layer:order){
            var mine=new ArrayList<Integer>();for(int i=0;i<list.size();i++)if(here.test(list.get(i))&&layer.contains(list.get(i).component))mine.add(i);
            if(mine.isEmpty())continue;
            var free=mine.stream().filter(i->!locked(l,list.get(i))&&list.get(i).mesh.hold==null).toList();
            if(any&&!free.isEmpty()&&!layer.contains("body")){
                Field inner=new Field(120,150,-2,.12f),push=new Field(120,150,-2,.12f);Arrays.fill(inner.a,-99);
                for(int i:free){float[] v=list.get(i).mesh.v;for(int j=0;j<v.length;j+=8){float x=v[j]*16-cx,y=v[j+1]*16,z=v[j+2]*16;inner.most(x,y,z,-(float)Math.sqrt(x*x+z*z));}}
                // Only small pieces are taken in. The shape of a gown is its own.
                boolean small=!layer.contains("bodice")&&!layer.contains("sleeves")&&!layer.contains("jacket");
                for(int i=0;i<push.a.length;i++)if(inner.a[i]>-99&&under.a[i]>0){float d=under.a[i]+.09f+inner.a[i];push.a[i]=Math.max(0,Math.min(1.6f,d));}
                float gap=small?gap(inner,under):0;
                push.grow(1);push.soften(3);
                for(int i:free){Part p=list.get(i);Mesh r=p.mesh.retile(1);float[] v=r.v;
                    for(int j=0;j<v.length;j+=8){float x=v[j]*16-cx,y=v[j+1]*16,z=v[j+2]*16,d=(float)Math.sqrt(x*x+z*z);if(d<.05f)continue;float s=push.at(push.turn(x,z),y)*(small?1:flat(y,cx==0?.8f:1.1f));if(p.component.equals("necklace"))s=worn(s,y);float k=(s-Math.max(0,gap-slack))/d/16;v[j]+=x*k;v[j+2]+=z*k;}
                    replace(list,i,r);}
            }
            for(int i:mine)if(!list.get(i).alpha)trace(under,list.get(i).mesh,cx);
            under.grow(1);any=true;
        }
    }
    /** How far a layer stands off everywhere. */
    private static float gap(Field inner,Field under){float least=99;for(int i=0;i<inner.a.length;i++)if(inner.a[i]>-99&&under.a[i]>0)least=Math.min(least,-inner.a[i]-under.a[i]);return least>90?0:Math.max(0,least);}
    private static void trace(Field f,Mesh m,float cx){
        float[] v=m.v;for(int q=0;q<m.index.length;q+=4){float x=0,y=0,z=0;for(int k=0;k<4;k++){int j=m.index[q+k]*8;float a=v[j]*16-cx,b=v[j+1]*16,c=v[j+2]*16;f.most(a,b,c,(float)Math.sqrt(a*a+c*c));x+=a/4;y+=b/4;z+=c/4;}f.most(x,y,z,(float)Math.sqrt(x*x+z*z));}
    }
    private static void replace(List<Part> list,int i,Mesh r){Part p=list.get(i),q=new Part(p,r,p.cloth,true);q.component=p.component;moved.put(q,moved.get(p));list.set(i,q);}
    /** Hair that would come through a hat lies flat under it. */
    private static void settle(Look l,List<Part> list){
        Cast hat=new Cast();for(Part p:list)if(p.slot==1&&p.component.equals("headwear")&&!p.alpha)hat.add(p.mesh);
        if(hat.empty())return;
        // A deep crown has a wall nearly all round. Pins, combs and flat hats have none, there only the thorough fit touches the hair.
        int wall=0;for(int k=0;k<8;k++){double a=k*Math.PI/4;if(hat.first(0,-8.6f,.3f,(float)Math.sin(a),0,(float)Math.cos(a),2.5f,8.5f)!=Cast.MISS)wall++;}
        if(wall<5&&!l.measured)return;
        // Under a closed crown a whole bun lies down. A wreath or a tiara is open above, there it stands through the middle.
        int roof=0;for(int k=0;k<5;k++)if(hat.first(k==1?-1.6f:k==2?1.6f:0,-8.2f,k==3?-1.6f:k==4?1.6f:0,0,-1,0,0,9f)!=Cast.MISS)roof++;
        float reach=wall>=5&&roof>=4?5.5f:1.7f;
        for(int i=0;i<list.size();i++){Part p=list.get(i);if(!hair(l,p)||p.slot!=1&&wall<5)continue;
            Mesh r=null;float[] v=p.mesh.v;
            for(int j=0;j<v.length;j+=8){
                float x=v[j]*16,y=v[j+1]*16,z=v[j+2]*16;if(y>-6.5f)continue;
                float down=hat.first(x,y,z,0,1,0,0,reach);if(down==Cast.MISS)continue;
                // Under the lowest shell of the hat, not between its two sides.
                float more=hat.first(x,y+down+.05f,z,0,1,0,0,.7f);if(more!=Cast.MISS)down+=more+.05f;
                if(r==null)r=p.mesh.retile(1);r.v[j+1]+=Math.min(reach+.2f,down+.12f)/16;
            }
            if(r!=null)replace(list,i,r);}
        if(wall>4)under(l,list,hat);
    }
    private static boolean hair(Look l,Part p){return p.component.equals("hair")&&(p.slot==1||p.slot==6||p.slot==7)&&!locked(l,p);}
    /** Hair under a deep crown is pressed together between the head and the wall, in its order, and comes out from under the rim. */
    private static void under(Look l,List<Part> list,Cast hat){
        final float ROOM=1.3f,MOST=3.6f;final int ROWS=54;
        Field wall=new Field(72,ROWS,-14,.35f),push=new Field(72,ROWS,-14,.35f);
        for(int t=0;t<72;t++){
            // The same directions as in Field.turn: 0 behind, a quarter for each side of the square.
            float q=(t+.5f)/18;int s=(int)q;q-=s;float c=Math.min(1,2*q),d=Math.min(1,2-2*q),x=s==0?c:s==1?d:s==2?-c:-d,z=s==0?d:s==1?-c:s==2?-d:c,far=(float)Math.sqrt(x*x+z*z);
            x/=far;z/=far;float last=0;
            for(int h=0;h<ROWS;h++){
                float in=hat.first(0,-14+(h+.5f)*.35f,.3f,x,0,z,2.2f,8.8f);
                // Below the rim the last width counts on, the push runs out there.
                if(in!=Cast.MISS)last=in;wall.a[h*72+t]=last;
            }
        }
        // A sloping brim changes its distance quickly. The closest of the neighbours counts.
        float[] near=wall.a.clone();for(int h=1;h<ROWS-1;h++)for(int t=0;t<72;t++)for(int b=-1;b<2;b++)for(int c=-1;c<2;c++){float w=near[(h+b)*72+(t+c+72)%72];if(w>0&&w<wall.a[h*72+t])wall.a[h*72+t]=w;}
        for(Part p:list){if(!hair(l,p))continue;float[] v=p.mesh.v;
            for(int j=0;j<v.length;j+=8){float x=v[j]*16,y=v[j+1]*16,z=v[j+2]*16-.3f;if(y>-1.5f||y<-14)continue;
                float t=push.turn(x,z),w=wall.at(t,y);if(w<2.2f)continue;float r=(float)Math.sqrt(x*x+z*z),out=r+.30f-w;
                if(out<=0||out>MOST||hat.first(0,y,.3f,x/r,0,z/r,2.2f,r+.1f)==Cast.MISS)continue;push.most(x,y,z,out);}}
        push.grow(3);push.soften(1);
        for(int h=1;h<ROWS;h++)for(int t=0;t<72;t++)push.a[h*72+t]=Math.max(push.a[h*72+t],push.a[h*72+t-72]*.88f-.02f);
        for(int i=0;i<list.size();i++){Part p=list.get(i);if(!hair(l,p))continue;Mesh m=null;float[] v=p.mesh.v;
            for(int j=0;j<v.length;j+=8){float x=v[j]*16,y=v[j+1]*16,z=v[j+2]*16-.3f;if(y>=4.5f)continue;
                float t=push.turn(x,z),k=push.at(t,y);if(k<.02f)continue;
                float r=(float)Math.sqrt(x*x+z*z),from=wall.at(t,y)-ROOM;if(r<=from)continue;
                float to=from+(r-from)*ROOM/(ROOM+k)-(r-from)/(ROOM+k)*.1f;
                // Never into the face or the ears. Behind them the hat itself lies close round the corners of the head.
                float skin=y>.4f?0:ease((1.6f-z)/2)*4.25f*r/Math.max(Math.abs(x),Math.abs(z+.3f));to=Math.max(to,Math.min(r,skin+.25f*Math.max(0,r-skin)*Math.min(1,k)));if(m==null)m=p.mesh.retile(1);m.v[j]=x*to/r/16;m.v[j+2]=(z*to/r+.3f)/16;}
            if(m!=null)replace(list,i,m);}
    }
    /** Earrings hang from the ear, outside of hair that covers it. */
    private static void jewels(Look l,List<Part> list){
        Cast hair=new Cast();for(Part p:list)if((p.slot==1||p.slot==6)&&p.component.equals("hair")&&!p.alpha)hair.add(p.mesh);
        if(hair.empty())return;
        for(int i=0;i<list.size();i++){Part p=list.get(i);if(p.slot!=1||!p.component.equals("earrings")||locked(l,p))continue;
            float[] out=new float[2];float[] v=p.mesh.v;
            for(int j=0;j<v.length;j+=8){int s=v[j]>0?1:0;float d=hair.first(v[j]*16,v[j+1]*16,v[j+2]*16,s*2-1,0,0,0,.8f);if(d!=Cast.MISS)out[s]=Math.max(out[s],d+.1f);}
            if(out[0]==0&&out[1]==0)continue;
            Mesh r=p.mesh.retile(1);for(int j=0;j<v.length;j+=8)r.v[j]+=v[j]>0?out[1]/16:-out[0]/16;replace(list,i,r);}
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
    /** Long gloves, with whatever is sewn to them at the shoulder, go into the sleeve of a jacket. */
    private static void sleeve(List<Part> out,Map<Part,String> origin,List<Part> list,int slot,float cx){
        Field side=null;String of=null;
        for(Part p:out)if(p.slot==slot&&p.component.equals("jacket")&&!p.alpha){if(side==null){side=new Field(120,110,-3,.3f);of=from(p,origin,list);}trace(side,p.mesh,cx);}
        if(side==null)return;side.grow(1);
        for(int i=0;i<out.size();i++){
            Part p=out.get(i);if(p.slot!=slot||!p.component.equals("gloves")&&!p.component.equals("ribbons")||of.equals(from(p,origin,list)))continue;
            Mesh r=p.mesh.retile(1);if(p.mesh.hold!=null)r.hold=p.mesh.hold.clone();boolean any=false;
            for(int j=0;j<r.v.length;j+=8){
                float x=r.v[j]*16-cx,y=r.v[j+1]*16,z=r.v[j+2]*16,d=(float)Math.sqrt(x*x+z*z);if(y>9||d<.05f)continue;
                float in=side.at(side.turn(x,z),Math.max(y,1.6f)),most=in-.2f;if(in<.8f||d<=most)continue;
                float k=(1-most/d)*(1-ease((y-6.5f)/2f))/16;r.v[j]-=x*k;r.v[j+2]-=z*k;if(r.hold!=null){r.hold[j]-=x*k;r.hold[j+2]-=z*k;}any=true;
            }
            if(any){Part q=new Part(p,r,p.cloth,true);q.component=p.component;moved.put(q,from(p,origin,list));out.set(i,q);}
        }
    }
    /** Shoulders, straps and drapes of another bodice lie under a jacket and not on it. Where the jacket is open nothing changes. */
    private static void cover(List<Part> out,Map<Part,String> origin,List<Part> list){
        final int n=96;final float cell=.15f;Field side=null;float[] top=null;String of=null;
        for(Part p:out)if(p.slot==2&&p.component.equals("jacket")&&!p.alpha){
            if(side==null){side=new Field(120,110,-3,.3f);top=new float[n*n];Arrays.fill(top,99);of=from(p,origin,list);}
            trace(side,p.mesh);float[] v=p.mesh.v;
            for(int q=0;q<p.mesh.index.length;q+=4)for(int a=0;a<5;a++)for(int b=0;b<5;b++){
                float x=0,y=0,z=0;for(int k=0;k<4;k++){int j=p.mesh.index[q+k]*8;float w=(k==0||k==3?1-a/4f:a/4f)*(k<2?1-b/4f:b/4f);x+=v[j]*16*w;y+=v[j+1]*16*w;z+=v[j+2]*16*w;}
                int i=(int)(x/cell+n/2f),h=(int)(z/cell+n/2f);if(y<3.4f&&i>=0&&h>=0&&i<n&&h<n)top[h*n+i]=Math.min(top[h*n+i],y);}
        }
        if(side==null)return;side.grow(1);
        for(int i=0;i<out.size();i++){
            Part p=out.get(i);if(p.slot!=2||!List.of("bodice","ornament","collar","flourish","bow").contains(p.component)||of.equals(from(p,origin,list)))continue;
            Mesh r=p.mesh.retile(1);boolean any=false;
            for(int j=0;j<r.v.length;j+=8){
                float x=r.v[j]*16,y=r.v[j+1]*16,z=r.v[j+2]*16,d=(float)Math.sqrt(x*x+z*z);if(y>9||d<(p.component.equals("collar")?3.3f:2.3f))continue;
                // First from the side: nothing stands out further than the jacket does.
                int t=(int)side.turn(x,z)%120,h=(int)((Math.max(y,1.3f)+3)/.3f);float a=side.a[h*120+t],b=side.a[h*120+(t+1)%120],c=side.a[h*120+(t+119)%120];
                if(a>2&&b>2&&c>2){float most=Math.min(a,Math.min(b,c))-.42f;if(d>most){float k=1-(1-most/d)*(1-ease((y-7.5f)/1.5f));x*=k;z*=k;any=true;}}
                // Then from above.
                int e=(int)(x/cell+n/2f),g=(int)(z/cell+n/2f);if(y<3.4f&&e>0&&g>0&&e<n-1&&g<n-1){float low=-99;for(int m=-1;m<2;m++)for(int o=-1;o<2;o++){float q=top[(g+m)*n+e+o];if(q<90)low=Math.max(low,q);}
                    if(low>-90&&y<low+.24f){y=low+.24f;any=true;}}
                r.v[j]=x/16;r.v[j+1]=y/16;r.v[j+2]=z/16;
            }
            if(any){Part q=new Part(p,r,p.cloth,true);q.component=p.component;moved.put(q,from(p,origin,list));out.set(i,q);}
        }
    }
    private static final Map<Part,String> moved=new IdentityHashMap<>();
    private static String from(Part p,Map<Part,String> origin,List<Part> list){String s=origin.get(p);return s!=null?s:moved.get(p);}
    /** The top of a shoulder lies flat. There a distance from the axis says nothing, and cloth that followed it would tear into teeth. */
    private static float flat(float y,float from){return ease((y-from)/1.7f);}
    /**
     * What goes round the neck stays at the neck. A wide collar or the shoulder of a bodice stands far out at the sides, and let out as far a chain
     * floated round her like a hoop. There it goes under the cloth instead. Below, on the chest, it lies on top.
     */
    private static float worn(float s,float y){float a=flat(y,.8f);return s*(a+(1-a)*(1-ease((s-.7f)/.8f)));}
    private static Mesh pushed(Mesh m,Field push,boolean shoulders,boolean sheer,boolean neck){
        Mesh r=m.retile(1);var lining=m.lining();
        for(int j=0;j<r.v.length;j+=8){
            float x=r.v[j]*16,y=r.v[j+1]*16,z=r.v[j+2]*16,d=(float)Math.sqrt(x*x+z*z);if(d<.05f)continue;
            // The lining has wider meshes. Where both are let out it stays a little further in, so it never comes through its own cloth. Through sheer cloth everybody sees it, there it stays with it, or it would sink into the skirt below.
            float s=push.at(push.turn(x,z),y);if(!sheer&&lining.get(j/8))s-=.26f*Math.min(1,s*2);if(shoulders)s*=flat(y,.8f);if(neck)s=worn(s,y);
            float k=s/d/16;r.v[j]+=x*k;r.v[j+2]+=z*k;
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
        // A hat that is an asset by itself brings no hair of its own. It was made on the middle height of all of them. The court headdress of 2.4 keeps its seat.
        float a=Catalog.single(hat)&&!hat.equals("a2_1_22")?CROWN:crown(Composer.hair(hat,1,true,false,0),hats),b=crown(list.stream().filter(p->p.component.equals("hair")).toList(),hats);
        // A hat sinks a little into ordinary hair. On a tower of hair, higher than 2.45, it goes all the way up, but ribbons stay tied below the chin.
        float d=b-a,lift=Math.max(-1.1f,Math.min(1.4f,d)),more=Math.max(0,Math.min(5.5f,Math.min(d,1.4f+(d-2.45f)*2.05f))-lift);
        if(Math.abs(lift)<.06f)return;
        for(int i=0;i<list.size();i++){
            Part p=list.get(i);if(!p.component.equals("headwear")||p.slot!=1)continue;
            Mesh m=p.mesh.retile(1);for(int j=1;j<m.v.length;j+=8)m.v[j]-=(lift+(more==0?0:more*Math.max(0,Math.min(1,(-1-m.v[j]*16)/5))))/16;
            Part q=new Part(p,m,p.cloth,true);list.set(i,q);
        }
    }
    private static final float CROWN=9.4f;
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

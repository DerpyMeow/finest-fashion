package dev.finestfashion;

import java.lang.reflect.*;
import java.nio.ByteBuffer;
import java.util.*;
import com.mojang.blaze3d.vertex.*;
import net.minecraft.client.renderer.*;
import org.joml.Vector3f;
import org.lwjgl.system.MemoryUtil;
import dev.finestfashion.FinestFashion.Mesh;

/**
 * Collects a finished outfit in the space of its wearer, then draws it as often as needed.
 * A shader pack asks for the same frame again for its shadows. Only the last, cheap step is repeated.
 */
final class Loom implements MultiBufferSource {
    /** Everything drawn from one deformed mesh, or a run of single vertices. */
    static final class Bolt {
        RenderType type;Mesh mesh;Atelier.Sheet sheet;
        /** Six floats per mesh vertex, or fourteen per single vertex. */
        float[] data=new float[0];/** Points of a piece that is bent before it is posed. */float[] bowed=new float[0];
        int count,light,slot;float offset;
        // Scratch space of the drawing step: position and normal, packed normals and colors.
        float[] at=new float[0];int[] normal=new int[0],tint=new int[0];
    }
    /** Fixed facts about a mesh and its texture. */
    static final class Cut {
        final long[] uv;final int[] cloth;final long[] middle;
        /** The mesh with an evenly lit face. */
        final float[] v;
        /** The lowest point, in pixels. */
        final float low;
        Cut(Mesh m,Atelier.Sheet sheet){
            int n=m.weight.length,q=m.index.length/4;float[] v=m.v,lit=v;
            float down=-99;for(int j=1;j<v.length;j+=8)down=Math.max(down,v[j]*16);low=down;
            uv=new long[n];cloth=new int[n];middle=new long[q];
            for(int i=0,j=0;i<n;i++,j+=8){
                uv[i]=pair(v[j+3],v[j+4]);
                cloth[i]=sheet==null?0:sheet.cloth(v[j+3],v[j+4]);
                if(cloth[i]!=Atelier.FACE)continue;
                // The front of a face is only calmed, so a chin is no grey wedge and the cheeks still turn away from the light.
                if(lit==v)lit=v.clone();
                float k=Math.max(0,Math.min(1,(-v[j+7]-.05f)/.55f));k=k*k*(3-2*k)*.55f;
                float x=v[j+5]*(1-k),y=v[j+6]*(1-k)-.35f*k,z=v[j+7]*(1-k)-.94f*k,l=1/(float)Math.sqrt(x*x+y*y+z*z+1e-9f);
                lit[j+5]=x*l;lit[j+6]=y*l;lit[j+7]=z*l;
            }
            this.v=lit;
            for(int k=0;k<q;k++){
                int a=m.index[4*k]*8,b=m.index[4*k+1]*8,c=m.index[4*k+2]*8,d=m.index[4*k+3]*8;
                middle[k]=pair((v[a+3]+v[b+3]+v[c+3]+v[d+3])/4,(v[a+4]+v[b+4]+v[c+4]+v[d+4])/4);
            }
        }
    }
    /** Prepares a mesh for its first picture. Any thread may do it, the result is always the same. */
    static void prepare(Mesh m,Atelier.Sheet sheet){if(m!=null&&m.cut==null)m.cut=new Cut(m,sheet);}
    static long pair(float a,float b){return Float.floatToRawIntBits(a)&0xffffffffL|(long)Float.floatToRawIntBits(b)<<32;}

    /** Stands in for the vertex buffer of one render type while the outfit is being posed. */
    final class Strand implements VertexConsumer {
        final RenderType type;
        Strand(RenderType type){this.type=type;}
        void slot(int s){slot=s;}
        void mesh(Mesh mesh,float[] posed,int light,float offset){
            System.arraycopy(posed,0,reserve(mesh,light,offset).data,0,mesh.weight.length*6);
        }
        /** A place in the drawing order whose data follows. */
        Bolt reserve(Mesh mesh,int light,float offset){
            Bolt b=take(type,mesh);
            int n=mesh.weight.length*6;
            if(b.data.length<n)b.data=new float[n];
            b.count=mesh.index.length;b.light=light;b.offset=offset;
            return b;
        }
        void later(Runnable work){jobs.add(work);}
        public void m_5954_(float x,float y,float z,float r,float g,float b,float a,float u,float v,int overlay,int light,float nx,float ny,float nz){
            Bolt t=used>0?bolts.get(used-1):null;
            if(t==null||t.mesh!=null||t.type!=type)t=take(type,null);
            int i=t.count++*14;
            if(t.data.length<i+14)t.data=Arrays.copyOf(t.data,Math.max(896,t.data.length*2));
            float[] d=t.data;
            d[i]=x;d[i+1]=y;d[i+2]=z;d[i+3]=nx;d[i+4]=ny;d[i+5]=nz;d[i+6]=r;d[i+7]=g;d[i+8]=b;d[i+9]=a;d[i+10]=u;d[i+11]=v;
            d[i+12]=Float.intBitsToFloat(overlay);d[i+13]=Float.intBitsToFloat(light);
        }
        // Outfits only ever send whole vertices.
        private VertexConsumer whole(){throw new UnsupportedOperationException();}
        public VertexConsumer m_5483_(double x,double y,double z){return whole();}
        public VertexConsumer m_6122_(int r,int g,int b,int a){return whole();}
        public VertexConsumer m_7421_(float u,float v){return whole();}
        public VertexConsumer m_7122_(int u,int v){return whole();}
        public VertexConsumer m_7120_(int u,int v){return whole();}
        public VertexConsumer m_5601_(float x,float y,float z){return whole();}
        public void m_5752_(){whole();}
        public void m_7404_(int r,int g,int b,int a){whole();}
        public void m_141991_(){whole();}
    }

    final ArrayList<Bolt> bolts=new ArrayList<>();
    int used;
    private final Map<RenderType,Strand> strands=new IdentityHashMap<>();
    /** What is shown together. The contact shadows depend on it. */
    final Shade shade=new Shade();
    /** Part of the body that the next mesh belongs to. */
    int slot;
    Object key;

    private final ArrayList<Runnable> jobs=new ArrayList<>();
    void clear(){used=0;key=null;jobs.clear();shade.begin();}
    /** Poses every panel that was put off. */
    void sew(){try{if(alone)for(var j:jobs)j.run();else Hands.all(jobs);}finally{jobs.clear();}}
    /** Works without the helpers. */
    boolean alone;
    private final Fit.Comb comb=new Fit.Comb();
    /** How much higher than on the first figure the gown lies while she sits, in pixels. */
    float raised;
    /** How far she sits in a side saddle, from 0 to 1. */
    float beside;
    /** Eases long hair off the clothes as they lie at this moment. lean: how far the shoulders are in front of the waist, in pixels. */
    void clear(float lean,float tilt,boolean crouch){
        if(!Fit.on)return;
        boolean loose=false;
        for(int i=0;i<used;i++){Bolt b=bolts.get(i);loose|=b.mesh!=null&&(b.slot==6||b.slot==7);}
        if(!loose){if(kit!=null&&kit.standing()){comb.begin(lean,tilt);drape();}return;}
        comb.begin(lean,tilt);comb.seated(raised);comb.rest=crouch?0:beside;
        if(crouch){comb.crouch();for(int i=0;i<used;i++){Bolt b=bolts.get(i);if(b.mesh!=null&&(b.slot==2||b.slot==5))comb.front(b.data,b.mesh.weight.length);}comb.found();}
        for(int i=0;i<used;i++){Bolt b=bolts.get(i);if(b.mesh!=null&&(b.slot==2||b.slot==5||b.slot==8||b.slot==9&&!(kit!=null&&kit.hangs(b.mesh))||b.slot>=13&&b.slot<=15||b.slot==11))comb.add(false,b.data,b.mesh.weight.length);else if(b.mesh!=null&&(b.slot==6||b.slot==7))comb.add(true,b.data,b.mesh.weight.length);}
        comb.garments();comb.ready();
        // Bent over, hair has a long way to go. What the first round leaves is found by the second.
        for(int round=crouch?2:1;round>0;round--){
            comb.measure();comb.settle();comb.move();comb.again();
        }
        comb.finish();
        if(kit!=null&&kit.standing())drape();
        if(comb.rest>0){
            for(int i=0;i<used;i++){Bolt b=bolts.get(i);if(b.mesh!=null&&(b.slot==5||b.slot==8||b.slot>=13&&b.slot<=15)){lengths.add(b.data);points.add(b.mesh.weight.length);}}
            if(!lengths.isEmpty()){comb.bed(lengths,points);for(int i=0;i<used;i++){Bolt b=bolts.get(i);if(b.mesh!=null&&b.slot==7)comb.lay(b.data,b.mesh.weight.length);}}
            lengths.clear();points.clear();
        }
    }
    /** What is worn. A collar that stands behind the head is known to it. */
    Wardrobe kit;
    /** How much short hair is taken in behind that collar in this pose. */
    float tuck;
    /** Origin of the upper body and its lean, in pixels of the figure. */
    float down,back,slope;
    private final ArrayList<float[]> collars=new ArrayList<>(),lengths=new ArrayList<>(),shorts=new ArrayList<>();private final ArrayList<Integer> rims=new ArrayList<>(),points=new ArrayList<>(),counts=new ArrayList<>();
    /** Loose hair that reaches below the seam of a standing collar falls outside of it, other hair stays inside. */
    private void drape(){
        comb.seat(down,back,slope);
        for(int i=0;i<used;i++){Bolt b=bolts.get(i);if(b.mesh==null)continue;
            if(b.slot==2&&kit.stands(b.mesh)){collars.add(b.data);rims.add(b.mesh.weight.length);}
            else if((b.slot==6||b.slot==7)&&b.mesh.cut.low>1.2f){lengths.add(b.data);points.add(b.mesh.weight.length);}
            else if(b.slot==6||b.slot==7||b.slot==1&&kit.hair(b.mesh)){shorts.add(b.data);counts.add(b.mesh.weight.length);}}
        if(tuck>0&&!collars.isEmpty()&&!shorts.isEmpty())comb.tuck(tuck,collars,rims,shorts,counts);
        if(!collars.isEmpty()&&!lengths.isEmpty())comb.drape(collars,rims,lengths,points);
        shorts.clear();counts.clear();
        collars.clear();rims.clear();lengths.clear();points.clear();
    }
    /** Hair makes way for the arms of a figure that holds a pose. Each arm is a chain of short round pieces. */
    void aside(){
        final int N=15;
        for(int slot=3;slot<=4;slot++){
            float[] c=new float[N*3],r=new float[N];int[] n=new int[N];
            for(int turn=0;turn<2;turn++){
                for(int i=0;i<used;i++){Bolt b=bolts.get(i);if(b.mesh==null||b.slot!=slot)continue;float[] d=b.data,v=b.mesh.v;
                    for(int k=0;k<b.mesh.weight.length;k++){int g=Math.round(v[k*8+1]*16)+1;if(g<0||g>=N)continue;float x=d[k*6],y=d[k*6+1],z=d[k*6+2];
                        if(turn==0){c[g*3]+=x;c[g*3+1]+=y;c[g*3+2]+=z;n[g]++;}else{x-=c[g*3];y-=c[g*3+1];z-=c[g*3+2];r[g]=Math.max(r[g],(float)Math.sqrt(x*x+y*y+z*z));}}}
                if(turn==0)for(int g=0;g<N;g++)if(n[g]>0){c[g*3]/=n[g];c[g*3+1]/=n[g];c[g*3+2]/=n[g];}
            }
            for(int i=0;i<used;i++){Bolt b=bolts.get(i);if(b.mesh==null||b.slot!=6&&b.slot!=7)continue;float[] d=b.data;
                for(int k=0,j=0;k<b.mesh.weight.length;k++,j+=6)for(int g=2;g<N;g++){
                    if(n[g]==0)continue;float x=d[j]-c[g*3],y=d[j+1]-c[g*3+1],z=d[j+2]-c[g*3+2],far=Math.min(r[g],4/16f)+.3f/16,l=x*x+y*y+z*z;if(l>=far*far)continue;
                    // Rather behind the arm than in front of it.
                    z+=far*.5f;l=(float)Math.sqrt(x*x+y*y+z*z)+1e-6f;z/=l;x/=l;y/=l;d[j]=c[g*3]+x*far;d[j+1]=c[g*3+1]+y*far;d[j+2]=c[g*3+2]+z*far;
                }}
        }
    }
    private Bolt take(RenderType type,Mesh mesh){
        if(used==bolts.size())bolts.add(new Bolt());
        Bolt b=bolts.get(used++);
        b.type=type;b.mesh=mesh;b.slot=slot;b.sheet=Atelier.sheets.get(type);b.count=0;b.offset=0;
        if(mesh!=null){
            if(mesh.cut==null)mesh.cut=new Cut(mesh,b.sheet);
            shade.wear(mesh,slot,b.sheet!=null&&type==b.sheet.glass);
        }
        return b;
    }
    public VertexConsumer m_6299_(RenderType type){return strands.computeIfAbsent(type,Strand::new);}

    // The matrices as plain numbers.
    private float ox,oy,oz,xx,xy,xz,yx,yy,yz,zx,zy,zz,nxx,nxy,nxz,nyx,nyy,nyz,nzx,nzy,nzz;
    private final Vector3f t=new Vector3f();
    private void read(PoseStack.Pose root){
        var m=root.m_252922_();var n=root.m_252943_();
        m.transformPosition(0,0,0,t);ox=t.x;oy=t.y;oz=t.z;
        m.transformPosition(1,0,0,t);xx=t.x-ox;xy=t.y-oy;xz=t.z-oz;
        m.transformPosition(0,1,0,t);yx=t.x-ox;yy=t.y-oy;yz=t.z-oz;
        m.transformPosition(0,0,1,t);zx=t.x-ox;zy=t.y-oy;zz=t.z-oz;
        n.transform(1,0,0,t);t.normalize();nxx=t.x;nxy=t.y;nxz=t.z;
        n.transform(0,1,0,t);t.normalize();nyx=t.x;nyy=t.y;nyz=t.z;
        n.transform(0,0,1,t);t.normalize();nzx=t.x;nzy=t.y;nzz=t.z;
    }

    /** Draws the collected outfit under a pose. Solid cloth first, one texture at a time. */
    void draw(PoseStack.Pose root,MultiBufferSource buffers){
        read(root);
        shade.finish();
        boolean woven=Weave.ready();MultiBufferSource haze=null;
        for(int pass=0;pass<2;pass++)for(int i=0;i<used;i++){
            Bolt first=bolts.get(i);
            if(glass(first)!=(pass==1)||first.count==0)continue;
            boolean seen=false;
            for(int k=0;k<i&&!seen;k++)seen=bolts.get(k).type==first.type;
            if(seen)continue;
            if(first.sheet!=null&&Buffers.usable)Weave.hang(first.sheet);
            RenderType type=woven?Weave.type(first.sheet,first.type):first.type;
            if(pass==1&&haze==null&&(haze=Haze.of(root,buffers))==null)haze=buffers;
            VertexConsumer out=(pass==1?haze:buffers).m_6299_(type);
            boolean cloth=type!=first.type;
            for(int k=i;k<used;k++){
                Bolt b=bolts.get(k);
                if(b.type==first.type&&b.count>0)row.add(b);
            }
            send(out,cloth);
            row.clear();
        }
        glint(buffers);
    }
    /** The shimmer of enchanted armor. It is drawn at exactly the depth of the armor, so it can never touch cloth. */
    private void glint(MultiBufferSource buffers){
        if(!Taste.glint)return;
        VertexConsumer out=null;
        for(int i=0;i<used;i++){
            Bolt b=bolts.get(i);if(b.mesh==null||!b.mesh.glint)continue;
            if(out==null)out=buffers.m_6299_(RenderType.m_110499_());
            float[] at=b.at,v=b.mesh.v;
            // One pattern over the whole figure. Stretched per plate it would show every seam.
            for(int k:b.mesh.index){int j=k*6,l=k*8;out.m_5483_(at[j],at[j+1],at[j+2]).m_7421_((v[l]+.7f*v[l+2])*1.1f,(v[l+1]+.3f*v[l+2])*1.1f).m_5752_();}
        }
    }
    static boolean filtered(){return Buffers.usable;}
    private static boolean glass(Bolt b){return b.sheet!=null&&b.type==b.sheet.glass;}

    private final ArrayList<Bolt> row=new ArrayList<>();
    /** All panels of one texture. */
    private void send(VertexConsumer out,boolean woven){
        boolean fits=Buffers.fits(out);
        int total=0;for(Bolt b:row)total+=b.count;
        long start=fits?Buffers.open(out,total,row.get(0).data):0;
        for(Bolt b:row){
            byte[] soft=b.mesh==null?null:shade.of(b.mesh);long p=start;
            if(!fits)jobs.add(()->place(b));
            else jobs.add(()->{place(b);finish(b,soft,woven);if(b.mesh==null)Buffers.loose(b,p,woven);else Buffers.mesh(b,p,woven);});
            start+=(long)b.count*Buffers.stride;
        }
        sew();
        if(fits)Buffers.close(out,total);
        else for(Bolt b:row)plain(b,out,b.mesh==null?null:shade.of(b.mesh),woven);
    }
    private static int points(Bolt b){return b.mesh==null?b.count:b.mesh.weight.length;}
    private void place(Bolt b){
        int n=points(b),step=b.mesh==null?14:6;
        if(b.at.length<n*6){b.at=new float[n*6];b.normal=new int[n];b.tint=new int[n];}
        float[] d=b.data,at=b.at;
        for(int i=0,j=0,k=0;i<n;i++,j+=step,k+=6){
            float x=d[j],y=d[j+1],z=d[j+2],a=d[j+3],q=d[j+4],c=d[j+5];
            at[k]=ox+xx*x+yx*y+zx*z;at[k+1]=oy+xy*x+yy*y+zy*z;at[k+2]=oz+xz*x+yz*y+zz*z;
            at[k+3]=nxx*a+nyx*q+nzx*c;at[k+4]=nxy*a+nyy*q+nzy*c;at[k+5]=nxz*a+nyz*q+nzz*c;
        }
    }
    private static void finish(Bolt b,byte[] soft,boolean woven){
        int n=points(b);float[] at=b.at;int[] normal=b.normal,tint=b.tint;
        for(int i=0,k=3;i<n;i++,k+=6){
            normal[i]=pack(at[k],at[k+1],at[k+2]);
            if(b.mesh==null)continue;
            tint[i]=times(soft==null?-1:color(soft[i]&255),woven?-1:b.mesh.tint);
        }
    }
    /** Shadows between layers of cloth are a little warm, never plain gray. */
    static int color(int s){
        int dark=255-s;
        return 255-dark*248/256|(255-dark)<<8|(255-dark*250/256)<<16|0xff000000;
    }
    /** The color of a tinted mesh for the fabric shader: five, six and five bits beside the number of the cloth. */
    private static int dye(int t){return t==-1?0:((t&255)>>3<<11|(t>>8&255)>>2<<5|(t>>16&255)>>3|1)<<16;}
    private static int times(int c,int t){
        if(t==-1)return c;
        return (c&255)*(t&255)/255|(c>>8&255)*(t>>8&255)/255<<8|(c>>16&255)*(t>>16&255)/255<<16|c&0xff000000;
    }
    static int pack(float x,float y,float z){return (int)(x*127)&255|((int)(y*127)&255)<<8|((int)(z*127)&255)<<16;}

    /** For any other kind of consumer, such as outlines or another mod's wrapper. */
    private void plain(Bolt b,VertexConsumer out,byte[] soft,boolean woven){
        float[] at=b.at;
        if(b.mesh==null){
            float[] d=b.data;
            for(int i=0,j=0,k=0;i<b.count;i++,j+=14,k+=6)
                out.m_5954_(at[k],at[k+1],at[k+2],d[j+6],d[j+7],d[j+8],d[j+9],d[j+10],d[j+11],woven?0:Float.floatToRawIntBits(d[j+12]),
                    Float.floatToRawIntBits(d[j+13]),at[k+3],at[k+4],at[k+5]);
            return;
        }
        float[] v=b.mesh.v;
        for(int i:b.mesh.index){
            int k=i*6,j=i*8,c=times(soft==null?-1:color(soft[i]&255),woven?-1:b.mesh.tint);
            out.m_5954_(at[k],at[k+1],at[k+2],(c&255)/255f,(c>>8&255)/255f,(c>>16&255)/255f,1,v[j+3]+b.offset,v[j+4]+b.offset,
                woven?b.mesh.cut.cloth[i]|dye(b.mesh.tint):655360,b.light,at[k+3],at[k+4],at[k+5]);
        }
    }

    /** Writes finished vertices straight into the game's own buffer. */
    static final class Buffers {
        private static Field data,next,vertices,format,mode;private static Method grow;
        private static boolean usable;
        private static VertexFormat known;private static int stride,middle=-1,tangent=-1;private static boolean wide;
        static{
            try{
                Class<?> c=BufferBuilder.class;
                data=field(c,"f_85648_");next=field(c,"f_85652_");vertices=field(c,"f_85654_");format=field(c,"f_85658_");mode=field(c,"f_85657_");
                grow=c.getDeclaredMethod("m_85722_",int.class);grow.setAccessible(true);
                // OptiFine keeps its own copy of the vertex layout.
                usable=!Weave.present("net.optifine.Config");
            }catch(ReflectiveOperationException|RuntimeException e){usable=false;}
        }
        private static Field field(Class<?> c,String name)throws ReflectiveOperationException{Field f=c.getDeclaredField(name);f.setAccessible(true);return f;}
        static boolean fits(VertexConsumer out){
            if(!usable||out.getClass()!=BufferBuilder.class)return false;
            try{
                VertexFormat f=(VertexFormat)format.get(out);
                if(f!=known){
                    known=f;stride=f.m_86020_();middle=tangent=-1;
                    var names=f.m_166911_();
                    wide=stride>36;
                    if(wide){
                        // The layout of a shader pack: the usual 36 bytes, then its additions.
                        middle=names.indexOf("mc_midTexCoord");tangent=names.indexOf("at_tangent");
                        middle=middle<0?-1:offset(f,middle);tangent=tangent<0?-1:offset(f,tangent);
                    }
                    if(stride<36||!names.subList(0,6).equals(List.of("Position","Color","UV0","UV1","UV2","Normal")))stride=0;
                }
                return stride>0&&mode.get(out)==VertexFormat.Mode.QUADS;
            }catch(ReflectiveOperationException|RuntimeException e){usable=false;return false;}
        }
        private static int offset(VertexFormat f,int element){int n=0;for(int i=0;i<element;i++)n+=f.m_86023_().get(i).m_86050_();return n;}
        private static final long[] extra=new long[16];
        /** Room for whole quads. With a shader pack the first is sent normally, to learn its extra fields. */
        static long open(VertexConsumer out,int count,float[] at){
            try{
            if(wide){
                int start=next.getInt(out);
                for(int i=0;i<4;i++)out.m_5954_(at[0],at[1],at[2],1,1,1,1,0,0,655360,0,0,1,0);
                long a=MemoryUtil.memAddress0((ByteBuffer)data.get(out))+start;
                for(int i=36,k=0;i<stride;i+=4,k++)extra[k]=MemoryUtil.memGetInt(a+i);
                next.setInt(out,start);vertices.setInt(out,vertices.getInt(out)-4);
            }
            grow.invoke(out,(count+4)*stride);
            return MemoryUtil.memAddress0((ByteBuffer)data.get(out))+next.getInt(out);
            }catch(ReflectiveOperationException e){throw new IllegalStateException(e);}
        }
        static void close(VertexConsumer out,int count){
            try{next.setInt(out,next.getInt(out)+count*stride);vertices.setInt(out,vertices.getInt(out)+count);}
            catch(ReflectiveOperationException e){throw new IllegalStateException(e);}
        }
        private static void rest(long p,long mid,int n){
            for(int i=36,k=0;i<stride;i+=4,k++)MemoryUtil.memPutInt(p+i,(int)extra[k]);
            if(middle>0)MemoryUtil.memPutLong(p+middle,mid);
            if(tangent>0){
                // Any direction within the surface. The outfits have no normal maps.
                float x=(byte)n,y=(byte)(n>>8),z=(byte)(n>>16);
                float a=Math.abs(y)<100?-z:0,b=Math.abs(y)<100?0:z,c=Math.abs(y)<100?x:-y,s=1/(float)Math.sqrt(a*a+b*b+c*c+1e-6f);
                MemoryUtil.memPutInt(p+tangent,pack(a*s,b*s,c*s)|127<<24);
            }
        }
        /** Four corners per quad, from the finished points. */
        static void mesh(Bolt b,long p,boolean woven){
                int[] index=b.mesh.index,normal=b.normal,tint=b.tint;Cut cut=b.mesh.cut;float[] at=b.at;
                long lamp=(long)b.light<<32;
                boolean moved=b.offset!=0;int dye=dye(b.mesh.tint);
                for(int q=0,l=0;l<index.length;q++,l+=4){
                    for(int k=l;k<l+4;k++,p+=stride){
                        int i=index[k],j=i*6;
                        MemoryUtil.memPutLong(p,pair(at[j],at[j+1]));
                        MemoryUtil.memPutLong(p+8,Float.floatToRawIntBits(at[j+2])&0xffffffffL|(long)tint[i]<<32);
                        long uv=cut.uv[i];
                        if(moved)uv=pair(Float.intBitsToFloat((int)uv)+b.offset,Float.intBitsToFloat((int)(uv>>>32))+b.offset);
                        MemoryUtil.memPutLong(p+16,uv);
                        MemoryUtil.memPutLong(p+24,lamp|(woven?cut.cloth[i]|dye:655360)&0xffffffffL);
                        int m=normal[i];
                        MemoryUtil.memPutInt(p+32,m);
                        if(wide)rest(p,cut.middle[q],m);
                    }
                }
        }
        static void loose(Bolt b,long p,boolean woven){
                float[] d=b.data,at=b.at;int[] normal=b.normal;
                for(int i=0,j=0,k=0;i<b.count;i++,j+=14,k+=6,p+=stride){
                    MemoryUtil.memPutLong(p,pair(at[k],at[k+1]));
                    int c=(int)(d[j+6]*255)|(int)(d[j+7]*255)<<8|(int)(d[j+8]*255)<<16|(int)(d[j+9]*255)<<24;
                    MemoryUtil.memPutLong(p+8,Float.floatToRawIntBits(at[k+2])&0xffffffffL|(long)c<<32);
                    MemoryUtil.memPutLong(p+16,pair(d[j+10],d[j+11]));
                    int cloth=woven?b.sheet.cloth(d[j+10],d[j+11]):Float.floatToRawIntBits(d[j+12]);
                    MemoryUtil.memPutLong(p+24,(long)Float.floatToRawIntBits(d[j+13])<<32|cloth);
                    MemoryUtil.memPutInt(p+32,normal[i]);
                    if(wide)rest(p,pair(d[j+10],d[j+11]),normal[i]);
                }
        }
    }
}

package dev.finestfashion;

import java.io.*;
import java.lang.reflect.*;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.BooleanSupplier;
import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.platform.TextureUtil;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.*;
import net.minecraft.client.renderer.texture.SimpleTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraftforge.client.event.RegisterShadersEvent;
import org.lwjgl.opengl.GL;
import org.lwjgl.opengl.GL11;

/** Filtered outfit textures and the lighting that tells silk, velvet, hair and metal apart. */
final class Weave {
    private Weave(){}
    static ShaderInstance shader;
    static boolean present(String type){
        try{Class.forName(type,false,Weave.class.getClassLoader());return true;}catch(ClassNotFoundException|LinkageError e){return false;}
    }
    static void register(RegisterShadersEvent e){
        try{e.registerShader(new ShaderInstance(e.getResourceProvider(),new ResourceLocation("finest_fashion","fabric"),DefaultVertexFormat.f_85812_),s->shader=s);}
        catch(IOException|RuntimeException x){
            // The game's own cloth lighting still works with everything else.
            shader=null;System.err.println("Finest Fashion: fabric lighting is unavailable, "+x);
        }
        try{
            e.registerShader(new ShaderInstance(e.getResourceProvider(),new ResourceLocation("finest_fashion","brush"),DefaultVertexFormat.f_85819_),s->Brush.shader=s);
            e.registerShader(new ShaderInstance(e.getResourceProvider(),new ResourceLocation("finest_fashion","salon"),DefaultVertexFormat.f_85811_),s->Chamber.shader=s);
        }catch(IOException|RuntimeException x){System.err.println("Finest Fashion: the dressing chamber is unavailable, "+x);}
    }
    /** A shader pack lights the whole world itself. Then the outfit uses the normal types, so it is lit alike. */
    private static final BooleanSupplier pack=pack();
    private static BooleanSupplier pack(){
        try{
            Class<?> c=Class.forName("net.irisshaders.iris.api.v0.IrisApi");
            Object api=c.getMethod("getInstance").invoke(null);Method m=c.getMethod("isShaderPackInUse");
            return ()->{try{return (Boolean)m.invoke(api);}catch(ReflectiveOperationException e){return true;}};
        }catch(ReflectiveOperationException|LinkageError e){/* Not installed. */}
        try{
            Method m=Class.forName("net.optifine.Config").getMethod("isShaders");
            return ()->{try{return (Boolean)m.invoke(null);}catch(ReflectiveOperationException e){return true;}};
        }catch(ReflectiveOperationException|LinkageError e){return ()->false;}
    }
    /** In the salon there is no shader pack, whatever the world outside uses. */
    static boolean indoors;
    static boolean ready(){return shader!=null&&(indoors||!pack.getAsBoolean());}

    /** The game's type with another shader. Every other state stays what the game sets, and so does the glowing outline. */
    private static final class Woven extends RenderType {
        private final RenderType base;
        Woven(RenderType base,boolean sheer){
            super(sheer?"finest_fashion_sheer":"finest_fashion_fabric",base.m_110508_(),VertexFormat.Mode.QUADS,1<<(sheer?16:18),false,sheer,
                ()->{base.m_110185_();RenderSystem.setShader(()->shader);},base::m_110188_);
            this.base=base;
        }
        @Override public Optional<RenderType> m_7280_(){return base.m_7280_();}
    }
    static RenderType type(Atelier.Sheet s,RenderType base){
        if(s==null)return base;
        if(base==s.glass)return s.wovenGlass==null?s.wovenGlass=new Woven(base,true):s.wovenGlass;
        return s.wovenSolid==null?s.wovenSolid=new Woven(base,false):s.wovenSolid;
    }

    // ------------------------------------------------------------------ textures
    private static final Set<Atelier.Sheet> hung=Collections.newSetFromMap(new ConcurrentHashMap<>());
    /** A picture with its smaller copies, ready for the graphics card. */
    private record Ready(int w,int h,int[][] levels){}
    static final int AHEAD=6;
    /** Pictures that were read beside the game and wait to be hung. A few at most, for each takes twenty megabytes. */
    private static final Map<Atelier.Sheet,Ready> ahead=new LinkedHashMap<>(){@Override protected boolean removeEldestEntry(Map.Entry<Atelier.Sheet,Ready> e){return size()>AHEAD;}};
    static boolean hangs(Atelier.Sheet s){return s.own||hung.contains(s);}
    /** Reads a picture before it is needed. For any thread but the one that draws: a large one takes fifty milliseconds. */
    static void prepare(Atelier.Sheet s){
        if(hangs(s))return;synchronized(ahead){if(ahead.containsKey(s))return;}
        try{Ready r=read(s,Minecraft.m_91087_().m_91098_());synchronized(ahead){ahead.put(s,r);}}catch(IOException|RuntimeException e){/* It is read again, and any trouble told, when it is hung. */}
    }
    /** Whether there is room for pictures that nobody has asked for yet. */
    static boolean roomy(){long all=0;for(var s:hung)all+=s.room;return all<(long)ROOM*3/4<<20;}
    static boolean prepared(Atelier.Sheet s){if(hangs(s))return true;synchronized(ahead){return ahead.containsKey(s);}}
    private static Ready read(Atelier.Sheet s,ResourceManager from)throws IOException{
        try(InputStream in=from.m_215595_(s.image);NativeImage image=NativeImage.m_85058_(in)){
            int w=image.m_84982_(),h=image.m_85084_(),levels=Math.max(0,Math.min(LEVELS,Integer.numberOfTrailingZeros(Math.min(w,h))-3));return new Ready(w,h,smaller(image,w,h,levels,s.sheer));
        }
    }
    /** Sends finished pixels to the picture that is bound. */
    static void upload(int level,int x,int y,int w,int h,int[] p){Quill.tidy();GL11.glPixelStorei(GL11.GL_UNPACK_ALIGNMENT,4);GL11.glTexSubImage2D(GL11.GL_TEXTURE_2D,level,x,y,w,h,GL11.GL_RGBA,GL11.GL_UNSIGNED_BYTE,p);}
    /** Some rows of a picture as wide as its level. */
    private static void rows(int level,int y,int w,int rows,int[] p){
        Quill.tidy();GL11.glPixelStorei(GL11.GL_UNPACK_ALIGNMENT,4);GL11.glPixelStorei(GL11.GL_UNPACK_SKIP_ROWS,y);
        GL11.glTexSubImage2D(GL11.GL_TEXTURE_2D,level,0,y,w,rows,GL11.GL_RGBA,GL11.GL_UNSIGNED_BYTE,p);GL11.glPixelStorei(GL11.GL_UNPACK_SKIP_ROWS,0);
    }
    /** Pictures take no more room than this, in megabytes, unless all of them are being looked at. */
    static final int ROOM=512;private static final long UNSEEN=60_000_000_000L;
    /** Takes down what nobody has seen for a minute once there are too many. On the render thread, now and then. */
    static void sweep(){
        long all=0;for(var s:hung)all+=s.room;if(all<(long)ROOM<<20)return;long now=System.nanoTime();
        for(var s:hung.stream().filter(s->now-s.used>UNSEEN).sorted(Comparator.comparingLong(s->s.used)).toList()){if(all<(long)ROOM*3/4<<20)break;all-=s.room;drop(s);}
    }
    private static void drop(Atelier.Sheet s){hung.remove(s);Minecraft.m_91087_().m_91097_().m_118513_(s.image);}
    /** Everything is given back when a world is left. */
    static void clear(){for(var s:List.copyOf(hung))drop(s);synchronized(ahead){ahead.clear();}lower();}
    /** Pictures on their way to the graphics card, a few rows in each frame. Only the render thread changes it. */
    private static final Map<Atelier.Sheet,Cloth> rising=Collections.synchronizedMap(new LinkedHashMap<>());
    /** So many pixels go up in one frame, four megabytes. A whole picture at once held up the frame for ten to twenty milliseconds. */
    static final int LOAD=1<<20;
    /** Brings the next rows of a picture that was read ahead to the graphics card. Whether it hangs now. */
    static boolean raise(Atelier.Sheet s){
        if(hangs(s))return true;
        Cloth c=rising.get(s);
        if(c==null){
            Ready r;synchronized(ahead){r=ahead.remove(s);}if(r==null)return false;
            // Whoever changes her mind quickly leaves pictures half way up.
            if(rising.size()>=AHEAD){var i=rising.values().iterator();i.next().m_117964_();i.remove();}
            rising.put(s,c=new Cloth(s));c.begin(r);
        }
        if(!c.more(LOAD))return false;
        hang(s);return true;
    }
    static boolean rises(Atelier.Sheet s){return rising.containsKey(s);}
    private static void lower(){for(var c:rising.values())c.m_117964_();rising.clear();}
    /** Notes what is hung for a figure that is kept on the graphics card, because it is drawn later without asking for its pictures. */
    static Set<Atelier.Sheet> tally;
    /** Replaces the plain textures of these sheets. Must run on the render thread. */
    static void hang(Atelier.Sheet s){
        s.used=System.nanoTime();if(tally!=null)tally.add(s);if(s.own||!hung.add(s))return;
        Cloth c=rising.remove(s);if(c==null)c=new Cloth(s);else{c.more(Integer.MAX_VALUE);c.there=true;}
        Minecraft.m_91087_().m_91097_().m_118495_(s.image,c);
    }
    /** Back to the game's own handling of these images. */
    static void plain(){
        for(var s:hung)Minecraft.m_91087_().m_91097_().m_118495_(s.image,new SimpleTexture(s.image));
        hung.clear();lower();
    }
    /** Smaller copies stop lace, pearls and embroidery from flickering when they are far away. */
    static final int LEVELS=4;
    static final class Cloth extends SimpleTexture {
        final Atelier.Sheet sheet;
        Cloth(Atelier.Sheet sheet){super(sheet.image);this.sheet=sheet;}
        @Override public void m_6704_(ResourceManager from)throws IOException{
            // The game loads what it is given. A picture that went up row by row is complete already, but only this once: after a change of resources it is read again.
            if(there){there=false;return;}
            Ready r;synchronized(ahead){r=ahead.remove(sheet);}if(r==null)r=read(sheet,from);
            begin(r);more(Integer.MAX_VALUE);
        }
        private Ready work;private int level,row;boolean there;
        private void begin(Ready r){work=r;level=row=0;TextureUtil.prepareImage(m_117963_(),r.levels.length-1,r.w,r.h);}
        /** Sends whole rows, this many pixels at most. Whether the picture is complete. */
        private boolean more(int pixels){
            if(work==null)return true;m_117966_();
            while(level<work.levels.length){
                int w=work.w>>level,h=work.h>>level,rows=Math.min(h-row,Math.max(1,pixels/w));if(pixels<w)return false;
                rows(level,row,w,rows,work.levels[level]);pixels-=rows*w;row+=rows;if(row>=h){level++;row=0;}
            }
            sheet.room=work.w*work.h/3*16;filter(work.levels.length-1);work=null;return true;
        }
        /** The game asks for hard pixels each time it binds an entity texture. */
        @Override public void m_117960_(boolean blur,boolean mipmap){m_117966_();}
        private static float sharp=-1;
        /** Asked once. The answer never changes, and the question makes the processor wait for the graphics card. */
        private static float sharp(){return sharp>0?sharp:(sharp=Math.min(8,GL11.glGetFloat(0x84FF)));}
        static void filter(int levels){
            GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL11.GL_TEXTURE_MIN_FILTER,levels>0?GL11.GL_LINEAR_MIPMAP_LINEAR:GL11.GL_LINEAR);
            GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL11.GL_TEXTURE_MAG_FILTER,GL11.GL_LINEAR);
            if(GL.getCapabilities().GL_EXT_texture_filter_anisotropic)
                GL11.glTexParameterf(GL11.GL_TEXTURE_2D,0x84FE,sharp());
        }
    }
    /**
     * All levels of an atlas. Every tile is reduced by itself, so neighbours never mix.
     * Cut-out lace keeps the share of thread it has at full size and does not fill up or vanish.
     */
    static int[][] smaller(NativeImage image,int w,int h,int levels,int sheer){
        int[] a=new int[w*h];
        for(int y=0,i=0;y<h;y++)for(int x=0;x<w;x++)a[i++]=image.m_84985_(x,y);
        return smaller(a,w,h,levels,sheer,4);
    }
    static int[][] smaller(int[] a,int w,int h,int levels,int sheer,int side){
        int[][] all=new int[levels+1][];all[0]=a;
        for(int l=1;l<=levels;l++){
            int pw=w>>l,ph=h>>l,s=w>>l-1;int[] b=all[l]=new int[pw*ph];a=all[l-1];
            for(int y=0;y<ph;y++)for(int x=0;x<pw;x++){
                int i=2*(y*s+x),p=a[i],q=a[i+1],r=a[i+s],t=a[i+s+1];
                int pa=p>>>24,qa=q>>>24,ra=r>>>24,ta=t>>>24,sum=pa+qa+ra+ta,c=0;
                if(sum==0)c=mean(p,q,r,t,0)|mean(p,q,r,t,8)<<8|mean(p,q,r,t,16)<<16;
                else for(int k=0;k<24;k+=8)c|=((p>>k&255)*pa+(q>>k&255)*qa+(r>>k&255)*ra+(t>>k&255)*ta+sum/2)/sum<<k;
                b[y*pw+x]=c|(sum+2)/4<<24;
            }
        }
        for(int tile=0;tile<side*side;tile++){
            if((sheer>>tile&1)!=0)continue;
            float share=0;
            for(int l=0;l<=levels;l++){
                int tw=(w>>l)/side,th=(h>>l)/side,x0=tile%side*tw,y0=tile/side*th;int[] p=all[l],count=new int[256];
                for(int y=y0;y<y0+th;y++)for(int x=x0;x<x0+tw;x++)count[p[y*(w>>l)+x]>>>24]++;
                if(l==0){
                    if(count[255]==tw*th)break;
                    int solid=0;for(int k=128;k<256;k++)solid+=count[k];
                    share=solid/(float)(tw*th);
                }
                int edge=128;
                if(l>0){
                    // Filtering widens every thread. Choose the edge so that the drawn image covers what the full one does.
                    int lo=8,hi=254;
                    while(lo<hi){
                        edge=(lo+hi+1)/2;
                        if(covered(p,w>>l,x0,y0,tw,th,edge)>=share)lo=edge;else hi=edge-1;
                    }
                    edge=lo;
                }
                // The game keeps every pixel above one tenth. Move the true edge there.
                for(int y=y0;y<y0+th;y++)for(int x=x0;x<x0+tw;x++){
                    int i=y*(w>>l)+x,al=p[i]>>>24;
                    al=moved(al,edge);
                    p[i]=p[i]&0xffffff|al<<24;
                }
            }
        }
        return all;
    }
    private static int moved(int alpha,int edge){return alpha<edge?alpha*25/edge:26+(alpha-edge)*229/Math.max(1,255-edge);}
    /** Share of a tile that is drawn when its pixels are blended, sampled on every third row. */
    private static float covered(int[] p,int row,int x0,int y0,int w,int h,int edge){
        int[] m=new int[256];for(int i=0;i<256;i++)m[i]=moved(i,edge);
        int seen=0,all=0;
        for(int y=y0+1;y<y0+h-1;y+=3)for(int x=x0;x<x0+w-1;x++){
            int i=y*row+x,a=m[p[i]>>>24],b=m[p[i+1]>>>24],c=m[p[i+row]>>>24],d=m[p[i+row+1]>>>24];
            all+=4;if(a>25)seen++;if(a+b>51)seen++;if(a+c>51)seen++;if(a+b+c+d>102)seen++;
        }
        return seen/(float)all;
    }
    private static int mean(int p,int q,int r,int t,int k){return ((p>>k&255)+(q>>k&255)+(r>>k&255)+(t>>k&255))/4;}
}

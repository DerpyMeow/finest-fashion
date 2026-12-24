package dev.finestfashion;

import java.io.*;
import java.lang.reflect.*;
import java.util.*;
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
    private static final Set<Atelier.Sheet> hung=Collections.newSetFromMap(new IdentityHashMap<>());
    /** Replaces the plain textures of these sheets. Must run on the render thread. */
    static void hang(Atelier.Sheet s){
        if(s.own||!hung.add(s))return;
        Minecraft.m_91087_().m_91097_().m_118495_(s.image,new Cloth(s));
    }
    /** Back to the game's own handling of these images. */
    static void plain(){
        for(var s:hung)Minecraft.m_91087_().m_91097_().m_118495_(s.image,new SimpleTexture(s.image));
        hung.clear();
    }
    /** Smaller copies stop lace, pearls and embroidery from flickering when they are far away. */
    static final int LEVELS=4;
    static final class Cloth extends SimpleTexture {
        final Atelier.Sheet sheet;
        Cloth(Atelier.Sheet sheet){super(sheet.image);this.sheet=sheet;}
        @Override public void m_6704_(ResourceManager from)throws IOException{
            NativeImage image;
            try(InputStream in=from.m_215595_(sheet.image)){image=NativeImage.m_85058_(in);}
            try(image){
                int w=image.m_84982_(),h=image.m_85084_(),levels=Math.min(LEVELS,Integer.numberOfTrailingZeros(Math.min(w,h))-3);
                levels=Math.max(0,levels);
                int[][] all=smaller(image,w,h,levels,sheet.sheer);
                TextureUtil.prepareImage(m_117963_(),levels,w,h);
                for(int l=0;l<=levels;l++)try(NativeImage part=new NativeImage(w>>l,h>>l,false)){
                    int[] p=all[l];int pw=w>>l;
                    for(int y=0,i=0;y<h>>l;y++)for(int x=0;x<pw;x++)part.m_84988_(x,y,p[i++]);
                    part.m_85040_(l,0,0,false);
                }
                m_117966_();filter(levels);
            }
        }
        /** The game asks for hard pixels each time it binds an entity texture. */
        @Override public void m_117960_(boolean blur,boolean mipmap){m_117966_();}
        static void filter(int levels){
            GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL11.GL_TEXTURE_MIN_FILTER,levels>0?GL11.GL_LINEAR_MIPMAP_LINEAR:GL11.GL_LINEAR);
            GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL11.GL_TEXTURE_MAG_FILTER,GL11.GL_LINEAR);
            if(GL.getCapabilities().GL_EXT_texture_filter_anisotropic)
                GL11.glTexParameterf(GL11.GL_TEXTURE_2D,0x84FE,Math.min(8,GL11.glGetFloat(0x84FF)));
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

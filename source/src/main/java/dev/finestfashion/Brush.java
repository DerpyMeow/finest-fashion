package dev.finestfashion;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.platform.TextureUtil;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.*;
import org.joml.Matrix4f;
import org.lwjgl.opengl.*;

/** Draws the surface of the salon: frames, pictures and letters, in units of a page 1080 high. */
final class Brush {
    static ShaderInstance shader;
    record Piece(float u0,float v0,float u1,float v1,int w,int h,int edge){}
    private static final Map<String,Piece> pieces=new HashMap<>();
    private static int atlas;
    /** Pixels of the screen for one unit, and the size of the page in units. */
    float k=1,w,h,alpha=1;int pw,ph;
    private BufferBuilder out;private int bound;
    private final Matrix4f flat=new Matrix4f();

    static boolean open(){
        if(atlas!=0)return true;
        try(var list=Brush.class.getResourceAsStream("/assets/finest_fashion/salon/ui.txt");var in=Brush.class.getResourceAsStream("/assets/finest_fashion/salon/ui.png");NativeImage image=NativeImage.m_85058_(in)){
            float iw=image.m_84982_(),ih=image.m_85084_();
            for(String l:new String(list.readAllBytes(),StandardCharsets.UTF_8).split("\n")){String[] a=l.trim().split(" ");if(a.length<6)continue;int x=Integer.parseInt(a[1]),y=Integer.parseInt(a[2]),w=Integer.parseInt(a[3]),h=Integer.parseInt(a[4]);pieces.put(a[0],new Piece(x/iw,y/ih,(x+w)/iw,(y+h)/ih,w,h,Integer.parseInt(a[5])));}
            atlas=picture(image,3);return true;
        }catch(IOException e){return false;}
    }
    /** Puts a picture on the graphics card with smaller copies of itself. */
    static int picture(NativeImage image,int levels){
        int id=TextureUtil.generateTextureId();TextureUtil.prepareImage(id,levels,image.m_84982_(),image.m_85084_());
        image.m_85013_(0,0,0,0,0,image.m_84982_(),image.m_85084_(),true,levels>0,false,false);Quill.bind(id);
        GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL12.GL_TEXTURE_MAX_LEVEL,levels);GL30.glGenerateMipmap(GL11.GL_TEXTURE_2D);
        GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL11.GL_TEXTURE_MIN_FILTER,levels>0?GL11.GL_LINEAR_MIPMAP_LINEAR:GL11.GL_LINEAR);GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL11.GL_TEXTURE_MAG_FILTER,GL11.GL_LINEAR);
        if(GL.getCapabilities().GL_EXT_texture_filter_anisotropic)GL11.glTexParameterf(GL11.GL_TEXTURE_2D,0x84FE,Math.min(8,GL11.glGetFloat(0x84FF)));
        return id;
    }
    static Piece piece(String name){return open()?pieces.get(name):null;}
    /** Pictures of the atlas placed in a room. */
    static BufferBuilder sprites(){RenderSystem.setShader(()->shader==null?GameRenderer.m_172820_():shader);RenderSystem.setShaderTexture(0,atlas);var b=Tesselator.m_85913_().m_85915_();b.m_166779_(VertexFormat.Mode.QUADS,DefaultVertexFormat.f_85819_);return b;}
    static void show(BufferBuilder b){BufferUploader.m_231202_(b.m_231175_());}
    void begin(float k,int pw,int ph){
        this.k=k;this.pw=pw;this.ph=ph;w=pw/k;h=ph/k;alpha=1;bound=0;out=null;
        RenderSystem.disableDepthTest();RenderSystem.disableCull();RenderSystem.enableBlend();RenderSystem.defaultBlendFunc();
        RenderSystem.backupProjectionMatrix();RenderSystem.setProjectionMatrix(flat.identity().ortho(0,pw,ph,0,-1000,1000),VertexSorting.f_276633_);
        var m=RenderSystem.getModelViewStack();m.m_85836_();m.m_166856_();RenderSystem.applyModelViewMatrix();RenderSystem.setShaderColor(1,1,1,1);
    }
    void end(){
        flush();clip.clear();RenderSystem.disableScissor();RenderSystem.getModelViewStack().m_85849_();RenderSystem.applyModelViewMatrix();RenderSystem.restoreProjectionMatrix();RenderSystem.enableDepthTest();RenderSystem.enableCull();
    }
    void flush(){
        if(out==null)return;
        BufferBuilder b=out;out=null;RenderSystem.setShader(()->shader==null?GameRenderer.m_172820_():shader);RenderSystem.setShaderTexture(0,bound);BufferUploader.m_231202_(b.m_231175_());
    }
    private void paint(int texture){
        if(out!=null&&bound==texture)return;
        flush();bound=texture;out=Tesselator.m_85913_().m_85915_();out.m_166779_(VertexFormat.Mode.QUADS,DefaultVertexFormat.f_85819_);
    }
    private void corner(float x,float y,float u,float v,int c){out.m_5483_(x,y,0).m_7421_(u,v).m_6122_(c>>16&255,c>>8&255,c&255,Math.round((c>>>24)*alpha)).m_5752_();}
    /** Pixels of the screen. Colors are 0xAARRGGBB. */
    private void quad(float x0,float y0,float x1,float y1,float u0,float v0,float u1,float v1,int c){corner(x0,y0,u0,v0,c);corner(x0,y1,u0,v1,c);corner(x1,y1,u1,v1,c);corner(x1,y0,u1,v0,c);}

    // ------------------------------------------------------------------ in units
    static final int WHITE=0xffffffff,INK=0xff4b250d,SOFT=0xff653f1f,ACCENT=0xff7a3410,GOLD=0xff84590a,CREAM=0xfffdf1dc;
    private final Deque<float[]> clip=new ArrayDeque<>();
    void clip(float x,float y,float w,float h){
        flush();float[] a={x,y,x+w,y+h},b=clip.peek();if(b!=null)a=new float[]{Math.max(a[0],b[0]),Math.max(a[1],b[1]),Math.max(a[0],Math.min(a[2],b[2])),Math.max(a[1],Math.min(a[3],b[3]))};clip.push(a);apply();
    }
    void unclip(){flush();clip.pop();apply();}
    private void apply(){
        float[] a=clip.peek();if(a==null){RenderSystem.disableScissor();return;}
        int x=Math.round(a[0]*k),y=Math.round(a[1]*k),x1=Math.round(a[2]*k),y1=Math.round(a[3]*k);RenderSystem.enableScissor(x,ph-y1,Math.max(0,x1-x),Math.max(0,y1-y));
    }
    boolean seen(float x,float y,float w,float h){float[] a=clip.peek();return a==null||x<a[2]&&x+w>a[0]&&y<a[3]&&y+h>a[1];}
    void image(int texture,float x,float y,float w,float h,float u0,float v0,float u1,float v1,int color){if(texture==0||!seen(x,y,w,h))return;paint(texture);quad(x*k,y*k,(x+w)*k,(y+h)*k,u0,v0,u1,v1,color);}
    void piece(String name,float x,float y,float w,float h,int color){Piece p=pieces.get(name);if(p==null||!seen(x,y,w,h))return;paint(atlas);quad(x*k,y*k,(x+w)*k,(y+h)*k,p.u0,p.v0,p.u1,p.v1,color);}
    void icon(String name,float x,float y,float size,int color){piece("i_"+name,x,y,size,size,color);}
    /** A frame whose corners keep their shape. edge: size of the corners in units. */
    void frame(String name,float x,float y,float w,float h,float edge,int color){
        Piece p=pieces.get(name);if(p==null||!seen(x,y,w,h))return;
        paint(atlas);edge=Math.min(edge,Math.min(w,h)/2);
        float[] a={x*k,Math.round((x+edge)*k),Math.round((x+w-edge)*k),(x+w)*k},b={y*k,Math.round((y+edge)*k),Math.round((y+h-edge)*k),(y+h)*k};
        float eu=(p.u1-p.u0)*p.edge/p.w,ev=(p.v1-p.v0)*p.edge/p.h;float[] u={p.u0,p.u0+eu,p.u1-eu,p.u1},v={p.v0,p.v0+ev,p.v1-ev,p.v1};
        for(int j=0;j<3;j++)for(int i=0;i<3;i++)if(a[i+1]>a[i]&&b[j+1]>b[j])quad(a[i],b[j],a[i+1],b[j+1],u[i],v[j],u[i+1],v[j+1],color);
    }
    void fill(float x,float y,float w,float h,int color){fade(x,y,w,h,color,color,color,color);}
    /** One color in each corner: upper left, upper right, lower right, lower left. */
    void fade(float x,float y,float w,float h,int a,int b,int c,int d){
        Piece p=pieces.get("white");if(p==null||!seen(x,y,w,h))return;paint(atlas);float u=(p.u0+p.u1)/2,v=(p.v0+p.v1)/2,x0=x*k,y0=y*k,x1=(x+w)*k,y1=(y+h)*k;corner(x0,y0,u,v,a);corner(x0,y1,u,v,d);corner(x1,y1,u,v,c);corner(x1,y0,u,v,b);
    }
    private int size(float s){return Math.max(8,Math.round(s*k));}
    float width(String s,float size,int style){
        if(Quill.knows(s))return Quill.width(s,size(size),Quill.suit(s,style))/k;
        return Minecraft.m_91087_().f_91062_.m_92895_(s)*size/9f;
    }
    /** Writes with the base of the letters at y. */
    void text(String s,float x,float y,float size,int style,int color){
        if(s.isEmpty()||!seen(x,y-size,4000,size*1.4f))return;
        if(Quill.knows(s)){Quill.write(s,x*k,y*k,size(size),Quill.suit(s,style),(g,a,b)->{paint(Quill.page);quad(a,b,a+g.w(),b+g.h(),g.u0(),g.v0(),g.u1(),g.v1(),color);});return;}
        // Letters the book face does not have, for example in names.
        flush();var pose=new PoseStack();float f=size*k/9f;pose.m_252880_(x*k,(y-size*.78f)*k,0);pose.m_85841_(f,f,1);var b=Minecraft.m_91087_().m_91269_().m_110104_();
        Minecraft.m_91087_().f_91062_.m_271703_(s,0,0,(color&0xffffff)|Math.round((color>>>24)*alpha)<<24,false,pose.m_85850_().m_252922_(),b,net.minecraft.client.gui.Font.DisplayMode.NORMAL,0,15728880);b.m_109911_();
        RenderSystem.disableDepthTest();RenderSystem.enableBlend();RenderSystem.disableCull();
    }
    void center(String s,float x,float y,float size,int style,int color){text(s,x-width(s,size,style)/2,y,size,style,color);}
    /** Shortens a line that is too long. */
    String fit(String s,float w,float size,int style){
        if(width(s,size,style)<=w)return s;
        while(s.length()>1&&width(s+"…",size,style)>w)s=s.substring(0,s.offsetByCodePoints(s.length(),-1));
        return s.stripTrailing()+"…";
    }
    List<String> wrap(String s,float w,float size,int style){
        var out=new ArrayList<String>();
        for(String part:s.split("\n")){String line="";for(String word:part.split(" ")){String t=line.isEmpty()?word:line+" "+word;if(!line.isEmpty()&&width(t,size,style)>w){out.add(line);line=word;}else line=t;}out.add(line);}
        return out;
    }
}

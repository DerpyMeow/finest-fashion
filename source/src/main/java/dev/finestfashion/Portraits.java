package dev.finestfashion;

import java.io.*;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.ForkJoinPool;
import com.mojang.blaze3d.platform.*;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.*;
import net.minecraft.client.Minecraft;
import org.joml.*;
import org.lwjgl.opengl.*;
import org.lwjgl.system.MemoryUtil;

/** Small pictures of looks for the wardrobe of the salon. One is painted at a time, then it is kept on the disk. */
final class Portraits {
    private Portraits(){}
    static final int W=288,H=384,COLUMNS=7,ROWS=5,SIDE=2048,PAGES=4;
    /** Changes whenever pictures of older versions no longer fit. */
    /** Height of the middle of a handbag or an umbrella on show. */
    private static final float BAG=1.0f;
    private static final String EDITION="3.4.0-1";
    record Cell(int texture,float u0,float v0,float u1,float v1){
        /** A part of the picture, from 0 to 1. */
        Cell crop(float a,float b,float c,float d){return new Cell(texture,u0+(u1-u0)*a,v0+(v1-v0)*b,u0+(u1-u0)*c,v0+(v1-v0)*d);}
    }
    private static final int[] pages=new int[PAGES];private static int frame,middle,middleFrame;
    private static final Map<String,Integer> places=new LinkedHashMap<>(16,.75f,true);
    private static final BitSet used=new BitSet();
    private static final LinkedHashMap<String,Look> wanted=new LinkedHashMap<>();
    private static final Set<String> lost=new HashSet<>();
    private static final Easel easel=new Easel();
    private static Figure sitter;private static String busy;private static int patience;private static boolean poised;
    private static final Map<String,String> names=new HashMap<>();

    private static String key(Look l){
        String t=Composer.key(l)+(l.on(Look.FAN)?"f"+l.pose:"")+(Purse.kind(l)==null||l.wood==3?"":"b"+l.carry+l.arm+(int)(l.strap*50+.5f))+(Parasol.worn(l)?"u"+l.shade+l.grasp:"");
        return names.computeIfAbsent(t,k->{try{var b=MessageDigest.getInstance("SHA-1").digest((EDITION+k).getBytes(StandardCharsets.UTF_8));var s=new StringBuilder();for(int i=0;i<12;i++)s.append(String.format("%02x",b[i]));return s.toString();}catch(Exception e){return Integer.toHexString(k.hashCode());}});
    }
    /** The picture of a look, or null while it is still to be painted. */
    static Cell get(Look l){
        if(names.size()>4000)names.clear();
        String k=key(l);Integer at=places.get(k);
        if(at==null){if(!lost.contains(k)&&!wanted.containsKey(k))wanted.put(k,l.copy());return null;}
        int page=at/(COLUMNS*ROWS),i=at%(COLUMNS*ROWS),x=i%COLUMNS*W,y=i/COLUMNS*H;return new Cell(pages[page],x/(float)SIDE,(y+H)/(float)SIDE,(x+W)/(float)SIDE,y/(float)SIDE);
    }
    /** Once a frame while the salon is open. What nobody asked for again since the last frame is dropped. */
    static void work(){
        try{
            if(busy==null){
                if(wanted.isEmpty())return;
                var first=wanted.entrySet().iterator().next();busy=first.getKey();Look l=first.getValue();
                if(fromDisk(busy)){wanted.remove(busy);busy=null;return;}
                if(sitter==null){sitter=new Figure();sitter.yaw=sitter.oldYaw=14;}
                sitter.avatar.wear(l);patience=600;poised=false;
            }
            if(sitter.avatar.look==null){busy=null;return;}
            sitter.avatar.refresh();
            if(!sitter.ready()){if(--patience<0){lost.add(busy);wanted.remove(busy);busy=null;}return;}
            // Her cloth comes to rest in one frame and she is painted in the next.
            if(!poised){for(int i=0;i<26;i++)sitter.tick();poised=true;return;}
            paint(busy);wanted.remove(busy);busy=null;
        }catch(RuntimeException e){
            System.err.println("Finest Fashion: a portrait could not be painted, "+e);if(busy!=null)lost.add(busy);wanted.remove(busy);busy=null;Easel.window();
        }
    }
    /** Pictures that scrolled out of sight before their turn are not painted. */
    static void settle(){if(wanted.size()>1){String b=busy;wanted.keySet().removeIf(k->!k.equals(b));}}
    private static int place(String k){
        int i=used.nextClearBit(0);
        if(i>=COLUMNS*ROWS*PAGES){var old=places.entrySet().iterator().next();i=old.getValue();places.remove(old.getKey());}
        used.set(i);places.put(k,i);int page=i/(COLUMNS*ROWS);
        if(pages[page]==0){
            pages[page]=GlStateManager._genTexture();Quill.bind(pages[page]);blank(SIDE,SIDE);GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL11.GL_TEXTURE_MIN_FILTER,GL11.GL_LINEAR);GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL11.GL_TEXTURE_MAG_FILTER,GL11.GL_LINEAR);
        }
        return i;
    }
    private static void blank(int w,int h){GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL12.GL_TEXTURE_MAX_LEVEL,0);GL11.glTexImage2D(GL11.GL_TEXTURE_2D,0,GL11.GL_RGBA8,w,h,0,GL11.GL_RGBA,GL11.GL_UNSIGNED_BYTE,(ByteBuffer)null);}
    private static void target(int page){
        if(frame==0)frame=GL30.glGenFramebuffers();
        GlStateManager._glBindFramebuffer(GL30.GL_FRAMEBUFFER,frame);GL30.glFramebufferTexture2D(GL30.GL_FRAMEBUFFER,GL30.GL_COLOR_ATTACHMENT0,GL11.GL_TEXTURE_2D,pages[page],0);
    }
    private static void paint(String k){
        int w=W*2,h=H*2;
        if(middle==0){middle=GlStateManager._genTexture();Quill.bind(middle);blank(w,h);GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL11.GL_TEXTURE_MIN_FILTER,GL11.GL_LINEAR);GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL11.GL_TEXTURE_MAG_FILTER,GL11.GL_LINEAR);
            middleFrame=GL30.glGenFramebuffers();GlStateManager._glBindFramebuffer(GL30.GL_FRAMEBUFFER,middleFrame);GL30.glFramebufferTexture2D(GL30.GL_FRAMEBUFFER,GL30.GL_COLOR_ATTACHMENT0,GL11.GL_TEXTURE_2D,middle,0);}
        if(!easel.open(w,h,4,.90f,.83f,.72f,0))throw new IllegalStateException("no frame");
        RenderSystem.enableDepthTest();RenderSystem.depthFunc(GL11.GL_LEQUAL);RenderSystem.disableCull();
        RenderSystem.backupProjectionMatrix();RenderSystem.setProjectionMatrix(new Matrix4f().perspective(.30f,W/(float)H,.5f,20),VertexSorting.f_276450_);
        var stack=RenderSystem.getModelViewStack();stack.m_85836_();stack.m_166856_();RenderSystem.applyModelViewMatrix();
        boolean alone=sitter.avatar.look.wood==3;Matrix4f view=alone?new Matrix4f().lookAt(0,BAG+.17f,2.35f,0,BAG,0,0,1,0):new Matrix4f().lookAt(0,1.42f,7.9f,0,1.09f,0,0,1,0);Matrix3f turn=new Matrix3f(view),back=new Matrix3f(RenderSystem.getInverseViewRotationMatrix());RenderSystem.setInverseViewRotationMatrix(new Matrix3f(turn).transpose());
        float fog0=RenderSystem.getShaderFogStart(),fog1=RenderSystem.getShaderFogEnd();RenderSystem.setShaderFogStart(1e6f);RenderSystem.setShaderFogEnd(2e6f);
        try{
            RenderSystem.setShaderLights(turn.transform(new Vector3f(-.46f,.62f,.63f).normalize()),turn.transform(new Vector3f(.72f,.28f,.50f).normalize()));RenderSystem.setShaderColor(1,1,1,1);
            var pose=new PoseStack();pose.m_85850_().m_252922_().mul(view);pose.m_85850_().m_252943_().mul(turn);var b=Minecraft.m_91087_().m_91269_().m_110104_();Weave.indoors=Shade.plain=true;
            try{sitter.draw(pose,b,15728880,0);b.m_109911_();}finally{Weave.indoors=Shade.plain=false;}
        }finally{
            RenderSystem.setShaderFogStart(fog0);RenderSystem.setShaderFogEnd(fog1);RenderSystem.setInverseViewRotationMatrix(back);stack.m_85849_();RenderSystem.applyModelViewMatrix();RenderSystem.restoreProjectionMatrix();Lighting.m_84931_();
        }
        easel.onto(middleFrame);
        int i=place(k),n=i%(COLUMNS*ROWS),x=n%COLUMNS*W,y=n/COLUMNS*H;target(i/(COLUMNS*ROWS));
        GlStateManager._glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER,middleFrame);GlStateManager._glBindFramebuffer(GL30.GL_DRAW_FRAMEBUFFER,frame);
        GL30.glBlitFramebuffer(0,0,w,h,x,y,x+W,y+H,GL11.GL_COLOR_BUFFER_BIT,GL11.GL_LINEAR);
        // A copy for the next time.
        GlStateManager._glBindFramebuffer(GL30.GL_FRAMEBUFFER,frame);GL11.glPixelStorei(GL11.GL_PACK_ALIGNMENT,4);GL11.glPixelStorei(GL11.GL_PACK_ROW_LENGTH,0);
        // The graphics card puts it aside and it is fetched a few frames later. Asked for at once, it held up the game until everything before it was drawn.
        int store=GL15.glGenBuffers();GL15.glBindBuffer(GL21.GL_PIXEL_PACK_BUFFER,store);GL15.glBufferData(GL21.GL_PIXEL_PACK_BUFFER,W*H*4L,GL15.GL_STREAM_READ);GL11.glReadPixels(x,y,W,H,GL11.GL_RGBA,GL11.GL_UNSIGNED_BYTE,0L);
        GL15.glBindBuffer(GL21.GL_PIXEL_PACK_BUFFER,0);copies.add(new Copy(k,store,GL32.glFenceSync(GL32.GL_SYNC_GPU_COMMANDS_COMPLETE,0)));Easel.window();
    }
    /** A finished portrait on its way from the graphics card to the disk. */
    private record Copy(String name,int store,long fence){}
    private static final ArrayDeque<Copy> copies=new ArrayDeque<>();
    /** Fetches what the graphics card has finished, one portrait a tick. */
    static void fetch(){
        Copy c=copies.peek();if(c==null)return;int s=GL32.glClientWaitSync(c.fence,0,0);if(s==GL32.GL_TIMEOUT_EXPIRED)return;copies.remove();
        ByteBuffer d=MemoryUtil.memAlloc(W*H*4);GL15.glBindBuffer(GL21.GL_PIXEL_PACK_BUFFER,c.store);GL15.glGetBufferSubData(GL21.GL_PIXEL_PACK_BUFFER,0,d);GL15.glBindBuffer(GL21.GL_PIXEL_PACK_BUFFER,0);drop(c);
        String k=c.name;Path f=file(k);
        ForkJoinPool.commonPool().execute(()->{
            try(NativeImage out=new NativeImage(W,H,false)){for(int j=0;j<W*H;j++)out.m_84988_(j%W,H-1-j/W,d.getInt(j*4));if(f!=null){Files.createDirectories(f.getParent());tidy(f.getParent());Path t=f.resolveSibling(k+".new");out.m_85066_(t);Files.move(t,f,StandardCopyOption.REPLACE_EXISTING);}}
            catch(IOException|RuntimeException e){/* It is painted again next time. */}finally{MemoryUtil.memFree(d);}
        });
    }
    private static void drop(Copy c){GL32.glDeleteSync(c.fence);GL15.glDeleteBuffers(c.store);}
    private static Path file(String k){Path f=Taste.folder();return f==null?null:f.resolve("portraits").resolve(k+".png");}
    /** The folder holds only pictures that can be painted again. The oldest go first. */
    private static void tidy(Path folder)throws IOException{
        try(var all=Files.list(folder)){
            var list=new ArrayList<>(all.filter(p->p.getFileName().toString().matches("[0-9a-f]{24}\\.png")).toList());if(list.size()<400)return;
            list.sort(Comparator.comparingLong(p->p.toFile().lastModified()));for(Path p:list.subList(0,100))Files.deleteIfExists(p);
        }
    }
    private static boolean fromDisk(String k){
        Path f=file(k);if(f==null||!Files.isRegularFile(f))return false;
        try(var in=Files.newInputStream(f);NativeImage image=NativeImage.m_85058_(in)){
            if(image.m_84982_()!=W||image.m_85084_()!=H)return false;
            ByteBuffer d=MemoryUtil.memAlloc(W*H*4);
            try{
                for(int j=0;j<W*H;j++)d.putInt(j*4,image.m_84985_(j%W,H-1-j/W));
                int i=place(k),n=i%(COLUMNS*ROWS);Quill.bind(pages[i/(COLUMNS*ROWS)]);Quill.tidy();GL11.glPixelStorei(GL11.GL_UNPACK_ALIGNMENT,4);
                GL11.glTexSubImage2D(GL11.GL_TEXTURE_2D,0,n%COLUMNS*W,n/COLUMNS*H,W,H,GL11.GL_RGBA,GL11.GL_UNSIGNED_BYTE,d);return true;
            }finally{MemoryUtil.memFree(d);}
        }catch(IOException|RuntimeException e){return false;}
    }
    static void close(){
        for(Copy c:copies)drop(c);copies.clear();
        for(int i=0;i<PAGES;i++)if(pages[i]!=0){GlStateManager._deleteTexture(pages[i]);pages[i]=0;}
        if(frame!=0)GL30.glDeleteFramebuffers(frame);if(middleFrame!=0)GL30.glDeleteFramebuffers(middleFrame);if(middle!=0)GlStateManager._deleteTexture(middle);
        frame=middle=middleFrame=0;places.clear();used.clear();wanted.clear();lost.clear();busy=null;sitter=null;easel.close();
    }
}

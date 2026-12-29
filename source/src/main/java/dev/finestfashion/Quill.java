package dev.finestfashion;

import java.nio.*;
import java.nio.file.*;
import java.util.*;
import org.lwjgl.opengl.*;
import org.lwjgl.stb.*;
import org.lwjgl.system.*;

/**
 * Writes with a book face of this computer, at exactly the size it is shown, so letters stay sharp at any window size.
 * No font is shipped. Without a known one the salon falls back to the letters of the game.
 */
final class Quill {
    private Quill(){}
    static final int PLAIN=0,BOLD=1,ITALIC=2,HAND=3;
    /** Written by hand, for large headings only. Without one of these the italic takes its place. */
    private static final String[] HANDS={"C:/Windows/Fonts/Inkfree.ttf","C:/Windows/Fonts/segoepr.ttf","/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf","/usr/share/fonts/truetype/dancingscript/DancingScript-Regular.ttf"};
    private static final String[][][] KNOWN={
        {{"C:/Windows/Fonts/pala.ttf","C:/Windows/Fonts/palab.ttf","C:/Windows/Fonts/palai.ttf"},{"C:/Windows/Fonts/georgia.ttf","C:/Windows/Fonts/georgiab.ttf","C:/Windows/Fonts/georgiai.ttf"},{"C:/Windows/Fonts/times.ttf","C:/Windows/Fonts/timesbd.ttf","C:/Windows/Fonts/timesi.ttf"}},
        {{"/System/Library/Fonts/Supplemental/Georgia.ttf","/System/Library/Fonts/Supplemental/Georgia Bold.ttf","/System/Library/Fonts/Supplemental/Georgia Italic.ttf"},{"/Library/Fonts/Georgia.ttf","/Library/Fonts/Georgia Bold.ttf","/Library/Fonts/Georgia Italic.ttf"}},
        {{"/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf","/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf","/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"},
         {"/usr/share/fonts/liberation-serif/LiberationSerif-Regular.ttf","/usr/share/fonts/liberation-serif/LiberationSerif-Bold.ttf","/usr/share/fonts/liberation-serif/LiberationSerif-Italic.ttf"},
         {"/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"},{"/usr/share/fonts/TTF/DejaVuSerif.ttf","/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf","/usr/share/fonts/TTF/DejaVuSerif-Italic.ttf"}}};
    private static final STBTTFontinfo[] faces=new STBTTFontinfo[4];
    /** The library reads from these while a face is in use. */
    private static final ByteBuffer[] files=new ByteBuffer[4];
    private static boolean tried;
    record Glyph(float u0,float v0,float u1,float v1,int x,int y,int w,int h){}
    private static final Map<Long,Glyph> glyphs=new HashMap<>();
    static final int SIDE=2048;
    static int page;private static int x=1,y=1,row;

    static boolean ready(){
        if(!tried){
            tried=true;
            search:for(var system:KNOWN)for(var family:system){
                if(!Files.isRegularFile(Path.of(family[0])))continue;
                for(int i=0;i<3;i++)faces[i]=read(i,family[i]);
                if(faces[0]!=null)break search;
            }
            for(String h:HANDS)if(faces[0]!=null&&faces[HAND]==null&&Files.isRegularFile(Path.of(h)))faces[HAND]=read(HAND,h);
        }
        return faces[0]!=null;
    }
    private static STBTTFontinfo read(int i,String file){
        try{
            byte[] b=Files.readAllBytes(Path.of(file));ByteBuffer d=MemoryUtil.memAlloc(b.length);d.put(b).flip();
            var f=STBTTFontinfo.malloc();if(!STBTruetype.stbtt_InitFont(f,d)){f.free();MemoryUtil.memFree(d);return null;}
            files[i]=d;return f;
        }catch(Exception|LinkageError e){return null;}
    }
    private static STBTTFontinfo face(int style){return faces[style]==null?faces[0]:faces[style];}
    /** The style in which these letters can be written: the hand only knows the usual ones. */
    static int suit(String s,int style){
        if(style!=HAND)return style;if(!ready()||faces[HAND]==null)return ITALIC;
        for(int i=0;i<s.length();){int c=s.codePointAt(i);i+=Character.charCount(c);if(c!=' '&&STBTruetype.stbtt_FindGlyphIndex(faces[HAND],c)==0)return ITALIC;}return HAND;
    }
    /** Whether the face has all these letters. */
    static boolean knows(String s){
        if(!ready())return false;
        for(int i=0;i<s.length();){int c=s.codePointAt(i);i+=Character.charCount(c);if(c!=' '&&STBTruetype.stbtt_FindGlyphIndex(faces[0],c)==0)return false;}
        return true;
    }
    private static float scale(STBTTFontinfo f,int size){return STBTruetype.stbtt_ScaleForMappingEmToPixels(f,size);}
    /** Width in pixels of the screen. */
    static float width(String s,int size,int style){
        var f=face(style);float k=scale(f,size),w=0;int last=0;
        try(var m=MemoryStack.stackPush()){
            IntBuffer a=m.mallocInt(1),b=m.mallocInt(1);
            for(int i=0;i<s.length();){int c=s.codePointAt(i);i+=Character.charCount(c);if(last!=0)w+=k*STBTruetype.stbtt_GetCodepointKernAdvance(f,last,c);STBTruetype.stbtt_GetCodepointHMetrics(f,c,a,b);w+=k*a.get(0);last=c;}
        }
        return w;
    }
    interface Ink{void glyph(Glyph g,float x,float y);}
    /** Sets a line whose base stands at y, all in pixels of the screen. */
    static void write(String s,float x0,float base,int size,int style,Ink ink){
        var f=face(style);float k=scale(f,size),at=x0;int last=0;
        try(var m=MemoryStack.stackPush()){
            IntBuffer a=m.mallocInt(1),b=m.mallocInt(1);
            for(int i=0;i<s.length();){
                int c=s.codePointAt(i);i+=Character.charCount(c);
                if(last!=0)at+=k*STBTruetype.stbtt_GetCodepointKernAdvance(f,last,c);
                // Letters start on quarters of a pixel. That keeps the spacing even without blurring them.
                int whole=(int)Math.floor(at),part=(int)((at-whole)*4);
                Glyph g=glyph(f,c,size,style,part);if(g!=null&&g.w>0)ink.glyph(g,whole+g.x,Math.round(base)+g.y);
                STBTruetype.stbtt_GetCodepointHMetrics(f,c,a,b);at+=k*a.get(0);last=c;
            }
        }
    }
    private static Glyph glyph(STBTTFontinfo f,int c,int size,int style,int part){
        long key=(long)c<<20|(long)size<<4|style<<2|part;Glyph g=glyphs.get(key);
        if(g!=null)return g;
        float k=scale(f,size);
        try(var m=MemoryStack.stackPush()){
            IntBuffer x0=m.mallocInt(1),y0=m.mallocInt(1),x1=m.mallocInt(1),y1=m.mallocInt(1);
            STBTruetype.stbtt_GetCodepointBitmapBoxSubpixel(f,c,k,k,part/4f,0,x0,y0,x1,y1);
            int w=x1.get(0)-x0.get(0),h=y1.get(0)-y0.get(0);
            if(w<=0||h<=0){g=new Glyph(0,0,0,0,0,0,0,0);glyphs.put(key,g);return g;}
            if(x+w+2>SIDE){x=1;y+=row+2;row=0;}
            if(y+h+2>SIDE){forget();return null;}
            ByteBuffer one=MemoryUtil.memCalloc(w*h);
            try{
                STBTruetype.stbtt_MakeCodepointBitmapSubpixel(f,one,w,h,w,k,k,part/4f,0,c);
                // Thin strokes on a light page look too thin otherwise.
                for(int i=0;i<w*h;i++){float a=(one.get(i)&255)/255f;one.put(i,(byte)Math.round(255*(float)Math.pow(a,.80)));}
                paper();bind(page);tidy();GL11.glPixelStorei(GL11.GL_UNPACK_ALIGNMENT,1);
                GL11.glTexSubImage2D(GL11.GL_TEXTURE_2D,0,x,y,w,h,GL11.GL_RED,GL11.GL_UNSIGNED_BYTE,one);GL11.glPixelStorei(GL11.GL_UNPACK_ALIGNMENT,4);
            }finally{MemoryUtil.memFree(one);}
            g=new Glyph(x/(float)SIDE,y/(float)SIDE,(x+w)/(float)SIDE,(y+h)/(float)SIDE,x0.get(0),y0.get(0),w,h);glyphs.put(key,g);x+=w+2;row=Math.max(row,h);return g;
        }
    }
    static void bind(int texture){com.mojang.blaze3d.platform.GlStateManager._bindTexture(texture);}
    /** The game leaves its own settings for how pictures are read. */
    static void tidy(){GL11.glPixelStorei(GL11.GL_UNPACK_ROW_LENGTH,0);GL11.glPixelStorei(GL11.GL_UNPACK_SKIP_ROWS,0);GL11.glPixelStorei(GL11.GL_UNPACK_SKIP_PIXELS,0);}
    private static void paper(){
        if(page!=0)return;
        page=com.mojang.blaze3d.platform.GlStateManager._genTexture();bind(page);tidy();ByteBuffer b=MemoryUtil.memCalloc(SIDE*SIDE);
        try{GL11.glPixelStorei(GL11.GL_UNPACK_ALIGNMENT,1);GL11.glTexImage2D(GL11.GL_TEXTURE_2D,0,GL30.GL_R8,SIDE,SIDE,0,GL11.GL_RED,GL11.GL_UNSIGNED_BYTE,b);GL11.glPixelStorei(GL11.GL_UNPACK_ALIGNMENT,4);}finally{MemoryUtil.memFree(b);}
        GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL11.GL_TEXTURE_MIN_FILTER,GL11.GL_LINEAR);GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL11.GL_TEXTURE_MAG_FILTER,GL11.GL_LINEAR);
        GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL12.GL_TEXTURE_MAX_LEVEL,0);
        GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL33.GL_TEXTURE_SWIZZLE_R,GL11.GL_ONE);GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL33.GL_TEXTURE_SWIZZLE_G,GL11.GL_ONE);
        GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL33.GL_TEXTURE_SWIZZLE_B,GL11.GL_ONE);GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL33.GL_TEXTURE_SWIZZLE_A,GL11.GL_RED);
    }
    /** After the window changed its size, or when the page is full. */
    static void forget(){glyphs.clear();x=y=1;row=0;if(page!=0){com.mojang.blaze3d.platform.GlStateManager._deleteTexture(page);page=0;}}
}

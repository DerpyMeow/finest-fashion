package dev.finestfashion;

import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.Minecraft;
import org.lwjgl.opengl.*;

/** A picture of its own with smooth edges. The finished image is copied to the window or to a page of portraits. */
final class Easel {
    private int frame,color,depth;int w,h;private int samples;
    /** Begins a picture. The caller restores the window with done(). */
    boolean open(int w,int h,int wish,float r,float g,float b,float a){
        int most=GL11.glGetInteger(GL30.GL_MAX_SAMPLES);int n=Math.min(wish,most);
        if(frame==0||w!=this.w||h!=this.h||n!=samples){
            close();this.w=w;this.h=h;samples=n;
            frame=GL30.glGenFramebuffers();color=GL30.glGenRenderbuffers();depth=GL30.glGenRenderbuffers();
            GL30.glBindRenderbuffer(GL30.GL_RENDERBUFFER,color);GL30.glRenderbufferStorageMultisample(GL30.GL_RENDERBUFFER,n,GL11.GL_RGBA8,w,h);
            GL30.glBindRenderbuffer(GL30.GL_RENDERBUFFER,depth);GL30.glRenderbufferStorageMultisample(GL30.GL_RENDERBUFFER,n,GL14.GL_DEPTH_COMPONENT24,w,h);GL30.glBindRenderbuffer(GL30.GL_RENDERBUFFER,0);
            GlStateManager._glBindFramebuffer(GL30.GL_FRAMEBUFFER,frame);
            GL30.glFramebufferRenderbuffer(GL30.GL_FRAMEBUFFER,GL30.GL_COLOR_ATTACHMENT0,GL30.GL_RENDERBUFFER,color);GL30.glFramebufferRenderbuffer(GL30.GL_FRAMEBUFFER,GL30.GL_DEPTH_ATTACHMENT,GL30.GL_RENDERBUFFER,depth);
            if(GL30.glCheckFramebufferStatus(GL30.GL_FRAMEBUFFER)!=GL30.GL_FRAMEBUFFER_COMPLETE){close();window();return false;}
        }
        GlStateManager._glBindFramebuffer(GL30.GL_FRAMEBUFFER,frame);RenderSystem.viewport(0,0,w,h);RenderSystem.disableScissor();RenderSystem.colorMask(true,true,true,true);RenderSystem.depthMask(true);
        RenderSystem.clearColor(r,g,b,a);RenderSystem.clearDepth(1);RenderSystem.clear(GL11.GL_COLOR_BUFFER_BIT|GL11.GL_DEPTH_BUFFER_BIT,false);return true;
    }
    /** Copies the picture into another frame of the same size. */
    void onto(int target){
        GlStateManager._glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER,frame);GlStateManager._glBindFramebuffer(GL30.GL_DRAW_FRAMEBUFFER,target);
        GL30.glBlitFramebuffer(0,0,w,h,0,0,w,h,GL11.GL_COLOR_BUFFER_BIT,GL11.GL_NEAREST);
    }
    /** The finished picture as a texture, for the mirror. */
    int page;private int sheet;
    boolean print(){
        if(page==0){
            page=com.mojang.blaze3d.platform.TextureUtil.generateTextureId();RenderSystem.bindTexture(page);GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL11.GL_TEXTURE_MIN_FILTER,GL11.GL_LINEAR);GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL11.GL_TEXTURE_MAG_FILTER,GL11.GL_LINEAR);
            GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL11.GL_TEXTURE_WRAP_S,GL12.GL_CLAMP_TO_EDGE);GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL11.GL_TEXTURE_WRAP_T,GL12.GL_CLAMP_TO_EDGE);GL11.glTexImage2D(GL11.GL_TEXTURE_2D,0,GL11.GL_RGBA8,w,h,0,GL11.GL_RGBA,GL11.GL_UNSIGNED_BYTE,(java.nio.ByteBuffer)null);
            sheet=GL30.glGenFramebuffers();GlStateManager._glBindFramebuffer(GL30.GL_FRAMEBUFFER,sheet);GL30.glFramebufferTexture2D(GL30.GL_FRAMEBUFFER,GL30.GL_COLOR_ATTACHMENT0,GL11.GL_TEXTURE_2D,page,0);
            if(GL30.glCheckFramebufferStatus(GL30.GL_FRAMEBUFFER)!=GL30.GL_FRAMEBUFFER_COMPLETE){close();window();return false;}
        }
        onto(sheet);window();return true;
    }
    /** Back to the window of the game. */
    static void window(){Minecraft.m_91087_().m_91385_().m_83947_(true);}
    void close(){
        if(frame!=0){GL30.glDeleteFramebuffers(frame);GL30.glDeleteRenderbuffers(color);GL30.glDeleteRenderbuffers(depth);}
        if(page!=0){com.mojang.blaze3d.platform.TextureUtil.releaseTextureId(page);GL30.glDeleteFramebuffers(sheet);}
        frame=color=depth=w=h=page=sheet=0;
    }
}

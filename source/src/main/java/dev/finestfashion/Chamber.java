package dev.finestfashion;

import java.io.*;
import java.nio.*;
import java.util.*;
import java.util.concurrent.*;
import com.mojang.blaze3d.platform.*;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.*;
import org.joml.*;
import org.lwjgl.opengl.*;
import org.lwjgl.system.MemoryUtil;
import java.lang.Math;

/**
 * The dressing chamber, a room that exists only on the screen. library/generators/salon.py models it and lights it in advance.
 * Here the camera moves, candles flicker and the lady is drawn into it. The world is never touched.
 */
final class Chamber {
    static ShaderInstance shader;
    private record Data(ByteBuffer points,ByteBuffer quads,int count,NativeImage picture){}
    private static Future<Data> load;
    private static int array,vertices,indices,picture,opaque,flames;private static long flameStart;
    private static boolean broken;
    static final Easel easel=new Easel();

    /** Starts reading. The files are read beside the game. */
    static void prepare(){if(load==null&&array==0&&!broken)load=ForkJoinPool.commonPool().submit(Chamber::read);}
    private static Data read()throws IOException{
        try(var in=Chamber.class.getResourceAsStream("/assets/finest_fashion/salon/salon.bin");var png=Chamber.class.getResourceAsStream("/assets/finest_fashion/salon/salon.png")){
            if(in==null||png==null)throw new FileNotFoundException("salon");
            byte[] b=in.readAllBytes();ByteBuffer d=ByteBuffer.wrap(b).order(ByteOrder.LITTLE_ENDIAN);
            if(d.getInt()!=0x31534646)throw new IOException("Unknown salon");
            int n=d.getInt(),q=d.getInt();ByteBuffer v=MemoryUtil.memAlloc(n*32);v.put(b,12,n*32).flip();
            // Two triangles per quad. Flames come last, they are drawn over everything else.
            ByteBuffer e=MemoryUtil.memAlloc(q*24);int at=12+n*32,count=0;
            for(int pass=0;pass<2;pass++){
                for(int i=0;i<q;i++){int a=d.getInt(at+i*16),x=d.getInt(at+i*16+4),y=d.getInt(at+i*16+8),z=d.getInt(at+i*16+12);boolean flame=d.getShort(12+a*32+24)>>5==5;if(flame!=(pass==1))continue;e.putInt(a).putInt(x).putInt(y).putInt(a).putInt(y).putInt(z);}
                if(pass==0)count=e.position()/4;
            }
            e.flip();return new Data(v,e,count,NativeImage.m_85058_(png));
        }
    }
    static boolean ready(){
        if(array!=0)return true;
        prepare();if(broken||load==null||!load.isDone()||shader==null)return false;
        try{
            Data d=load.get();load=null;
            array=GL30.glGenVertexArrays();vertices=GL15.glGenBuffers();indices=GL15.glGenBuffers();
            GlStateManager._glBindVertexArray(array);GlStateManager._glBindBuffer(GL15.GL_ARRAY_BUFFER,vertices);GL15.glBufferData(GL15.GL_ARRAY_BUFFER,d.points,GL15.GL_STATIC_DRAW);
            // Written out here, because shader packs exchange the game's own layout for a longer one.
            GL20.glVertexAttribPointer(0,3,GL11.GL_FLOAT,false,32,0);GL20.glVertexAttribPointer(1,4,GL11.GL_UNSIGNED_BYTE,true,32,12);GL20.glVertexAttribPointer(2,2,GL11.GL_FLOAT,false,32,16);
            GL30.glVertexAttribIPointer(3,2,GL11.GL_SHORT,32,24);GL20.glVertexAttribPointer(4,3,GL11.GL_BYTE,true,32,28);for(int i=0;i<5;i++)GL20.glEnableVertexAttribArray(i);
            GlStateManager._glBindBuffer(GL15.GL_ELEMENT_ARRAY_BUFFER,indices);GL15.glBufferData(GL15.GL_ELEMENT_ARRAY_BUFFER,d.quads,GL15.GL_STATIC_DRAW);
            opaque=d.count;flames=d.quads.remaining()/4-opaque;flameStart=opaque*4L;
            GlStateManager._glBindVertexArray(0);BufferUploader.m_231208_();MemoryUtil.memFree(d.points);MemoryUtil.memFree(d.quads);
            try(d.picture){picture=Brush.picture(d.picture,4);}
            return true;
        }catch(Exception e){broken=true;System.err.println("Finest Fashion: the dressing chamber is unavailable, "+e);return false;}
    }
    static boolean failed(){return broken||shader==null;}
    static void close(){
        if(array!=0){GL30.glDeleteVertexArrays(array);GL15.glDeleteBuffers(vertices);GL15.glDeleteBuffers(indices);TextureUtil.releaseTextureId(picture);}
        array=vertices=indices=picture=0;easel.close();
    }

    // ------------------------------------------------------------------ light of the day
    /** day, hearth, wax, air, sky, color of the light on the lady, strength of the sunbeams. */
    private static final float[][] MOODS={
        {1.42f,1.24f,.98f, .85f,.40f,.16f, .60f,.41f,.21f, .165f,.146f,.122f, 1.05f,.98f,.86f, .94f,.91f,.87f, 1},
        {.045f,.065f,.115f, 1.35f,.62f,.24f, 1.42f,.92f,.46f, .042f,.040f,.050f, .10f,.14f,.26f, 1.0f,.90f,.76f, 0},
        {.92f,.50f,.42f, .95f,.44f,.18f, .80f,.52f,.28f, .085f,.066f,.074f, 1.05f,.58f,.48f, .97f,.88f,.84f, .75f},
        {.80f,.80f,.80f, .34f,.32f,.30f, .52f,.51f,.50f, .20f,.20f,.20f, .92f,.93f,.95f, .95f,.95f,.95f, .25f}};
    private static final float[] now=MOODS[0].clone();private static long last;
    /** Skips the slow change, for the first picture. */
    static void set(int light){System.arraycopy(MOODS[light],0,now,0,now.length);}

    // ------------------------------------------------------------------ the camera
    static final class View {
        float yaw,pitch=4,far=4.25f,high=1.02f,side;
        float ayaw,apitch=4,afar=4.25f,ahigh=1.02f,aside;
        void aim(float yaw,float pitch,float far,float high){
            // The short way round.
            while(yaw-ayaw>180)ayaw+=360;while(yaw-ayaw<-180)ayaw-=360;this.yaw=yaw;this.pitch=pitch;this.far=far;this.high=high;side=0;}
        void turn(float x,float y){yaw+=x;pitch=clamp(pitch+y,-14,62);}
        void move(float x,float y){side=clamp(side+x,-.7f,.7f);high=clamp(high+y,.10f,2.05f);}
        void zoom(float f){float old=far;far=clamp(far*f,.62f,4.9f);
            // Closer means nearer to her face, unless something else was chosen before.
            if(f<1&&high>.75f)high+=(1.62f-high)*(1-far/old)*1.15f;else if(f>1)high+=(1.02f-high)*clamp((far/old-1)*1.6f,0,1);}
        void follow(float t){float a=1-(float)Math.exp(-t*9);ayaw+=(yaw-ayaw)*a;apitch+=(pitch-apitch)*a;afar+=(far-afar)*a;ahigh+=(high-ahigh)*a;aside+=(side-aside)*a;}
        void jump(){ayaw=yaw;apitch=pitch;afar=far;ahigh=high;aside=side;}
    }
    private static float clamp(float v,float lo,float hi){return Math.max(lo,Math.min(hi,v));}
    private static final Matrix4f eyeSpace=new Matrix4f(),lens=new Matrix4f();private static final Vector3f eye=new Vector3f();

    /** Paints the room and the lady into the window. */
    static void paint(View c,Figure lady,float partial,int light,boolean ambience,float dim){
        var mc=Minecraft.m_91087_();var window=mc.m_91385_();
        long t=System.nanoTime();float step=last==0?.016f:Math.min(.1f,(t-last)/1e9f);last=t;c.follow(step);
        float blend=1-(float)Math.exp(-step*2.2f);for(int i=0;i<now.length;i++)now[i]+=(MOODS[light][i]-now[i])*blend;
        float clock=(float)(t/1e9%3600);
        double yaw=Math.toRadians(c.ayaw),pitch=Math.toRadians(c.apitch);float cp=(float)Math.cos(pitch);
        float sx=(float)Math.cos(yaw),sz=-(float)Math.sin(yaw);
        Vector3f aim=new Vector3f(c.aside*sx,c.ahigh,c.aside*sz);
        eye.set(aim.x+(float)Math.sin(yaw)*cp*c.afar,aim.y+(float)Math.sin(pitch)*c.afar,aim.z+(float)Math.cos(yaw)*cp*c.afar);
        // Walls and furniture stay in front of the lens.
        eye.x=clamp(eye.x,-3.55f,3.35f);eye.y=clamp(eye.y,-.06f,3.0f);eye.z=clamp(eye.z,-3.65f,4.32f);
        if(eye.distance(aim)<.45f)eye.sub(aim).normalize(.45f).add(aim);
        eyeSpace.identity().lookAt(eye,aim,new Vector3f(0,1,0));
        lens.identity().perspective((float)Math.toRadians(38),window.f_83915_/(float)window.f_83916_,.05f,30);
        RenderSystem.enableDepthTest();RenderSystem.depthFunc(GL11.GL_LEQUAL);RenderSystem.disableBlend();RenderSystem.disableCull();
        boolean own=easel.open(window.f_83915_,window.f_83916_,Taste.quality==0?8:Taste.quality==1?4:0,.05f,.035f,.03f,1);
        if(!own)window.m_83954_(false);
        if(!own)window.m_83947_(true);
        // The room.
        float gutter=1+.05f*(float)Math.sin(clock*9.1)+.04f*(float)Math.sin(clock*13.7+1)+.03f*(float)Math.sin(clock*23.3),wax=1+.018f*(float)Math.sin(clock*6.3)+.014f*(float)Math.sin(clock*11.9);
        if(!ambience)gutter=wax=1;
        shader.m_173350_("Sampler0",picture);
        shader.m_173356_("ModelViewMat").m_5679_(eyeSpace);shader.m_173356_("ProjMat").m_5679_(lens);shader.m_173356_("Eye").m_5889_(eye.x,eye.y,eye.z);shader.m_173356_("Clock").m_5985_(ambience?clock:0f);
        shader.m_173356_("Day").m_5889_(now[0],now[1],now[2]);shader.m_173356_("Hearth").m_5889_(now[3]*gutter,now[4]*gutter,now[5]*gutter);shader.m_173356_("Wax").m_5889_(now[6]*wax,now[7]*wax,now[8]*wax);
        shader.m_173356_("Air").m_5889_(now[9],now[10],now[11]);shader.m_173356_("Sky").m_5889_(now[12],now[13],now[14]);
        shader.m_173363_();GlStateManager._glBindVertexArray(array);GL11.glDrawElements(GL11.GL_TRIANGLES,opaque,GL11.GL_UNSIGNED_INT,0);
        RenderSystem.enableBlend();
        // The lady.
        GlStateManager._glBindVertexArray(0);shader.m_173362_();BufferUploader.m_231208_();
        RenderSystem.backupProjectionMatrix();RenderSystem.setProjectionMatrix(lens,VertexSorting.f_276450_);
        var stack=RenderSystem.getModelViewStack();stack.m_85836_();stack.m_166856_();RenderSystem.applyModelViewMatrix();
        Matrix3f turn=new Matrix3f(eyeSpace);Matrix3f back=new Matrix3f(RenderSystem.getInverseViewRotationMatrix());RenderSystem.setInverseViewRotationMatrix(new Matrix3f(turn).transpose());
        float fog0=RenderSystem.getShaderFogStart(),fog1=RenderSystem.getShaderFogEnd();RenderSystem.setShaderFogStart(1e6f);RenderSystem.setShaderFogEnd(2e6f);
        try{
            glow(lady.act==Figure.LEAP?.6f:.95f);
            // Somebody holds a lamp beside whoever looks at her, so her back is as well lit as her face.
            Quaternionf beside=new Quaternionf().rotationY((float)yaw*.88f);
            RenderSystem.setShaderLights(turn.transform(beside.transform(new Vector3f(-.42f,.46f,.78f).normalize())),turn.transform(beside.transform(new Vector3f(.92f,.22f,-.12f).normalize())));
            RenderSystem.setShaderColor(now[15],now[16],now[17],1);
            var pose=new PoseStack();pose.m_85850_().m_252922_().mul(eyeSpace);pose.m_85850_().m_252943_().mul(turn);
            pose.m_252880_(0,.013f,0);
            var buffers=mc.m_91269_().m_110104_();Weave.indoors=true;
            try{lady.draw(pose,buffers,15728880,partial);buffers.m_109911_();}finally{Weave.indoors=false;}
            RenderSystem.setShaderColor(1,1,1,1);
            // Fire over everything, then light that hangs in the air.
            RenderSystem.enableDepthTest();RenderSystem.depthMask(false);RenderSystem.enableBlend();RenderSystem.disableCull();
            shader.m_173363_();RenderSystem.enableBlend();RenderSystem.blendFunc(GL11.GL_ONE,GL11.GL_ONE);GlStateManager._glBindVertexArray(array);GL11.glDrawElements(GL11.GL_TRIANGLES,flames,GL11.GL_UNSIGNED_INT,flameStart);
            GlStateManager._glBindVertexArray(0);shader.m_173362_();BufferUploader.m_231208_();
            if(ambience)air(clock);
        }finally{
            RenderSystem.defaultBlendFunc();RenderSystem.depthMask(true);RenderSystem.enableCull();RenderSystem.setShaderFogStart(fog0);RenderSystem.setShaderFogEnd(fog1);RenderSystem.setInverseViewRotationMatrix(back);
            stack.m_85849_();RenderSystem.applyModelViewMatrix();RenderSystem.restoreProjectionMatrix();RenderSystem.setShaderColor(1,1,1,1);Lighting.m_84931_();
        }
        if(own)easel.onto(window.f_83920_);
        window.m_83947_(true);RenderSystem.clear(GL11.GL_DEPTH_BUFFER_BIT,false);
    }
    private static void corner(BufferBuilder b,float x,float y,float z,float u,float v,float r,float g,float bl,float a){b.m_5483_(eyeSpace.m00()*x+eyeSpace.m10()*y+eyeSpace.m20()*z+eyeSpace.m30(),eyeSpace.m01()*x+eyeSpace.m11()*y+eyeSpace.m21()*z+eyeSpace.m31(),eyeSpace.m02()*x+eyeSpace.m12()*y+eyeSpace.m22()*z+eyeSpace.m32()).m_7421_(u,v).m_85950_(r,g,bl,a).m_5752_();}
    /** The gown darkens the rug it stands on. */
    private static void glow(float size){
        var p=Brush.piece("shadow");if(p==null)return;
        RenderSystem.enableBlend();RenderSystem.defaultBlendFunc();RenderSystem.depthMask(false);RenderSystem.disableCull();
        BufferBuilder b=Brush.sprites();for(int i=0;i<2;i++){float r=size*(i==0?1.05f:.62f),y=.0145f;float a=i==0?.42f:.40f;corner(b,-r,y,-r,p.u0(),p.v0(),.07f,.03f,.02f,a);corner(b,-r,y,r,p.u0(),p.v1(),.07f,.03f,.02f,a);corner(b,r,y,r,p.u1(),p.v1(),.07f,.03f,.02f,a);corner(b,r,y,-r,p.u1(),p.v0(),.07f,.03f,.02f,a);}
        Brush.show(b);RenderSystem.depthMask(true);
    }
    /** Shafts of sunlight and dust that drifts through them, halos round the candles. */
    private static void air(float clock){
        var p=Brush.piece("glow");var w=Brush.piece("white");if(p==null)return;
        RenderSystem.blendFunc(GL11.GL_SRC_ALPHA,GL11.GL_ONE);BufferBuilder b=Brush.sprites();
        float sun=now[18],r=now[12],g=now[13],l=now[14];float u=(w.u0()+w.u1())/2,v=(w.v0()+w.v1())/2;
        float dx=.34f,dy=-.62f,dz=.86f;
        if(sun>.02f)for(int s=-1;s<=1;s+=2)for(int i=0;i<9;i++){
            float x=s*2.35f+(i-4)*.115f,k=.017f*sun*(1-.13f*Math.abs(i-4))*(1+.25f*(float)Math.sin(clock*.23+i*1.7+s));
            for(int j=0;j<6;j++){float a=j*.75f,c=a+.75f,fa=k*(1-j/6f),fc=k*(1-(j+1)/6f);
                corner(b,x+dx*a,2.95f+dy*a,-4.75f+dz*a,u,v,r,g,l,fa);corner(b,x+dx*a,1.0f+dy*a,-4.75f+dz*a,u,v,r,g,l,fa*.8f);corner(b,x+dx*c,1.0f+dy*c,-4.75f+dz*c,u,v,r,g,l,fc*.8f);corner(b,x+dx*c,2.95f+dy*c,-4.75f+dz*c,u,v,r,g,l,fc);}
        }
        Vector3f right=new Vector3f(eyeSpace.m00(),eyeSpace.m10(),eyeSpace.m20()),up=new Vector3f(eyeSpace.m01(),eyeSpace.m11(),eyeSpace.m21());
        for(int i=0;i<110;i++){
            float a=i*2.399f,q=(i*.6180339f)%1,h=(i*.7548776f)%1,x=-3.4f+6.8f*q+.35f*(float)Math.sin(clock*.11+a),y=.1f+((h*2.9f+clock*(.010f+.012f*q))%2.9f),z=-3.6f+6.4f*((i*.5698402f)%1)+.35f*(float)Math.cos(clock*.09+a*1.3);
            float e=.0055f+.0045f*h,f=(.20f+.35f*sun)*(.55f+.45f*(float)Math.sin(clock*.6+a*3));
            sprite(b,p,right,up,x,y,z,e,1,.88f,.66f,f);
        }
        float wax=(now[6]+now[7])*.055f;
        for(int i=0;i<8;i++){double a=Math.PI*2*i/8;sprite(b,p,right,up,.62f*(float)Math.sin(a),3.27f,-1.55f+.62f*(float)Math.cos(a),.19f,1,.72f,.38f,wax);}
        sprite(b,p,right,up,4.25f,.35f,.1f,1.15f,1,.50f,.20f,now[3]*.12f*(1+.08f*(float)Math.sin(clock*9.1)));
        Brush.show(b);
    }
    private static void sprite(BufferBuilder b,Brush.Piece p,Vector3f right,Vector3f up,float x,float y,float z,float e,float r,float g,float l,float a){
        a=clamp(a,0,1);float rx=right.x*e,ry=right.y*e,rz=right.z*e,ux=up.x*e,uy=up.y*e,uz=up.z*e;
        corner(b,x-rx+ux,y-ry+uy,z-rz+uz,p.u0(),p.v0(),r,g,l,a);corner(b,x-rx-ux,y-ry-uy,z-rz-uz,p.u0(),p.v1(),r,g,l,a);corner(b,x+rx-ux,y+ry-uy,z+rz-uz,p.u1(),p.v1(),r,g,l,a);corner(b,x+rx+ux,y+ry+uy,z+rz+uz,p.u1(),p.v0(),r,g,l,a);
    }
}

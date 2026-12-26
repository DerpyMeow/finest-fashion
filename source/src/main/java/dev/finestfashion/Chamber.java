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
    /** Quads that belong together. Props can be walked round, so they thin out when they stand in the way. */
    record Group(int id,int from,int count,float x,float y,float z,float r){}
    /** A hook with a gown. top: height of its shoulders. */
    record Hook(String outfit,int from,int count,float x,float top,float z,float yaw,int prop){}
    private record Data(ByteBuffer points,ByteBuffer quads,List<Group> groups,NativeImage picture,ByteBuffer cloth,ByteBuffer seams,List<Hook> hooks,NativeImage gowns,float[] glass){}
    private static List<Group> groups=List.of();static List<Hook> hooks=List.of();private static float[] glass={0,0,0};
    private static int rackArray,rackPoints,rackQuads,gowns;
    private static Future<Data> load;
    private static int array,vertices,indices,picture;
    private static boolean broken;
    static final Easel easel=new Easel();

    /** Starts reading. The files are read beside the game. */
    static void prepare(){if(load==null&&array==0&&!broken)load=ForkJoinPool.commonPool().submit(Chamber::read);}
    private static Data read()throws IOException{
        try(var in=Chamber.class.getResourceAsStream("/assets/finest_fashion/salon/salon.bin");var png=Chamber.class.getResourceAsStream("/assets/finest_fashion/salon/salon.png");var robes=Chamber.class.getResourceAsStream("/assets/finest_fashion/salon/racks.bin");var cloth=Chamber.class.getResourceAsStream("/assets/finest_fashion/salon/racks.png")){
            if(in==null||png==null||robes==null||cloth==null)throw new FileNotFoundException("salon");
            byte[] b=in.readAllBytes();ByteBuffer d=ByteBuffer.wrap(b).order(ByteOrder.LITTLE_ENDIAN);
            if(d.getInt()!=0x32534646)throw new IOException("Unknown salon");
            int n=d.getInt(),q=d.getInt(),g=d.getInt();float[] glass={d.getFloat(),d.getFloat(),d.getFloat()};var groups=new ArrayList<Group>();
            for(int i=0;i<g;i++)groups.add(new Group(d.getInt(),d.getInt(),d.getInt(),d.getFloat(),d.getFloat(),d.getFloat(),d.getFloat()));
            int at=d.position();ByteBuffer v=MemoryUtil.memAlloc(n*32);v.put(b,at,n*32).flip();ByteBuffer e=triangles(d,at+n*32,q);
            byte[] c=robes.readAllBytes();ByteBuffer r=ByteBuffer.wrap(c).order(ByteOrder.LITTLE_ENDIAN);if(r.getInt()!=0x31524646)throw new IOException("Unknown racks");
            int m=r.getInt(),h=r.getInt(),from=0;var hooks=new ArrayList<Hook>();byte[] name=new byte[16];
            for(int i=0;i<h;i++){r.get(name);int k=r.getInt();hooks.add(new Hook(new String(name,java.nio.charset.StandardCharsets.US_ASCII).trim(),from,k,r.getFloat(),r.getFloat(),r.getFloat(),r.getFloat(),r.getInt()));from+=k;}
            int start=r.position();ByteBuffer rv=MemoryUtil.memAlloc(m*32);rv.put(c,start,m*32).flip();
            return new Data(v,e,List.copyOf(groups),NativeImage.m_85058_(png),rv,triangles(r,start+m*32,from),List.copyOf(hooks),NativeImage.m_85058_(cloth),glass);
        }
    }
    /** Two triangles per quad. */
    private static ByteBuffer triangles(ByteBuffer d,int at,int q){
        ByteBuffer e=MemoryUtil.memAlloc(q*24);for(int i=0;i<q;i++){int a=d.getInt(at+i*16),y=d.getInt(at+i*16+8);e.putInt(a).putInt(d.getInt(at+i*16+4)).putInt(y).putInt(a).putInt(y).putInt(d.getInt(at+i*16+12));}return e.flip();
    }
    private static int[] store(ByteBuffer points,ByteBuffer quads){
        int a=GL30.glGenVertexArrays(),v=GL15.glGenBuffers(),i=GL15.glGenBuffers();
        GlStateManager._glBindVertexArray(a);GlStateManager._glBindBuffer(GL15.GL_ARRAY_BUFFER,v);GL15.glBufferData(GL15.GL_ARRAY_BUFFER,points,GL15.GL_STATIC_DRAW);
        // Written out here, because shader packs exchange the game's own layout for a longer one.
        GL20.glVertexAttribPointer(0,3,GL11.GL_FLOAT,false,32,0);GL20.glVertexAttribPointer(1,4,GL11.GL_UNSIGNED_BYTE,true,32,12);GL20.glVertexAttribPointer(2,2,GL11.GL_FLOAT,false,32,16);
        GL30.glVertexAttribIPointer(3,2,GL11.GL_SHORT,32,24);GL20.glVertexAttribPointer(4,3,GL11.GL_BYTE,true,32,28);for(int k=0;k<5;k++)GL20.glEnableVertexAttribArray(k);
        GlStateManager._glBindBuffer(GL15.GL_ELEMENT_ARRAY_BUFFER,i);GL15.glBufferData(GL15.GL_ELEMENT_ARRAY_BUFFER,quads,GL15.GL_STATIC_DRAW);GlStateManager._glBindVertexArray(0);
        MemoryUtil.memFree(points);MemoryUtil.memFree(quads);return new int[]{a,v,i};
    }
    static boolean ready(){
        if(array!=0)return true;
        prepare();if(broken||load==null||!load.isDone()||shader==null)return false;
        try{
            Data d=load.get();load=null;
            int[] a=store(d.points,d.quads),c=store(d.cloth,d.seams);array=a[0];vertices=a[1];indices=a[2];rackArray=c[0];rackPoints=c[1];rackQuads=c[2];BufferUploader.m_231208_();
            groups=d.groups;hooks=d.hooks;glass=d.glass;
            try(d.picture;d.gowns){picture=Brush.picture(d.picture,4);gowns=Brush.picture(d.gowns,4);}
            return true;
        }catch(Exception e){broken=true;System.err.println("Finest Fashion: the dressing chamber is unavailable, "+e);return false;}
    }
    static boolean failed(){return broken||shader==null;}
    static void close(){
        if(array!=0)for(int[] m:new int[][]{{array,vertices,indices,picture},{rackArray,rackPoints,rackQuads,gowns}}){GL30.glDeleteVertexArrays(m[0]);GL15.glDeleteBuffers(m[1]);GL15.glDeleteBuffers(m[2]);TextureUtil.releaseTextureId(m[3]);}
        array=vertices=indices=picture=rackArray=rackPoints=rackQuads=gowns=0;easel.close();polish.close();
    }

    // ------------------------------------------------------------------ light of the day
    /** day, hearth, wax, air, sky, color of the light on the lady, strength of the sunbeams. */
    private static final float[][] MOODS={
        {2.016f,1.761f,1.392f,0.977f,0.46f,0.184f,0.93f,0.635f,0.326f,0.234f,0.207f,0.173f,1.05f,0.98f,0.86f,0.94f,0.91f,0.87f,1f},
        {0.064f,0.092f,0.163f,1.552f,0.713f,0.276f,2.201f,1.426f,0.713f,0.06f,0.057f,0.071f,0.1f,0.14f,0.26f,1f,0.9f,0.76f,0f},
        {1.306f,0.71f,0.596f,1.092f,0.506f,0.207f,1.24f,0.806f,0.434f,0.121f,0.094f,0.105f,1.05f,0.58f,0.48f,0.97f,0.88f,0.84f,0.75f},
        {1.136f,1.136f,1.136f,0.391f,0.368f,0.345f,0.806f,0.791f,0.775f,0.284f,0.284f,0.284f,0.92f,0.93f,0.95f,0.95f,0.95f,0.95f,0.25f}};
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
        void move(float x,float y){side=clamp(side+x,-.9f,.9f);high=clamp(high+y,.10f,2.05f);}
        void zoom(float f){float old=far;far=clamp(far*f,.62f,5.1f);
            // Closer means nearer to her face, unless something else was chosen before.
            if(f<1&&high>.75f)high+=(1.62f-high)*(1-far/old)*1.15f;else if(f>1)high+=(1.02f-high)*clamp((far/old-1)*1.6f,0,1);}
        void follow(float t){float a=1-(float)Math.exp(-t*9);ayaw+=(yaw-ayaw)*a;apitch+=(pitch-apitch)*a;afar+=(far-afar)*a;ahigh+=(high-ahigh)*a;aside+=(side-aside)*a;}
        void jump(){ayaw=yaw;apitch=pitch;afar=far;ahigh=high;aside=side;}
    }
    private static float clamp(float v,float lo,float hi){return Math.max(lo,Math.min(hi,v));}
    private static final Matrix4f eyeSpace=new Matrix4f(),lens=new Matrix4f();private static final Vector3f eye=new Vector3f();

    /** Paints the room and the lady into the window. */
    static void paint(View c,Figure lady,Stylist maid,float partial,int light,boolean ambience){
        var mc=Minecraft.m_91087_();var window=mc.m_91385_();
        long t=System.nanoTime();float step=last==0?.016f:Math.min(.1f,(t-last)/1e9f);last=t;c.follow(step);
        float blend=1-(float)Math.exp(-step*2.2f);for(int i=0;i<now.length;i++)now[i]+=(MOODS[light][i]-now[i])*blend;
        float clock=(float)(t/1e9%3600);
        double yaw=Math.toRadians(c.ayaw),pitch=Math.toRadians(c.apitch);float cp=(float)Math.cos(pitch);
        float sx=(float)Math.cos(yaw),sz=-(float)Math.sin(yaw);
        Vector3f aim=new Vector3f(c.aside*sx,c.ahigh,c.aside*sz);
        eye.set(aim.x+(float)Math.sin(yaw)*cp*c.afar,aim.y+(float)Math.sin(pitch)*c.afar,aim.z+(float)Math.cos(yaw)*cp*c.afar);
        // Walls and furniture stay in front of the lens.
        eye.x=clamp(eye.x,-5.0f,4.7f);eye.y=clamp(eye.y,-.06f,3.7f);eye.z=clamp(eye.z,-4.7f,5.2f);
        if(eye.distance(aim)<.45f)eye.sub(aim).normalize(.45f).add(aim);
        eyeSpace.identity().lookAt(eye,aim,new Vector3f(0,1,0));
        lens.identity().perspective((float)Math.toRadians(38),window.f_83915_/(float)window.f_83916_,.05f,30);
        // Fire and candles are never quite still.
        float gutter=1+.05f*(float)Math.sin(clock*9.1)+.04f*(float)Math.sin(clock*13.7+1)+.03f*(float)Math.sin(clock*23.3),wax=1+.018f*(float)Math.sin(clock*6.3)+.014f*(float)Math.sin(clock*11.9);
        if(!ambience)gutter=wax=1;
        thin(aim);float tilt=(float)Math.toRadians(glass[2]),nx=(float)Math.sin(tilt),nz=(float)Math.cos(tilt),before=(eye.x-glass[0])*nx+(eye.z-glass[1])*nz;boolean mirrored=false;
        if(before>.08f&&fade[4]>0&&Taste.mirror&&Taste.quality<2&&seen(window.f_83915_/(float)window.f_83916_)){
            // The same room and the same lady, drawn once more from the other side of the glass.
            Vector3f real=new Vector3f(eye);Matrix4f straight=new Matrix4f(eyeSpace);float k=glass[0]*nx+glass[1]*nz;
            eyeSpace.mul(new Matrix4f().reflect(nx,0,nz,-k));eye.sub(new Vector3f(nx,0,nz).mul(2*before));
            float size=Taste.quality==0?.75f:.5f;int w=Math.max(16,(int)(window.f_83915_*size)),h=Math.max(16,(int)(window.f_83916_*size));
            if(polish.open(w,h,4,.05f,.035f,.03f,1)){
                GL11.glFrontFace(GL11.GL_CW);RenderSystem.enableDepthTest();RenderSystem.depthFunc(GL11.GL_LEQUAL);RenderSystem.disableBlend();RenderSystem.disableCull();
                try{pass(lady,maid,partial,clock,gutter,wax,(float)yaw,ambience,new float[]{nx,0,nz,-k-.02f},false);}finally{GL11.glFrontFace(GL11.GL_CCW);}
                mirrored=polish.print();
            }
            eye.set(real);eyeSpace.set(straight);
        }
        RenderSystem.enableDepthTest();RenderSystem.depthFunc(GL11.GL_LEQUAL);RenderSystem.disableBlend();RenderSystem.disableCull();
        boolean own=easel.open(window.f_83915_,window.f_83916_,Taste.quality==0?8:Taste.quality==1?4:0,.05f,.035f,.03f,1);
        if(!own)window.m_83954_(false);
        if(!own)window.m_83947_(true);
        pass(lady,maid,partial,clock,gutter,wax,(float)yaw,ambience,null,mirrored);
        if(own)easel.onto(window.f_83920_);
        window.m_83947_(true);RenderSystem.clear(GL11.GL_DEPTH_BUFFER_BIT,false);
    }
    private static final Easel polish=new Easel();
    /** How solid each prop is, by its number. */
    private static final float[] fade=new float[100];
    /** Props between her and the lens give way. */
    private static void thin(Vector3f aim){
        Arrays.fill(fade,1);float dx=aim.x-eye.x,dz=aim.z-eye.z,l=dx*dx+dz*dz;
        for(Group g:groups){if(g.id==0||g.id>=70)continue;float t=clamp(((g.x-eye.x)*dx+(g.z-eye.z)*dz)/l,0,1),ex=eye.x+dx*t-g.x,ez=eye.z+dz*t-g.z,d=(float)Math.sqrt(ex*ex+ez*ez);if(t<.98f)fade[g.id]=clamp((d-g.r*.62f)/.35f,0,1);}
    }
    /** Whether any corner of the glass is in the picture. */
    private static boolean seen(float wide){
        float tilt=(float)Math.toRadians(glass[2]),tx=(float)Math.cos(tilt),tz=-(float)Math.sin(tilt);int left=0,right=0;
        for(int i=0;i<6;i++){float s=i%3-1;var p=eyeSpace.transformPosition(new Vector3f(glass[0]+tx*s*.45f,i<3?0:1.85f,glass[1]+tz*s*.45f));if(p.z>-.05f)return true;float e=-p.z*.3443f*wide;if(p.x<-e)left++;if(p.x>e)right++;}
        return left<6&&right<6;
    }
    private static void draw(int from,int count){GL11.glDrawElements(GL11.GL_TRIANGLES,count*6,GL11.GL_UNSIGNED_INT,from*24L);}
    private static void set(String name,float... v){var u=shader.m_173356_(name);if(v.length==1)u.m_5985_(v[0]);else if(v.length==2)u.m_7971_(v[0],v[1]);else if(v.length==3)u.m_5889_(v[0],v[1],v[2]);else u.m_5805_(v[0],v[1],v[2],v[3]);}
    /** One picture of everything. clip: the plane of the glass while the reflection is drawn. */
    private static void pass(Figure lady,Stylist maid,float partial,float clock,float gutter,float wax,float yaw,boolean ambience,float[] clip,boolean mirrored){
        var mc=Minecraft.m_91087_();
        // The room.
        shader.m_173350_("Sampler0",picture);if(mirrored)shader.m_173350_("Sampler1",polish.page);else shader.m_173350_("Sampler1",picture);
        if(clip==null)set("Clip",0,0,0,1);else set("Clip",clip);set("Fade",1);set("Glass",0);
        shader.m_173356_("ModelViewMat").m_5679_(eyeSpace);shader.m_173356_("ProjMat").m_5679_(lens);shader.m_173356_("Eye").m_5889_(eye.x,eye.y,eye.z);shader.m_173356_("Clock").m_5985_(ambience?clock:0f);
        shader.m_173356_("Day").m_5889_(now[0],now[1],now[2]);shader.m_173356_("Hearth").m_5889_(now[3]*gutter,now[4]*gutter,now[5]*gutter);shader.m_173356_("Wax").m_5889_(now[6]*wax,now[7]*wax,now[8]*wax);
        shader.m_173356_("Air").m_5889_(now[9],now[10],now[11]);shader.m_173356_("Sky").m_5889_(now[12],now[13],now[14]);
        for(Group g:groups){
            if(g.id>=80||clip!=null&&(g.id==70||g.id==4))continue;float f=g.id==70?fade[4]:fade[g.id];if(f<=0)continue;
            set("Fade",f);if(g.id==70){set("Glass",mirrored?1:0);int[] v=new int[4];GL11.glGetIntegerv(GL11.GL_VIEWPORT,v);set("Frame",v[2],v[3]);}
            shader.m_173363_();GlStateManager._glBindVertexArray(array);draw(g.from,g.count);set("Glass",0);
        }
        // The gowns on their hooks. What she wears and what the stylist carries is missing there.
        shader.m_173350_("Sampler0",gowns);
        for(int p=0;p<8;p++){
            float f=fade[p];if(f<=0)continue;boolean open=false;
            for(Hook h:hooks)if(h.prop==p&&!Stylist.taken(maid,lady,h)){if(!open){set("Fade",f);shader.m_173363_();GlStateManager._glBindVertexArray(rackArray);open=true;}draw(h.from,h.count);}
        }
        set("Fade",1);RenderSystem.enableBlend();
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
            try{lady.draw(pose,buffers,15728880,partial);buffers.m_109911_();if(maid!=null&&maid.present()&&(clip==null||maid.before(clip))){float seen=clip==null?maid.seen(eye,partial):1;if(seen>.02f){RenderSystem.setShaderColor(now[15],now[16],now[17],seen);maid.draw(pose,buffers,partial);buffers.m_109911_();RenderSystem.setShaderColor(now[15],now[16],now[17],1);}}}finally{Weave.indoors=false;}
            if(maid!=null&&maid.present()&&(clip==null?maid.seen(eye,partial)>.5f:maid.before(clip)))maid.extras(partial);
            RenderSystem.setShaderColor(1,1,1,1);
            // Fire over everything, then light that hangs in the air.
            RenderSystem.enableDepthTest();RenderSystem.depthMask(false);RenderSystem.enableBlend();RenderSystem.disableCull();
            shader.m_173350_("Sampler0",picture);shader.m_173363_();RenderSystem.enableBlend();RenderSystem.blendFunc(GL11.GL_ONE,GL11.GL_ONE);GlStateManager._glBindVertexArray(array);for(Group g:groups)if(g.id==80)draw(g.from,g.count);
            GlStateManager._glBindVertexArray(0);shader.m_173362_();BufferUploader.m_231208_();
            if(ambience&&clip==null)air(clock);
        }finally{
            RenderSystem.defaultBlendFunc();RenderSystem.depthMask(true);RenderSystem.enableCull();RenderSystem.setShaderFogStart(fog0);RenderSystem.setShaderFogEnd(fog1);RenderSystem.setInverseViewRotationMatrix(back);
            stack.m_85849_();RenderSystem.applyModelViewMatrix();RenderSystem.restoreProjectionMatrix();RenderSystem.setShaderColor(1,1,1,1);Lighting.m_84931_();
        }
    }
    /** A gown in somebody's hand. It hangs from a point of the picture and is turned like its bearer. */
    static void carried(Hook h,Vector3f hand,float yaw){
        shader.m_173350_("Sampler0",gowns);shader.m_173350_("Sampler1",picture);set("Clip",0,0,0,1);set("Fade",1);
        Matrix4f m=new Matrix4f().translation(hand).mul(new Matrix4f(eyeSpace).setTranslation(0,0,0)).rotateY(yaw).translate(0,-.17f,0).rotateY(-(float)Math.toRadians(h.yaw)).translate(-h.x,-h.top,-h.z);
        shader.m_173356_("ModelViewMat").m_5679_(m);RenderSystem.disableBlend();RenderSystem.disableCull();RenderSystem.enableDepthTest();RenderSystem.depthMask(true);shader.m_173363_();GlStateManager._glBindVertexArray(rackArray);draw(h.from,h.count);
        GlStateManager._glBindVertexArray(0);shader.m_173362_();BufferUploader.m_231208_();shader.m_173356_("ModelViewMat").m_5679_(eyeSpace);RenderSystem.enableBlend();
    }
    /** A length of cloth held up between two hands, in the color that was just chosen. */
    static void sample(Vector3f a,Vector3f z,int color){
        var w=Brush.piece("white");if(w==null)return;RenderSystem.enableDepthTest();RenderSystem.disableCull();RenderSystem.defaultBlendFunc();BufferBuilder b=Brush.sprites();float u=(w.u0()+w.u1())/2,v=(w.v0()+w.v1())/2,r=(color>>16&255)/255f*now[15],g=(color>>8&255)/255f*now[16],l=(color&255)/255f*now[17];
        for(int i=0;i<20;i++)for(int j=0;j<6;j++)for(int k=0;k<4;k++){
            float s=(i+(k==1||k==2?1:0))/20f,t=(j+(k>1?1:0))/6f,fold=(float)Math.cos(s*Math.PI*9),shade=.80f+.16f*fold*(1-.4f*t);Vector3f q=new Vector3f(a).lerp(z,s);q.y-=.06f*4*s*(1-s)*(1-.5f*t)+t*.42f;q.z+=.018f*fold*(.3f+t);b.m_5483_(q.x,q.y,q.z).m_7421_(u,v).m_85950_(r*shade,g*shade,l*shade,1).m_5752_();}
        Brush.show(b);
    }
    /** A narrow ribbon between two points of the picture: the measuring tape. */
    static void tape(Vector3f a,Vector3f z){
        var w=Brush.piece("white");if(w==null)return;RenderSystem.enableDepthTest();RenderSystem.disableCull();RenderSystem.defaultBlendFunc();BufferBuilder b=Brush.sprites();float u=(w.u0()+w.u1())/2,v=(w.v0()+w.v1())/2;Vector3f p=new Vector3f(a);
        for(int i=1;i<=24;i++){float t=i/24f;Vector3f q=new Vector3f(a).lerp(z,t);q.y-=.10f*4*t*(1-t);float g=i%2==0?1:.90f,e=.011f;b.m_5483_(p.x,p.y-e,p.z).m_7421_(u,v).m_85950_(.93f*g,.80f*g,.46f*g,1).m_5752_();b.m_5483_(q.x,q.y-e,q.z).m_7421_(u,v).m_85950_(.93f*g,.80f*g,.46f*g,1).m_5752_();b.m_5483_(q.x,q.y+e,q.z).m_7421_(u,v).m_85950_(.97f*g,.86f*g,.55f*g,1).m_5752_();b.m_5483_(p.x,p.y+e,p.z).m_7421_(u,v).m_85950_(.97f*g,.86f*g,.55f*g,1).m_5752_();p=q;}
        for(int s=0;s<2;s++){Vector3f c=s==0?a:z;float o=s==0?-1:1;b.m_5483_(c.x-.011f,c.y,c.z).m_7421_(u,v).m_85950_(.93f,.80f,.46f,1).m_5752_();b.m_5483_(c.x+.011f,c.y,c.z).m_7421_(u,v).m_85950_(.93f,.80f,.46f,1).m_5752_();b.m_5483_(c.x+.011f+o*.02f,c.y-.17f,c.z).m_7421_(u,v).m_85950_(.85f,.72f,.40f,1).m_5752_();b.m_5483_(c.x-.011f+o*.02f,c.y-.17f,c.z).m_7421_(u,v).m_85950_(.85f,.72f,.40f,1).m_5752_();}
        Brush.show(b);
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
            float x=s*4.05f+(i-4)*.165f,k=.017f*sun*(1-.13f*Math.abs(i-4))*(1+.25f*(float)Math.sin(clock*.23+i*1.7+s));
            for(int j=0;j<7;j++){float a=j*.75f,c=a+.75f,fa=k*(1-j/7f),fc=k*(1-(j+1)/7f);
                corner(b,x+dx*a,3.5f+dy*a,-6.1f+dz*a,u,v,r,g,l,fa);corner(b,x+dx*a,1.1f+dy*a,-6.1f+dz*a,u,v,r,g,l,fa*.8f);corner(b,x+dx*c,1.1f+dy*c,-6.1f+dz*c,u,v,r,g,l,fc*.8f);corner(b,x+dx*c,3.5f+dy*c,-6.1f+dz*c,u,v,r,g,l,fc);}
        }
        Vector3f right=new Vector3f(eyeSpace.m00(),eyeSpace.m10(),eyeSpace.m20()),up=new Vector3f(eyeSpace.m01(),eyeSpace.m11(),eyeSpace.m21());
        for(int i=0;i<150;i++){
            float a=i*2.399f,q=(i*.6180339f)%1,h=(i*.7548776f)%1,x=-4.8f+9.6f*q+.35f*(float)Math.sin(clock*.11+a),y=.1f+((h*2.9f+clock*(.010f+.012f*q))%2.9f),z=-4.8f+9.0f*((i*.5698402f)%1)+.35f*(float)Math.cos(clock*.09+a*1.3);
            float e=.0055f+.0045f*h,f=(.20f+.35f*sun)*(.55f+.45f*(float)Math.sin(clock*.6+a*3));
            sprite(b,p,right,up,x,y,z,e,1,.88f,.66f,f);
        }
        float wax=(now[6]+now[7])*.055f;
        for(int i=0;i<8;i++){double a=Math.PI*2*i/8;sprite(b,p,right,up,.62f*(float)Math.sin(a),3.84f,-1.55f+.62f*(float)Math.cos(a),.19f,1,.72f,.38f,wax);}
        sprite(b,p,right,up,5.65f,.35f,.1f,1.15f,1,.50f,.20f,now[3]*.12f*(1+.08f*(float)Math.sin(clock*9.1)));
        Brush.show(b);
    }
    private static void sprite(BufferBuilder b,Brush.Piece p,Vector3f right,Vector3f up,float x,float y,float z,float e,float r,float g,float l,float a){
        a=clamp(a,0,1);float rx=right.x*e,ry=right.y*e,rz=right.z*e,ux=up.x*e,uy=up.y*e,uz=up.z*e;
        corner(b,x-rx+ux,y-ry+uy,z-rz+uz,p.u0(),p.v0(),r,g,l,a);corner(b,x-rx-ux,y-ry-uy,z-rz-uz,p.u0(),p.v1(),r,g,l,a);corner(b,x+rx-ux,y+ry-uy,z+rz-uz,p.u1(),p.v1(),r,g,l,a);corner(b,x+rx+ux,y+ry+uy,z+rz+uz,p.u1(),p.v0(),r,g,l,a);
    }
}

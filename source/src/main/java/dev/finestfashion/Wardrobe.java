package dev.finestfashion;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.renderer.*;
import net.minecraft.resources.ResourceLocation;
import com.mojang.blaze3d.vertex.PoseStack;
import static dev.finestfashion.FinestFashion.*;
import static java.lang.Math.max;

/** Optional catalog. All resources are compiled into the mod by wardrobe.py. */
final class Wardrobe {
    static final String DIR="/assets/finest_fashion/wardrobe/";
    static final int GRAND=1, HAIR=2, GLOVES=4, OUTER=8, HAT=16, VEIL=32, FAN=64;
    static final KeyMapping hat=new KeyMapping("key.finest_fashion.hat",89,"key.categories.finest_fashion");
    static final KeyMapping veil=new KeyMapping("key.finest_fashion.veil",73,"key.categories.finest_fashion");
    static InputStream read(String path) throws IOException {
        InputStream s=Wardrobe.class.getResourceAsStream(DIR+path);
        if(s==null)throw new IOException("Missing wardrobe resource "+path);
        return new BufferedInputStream(s);
    }
    static String[] names(){
        try(var s=read("index.txt")){
            return new String(s.readAllBytes(), StandardCharsets.US_ASCII).lines().filter(t->!t.isBlank()).toArray(String[]::new);
        }catch(IOException e){throw new UncheckedIOException(e);}
    }
    static final String[] ids=names();
    static final Wardrobe[] entries=new Wardrobe[ids.length];
    static int index=-1,crimsonFlags,crimsonPose;
    static Wardrobe current;
    int flags,pose;
    final int replace;
    final boolean fur,winter;
    boolean capelet;
    final Part[] parts;
    final RenderType solid,transparent;
    final int largest;
    static class Part {
        final int slot,on,off;
        final boolean alpha,twinkle,streamer;
        final Mesh mesh;
        final float stiffness,drag,flex,flutter;
        final Spring arc=new Spring(),swing=new Spring(),turn=new Spring();
        float depth,shift,yaw;
        Part(DataInputStream s)throws IOException{
            int packed=s.readUnsignedByte();
            slot=packed&63;twinkle=(packed&128)!=0;streamer=(packed&64)!=0;
            on=s.readUnsignedByte();off=s.readUnsignedByte();alpha=s.readBoolean();
            float weight=s.readFloat();
            stiffness=s.readFloat()/weight;drag=s.readFloat();flex=s.readFloat();flutter=s.readFloat();
            float start=s.readFloat(),end=s.readFloat();
            mesh=new Mesh(s,slot==16||slot==17||slot==12?0:slot);
            if(slot!=3&&slot!=4){
                for(int i=0;i<mesh.weight.length;i++){
                    float t=ease((16*mesh.v[8*i+1]-start)/(end-start));
                    mesh.weight[i]=flex==0?0:t;
                }
            }
        }
        boolean visible(int state){return (state&on)==on&&(state&off)==0;}
        void reset(){arc.reset();swing.reset();turn.reset();}
        void move(Motion m){
            if(flex==0)return;
            arc.advance(m.back.value/16,stiffness,drag);
            swing.advance(m.side.value/16,stiffness,drag);
            turn.advance(m.skirtTurn.value,stiffness,drag);
        }
        void sample(float f){
            depth=clamp(arc.at(f),-.21f,.43f)*flex;
            shift=clamp(swing.at(f),-.21f,.21f)*flex;
            yaw=clamp(turn.at(f),-.41f,.41f)*flex;
        }
    }
    Wardrobe(String id){
        winter="winter".equals(id);
        if(!id.matches("[a-z][a-z0-9_]{0,39}"))throw new IllegalArgumentException(id);
        try(var in=new DataInputStream(read(id+".bin"))){
            if(in.readInt()!=0x52573031)throw new IOException("Invalid data for "+id);
            replace=in.readInt();flags=in.readUnsignedByte();fur=in.readBoolean();
            parts=new Part[in.readUnsignedShort()];
            int n=0;
            for(int i=0;i<parts.length;i++){
                parts[i]=new Part(in);
                if(parts[i].slot==9)capelet=true;
                n=max(n,parts[i].mesh.weight.length);
            }
            largest=n;
            if(in.read()!=-1)throw new IOException("Trailing data for "+id);
        }catch(IOException e){throw new UncheckedIOException(e);}
        var tex=new ResourceLocation("finest_fashion","wardrobe/"+id+".png");
        solid=RenderType.m_110458_(tex);transparent=RenderType.m_110473_(tex);
    }
    static int state(){
        return (Events.crimsonGrand?GRAND:0)|(Events.crimsonCurls?HAIR:0)|(Events.gloves?GLOVES:0)
            |(Events.crimsonFan?FAN:0)|(current==null?(Events.crimsonStole?OUTER:0):(current.flags&(OUTER|HAT|VEIL)));
    }
    static void apply(int bits,int pose){
        Events.crimsonGrand=(bits&GRAND)!=0; Events.crimsonCurls=(bits&HAIR)!=0;
        Events.gloves=(bits&GLOVES)!=0;Events.crimsonFan=(bits&FAN)!=0;
        Events.crimsonStole=(bits&OUTER)!=0&&(current==null||current.fur);
        Events.crimsonPose=pose;
    }
    static void clear(){
        current=null;index=-1;Arrays.fill(entries,null);
    }
    static void next(){
        if(!Events.crimson){Events.crimson=true;return;}
        if(current==null){crimsonFlags=state();crimsonPose=Events.crimsonPose;}
        else {current.flags=state();current.pose=Events.crimsonPose;}
        if(++index==ids.length){
            index=-1;current=null;apply(crimsonFlags,crimsonPose);Events.crimson=false;
        }else{
            if(entries[index]==null) entries[index]=new Wardrobe(ids[index]);
            current=entries[index];apply(current.flags,current.pose);
        }
    }
    static void outer(){
        if(current==null){if(Events.crimson)Events.crimsonStole=!Events.crimsonStole;else Events.stole=!Events.stole;}
        else {current.flags^=OUTER;Events.crimsonStole=current.fur&&(current.flags&OUTER)!=0;}
    }
    static void keys(){
        while(hat.m_90859_())if(current!=null&&Events.worn)current.flags^=HAT;
        while(veil.m_90859_())if(current!=null&&Events.worn)current.flags^=VEIL;
    }
    boolean replaces(int slot){return (replace&(1<<slot))!=0;}
    RenderType surface(int slot){
        for(Part p:parts)if(p.slot==slot&&p.visible(state()))return p.alpha?transparent:solid;
        return solid;
    }
    Mesh single(int slot,Mesh fallback){
        if(replaces(slot))for(Part p:parts)if(p.slot==slot&&p.visible(state()))return p.mesh;
        return fallback;
    }
    void render(Dress d,int slot,PoseStack.Pose pose,PoseStack.Pose root,MultiBufferSource buffers,int light){
        int state=state();
        boolean hair=slot==1||slot==6||slot==7;
        boolean alternate=hair&&!Events.crimsonCurls&&!replaces(0);
        if(slot!=9&&(!replaces(slot)||alternate)){
            var old=(hair?Dress.silk:Dress.crimsonFabric);
            d.draw(slot,pose,root,buffers.m_6299_(old),light,false);
        }

        for(Part p:parts)if(p.slot==slot&&p.visible(state)){
            d.panel(slot,p.mesh,pose,root,buffers.m_6299_(p.alpha?transparent:solid),light,false,p);
        }
    }
}

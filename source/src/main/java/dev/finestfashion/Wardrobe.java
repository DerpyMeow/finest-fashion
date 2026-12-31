package dev.finestfashion;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import net.minecraft.client.renderer.*;
import com.mojang.blaze3d.vertex.PoseStack;
import static dev.finestfashion.FinestFashion.*;
import static java.lang.Math.max;

/** Optional catalog. All resources are compiled into the mod by wardrobe.py. */
final class Wardrobe {
    static final String DIR="/assets/finest_fashion/wardrobe/";
    /** Costume rope of the seventh look. Drawn between both posed wrists, never from one arm. */
    static final int ROPE=18;
    static final int GRAND=1, HAIR=2, GLOVES=4, OUTER=8, HAT=16, VEIL=32, FAN=64;
    /** One more optional piece, such as the sash of the Sapphire Aristocrat. */
    static final int EXTRA=128;
    /** Outfits that rest in asset-library/unintegrated keep their habits here and in Couturier, so they can come back. New ones name theirs in the library.
     * Wide gowns that share their hand poses and the way long hair clears the bustle. */
    static final Set<String> GOWNS=Catalog.trait("gown",Set.of("sapphire","porcelain","rosempress","reverie","rosarium","nocturne","verdant","mourning",
            "maison","olive","ermine","peony","camellia","glacier","gobelin","chapel","swan","organza")),
        COATS=Catalog.trait("coat",Set.of("woodland","burgundy","sovereign","frost","blossom")),
        /** Rudbeckia wears a style made for the outfit, and her long waves when the hair switch is off. */
        STYLED=Set.of("reverie","verdant","woodland","glacier","chapel");
    static final Events.Press hat=new Events.Press();
    static final Events.Press veil=new Events.Press();
    static final Events.Press extra=new Events.Press();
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
    int replace;
    boolean fur,winter,slim,couture,empress,paired,gala,waves,styled,coat,bouquet;
    /** A close skirt to the floor is cut for heels of this height, in pixels. */
    float cut;
    /** Whose figure the clothes are on. */
    Stature build=Stature.CLASSIC;
    /** The skirt is cut close or short, so the legs carry it. */
    boolean close,trousers,narrow;
    /** Skirts and drapes come from more than one outfit. */
    private boolean mixed;boolean mixed(){return mixed;}Wardrobe mixed(boolean on){mixed=on;return this;}
    private int lining=-1;
    /** A skirt is worn over an underskirt. */
    boolean lined(){
        if(lining<0){boolean in=false,out=false;for(Part p:parts)if((p.slot==5||p.component.equals("skirt"))&&p.visible(flags)){if(p.component.equals("underskirt"))in=true;else out=true;}lining=in&&out?1:0;}
        return lining==1;
    }
    /** Put together from parts of several outfits, or recoloured. Its parts are all worn, whatever the switches say. */
    boolean composed;
    /** The violet lace stole hangs from both elbows. Only a composed look can wear it with another gown. */
    boolean lace;
    /** Cloth of a stole that has a motion of its own, when it is dyed. */
    RenderType stoleCloth;Mesh stoleMesh;
    final String id;
    /** Optional couture poses, remembered with the outfit. */
    boolean walk,hold;
    Part rope;
    /** The handbag, if one is carried. It is drawn by Purse and never one of the parts. */
    Part[] purse;
    /** The umbrella, drawn by Parasol. */
    Part[] parasol;
    boolean capelet;
    /** Whether some of what lies over the arms are sleeves. */
    boolean hangs;
    Part[] parts;
    final RenderType solid,transparent;
    int largest;
    static class Part {
        final int slot,on,off;
        final boolean alpha,twinkle,streamer;
        final Mesh mesh;
        /** The texture it is cut from. */
        RenderType cloth;
        /** Component name, set when an outfit is taken apart. */
        String component="";
        /** Only a face has a second picture for closed eyes. A mask or a hat on the head keeps its own while she blinks. */
        boolean face(){return cloth!=Timber.WOOD.solid&&!component.equals("headwear")&&!component.equals("hair")&&!component.equals("veil")&&!component.equals("earrings");}
        /** Sleeves that hang from the shoulder to the knee. */
        boolean hangs;
        /** A cape that reaches below the elbows. Its back stays behind when the arms go forward. */
        boolean flows;
        /** Which cloth of this piece lies under the others on a seat or a horse, see Mesh.below. 0: none. */
        int low;
        /** Openwork that is cut out, so the skin behind it shows. */
        boolean open;
        /** A dyed face keeps its closed eyes on another place of the page. */
        Mesh shut;RenderType shutCloth;
        float[] fit;
        /** A hand as the player sees it before the camera, and pieces that are not shown there. */
        Mesh fist,near;boolean hidden;
        boolean wrap;
        /** A gloved hand knows the cloth of its glove. */
        Catalog.Cloth palm;
        /** Which piece of a handbag or an umbrella it is. */
        int limb;
        /** Part of a visor. It turns round the temples. */
        boolean hinge;
        /** A collar that stands behind the head and leans back with it. */
        boolean stands;
        final float stiffness,drag,flex,flutter;
        final Spring arc=new Spring(),swing=new Spring(),turn=new Spring();
        float depth,shift,yaw;
        Part(DataInputStream s,boolean tight)throws IOException{
            int packed=s.readUnsignedByte();
            slot=packed&63;twinkle=(packed&128)!=0;streamer=(packed&64)!=0;
            on=s.readUnsignedByte();off=s.readUnsignedByte();alpha=s.readBoolean();
            float weight=s.readFloat();
            stiffness=s.readFloat()/weight;drag=s.readFloat();flex=s.readFloat();flutter=s.readFloat();
            float start=s.readFloat(),end=s.readFloat();
            mesh=new Mesh(s,slot>=16||slot==12?0:slot,tight);
            if(slot!=3&&slot!=4){
                for(int i=0;i<mesh.weight.length;i++){
                    float t=ease((16*mesh.v[8*i+1]-start)/(end-start));
                    mesh.weight[i]=flex==0?0:t;
                }
            }
        }
        /** The same piece on another figure, or with another mesh or cloth. Only the motion is new. */
        Part(Part p,Mesh mesh,RenderType cloth,boolean always){this(p,mesh,cloth,always,p.slot>=13&&p.slot<=15&&always?8:p.slot);}
        Part(Part p,Mesh mesh,RenderType cloth,boolean always,int slot){
            this.slot=slot;on=always?0:p.on;off=always?0:p.off;alpha=p.alpha;twinkle=p.twinkle;streamer=p.streamer;this.mesh=mesh;fit=p.fit;wrap=p.wrap;hinge=p.hinge;stands=p.stands;limb=p.limb;fist=p.fist;near=p.near;hidden=p.hidden;shut=p.shut;shutCloth=p.shutCloth;
            stiffness=p.stiffness;drag=p.drag;flex=p.flex;flutter=p.flutter;this.cloth=cloth;component=p.component;hangs=p.hangs;flows=p.flows;open=p.open;palm=p.palm;low=p.low;
        }
        /** A panel of the two outfits that predate the catalog. motion: mass, stiffness, drag, flex, flutter. */
        Part(int slot,Mesh mesh,int on,int off,boolean alpha,RenderType cloth,String component,float... motion){
            this.slot=slot;this.mesh=mesh;this.on=on;this.off=off;this.alpha=alpha;this.cloth=cloth;this.component=component;twinkle=streamer=false;
            stiffness=motion[1]/motion[0];drag=motion[2];flex=motion[3];flutter=motion[4];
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
        this.id=id;
        winter="winter".equals(id);slim="accused".equals(id);empress="empress".equals(id);paired="couturiere".equals(id);
        waves="porcelain".equals(id);styled=STYLED.contains(id);coat=COATS.contains(id);gala=coat||GOWNS.contains(id);close=Couturier.CLOSE.contains(id);trousers=Couturier.TROUSERS.contains(id);narrow=Couturier.NARROW.contains(id);cut=Couturier.COLUMNS.contains(id)?Couturier.HEELS.get(id):0;bouquet=BOUQUETS.contains(id);coat|=bouquet;
        if(!id.matches("[a-z][a-z0-9_]{0,39}"))throw new IllegalArgumentException(id);
        try(var in=new DataInputStream(read(id+".bin"))){
            int format=in.readInt();if(format!=0x52573031&&format!=0x52573032)throw new IOException("Invalid data for "+id);
            replace=in.readInt();flags=in.readUnsignedByte();
            int style=in.readUnsignedByte();fur=style==1;couture=style==2;
            if(style>2||couture&&flags!=Couture.valid(flags))throw new IOException("Unknown controls for "+id);
            parts=new Part[in.readUnsignedShort()];
            int n=0;
            for(int i=0;i<parts.length;i++){
                parts[i]=new Part(in,format==0x52573032);
                if(parts[i].slot==9)capelet=true;
                if(couture)parts[i].fit=Couture.weights(parts[i]);
                n=max(n,parts[i].mesh.weight.length);
            }
            largest=n;
            Part cord=null;
            for(Part p:parts)if(p.slot==ROPE)cord=p;
            rope=cord;
            if(rope!=null)for(Part p:parts)p.wrap=(p.slot==3||p.slot==4)&&(p.on&OUTER)!=0;
            if(in.read()!=-1)throw new IOException("Trailing data for "+id);
        }catch(IOException e){throw new UncheckedIOException(e);}
        var sheet=Atelier.sheet("wardrobe/"+id+".png",Atelier.letters(id));
        for(Part p:parts)if(p.alpha)sheet.sheer(p.mesh);
        solid=sheet.solid;transparent=sheet.glass;
        var panels=Catalog.entry(id).panels;
        for(int i=0;i<parts.length;i++){parts[i].cloth=parts[i].alpha?transparent:solid;if(i<panels.size()){parts[i].component=panels.get(i).slot();parts[i].open=panels.get(i).piece().contains("_net");if(parts[i].component.equals("umbrella"))parts[i].limb=Parasol.LIMBS.indexOf(panels.get(i).piece());}}
    }
    /** The same outfit for another figure. Meshes and pictures are shared, motion and switches are not. */
    private Wardrobe(Wardrobe w){
        purse=w.purse;parasol=w.parasol;close=w.close;trousers=w.trousers;narrow=w.narrow;mixed=w.mixed;build=w.build;cut=w.cut;id=w.id;replace=w.replace;flags=w.flags;pose=w.pose;fur=w.fur;winter=w.winter;slim=w.slim;couture=w.couture;empress=w.empress;paired=w.paired;gala=w.gala;waves=w.waves;styled=w.styled;coat=w.coat;bouquet=w.bouquet;
        composed=w.composed;lace=w.lace;stoleCloth=w.stoleCloth;stoleMesh=w.stoleMesh;capelet=w.capelet;hangs=w.hangs;solid=w.solid;transparent=w.transparent;largest=w.largest;
        parts=new Part[w.parts.length];Part cord=null;
        for(int i=0;i<parts.length;i++){parts[i]=new Part(w.parts[i],w.parts[i].mesh,w.parts[i].cloth,false);if(w.parts[i]==w.rope)cord=parts[i];}
        rope=cord;patterns=w.patterns;
    }
    /** Stands for the panels that are visible. What is measured on them once holds for every copy that shows the same ones. */
    private Map<Integer,Object> patterns=new java.util.concurrent.ConcurrentHashMap<>();
    Object pattern(){return patterns.computeIfAbsent(flags&~FAN,k->new Object());}
    Wardrobe own(){return new Wardrobe(this);}
    /** An empty stand for a composed look. */
    Wardrobe(List<Part> list,RenderType solid,RenderType transparent){
        id="";composed=true;gala=true;this.solid=solid;this.transparent=transparent;parts=list.toArray(new Part[0]);
        int n=0;for(Part p:parts){n=max(n,p.mesh.weight.length);if(p.slot==9)capelet=true;if(p.slot==ROPE)rope=p;}
        largest=n;replace=-1;
    }
    /** Outfits read from the JAR. They stay as long as memory allows, and every figure shares them. */
    private static final Map<String,java.lang.ref.SoftReference<Wardrobe>> shelf=new HashMap<>();
    static Wardrobe source(String id){
        synchronized(shelf){var r=shelf.get(id);Wardrobe w=r==null?null:r.get();if(w!=null)return w;}
        Wardrobe w=new Wardrobe(id);
        synchronized(shelf){shelf.put(id,new java.lang.ref.SoftReference<>(w));}
        return w;
    }
    static boolean ready(String id){synchronized(shelf){var r=shelf.get(id);return r!=null&&r.get()!=null;}}
    /** Seraphina wears the fur stole in black. */
    static boolean noir(){return Events.crimson&&current!=null&&current.empress;}
    /** She wears the violet lace stole. */
    static boolean lace(){return !Events.crimson||current!=null&&current.lace;}
    static int state(){
        if(current!=null&&current.couture)return current.flags;
        if(current!=null&&current.composed)return current.flags;
        return (Events.crimsonGrand?GRAND:0)|(Events.crimsonCurls?HAIR:0)|(Events.gloves?GLOVES:0)
            |(Events.crimsonFan?FAN:0)|(current==null?(Events.crimsonStole?OUTER:0):(current.flags&(OUTER|HAT|VEIL|EXTRA)));
    }
    static void apply(int bits,int pose){
        // Couture settings stay in their own mask. The shared switches rest at neutral values.
        if(current!=null&&current.couture){bits=HAIR|GLOVES;pose=0;}
        Events.crimsonGrand=(bits&GRAND)!=0; Events.crimsonCurls=(bits&HAIR)!=0;
        Events.gloves=(bits&GLOVES)!=0;Events.crimsonFan=(bits&FAN)!=0;
        Events.crimsonStole=(bits&OUTER)!=0&&(current==null||current.fur);
        Events.crimsonPose=pose;
    }
    static void clear(){
        current=null;index=-1;Arrays.fill(entries,null);
    }
    /** Catalog numbers for the two outfits that predate it. */
    static final int VIOLET=-2,CRIMSON=-1;
    static int worn(){return !Events.crimson?VIOLET:current==null?CRIMSON:index;}
    static void wear(int target){
        // Violet keeps its own settings. The rest share fields, saved on every change.
        if(current==null){crimsonFlags=state();crimsonPose=Events.crimsonPose;}
        else {current.flags=state();current.pose=Events.crimsonPose;}
        if(target<0){
            index=-1;current=null;apply(crimsonFlags,crimsonPose);Events.crimson=target==CRIMSON;
        }else{
            index=target;
            if(entries[index]==null){entries[index]=source(ids[index]).own();}
            current=entries[index];apply(current.flags,current.pose);Events.crimson=true;
        }
    }
    static void next(){wear(worn()+1==ids.length?VIOLET:worn()+1);}
    /** Whether an item exists on the current outfit. */
    static boolean has(int bit){
        if(!Events.crimson)return bit!=GLOVES&&bit!=HAT&&bit!=VEIL&&bit!=EXTRA;
        if(current==null)return bit!=HAT&&bit!=VEIL&&bit!=EXTRA;
        if(current.couture)return true;
        if(bit==HAIR&&current.paired)return false;
        if(bit==HAIR&&!current.replaces(0)||bit==FAN||bit==OUTER&&current.fur)return true;
        for(Part p:current.parts)if(((p.on|p.off)&bit)!=0)return true;
        return false;
    }
    static boolean on(int bit){
        if(Events.crimson&&current!=null&&current.couture)return Couture.on(current,bit);
        if(Events.crimson)return (state()&bit)!=0;
        return switch(bit){case GRAND->Events.grand;case HAIR->Events.firstCurls;case OUTER->Events.stole;case FAN->Events.fan;default->false;};
    }
    static void flip(int bit){
        if(Events.crimson&&current!=null&&current.couture){Couture.flip(current,bit);return;}
        boolean first=!Events.crimson;
        switch(bit){
            case GRAND->{if(first)Events.grand=!Events.grand;else Events.crimsonGrand=!Events.crimsonGrand;}
            case HAIR->{if(current!=null&&current.paired)break;if(first)Events.firstCurls=!Events.firstCurls;else Events.crimsonCurls=!Events.crimsonCurls;}
            case GLOVES->{if(!first)Events.gloves=!Events.gloves;}
            case FAN->{if(first)Events.fan=!Events.fan;else Events.crimsonFan=!Events.crimsonFan;}
            case OUTER->{
                if(first)Events.stole=!Events.stole;
                else if(current==null)Events.crimsonStole=!Events.crimsonStole;
                else {current.flags^=OUTER;Events.crimsonStole=current.fur&&(current.flags&OUTER)!=0;}
            }
            default->{if(current!=null)current.flags^=bit;}
        }
        // Both hands belong to the muff. Taking up the fan puts it away, and the other way round.
        if(current!=null&&current.coat&&!first&&on(bit)){
            if(bit==FAN&&on(OUTER))current.flags&=~OUTER;
            if(bit==OUTER&&on(FAN))Events.crimsonFan=false;
        }
    }
    /** The rope is selected. The pose itself also depends on what the player is doing. */
    static boolean bound(){return Events.crimson&&current!=null&&current.rope!=null&&current.rope.visible(state());}
    /** The hands rest in a fur muff instead of holding a rope. */
    static boolean muff(){return bound()&&current.coat;}
    /** Outfits with flowers for both hands. */
    static final Set<String> BOUQUETS=Set.of("chapel","swan","organza");
    static void nextPose(){
        if(Couture.active()){current.hold=!current.hold;return;}
        if(!Events.wearingFan())return;
        if(Events.crimson)Events.crimsonPose=(Events.crimsonPose+1)%4;else Events.pose=(Events.pose+1)%4;
    }
    static void keys(){
        while(hat.consumeClick())if(Events.worn)flip(HAT);
        while(veil.consumeClick())if(Events.worn)flip(VEIL);
        while(extra.consumeClick())if(Events.worn&&has(EXTRA))flip(EXTRA);
    }
    boolean replaces(int slot){return (replace&(1<<slot))!=0;}
    RenderType surface(int slot){
        for(Part p:parts)if(p.slot==slot&&p.visible(state()))return p.cloth;
        return solid;
    }
    Mesh single(int slot,Mesh fallback){
        if(replaces(slot))for(Part p:parts)if(p.slot==slot&&p.visible(state()))return p.mesh;
        return fallback;
    }
    /** Whether a collar is worn that leans back with the head. */
    boolean standing(){for(Part p:parts)if(p.stands)return true;return false;}
    boolean hair(FinestFashion.Mesh m){for(Part p:parts)if(p.mesh==m)return p.component.equals("hair");return false;}
    /** Long open sleeves swing with the arms. Hair is not laid over them. */
    boolean hangs(FinestFashion.Mesh m){for(Part p:parts)if(p.hangs&&p.mesh==m)return true;return false;}
    boolean stands(FinestFashion.Mesh m){for(Part p:parts)if(p.stands&&p.mesh==m)return true;return false;}
    private float[] girth;
    /** How far the sleeves reach from the middle of the arm, for every pixel from four above the shoulder down to the hand. */
    float[] girth(){
        if(girth!=null)return girth;
        float[] a=new float[16],b=new float[16];
        for(Part p:parts)if(p.slot==3&&!p.hangs&&!p.alpha)for(int j=0;j<p.mesh.v.length;j+=8){int y=Math.round(p.mesh.v[j+1]*16)+4;if(y>=0&&y<16)a[y]=Math.max(a[y],Math.min(3.8f,(float)Math.hypot(p.mesh.v[j]*16-5.95f,p.mesh.v[j+2]*16)));}
        // Above the highest cloth it ends in a slope, so a lock glides on instead of being kinked.
        for(int y=0;y<16;y++)b[y]=Math.max(a[y],Math.max(y>0?a[y-1]*.8f:0,y<15?a[y+1]*.8f:0));
        return girth=b;
    }
    void render(Dress d,int slot,PoseStack.Pose pose,PoseStack.Pose root,MultiBufferSource buffers,int light){
        int state=state();
        boolean hair=slot==1||slot==6||slot==7;
        boolean alternate=hair&&!Events.crimsonCurls&&!replaces(0);
        boolean inherited=!composed&&(!replaces(slot)||alternate);
        // The hat comes with its own updo. Without it she wears the long waves of the crimson look, unchanged.
        if(paired&&hair&&!composed)inherited=(state&HAT)==0;
        // The Porcelain Duchess keeps the approved waves as her first style and adds an updo as the second.
        if(waves&&hair&&!composed)inherited=(state&HAIR)!=0;
        // Later outfits of hers start with a style of their own. The switch brings the approved waves back.
        if(styled&&hair&&!composed)inherited=(state&HAIR)==0;
        if(slot!=9&&inherited){
            var old=(hair?Dress.silk:Dress.crimsonFabric);
            d.draw(slot,pose,root,buffers.m_6299_(old),light,false);
        }

        for(Part p:parts)if(p.slot==slot&&p.visible(state)&&!(p.wrap&&d.tie<=0)){
            d.panel(slot,p.mesh,pose,root,buffers.m_6299_(p.cloth),light,false,p);
        }
    }
}

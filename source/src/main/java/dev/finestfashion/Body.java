package dev.finestfashion;

import java.io.*;
import java.lang.ref.SoftReference;
import java.util.*;
import dev.finestfashion.FinestFashion.Mesh;
import dev.finestfashion.Wardrobe.Part;
import static java.lang.Math.*;

/**
 * The body under every outfit: head with ears and scalp, neck, torso, arms, five-finger hands, hips, legs and feet, with linen and stockings.
 * An outfit used to bring its own patches of skin, a block for a hand and two short posts for legs. They are left away when it is taken apart,
 * and the one connected body from generators/figure.py takes their place. A glove or a stocking is the same limb, a little larger, on the cloth of the outfit.
 */
final class Body {
    private Body(){}
    static final Atelier.Sheet SHEET=Atelier.sheet("wardrobe/figure.png",Atelier.letters("figure"));
    static final int SKIN=0,SCALP=1,NAIL=2,GLOSS=3,PEARL=4,SILK=5,SHEER=6,LINEN=7,LACE=8,RIBBON=9,NET=10,WOOL=11;
    /** Kinds of stockings and nails a look can choose. The first is worn without a choice. */
    static final List<String> HOSIERY=Catalog.OPTIONS.get("hosiery"),NAILS=Catalog.OPTIONS.get("nails");
    static final float ARM=5.95f;
    /** Name for the origin of all these parts. No outfit is called like this. */
    static final String SELF="body";
    private static Map<String,Part> pieces;
    /** One mesh of the body as it was made. */
    static synchronized Part piece(String name){
        if(pieces==null){
            var m=new HashMap<String,Part>();
            try(var in=new DataInputStream(Wardrobe.read("figure.bin"))){
                int format=in.readInt();in.readInt();in.readUnsignedShort();int n=in.readUnsignedShort();var names=Catalog.entry("figure").panels;
                for(int i=0;i<n;i++){Part p=new Part(in,format==0x52573032);p.cloth=SHEET.solid;p.component=SELF;m.put(names.get(i).piece(),p);}
            }catch(IOException e){throw new UncheckedIOException(e);}
            // A hand knows how it closes, and what the player sees of it before the camera.
            for(String s:new String[]{"_l","_r"}){m.get("hand"+s).mesh.hold=m.get("hand"+s+"_hold").mesh.v;m.get("nails"+s).mesh.hold=m.get("nails"+s+"_hold").mesh.v;
                m.get("hand"+s).fist=m.get("fist"+s).mesh;m.get("nails"+s).hidden=true;}
            pieces=m;
        }
        return pieces.get(name);
    }

    // ------------------------------------------------------------------ taking the old patches away
    /** An outfit without its own skin, hands and legs. hose: the cloth its legs were covered with. */
    static final class Kit {final List<Part> parts=new ArrayList<>();Catalog.Cloth hose;}
    private static final Map<String,SoftReference<Kit>> kits=new HashMap<>();
    static Kit kit(String outfit,List<Part> whole){
        synchronized(kits){var r=kits.get(outfit);Kit k=r==null?null:r.get();if(k!=null)return k;}
        Kit k=new Kit();boolean own=Catalog.single(outfit);for(Part p:whole)bared(p,k,own);
        synchronized(kits){kits.put(outfit,new SoftReference<>(k));}
        return k;
    }
    /** own: a piece that belongs to no outfit. Such shoes were made without legs, so whatever reaches up the leg is part of them. */
    private static void bared(Part p,Kit k,boolean own){
        boolean arm=p.slot==3||p.slot==4,limb=arm&&(p.component.equals("sleeves")||p.component.equals("gloves")),leg=!own&&p.slot==12&&p.component.equals("shoes");
        if(p.slot!=1&&p.slot!=2&&!limb&&!leg){k.parts.add(p);return;}
        var s=Composer.sheet(p);Mesh m=p.mesh;float[] v=m.v;int n=m.index.length/4;float cx=p.slot==3?ARM:-ARM;
        var cloth=new Catalog.Cloth[n];float[] high=new float[n];boolean[] hand=new boolean[n];var cover=new HashMap<Catalog.Cloth,Float>();var hose=new HashMap<Catalog.Cloth,Float>();
        for(int q=0;q<n;q++){
            float x=0,y=0,z=0,u=0,w=0;for(int c=0;c<4;c++){int j=m.index[q*4+c]*8;x+=v[j]*4;y+=v[j+1]*4;z+=v[j+2]*4;u+=v[j+3]/4;w+=v[j+4]/4;}
            var c=cloth[q]=Composer.cloth(s,u,w);high[q]=y;char f=c==null?'.':c.fabric();
            if(limb&&f!='k'){hand[q]=y>10.2f&&abs(x-cx)<1.32f&&abs(z)<1.5f&&"mpg".indexOf(f)<0;if(hand[q]&&y>11.05f)cover.merge(c,1f,Float::sum);}
            if(leg&&y<20.4f&&c!=null)hose.merge(c,1f,Float::sum);
        }
        Catalog.Cloth glove=null;float most=8;for(var e:cover.entrySet())if(e.getValue()>most){most=e.getValue();glove=e.getKey();}
        if(!hose.isEmpty()&&k.hose==null)k.hose=Collections.max(hose.entrySet(),Map.Entry.comparingByValue()).getKey();
        // Old stockings that reach into the shoe go as well. A boot has the same cloth at the foot.
        Catalog.Cloth sock=null;if(leg&&!hose.isEmpty()){sock=Collections.max(hose.entrySet(),Map.Entry.comparingByValue()).getKey();int foot=0;for(int q=0;q<n;q++)if(cloth[q]==sock&&high[q]>22.5f)foot++;if(foot>3)sock=null;}
        var keep=new ArrayList<Integer>();
        for(int q=0;q<n;q++){
            boolean skin=cloth[q]!=null&&cloth[q].fabric()=='k';
            if(skin||leg&&(high[q]<20.4f||sock!=null&&cloth[q]==sock)||glove!=null&&hand[q]&&cloth[q]==glove)continue;keep.add(q*4);
        }
        if(keep.size()==n)k.parts.add(p);
        else if(!keep.isEmpty()){Part r=new Part(p,m.only(keep),p.cloth,false);k.parts.add(r);}
        if(glove!=null){
            Part h=piece(p.slot==3?"hand_l":"hand_r");Part r=new Part(p,larger(onto(h.mesh,glove),.045f),p.cloth,false);r.fist=larger(onto(h.fist,glove),.03f);r.palm=glove;k.parts.add(r);
        }
    }
    /** A mesh of the first tile of the body, moved to the place of a cloth on the sheet of an outfit. */
    static Mesh onto(Mesh m,Catalog.Cloth c){
        Mesh r=m.retile(1);int n=c.number();float s=n==Catalog.WHOLE?1:n>=100?.125f:.25f,u0=0,v0=0;
        if(n>=100){int t=(n-100)/4,q=(n-100)%4;u0=t%4*.25f+q%2*.125f;v0=t/4*.25f+q/2*.125f;}else if(n!=Catalog.WHOLE){u0=n%4*.25f;v0=n/4*.25f;}
        for(int j=0;j<r.v.length;j+=8){r.v[j+3]=u0+(r.v[j+3]*4%1)*s;r.v[j+4]=v0+(r.v[j+4]*4%1)*s;}
        return r;
    }
    /** The rounded front of the head for the oldest portrait, whose own flat plate stood off the head. Every feature keeps its place. */
    static Mesh plate(){
        Mesh r=piece("plate").mesh.retile(1);float[] v=r.v;
        for(int j=0;j<v.length;j+=8){v[j+3]=max(.0012f,min(.2488f,.125f+.0328f*16*v[j]));v[j+4]=max(.0012f,min(.2488f,.2513f+.0321f*16*v[j+1]));}
        return r;
    }
    /** Moves every point outwards, in pixels. The closed hand moves with it. */
    static Mesh larger(Mesh m,float by){
        Mesh r=m.retile(1);for(int j=0;j<r.v.length;j+=8)for(int k=0;k<3;k++)r.v[j+k]+=r.v[j+5+k]*by/16;
        if(m.hold!=null){r.hold=m.hold.clone();for(int j=0;j<r.v.length;j+=8)for(int k=0;k<3;k++)r.hold[j+k]+=r.hold[j+5+k]*by/16;}
        return r;
    }

    /** The last pixel of an arm before the hand, or all the rest of it. */
    private static Mesh wrist(Mesh m,boolean end){
        var quads=new ArrayList<Integer>();for(int q=0;q<m.index.length;q+=4){float y=0;for(int k=0;k<4;k++)y+=m.v[m.index[q+k]*8+1]*4;if(y>8.9f==end)quads.add(q);}return m.only(quads);
    }

    // ------------------------------------------------------------------ putting the body in
    /** Outfits that show legs or are cut close. They go without gathered linen below. */
    private static boolean plain(String skirt){return skirt!=null&&Couturier.CLOSE.contains(skirt);}
    /** Adds everything of the body that this look needs. skin: its color. */
    static void wear(Look l,Gear gear,int skin,List<Part> list,Map<Part,String> origin,Set<Dye.Slot> dyes,Map<Part,Boolean> bark){
        // A wooden figure has the same limbs, carved. Its head, and whatever nothing is worn on, is turned in Timber.
        boolean wood=l.wood>0,trunk=!wood||l.source("bodice")!=null,arms=!wood||l.source("sleeves")!=null,legs=!wood||l.source("shoes")!=null;if(wood)skin=0xc49a68;
        var out=new ArrayList<Part>();boolean[] gloved=new boolean[2];Part[] glove=new Part[2];boolean bodice=false,skirt=false,shoes=false;
        for(Part p:list){
            if((p.slot==3||p.slot==4)&&p.mesh.hold!=null&&!p.alpha){gloved[p.slot-3]=true;glove[p.slot-3]=p;}
            bodice|=p.slot==2&&p.component.equals("bodice");skirt|=p.slot==5;shoes|=p.slot==12;
        }
        // Shoes that show the foot stand on it. Armor boots take the place of heels.
        String feet=l.source("shoes");float heel=Couturier.heel(l,gear);
        if(gear.feet()!=null&&feet!=null&&Couturier.HEELS.containsKey(feet)){list.removeIf(p->p.slot==12&&p.component.equals("shoes"));shoes=false;}
        boolean foot=!shoes||Couturier.OPEN.contains(feet);String step=heel<.1f||!shoes?"":heel<1?"_mid":"_high";
        if(trunk)limb(out,dyes,"torso",skin,bark);
        if(!wood){add(out,dyes,"head",SKIN,skin);add(out,dyes,"scalp",l.source("hair")==null?SKIN:SCALP,l.source("hair")==null?skin:roots(l,list));}
        if(arms)for(int i=0;i<2;i++){
            String s=i==0?"_l":"_r";if(!wood&&glove[i]!=null&&glove[i].palm!=null&&glove[i].palm.fabric()!='l'){
                // The glove goes on over the wrist. Otherwise a strip of skin shows between a wide cuff and the hand.
                var c=glove[i].palm;var own=l.piece(glove[i].component);int color=own!=null&&own.dye.containsKey(c.number())?own.dye.get(c.number()):c.color();
                Part arm=piece("arm"+s);out.add(tinted(new Part(arm,wrist(arm.mesh,false),arm.cloth,true),SKIN,skin,dyes));out.add(tinted(new Part(arm,wrist(arm.mesh,true),arm.cloth,true),SILK,color,dyes));continue;
            }
            limb(out,dyes,"arm"+s,skin,bark);if(gloved[i])continue;
            limb(out,dyes,"hand"+s,skin,bark);if(wood)continue;var n=l.piece("nails");String kind=n==null||n.from==null?"natural":n.from;if(kind.equals(Look.NONE))continue;
            int tile=kind.equals("matte")?NAIL:kind.equals("pearl")?PEARL:GLOSS,color=n!=null&&n.dye.containsKey(NAIL)?n.dye.get(NAIL):kind.equals("natural")?mix(skin,0xe0969a,.38f):0xb03a4e;
            add(out,dyes,"nails"+s,tile,color);
        }
        if(!wood&&(!bodice||!skirt))out.add(piece("chemise"));
        String gown=l.source("skirt");boolean close=plain(gown);
        if(!wood){
            // Nobody is bare under a gown: linen closes the body from below, and the legs wear drawers, or fitted ones under what is cut close.
            out.add(piece("briefs"));out.add(piece(!skirt||!close&&!Couturier.SHORT.contains(gown)?"drawers":Couturier.SHORT.contains(gown)?"shorts":"longshorts"));
        }
        var h=l.piece("hosiery");String kind=h==null||h.from==null?null:h.from;boolean bare=Look.NONE.equals(kind)||kind==null&&close&&!Couturier.HOSE.containsKey(gown);
        if(legs){limb(out,dyes,"leg",skin,bark);if(foot)limb(out,dyes,"foot"+step,skin,bark);}
        if(!bare&&legs){
            Integer own=Couturier.HOSE.get(gown);int tile=kind==null?own!=null?SHEER:SILK:switch(kind){case "sheer","pearl"->SHEER;case "net"->NET;case "wool"->WOOL;default->SILK;};
            int color=h!=null&&h.dye.containsKey(SILK)?h.dye.get(SILK):hue(l,kind);
            // Sheer cloth lets the skin show through. That is cheaper and calmer as one mixed color than as a second glass layer.
            if(tile==SHEER)color=mix(skin,color,.55f);
            add(out,dyes,close||tile==SHEER?"tights":"stocking",tile,color);if(foot)add(out,dyes,"stocking_foot"+step,tile,color);
            if("pearl".equals(kind)||kind==null&&Couturier.PEARLED.contains(gown))out.add(piece("studs"));
        }
        for(Part p:out){list.add(p);origin.put(p,SELF);}
    }
    /**
     * Fits the skin under the clothes that lie close to it. Where cloth would be pierced, the skin goes in under it, and where it is covered for good
     * it is left away. Sheer cloth hides nothing. Sleeves bend with their arm and a bodice with its body, so this holds in every pose.
     */
    static void tuck(List<Part> list){
        for(int slot=2;slot<=4;slot++){
            Cast cloth=new Cast();for(Part p:list)if(p.slot==slot&&!p.alpha&&!SELF.equals(p.component)&&!p.open)cloth.add(p.mesh);
            if(cloth.empty())continue;
            for(int i=0;i<list.size();i++){Part p=list.get(i);if(p.slot!=slot||!SELF.equals(p.component)||p.mesh.hold!=null)continue;
                Mesh m=under(p.mesh,cloth,slot!=2);if(m==p.mesh)continue;if(m==null){list.remove(i--);continue;}
                Part q=new Part(p,m,p.cloth,true);list.set(i,q);}
        }
    }
    /** Down to this height the neck is never cut away. Whoever looks past the chin into a high collar would see that nothing is there. */
    private static final float COLLAR=.25f;
    private static final float NEAR=.13f,DEEP=1.05f,OVER=1.7f;
    /** Cloth that stands off the skin by more than this can be looked into. */
    private static final float WIDE=.24f;
    /** arm: a sleeve is open at the hand, so the arm stays in it from the hand up to where the cloth lies close. */
    private static Mesh under(Mesh m,Cast cloth,boolean arm){
        int n=m.weight.length;float[] v=m.v,d=new float[n],gap=new float[n];boolean[] hidden=new boolean[n];boolean any=false;
        for(int i=0,j=0;i<n;i++,j+=8){
            float x=v[j]*16,y=v[j+1]*16,z=v[j+2]*16,nx=v[j+5],ny=v[j+6],nz=v[j+7],t=cloth.first(x,y,z,nx,ny,nz,-DEEP,OVER);
            if(t==Cast.MISS)continue;hidden[i]=true;any=true;gap[i]=t;if(t<NEAR)d[i]=NEAR-t;
        }
        if(!any)return m;
        // Neighbours follow, so the skin sinks in under an edge instead of folding there.
        for(int round=0;round<3;round++){float[] e=d.clone();for(int q=0;q<m.index.length;q+=4)for(int k=0;k<4;k++){int a=m.index[q+k],b=m.index[q+(k+1&3)];float f=.72f*Math.max(d[a],d[b]);if(hidden[a]||round==0)e[a]=Math.max(e[a],f);if(hidden[b]||round==0)e[b]=Math.max(e[b],f);}d=e;}
        // Where a limb is sewn shut two points share one place. They go in equally far, or a slit opens along the front of the neck.
        var twin=new HashMap<Long,Integer>();for(int i=0,j=0;i<n;i++,j+=8){long key=(round(v[j]*32768)&0x1fffffL)<<42|(round(v[j+1]*32768)&0x1fffffL)<<21|round(v[j+2]*32768)&0x1fffffL;Integer o=twin.putIfAbsent(key,i);if(o!=null&&(d[i]>0||d[o]>0))d[i]=d[o]=Math.max(d[i],d[o]);}
        // One row of covered skin stays as a border.
        boolean[] keep=new boolean[n];for(int q=0;q<m.index.length;q+=4){boolean open=false;for(int k=0;k<4;k++)open|=!hidden[m.index[q+k]];if(open)for(int k=0;k<4;k++)keep[m.index[q+k]]=true;}
        if(arm){
            float end=-99;for(int j=1;j<v.length;j+=8)end=Math.max(end,v[j]*16);
            for(int q=0;q<m.index.length;q+=4){boolean last=false;for(int k=0;k<4;k++)last|=v[m.index[q+k]*8+1]*16>end-.3f;if(last)for(int k=0;k<4;k++)keep[m.index[q+k]]=true;}
            for(boolean more=true;more;){more=false;for(int q=0;q<m.index.length;q+=4){int in=0;boolean wide=false;for(int k=0;k<4;k++){int i=m.index[q+k];if(keep[i]){in++;wide|=!hidden[i]||gap[i]>WIDE;}}
                if(wide&&in<4){more=true;for(int k=0;k<4;k++)keep[m.index[q+k]]=true;}}}
        }
        var quads=new ArrayList<Integer>();for(int q=0;q<m.index.length;q+=4){boolean shown=false;for(int k=0;k<4;k++)shown|=keep[m.index[q+k]]||v[m.index[q+k]*8+1]*16<COLLAR;if(shown)quads.add(q);}
        if(quads.isEmpty())return null;
        Mesh r=m.retile(1);for(int i=0,j=0;i<n;i++,j+=8)for(int k=0;k<3;k++)r.v[j+k]-=v[j+5+k]*d[i]/16;
        return r.only(quads);
    }
    /** The color of the stockings before anybody dyes them. */
    static int hue(Look l,String kind){Integer own=Couturier.HOSE.get(l.source("skirt"));return own!=null&&kind==null?own:"net".equals(kind)?0x2a2326:"sheer".equals(kind)||"pearl".equals(kind)?0x3a3033:"wool".equals(kind)?0xd9cdbb:hose(l);}
    /** Whether stockings are worn at all, chosen or as the gown has them. */
    static boolean hosed(Look l){var h=l.piece("hosiery");String kind=h==null||h.from==null?null:h.from,gown=l.source("skirt");return !Look.NONE.equals(kind)&&(kind!=null||!plain(gown)||Couturier.HOSE.containsKey(gown));}
    /** Dark gowns came with dark legs, bright ones with bright legs. The color of the old pair decides. */
    static int hose(Look l){
        String from=l.source("shoes");if(from==null)from=l.mould();var c=kit(from,Composer.whole(from)).hose;
        if(c==null||"lm".indexOf(c.fabric())>=0)return dark(c)?0x2b2426:0xf1e8dc;
        int r=c.color()>>16&255,g=c.color()>>8&255,b=c.color()&255;return max(r,max(g,b))<120?mix(c.color(),0x1c181b,.45f):mix(c.color(),0xf6efe6,.72f);
    }
    private static boolean dark(Catalog.Cloth c){return c!=null&&(c.color()>>16&255)+(c.color()>>8&255)+(c.color()&255)<300;}
    /** The color of the hair that is worn, a little deeper, as it is close to the skin. */
    static int roots(Look l,List<Part> list){
        var hair=new ArrayList<Part>();for(Part p:Composer.pick(l,"hair"))hair.add(p);int color=0x5a4638;
        for(var c:Composer.cloths(hair))if(c.fabric()=='h'){color=c.color();var p=l.piece("hair");if(p!=null&&p.dye.containsKey(c.number()))color=p.dye.get(c.number());break;}
        return mix(color,0x1a1010,.30f);
    }
    static int mix(int a,int b,float f){int r=0;for(int k=0;k<24;k+=8)r|=(int)((a>>k&255)+((b>>k&255)-(a>>k&255))*f+.5f)<<k;return r;}
    /** A piece on one of the tiles of the body, in any color. */
    static Part tinted(Part p,int tile,int color,Set<Dye.Slot> dyes){
        var c=Catalog.entry("figure").cloths.get(tile);Mesh m=onto(p.mesh,c);
        Dye.Slot d=Dye.get(new Dye.Key(SHEET.image.m_135815_(),tile,color,-1,-1,-1,-1,0),c,false);
        Part q=new Part(p,d==null?m:Composer.placed(m,c,d),d==null?SHEET.solid:d.page.sheet.solid,true);
        if(p.fist!=null){Mesh f=onto(p.fist,c);q.fist=d==null?f:Composer.placed(f,c,d);}
        if(d!=null)dyes.add(d);return q;
    }
    /** A piece of skin, or the same piece in wood. */
    private static void limb(List<Part> out,Set<Dye.Slot> dyes,String name,int skin,Map<Part,Boolean> bark){
        if(bark==null){add(out,dyes,name,SKIN,skin);return;}
        Part p=piece(name),q=new Part(p,Timber.carved(p.mesh,p.slot),Timber.WOOD.solid,true);out.add(q);bark.put(q,true);
    }
    private static void add(List<Part> out,Set<Dye.Slot> dyes,String name,int tile,int color){out.add(tinted(piece(name),tile,color,dyes));}
}

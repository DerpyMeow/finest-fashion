package dev.finestfashion;

import java.util.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import dev.finestfashion.FinestFashion.Events;

/** Deliberately plain character and outfit picker. The visual design comes later. */
final class Menu extends Screen {
    static final String[] PEOPLE={"Rudbeckia","Penelope","Seraphina","Anok","Isolde","Rosalie"};
    static final int[] BITS={Wardrobe.GRAND,Wardrobe.HAIR,Wardrobe.GLOVES,Wardrobe.OUTER,Wardrobe.HAT,Wardrobe.VEIL,Wardrobe.FAN,Wardrobe.EXTRA};
    static final String[] ITEMS={"Skirt","Hair","Gloves","Outerwear","Headwear","Veil / pendant","Fan","Sash"};
    /** Name, wearer and labels of one outfit. hair: chosen and not chosen. A null label falls back to the plain one. */
    record Card(int person,String title,String[] hair,String hat,String outer,String veil,String extra){}
    private static Card card(int person,String title,String on,String off,String hat,String outer,String veil,String extra){return new Card(person,title,new String[]{on,off},hat,outer,veil,extra);}
    static final Map<String,Card> CARDS=Map.of(
        "reverie",card(0,"Porcelain Reverie","Pinned curls","Long waves","Hair flowers","Lace wrap","Jewelry",null),
        "rosarium",card(1,"Midnight Rosarium","Swept up","Long waves","Rose comb","Lace wrap","Jewelry",null),
        "nocturne",card(2,"Nocturne Brocade","Dark updo","Long hair","Comb","Lace wrap","Jewelry",null),
        "verdant",card(0,"Verdant Estate","Soft waves","Long waves","White rose","Lace wrap","Jewelry",null),
        "mourning",card(4,"Rosewood Mourning","Rolled curls","Long curls","Bonnet","Lace wrap","Jewelry",null),
        "woodland",card(0,"Woodland Heiress","Low braid","Long waves","Fur cap","Muff","Brooch",null),
        "burgundy",card(1,"Imperial Burgundy","Swept up","Long waves","Hat","Muff","Brooch",null),
        "sovereign",card(2,"Winter Sovereign","Dark updo","Long hair","Hat","Muff","Brooch",null),
        "frost",card(4,"Sapphire Frost","Rolled curls","Long curls","Hat","Muff","Brooch",null),
        "blossom",card(5,"Winter Blossom","Low twist","Long waves","Bonnet","Muff","Brooch",null));
    static String card(Card c,int bit,boolean on){
        String s=on?"ON":"OFF";
        return switch(bit){
            case Wardrobe.GRAND->"Skirt: "+(on?"Grand":"Practical");
            case Wardrobe.HAIR->"Hair: "+c.hair[on?0:1];
            case Wardrobe.HAT->c.hat+": "+s;case Wardrobe.OUTER->c.outer+": "+s;case Wardrobe.VEIL->c.veil+": "+s;
            case Wardrobe.EXTRA->c.extra==null?"Sash: -":c.extra+": "+s;
            default->null;
        };
    }
    private final List<Runnable> updates=new ArrayList<>();
    Menu(){super(Component.m_237113_("Finest Fashion"));}

    static int person(int outfit){
        if(outfit>=0&&CARDS.containsKey(Wardrobe.ids[outfit]))return CARDS.get(Wardrobe.ids[outfit]).person;
        if(outfit>=0&&Wardrobe.ids[outfit].equals("empress"))return 2;
        if(outfit>=0&&Wardrobe.ids[outfit].equals("sapphire"))return 4;
        if(outfit>=0&&Wardrobe.ids[outfit].equals("rosempress"))return 5;
        // Archived look. Its button appears only if the recipe is built into the catalog again.
        if(outfit>=0&&Wardrobe.ids[outfit].equals("obsidian"))return 3;
        return outfit>=0&&(Wardrobe.ids[outfit].equals("emerald")||Wardrobe.ids[outfit].equals("celestial")||Wardrobe.ids[outfit].equals("accused"))?1:0;
    }
    static String title(int outfit){
        if(outfit==Wardrobe.VIOLET)return "Violet Aristocrat";
        if(outfit==Wardrobe.CRIMSON)return "Crimson Noblewoman";
        if(CARDS.containsKey(Wardrobe.ids[outfit]))return CARDS.get(Wardrobe.ids[outfit]).title;
        return switch(Wardrobe.ids[outfit]){
            case "winter"->"Winter Duchess";case "rose"->"Rose Princess";
            case "emerald"->"Emerald Heiress";case "celestial"->"Celestial Duchess";case "accused"->"The Accused Duchess";
            case "empress"->"The Crimson Empress";case "couturiere"->"The Rose Couturière";
            case "sapphire"->"Sapphire Aristocrat";case "porcelain"->"Porcelain Duchess";case "rosempress"->"Rosé Empress";
            case "obsidian"->"Obsidian Couture";
            default->Wardrobe.ids[outfit];
        };
    }
    static List<Integer> outfits(int person){
        var list=new ArrayList<Integer>();
        for(int i=Wardrobe.VIOLET;i<Wardrobe.ids.length;i++)if(person(i)==person)list.add(i);
        return list;
    }
    static void wear(int outfit){
        var p=Minecraft.m_91087_().f_91074_;
        if(p==null)return;
        Wardrobe.wear(outfit);Events.worn=true;Events.motion.reset(p);
    }

    private Button button(String text,int x,int y,int width,Runnable action){
        return m_142416_(Button.m_253074_(Component.m_237113_(text),b->{action.run();refresh();}).m_252987_(x,y,width,16).m_253136_());
    }
    private void refresh(){updates.forEach(Runnable::run);}

    @Override protected void m_7856_(){
        updates.clear();
        int x=6,y=4;
        Button none=button("No outfit",x,y,59,()->Events.worn=false);
        updates.add(()->none.f_93623_=Events.worn);
        int shown=1;
        for(int i=0;i<PEOPLE.length;i++){
            int person=i;var list=outfits(person);
            if(list.isEmpty())continue;
            Button b=button(PEOPLE[i],x+62*(shown%4)-(shown<4?1:0),y+17*(shown++/4),59,()->wear(list.get(0)));
            updates.add(()->b.f_93623_=!(Events.worn&&person(Wardrobe.worn())==person));
        }
        y+=20+17*((shown-1)/4);
        // All characters share the same rows. Only the chosen one is shown.
        int rows=0;
        for(int i=0;i<PEOPLE.length;i++){
            int person=i;var list=outfits(person);rows=Math.max(rows,(list.size()+1)/2);
            for(int k=0;k<list.size();k++){
                int outfit=list.get(k);
                Button b=button(title(outfit),x+123*(k%2),y+17*(k/2),121,()->wear(outfit));
                updates.add(()->{
                    b.f_93624_=Events.worn&&person(Wardrobe.worn())==person;
                    b.f_93623_=Wardrobe.worn()!=outfit;
                });
            }
        }
        y+=17*rows+3;
        for(int i=0;i<=BITS.length;i++){
            int item=i;
            Button b=button("",x+123*(i%2),y+17*(i/2),121,()->{
                if(!Events.worn)return;
                if(item==BITS.length)Wardrobe.nextPose();else Wardrobe.flip(BITS[item]);
            });
            updates.add(()->{
                b.f_93623_=Events.worn&&(item==BITS.length?Events.wearingFan()||Couture.active():Wardrobe.has(BITS[item]));
                b.m_93666_(Component.m_237113_(label(item)));
            });
        }
        y+=17*((BITS.length+2)/2)+3;
        button("Done",x,y,121,this::m_7379_);
        Button look=button("",x+123,y,121,()->Atelier.turn(!Atelier.on));
        updates.add(()->look.m_93666_(Component.m_237113_(Atelier.on?"Look: Atelier":"Look: Classic")));
        refresh();
    }
    static final String[] TRAINS={"Practical","Extended","Runway"},HOODS={"Raised","Lowered","Removed"};
    static String couture(int item){
        Wardrobe w=Wardrobe.current;
        if(item==BITS.length)return "Hood pose: "+(w.hold?"ON":"OFF");
        String on=Wardrobe.on(BITS[item])?"ON":"OFF";
        return switch(BITS[item]){
            case Wardrobe.GRAND->"Train: "+TRAINS[Couture.train(w.flags)];
            case Wardrobe.HAT->"Hood: "+HOODS[Couture.hood(w.flags)];
            case Wardrobe.HAIR->"Gold tears: "+on;
            case Wardrobe.OUTER->"Earrings: "+on;
            case Wardrobe.VEIL->"Necklace: "+on;
            case Wardrobe.FAN->"Runway walk: "+on;
            default->"Gloves: "+on;
        };
    }
    /** The Crimson Empress pairs each hairstyle with the headpiece and has a fur stole on the outerwear key. Her hairstyle key works the earrings. */
    static String empress(int bit,boolean on){
        return switch(bit){
            case Wardrobe.GRAND->"Skirt: "+(on?"Grand":"Practical");
            case Wardrobe.HAT->"Headpiece: "+(on?"ON":"OFF");
            case Wardrobe.OUTER->"Fur stole: "+(on?"ON":"OFF");
            case Wardrobe.VEIL->"Necklace: "+(on?"ON":"OFF");
            case Wardrobe.HAIR->"Earrings: "+(on?"ON":"OFF");
            default->null;
        };
    }
    /** Rose Couture. The hat brings its own updo, so there is no separate hair switch. */
    static String couturiere(int bit,boolean on){
        return switch(bit){
            case Wardrobe.GRAND->"Skirt: "+(on?"Grand":"Practical");
            case Wardrobe.HAT->"Hat: "+(on?"ON (updo)":"OFF (long hair)");
            case Wardrobe.OUTER->"Earrings: "+(on?"ON":"OFF");
            case Wardrobe.VEIL->"Necklace: "+(on?"ON":"OFF");
            case Wardrobe.HAIR->"Hair: -";
            default->null;
        };
    }
    /** The three gala gowns. Each hairstyle works with and without the headpiece. */
    static String gala(String id,int bit,boolean on){
        boolean blue=id.equals("sapphire"),white=id.equals("porcelain");String s=on?"ON":"OFF";
        return switch(bit){
            case Wardrobe.GRAND->"Skirt: "+(on?"Grand":"Practical");
            case Wardrobe.HAIR->"Hair: "+(blue?on?"Court curls":"Long curls":white?on?"Long waves":"Updo":on?"Side tail":"Long waves");
            case Wardrobe.HAT->(blue?"Hat: ":white?"Hair clip: ":"Bow: ")+s;
            case Wardrobe.OUTER->"Lace wrap: "+s;
            case Wardrobe.VEIL->(white||blue?"Choker: ":"Jewelry: ")+s;
            default->null;
        };
    }
    static String label(int item){
        if(Couture.active())return couture(item);
        if(item==BITS.length)return "Fan pose: "+(Events.wearingPose()+1);
        boolean on=Wardrobe.on(BITS[item]);
        if(Events.crimson&&Wardrobe.current!=null&&Wardrobe.current.empress&&empress(BITS[item],on)!=null)return empress(BITS[item],on);
        if(Events.crimson&&Wardrobe.current!=null&&Wardrobe.current.paired&&couturiere(BITS[item],on)!=null)return couturiere(BITS[item],on);
        if(Events.crimson&&Wardrobe.current!=null&&Wardrobe.current.gala){
            Card c=CARDS.get(Wardrobe.ids[Wardrobe.index]);
            if(c!=null&&card(c,BITS[item],on)!=null)return card(c,BITS[item],on);
            if(c!=null)return ITEMS[item]+": "+(on?"ON":"OFF");
            String text=gala(Wardrobe.ids[Wardrobe.index],BITS[item],on);if(text!=null)return text;
        }
        boolean rope=Events.crimson&&Wardrobe.current!=null&&Wardrobe.current.rope!=null;
        if(BITS[item]==Wardrobe.OUTER&&rope)return "Wrist rope: "+(on?"ON":"OFF");
        if(BITS[item]==Wardrobe.FAN&&Wardrobe.bound())return "Fan: "+(on?"ON (rope)":"OFF");
        return ITEMS[item]+": "+switch(BITS[item]){
            case Wardrobe.GRAND->on?"Grand":"Classic";
            case Wardrobe.HAIR->on?"Style 2":"Style 1";
            default->!Wardrobe.has(BITS[item])?"-":on?"ON":"OFF";
        };
    }
    /** Keep the world moving so changes are visible in third person. */
    @Override public boolean m_7043_(){return false;}
}

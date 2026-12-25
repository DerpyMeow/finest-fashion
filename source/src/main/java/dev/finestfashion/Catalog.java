package dev.finestfashion;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Names and facts about every preset, for both sides. The components come from library/components.py. */
final class Catalog {
    private Catalog(){}
    /** @param hair labels of the two hairstyles, the first worn while the hair switch is on. */
    record Card(String id,int person,String title,int defaults,String hairOn,String hairOff,String mood){}
    static final String[] PEOPLE={"Rudbeckia","Penelope","Seraphina","Anok","Isolde","Rosalie","Vivienne","Amara","Marcelle"};
    /** A picture that is one single cloth. */
    static final int WHOLE=99;
    /** Components that are chosen by kind and not by outfit. */
    static final Map<String,List<String>> OPTIONS=Map.of("hosiery",List.of("silk","sheer","net","wool","pearl"),"nails",List.of("natural","matte","gloss","pearl"),
        "handbag",List.of("chandelle","coquelle","channoir","chenille","birdkin"));
    /** One cloth of an outfit. number: a tile, or 100+4*tile+quarter, or WHOLE. */
    record Cloth(int number,String name,char fabric,int color,int light){}
    record Panel(int index,String slot,String piece){}
    static final class Entry {final List<Panel> panels=new ArrayList<>();final Map<Integer,Cloth> cloths=new TreeMap<>();}
    private static final Map<String,Card> cards=new LinkedHashMap<>();
    private static final Map<String,Entry> entries=new HashMap<>();
    private static void card(String id,int person,String title,int defaults,String on,String off,String mood){cards.put(id,new Card(id,person,title,defaults,on,off,mood));}
    static{
        card("violet",0,"Violet Aristocrat",0,"Long curls","Smooth waves","court");
        card("crimson",0,"Crimson Noblewoman",6,"Long curls","Smooth waves","court");
        card("winter",0,"Winter Duchess",30,"Winter waves","Smooth waves","winter");
        card("rose",0,"Rose Princess",34,"Flaxen waves","Smooth waves","garden");
        card("emerald",1,"Emerald Heiress",2,"Loose at the front","Tucked back","court");
        card("celestial",1,"Celestial Duchess",54,"Loose temples","Pinned back","night");
        card("accused",1,"The Accused Duchess",2,"Loose at the front","Tucked back","day");
        card("empress",2,"The Crimson Empress",55,"Lacquered updo","Long dark hair","court");
        card("couturiere",0,"The Rose Couturière",27,"Curls under a hat","Long curls","garden");
        card("sapphire",4,"Sapphire Aristocrat",183,"Court curls","Long curls","court");
        card("porcelain",0,"Porcelain Duchess",55,"Long curls","Blossom updo","court");
        card("rosempress",5,"Rosé Empress",51,"Side tail","Long waves","court");
        card("reverie",0,"Porcelain Reverie",55,"Pinned curls","Long curls","garden");
        card("rosarium",1,"Midnight Rosarium",55,"Swept up","Long waves","night");
        card("nocturne",2,"Nocturne Brocade",55,"Dark updo","Long dark hair","night");
        card("verdant",0,"Verdant Estate",55,"Soft waves","Long curls","day");
        card("mourning",4,"Rosewood Mourning",55,"Rolled curls","Long curls","night");
        card("woodland",0,"Woodland Heiress",62,"Low braid","Long curls","winter");
        card("burgundy",1,"Imperial Burgundy",62,"Swept up","Long waves","winter");
        card("sovereign",2,"Winter Sovereign",62,"Dark updo","Long dark hair","winter");
        card("frost",4,"Sapphire Frost",62,"Rolled curls","Long curls","winter");
        card("blossom",5,"Winter Blossom",62,"Low twist","Long waves","winter");
        card("maison",6,"The Maison Ivory",58,"Loose waves","Curled bob","couture");
        card("olive",4,"The Olive Promenade",42,"Low knot","Long curls","couture");
        card("ermine",6,"The Ermine Soirée",39,"Curled bob","Loose waves","evening");
        card("peony",2,"The Peony Satin",47,"Curls piled high","Long dark hair","evening");
        card("camellia",7,"The Camellia Tweed",46,"Flipped bob","Low knot","couture");
        card("glacier",0,"The Glacier Muse",47,"Low knot","Long curls","evening");
        card("gobelin",8,"The Gobelin Column",35,"Set waves","Flipped bob","evening");
        card("chapel",0,"The Chapel Satin",55,"Long and straight","Long curls","bridal");
        card("swan",5,"The Swan Vow",171,"Soft low roll","Long waves","bridal");
        card("organza",8,"The Organza Vow",51,"Flipped bob","Set waves","bridal");
        try(var s=Catalog.class.getResourceAsStream("/assets/finest_fashion/wardrobe/components.txt")){
            Entry e=null;
            if(s!=null)for(String l:new String(s.readAllBytes(),StandardCharsets.UTF_8).split("\n")){
                String[] a=l.split(" ");
                if(a[0].equals("sheet"))entries.put(a[1],e=new Entry());
                else if(a[0].equals("outfit")){entries.put(a[1],e=new Entry());if(!cards.containsKey(a[1]))card(a[1],a[1].equals("obsidian")?3:0,a[1],2,"Style 1","Style 2","court");}
                else if(a[0].equals("p"))e.panels.add(new Panel(Integer.parseInt(a[1]),a[2],a[3]));
                else if(a[0].equals("t")){int n=Integer.parseInt(a[1]);e.cloths.put(n,new Cloth(n,a[2],a[3].charAt(0),Integer.parseInt(a[4],16),Integer.parseInt(a[5],16)));}
            }
            // A build with fewer recipes offers fewer looks.
            if(s!=null)cards.keySet().removeIf(k->!entries.containsKey(k)&&!k.equals("violet")&&!k.equals("crimson"));
        }catch(IOException x){throw new UncheckedIOException(x);}
    }
    static List<String> ids(){return List.copyOf(cards.keySet());}
    static boolean known(String id){return id!=null&&cards.containsKey(id);}
    static Card card(String id){return cards.get(id);}
    static Entry entry(String id){return entries.getOrDefault(id,new Entry());}
    /** Hairstyles that look different, as outfit and style: the same waves are inherited by many outfits. */
    static String fabric(char letter){
        return switch(letter){case 's'->"Satin";case 'v'->"Velvet";case 't'->"Silk";case 'h'->"Hair";case 'm'->"Metal";case 'p'->"Pearl";case 'g'->"Gems";
            case 'k'->"Skin";case 'f'->"Face";case 'u'->"Fur";case 'o'->"Organza";case 'l'->"Lacquer";case 'c'->"Night silk";default->"Cloth and lace";};
    }
}

package dev.finestfashion;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Names and facts about every preset and asset, for both sides. All of it comes from asset-library, put together by assemble.py. */
final class Catalog {
    private Catalog(){}
    /** @param hair labels of the two hairstyles, the first worn while the hair switch is on. */
    record Card(String id,int person,String title,int defaults,String hairOn,String hairOff,String mood){}
    static final String[] PEOPLE={"Rudbeckia","Penelope","Seraphina","Anok","Isolde","Rosalie","Vivienne","Amara","Marcelle","Odette","Maeve","Katya","Beatrice","Freya","Hana","Lucia","Noor","Elena","Mei","Priya","Marisol","Leila","Tala","Inez","Adaeze","Josephine","Zuri","Celeste","Imani","Carmilla"};
    /** A picture that is one single cloth. */
    static final int WHOLE=99;
    /** Components that are chosen by kind and not by outfit. */
    static final Map<String,List<String>> OPTIONS=Map.of("hosiery",List.of("silk","sheer","net","wool","pearl"),"nails",List.of("natural","matte","gloss","pearl"),
        "handbag",new ArrayList<>(List.of("chandelle","coquelle","channoir","chenille","birdkin")));
    /** One cloth of an outfit. number: a tile, or 100+4*tile+quarter, or WHOLE. */
    record Cloth(int number,String name,char fabric,int color,int light){}
    record Panel(int index,String slot,String piece){}
    static final class Entry {final List<Panel> panels=new ArrayList<>();final Map<Integer,Cloth> cloths=new TreeMap<>();}
    private static final Map<String,Card> cards=new LinkedHashMap<>();
    private static final Map<String,Entry> entries=new HashMap<>();
    /** Colors a preset comes with: place, then cloth and color. */
    private static final Map<String,Map<String,Map<Integer,Integer>>> colors=new HashMap<>();
    static Map<String,Map<Integer,Integer>> colors(String preset){return colors.getOrDefault(preset,Map.of());}
    /** An asset of the library where a preset wears it. home: the file it lies in if that is not the file of the preset, or null. form: day or grand, bare or gloved, style1 or style0. Only the identity stays for ever, so saved looks name it. */
    record Asset(String id,String outfit,String slot,String form,String name,String home){}
    /** A change of place and size that an asset needs beside another asset, a type of assets or in one preset. */
    record Fitting(String beside,float[] move,float[] size,float[] turn){}
    /** An outfit or asset that rests, and who takes its place, best first. */
    record Retired(String id,String title,List<String> heirs){}
    private static final Set<String> guests=new HashSet<>();
    private static final Map<String,List<Asset>> assets=new LinkedHashMap<>(),worn=new HashMap<>();
    private static final Map<String,Card> singles=new LinkedHashMap<>();
    private static final Map<String,List<Fitting>> fittings=new HashMap<>();
    private static final Map<String,Retired> retired=new HashMap<>();
    private static final Map<String,Set<String>> traits=new HashMap<>();
    /** Presets put together from assets that have a file for the pieces only they wear. The rest comes from the files of other outfits. */
    private static final Set<String> partial=new HashSet<>();
    /** The first figure, for which every garment is made. */
    static final String CLASSIC="1-1-1";
    private static final Map<String,String> figures=new LinkedHashMap<>();
    private static final Map<String,String[]> measures=new HashMap<>();
    /** The figure that suits short skirts. */
    private static String legs;
    private static List<String[]> rows(String file,int least){
        var out=new ArrayList<String[]>();
        try(var s=Catalog.class.getResourceAsStream("/assets/finest_fashion/wardrobe/"+file)){
            if(s!=null)for(String l:new String(s.readAllBytes(),StandardCharsets.UTF_8).split("\n")){String[] a=l.split("\\|",-1);if(a.length>=least)out.add(a);}
        }catch(IOException x){throw new UncheckedIOException(x);}
        return out;
    }
    private static float[] three(String s){String[] a=s.split(" ");return new float[]{Float.parseFloat(a[0]),Float.parseFloat(a[1]),Float.parseFloat(a[2])};}
    private static void traits(String[] a,int at){String id=a[at==7?0:1];if(a.length>at)for(String t:a[at].split(" "))if(!t.isEmpty())traits.computeIfAbsent(t,k->new HashSet<>()).add(id);}
    static{
        // Presets in the order of the wardrobe: id|person|title|switches|hair on|hair off|mood|traits|colors
        for(String[] a:rows("presets.txt",7)){cards.put(a[0],new Card(a[0],Integer.parseInt(a[1]),a[2],Integer.parseInt(a[3]),a[4],a[5],a[6]));traits(a,7);if(a.length>8&&!a[8].isEmpty())for(String s:a[8].split(";")){String[] k=s.split(":");var m=colors.computeIfAbsent(a[0],q->new TreeMap<>()).computeIfAbsent(k[0],q->new TreeMap<>());for(String c:k[1].split(",")){String[] v=c.split("=");m.put(Integer.parseInt(v[0]),Integer.parseInt(v[1],16));}}}
        // What every preset wears, and assets that belong to none: identity|outfit|place|form|name|traits|file
        for(String[] a:rows("assets.txt",5)){
            var one=new Asset(a[0],a[1],a[2],a[3],a[4],a.length>6&&!a[6].isEmpty()?a[6]:null);assets.computeIfAbsent(a[0],k->new ArrayList<>()).add(one);worn.computeIfAbsent(a[1]+"/"+a[2],k->new ArrayList<>()).add(one);if(one.home!=null&&!one.home.equals(a[1]))guests.add(a[1]);
            // The first five handbags share one file and go by a name. All later ones are single assets like a hat.
            boolean bag=a[2].equals("handbag")&&!OPTIONS.get(a[2]).contains(a[1]);if(bag)OPTIONS.get(a[2]).add(a[1]);
            if(!cards.containsKey(a[1])&&(bag||!OPTIONS.containsKey(a[2])))singles.put(a[1],new Card(a[1],0,a[4],2,a[4],a[4],""));traits(a,5);
        }
        for(String[] a:rows("fittings.txt",5))fittings.computeIfAbsent(a[0],k->new ArrayList<>()).add(new Fitting(a[1],three(a[2]),three(a[3]),three(a[4])));
        // Figures: identity|name|habits|seven measures, or ten with length, width and jaw of the head|body|arm|leg. The first one needs no measures.
        for(String[] a:rows("figures.txt",3)){figures.put(a[0],a[1]);if(a.length>=7)measures.put(a[0],a);if(List.of(a[2].split(" ")).contains("legs"))legs=a[0];}
        for(String[] a:rows("retired.txt",3))retired.put(a[0],new Retired(a[0],a[1],List.of(a[2].split(" "))));
        try(var s=Catalog.class.getResourceAsStream("/assets/finest_fashion/wardrobe/components.txt")){
            Entry e=null;
            if(s!=null)for(String l:new String(s.readAllBytes(),StandardCharsets.UTF_8).split("\n")){
                String[] a=l.split(" ");
                if(a[0].equals("sheet"))entries.put(a[1],e=new Entry());
                else if(a[0].equals("outfit")){entries.put(a[1],e=new Entry());if(a.length>2)partial.add(a[1]);if(!cards.containsKey(a[1])&&!singles.containsKey(a[1]))cards.put(a[1],new Card(a[1],a[1].equals("obsidian")?3:0,a[1],2,"Style 1","Style 2","court"));}
                else if(a[0].equals("p"))e.panels.add(new Panel(Integer.parseInt(a[1]),a[2],a[3]));
                else if(a[0].equals("t")){int n=Integer.parseInt(a[1]);e.cloths.put(n,new Cloth(n,a[2],a[3].charAt(0),Integer.parseInt(a[4],16),Integer.parseInt(a[5],16)));}
            }
            // A build with fewer recipes offers fewer looks.
            if(s!=null)cards.keySet().removeIf(k->mixed(k)&&worn.keySet().stream().filter(w->w.startsWith(k+"/")&&!w.endsWith("/body")).anyMatch(w->home(k,w.substring(k.length()+1))==null));
        }catch(IOException x){throw new UncheckedIOException(x);}
    }
    static List<String> ids(){return List.copyOf(cards.keySet());}
    static boolean known(String id){return id!=null&&cards.containsKey(id);}
    /** Whether pieces can be taken from here: a preset, or an asset that is worn by none. */
    static boolean source(String id){return known(id)||id!=null&&singles.containsKey(id);}
    static boolean single(String id){return singles.containsKey(id);}
    /** Every preset, then every single asset. */
    static List<String> sources(){var all=new ArrayList<>(cards.keySet());all.addAll(singles.keySet());return all;}
    static Card card(String id){Card c=cards.get(id);return c!=null?c:singles.get(id);}
    /** Whether a source brings something for a place, by the library. */
    static boolean has(String source,String slot){return worn.containsKey(source+"/"+slot);}
    private static boolean brings(String outfit,String slot){
        if(outfit.equals("violet")||outfit.equals("crimson"))return true;Entry e=entries.get(outfit);if(e==null)return false;if(!partial.contains(outfit))return true;
        for(var p:e.panels)if(p.slot.equals(slot))return true;return false;
    }
    /** Where a place of a preset comes from. One that was put together from assets borrows what it did not bring: null if it wears nothing there, the source itself for all others. */
    static String home(String source,String slot){
        if(!cards.containsKey(source)||OPTIONS.containsKey(slot)||brings(source,slot))return source;
        for(var a:worn.getOrDefault(source+"/"+slot,List.of()))for(var b:asset(a.id))if(brings(b.outfit,slot))return b.outfit;
        return null;
    }
    /** The same for what is worn with these switches. An asset with a file of its own stays there, whoever wears it. */
    static String home(String source,String slot,boolean grand,boolean gloved,int style){
        if(cards.containsKey(source)&&!OPTIONS.containsKey(slot)){var a=asset(source,slot,grand,gloved,style);if(a!=null&&a.home!=null)return a.home;}
        return home(source,slot);
    }
    /** Every file from which a preset dresses a place, with all its forms. */
    static Set<String> homes(String preset,String slot){
        var all=new LinkedHashSet<String>();for(var a:worn.getOrDefault(preset+"/"+slot,List.of())){String h=a.home!=null?a.home:home(preset,slot);if(h!=null)all.add(h);}return all;
    }
    /** Whether a place is dressed from files of other outfits alone. */
    static boolean borrows(String preset,String slot){var all=worn.getOrDefault(preset+"/"+slot,List.of());return !all.isEmpty()&&all.stream().allMatch(a->a.home!=null);}
    /** Whether a preset with a file of its own also wears something from another file. Its own panels alone do not show it then. */
    static boolean guests(String preset){return guests.contains(preset);}
    /** Whether a preset is only a list of assets. */
    static boolean mixed(String id){return cards.containsKey(id)&&(partial.contains(id)||!entries.containsKey(id)&&!id.equals("violet")&&!id.equals("crimson"));}
    /** The assets with this identity, one for each source that wears it. */
    static List<Asset> asset(String id){return assets.getOrDefault(id,List.of());}
    /** The form of a piece that is worn with these switches, or null. */
    static Asset asset(String source,String slot,boolean grand,boolean gloved,int style){
        search:for(var a:worn.getOrDefault(source+"/"+slot,List.of())){
            for(String f:a.form.split("_"))if(f.equals("day")&&grand||f.equals("grand")&&!grand||f.equals("bare")&&gloved||f.equals("gloved")&&!gloved||f.startsWith("style")&&!f.equals("style"+style))continue search;
            return a;
        }
        return null;
    }
    /** Every figure that can be chosen, by identity, with its name. */
    static Map<String,String> figures(){return figures;}
    /** The figure for a skirt that shows the legs, or null if this one does not. */
    static String legged(String skirt){return skirt!=null&&legs!=null&&traits.getOrDefault("mini",Set.of()).contains(skirt)?legs:null;}
    static Stature.Measures measures(String id){
        String[] a=measures.get(id);if(a==null)return null;String[] n=a[3].split(" ");float[] f={0,0,0,0,0,0,0,1,1,1};for(int i=0;i<Math.min(10,n.length);i++)f[i]=Float.parseFloat(n[i]);
        return new Stature.Measures(f[0],f[1],f[2],f[3],f[4],f[5],f[6],f[7],f[8],f[9],table(a[4]),table(a[5]),table(a[6]));
    }
    private static float[][] table(String s){
        String[] rows=s.split(",");var out=new float[rows.length][];for(int i=0;i<rows.length;i++){String[] n=rows[i].split(" ");out[i]=new float[n.length];for(int k=0;k<n.length;k++)out[i][k]=Float.parseFloat(n[k]);}return out;
    }
    static List<Fitting> fittings(String asset){return fittings.getOrDefault(asset,List.of());}
    static Retired retired(String id){return id==null?null:retired.get(id);}
    /** Who brings a place for an outfit that rests. null: nothing like it is left. */
    static String heir(Retired r,String slot){for(String o:r.heirs)if(source(o)&&has(o,slot))return o;return null;}
    /** Sources with a habit named in the library, added to those the mod knows by itself. */
    static Set<String> trait(String name,Set<String> known){var all=new HashSet<>(known);all.addAll(traits.getOrDefault(name,Set.of()));return all;}
    static Entry entry(String id){return entries.getOrDefault(id,new Entry());}
    /** The complexion that goes with a portrait: the skin it brings, or for one that stands alone the light parts of its picture with closed eyes. null: nothing is known. */
    static Cloth complexion(String who){
        Cloth own=null,face=null,shut=null;for(var c:entry(who).cloths.values()){if(c.fabric()=='k')own=c;if(c.fabric()=='f'){if(c.number()<15)face=c;else shut=c;}}
        return own!=null||face==null||!single(who)?own:new Cloth(face.number(),"skin",'k',shut==null?face.color():shut.light(),face.light());
    }
    /** Hairstyles that look different, as outfit and style: the same waves are inherited by many outfits. */
    static String fabric(char letter){
        return switch(letter){case 's'->"Satin";case 'v'->"Velvet";case 't'->"Silk";case 'h'->"Hair";case 'm'->"Metal";case 'p'->"Pearl";case 'g'->"Gems";
            case 'k'->"Skin";case 'f'->"Face";case 'u'->"Fur";case 'o'->"Organza";case 'l'->"Lacquer";case 'c'->"Night silk";default->"Cloth and lace";};
    }
}

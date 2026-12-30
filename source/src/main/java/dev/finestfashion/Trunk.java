package dev.finestfashion;

import com.google.gson.*;
import java.util.*;

/**
 * Everything one player owns in the wardrobe: what is worn, own looks, changed presets, the rotation and favorites.
 * The world keeps it. A file keeps it as well, for servers without the mod and as a start for a new world.
 */
public final class Trunk {
    static final int VERSION=2,MOST=96,TEXT=800_000;
    /** "" for no outfit, the id of a preset, or "my:" with the id of an own look. */
    String worn="";
    final Map<String,Look> saved=new LinkedHashMap<>();
    /** Presets worn with other switches or components, without being saved as a look of their own. */
    final Map<String,Look> adjusted=new TreeMap<>();
    /** What the two cycling keys go through. "none" is the player's own skin. */
    final List<String> rotation=new ArrayList<>();
    final Set<String> favorites=new LinkedHashSet<>();
    /** Titles of outfits that rest and were replaced while this wardrobe was read. The player is told once. */
    final Set<String> rested=new TreeSet<>();
    /** The regal walk: whether it is on, and its pace in hundredths of a block a second. */
    boolean regal;int pace=Regal.USUAL;
    Trunk(){rotation.addAll(Catalog.ids());}

    static String key(Look l){return l.custom()?"my:"+l.id:l.base;}
    boolean has(String key){return key.startsWith("my:")?saved.containsKey(key.substring(3)):Catalog.known(key);}
    /** The look behind a key, or null for none. */
    Look look(String key){
        if(key==null||key.isEmpty()||key.equals("none"))return null;
        if(key.startsWith("my:"))return saved.get(key.substring(3));
        Look l=adjusted.get(key);return l!=null?l:Catalog.known(key)?Look.preset(key):null;
    }
    boolean save(Look l){if(!l.custom()||!saved.containsKey(l.id)&&saved.size()>=MOST)return false;boolean fresh=!saved.containsKey(l.id);saved.put(l.id,l.copy());if(fresh&&!rotation.contains(key(l)))rotation.add(key(l));return true;}
    void adjust(Look l){if(l.custom()||l.equals(Look.preset(l.base)))adjusted.remove(l.base);else adjusted.put(l.base,l.copy());}
    /** Remembers a look that is worn. One whose outfit is gone must not change the settings of its heir. */
    boolean wear(Look l,Look.Notes n){if(l.custom()){if(!save(l))return false;}else if(n.base==null)adjust(l);worn=key(l);return true;}
    void delete(String id){saved.remove(id);rotation.remove("my:"+id);favorites.remove("my:"+id);if(worn.equals("my:"+id))worn="";}

    private static JsonArray list(Collection<String> c){var a=new JsonArray();c.forEach(a::add);return a;}
    String text(){
        var o=new JsonObject();o.addProperty("finest_fashion_wardrobe",VERSION);o.addProperty("worn",worn);
        var s=new JsonArray();saved.values().forEach(l->s.add(l.json()));o.add("looks",s);
        var j=new JsonArray();adjusted.values().forEach(l->j.add(l.json()));o.add("presets",j);
        o.add("rotation",list(rotation));o.add("favorites",list(favorites));if(regal)o.addProperty("regal",true);if(pace!=Regal.USUAL)o.addProperty("pace",pace);if(!rested.isEmpty())o.add("rested",list(rested));return o.toString();
    }
    static Trunk parse(String text){
        if(text==null||text.length()>TEXT)return null;
        try{
            var o=JsonParser.parseString(text).getAsJsonObject();
            if(!o.has("finest_fashion_wardrobe"))return null;
            var t=new Trunk();
            if(o.has("looks"))for(var e:o.getAsJsonArray("looks")){var n=new Look.Notes();Look l=Look.parse(e.toString(),true,n);if(l!=null&&l.custom()&&t.saved.size()<MOST)t.saved.put(l.id,l);t.rested.addAll(n.rested);}
            if(o.has("presets"))for(var e:o.getAsJsonArray("presets")){
                // Changes to a preset that is not there any more belong to no other preset.
                var n=new Look.Notes();Look l=Look.parse(e.toString(),false,n);if(l!=null&&n.base==null)t.adjusted.put(l.base,l);t.rested.addAll(n.rested);}
            if(o.has("rotation"))t.lists(o.getAsJsonArray("rotation"),o.has("favorites")?o.getAsJsonArray("favorites"):new JsonArray());
            if(t.rotation.isEmpty()&&o.has("rotation")&&!o.getAsJsonArray("rotation").isEmpty())t.rotation.addAll(Catalog.ids());
            if(o.has("regal"))t.regal=o.get("regal").getAsBoolean();if(o.has("pace"))t.pace=Regal.pace(o.get("pace").getAsInt());
            if(o.has("rested"))for(var e:o.getAsJsonArray("rested"))if(t.rested.size()<32)t.rested.add(Look.clean(e.getAsString(),40));
            String w=o.has("worn")?o.get("worn").getAsString():"";var gone=Catalog.retired(w);if(gone!=null){t.rested.add(gone.title());w=gone.heirs().get(0);}t.worn=w.isEmpty()||t.has(w)?w:"";
            return t;
        }catch(RuntimeException|StackOverflowError e){return null;}
    }
    void lists(JsonArray turn,JsonArray liked){
        rotation.clear();favorites.clear();
        for(var e:turn){String k=e.getAsString();if(rotation.size()<MOST+64&&(k.equals("none")||has(k))&&!rotation.contains(k))rotation.add(k);}
        for(var e:liked){String k=e.getAsString();if(favorites.size()<MOST+64&&has(k))favorites.add(k);}
    }
    String lists(){var o=new JsonObject();o.add("rotation",list(rotation));o.add("favorites",list(favorites));return o.toString();}
    boolean lists(String text){
        if(text==null||text.length()>20000)return false;
        try{var o=JsonParser.parseString(text).getAsJsonObject();lists(o.getAsJsonArray("rotation"),o.getAsJsonArray("favorites"));return true;}catch(RuntimeException e){return false;}
    }
}

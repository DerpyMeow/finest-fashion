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
    void delete(String id){saved.remove(id);rotation.remove("my:"+id);favorites.remove("my:"+id);if(worn.equals("my:"+id))worn="";}

    private static JsonArray list(Collection<String> c){var a=new JsonArray();c.forEach(a::add);return a;}
    String text(){
        var o=new JsonObject();o.addProperty("finest_fashion_wardrobe",VERSION);o.addProperty("worn",worn);
        var s=new JsonArray();saved.values().forEach(l->s.add(l.json()));o.add("looks",s);
        var j=new JsonArray();adjusted.values().forEach(l->j.add(l.json()));o.add("presets",j);
        o.add("rotation",list(rotation));o.add("favorites",list(favorites));return o.toString();
    }
    static Trunk parse(String text){
        if(text==null||text.length()>TEXT)return null;
        try{
            var o=JsonParser.parseString(text).getAsJsonObject();
            if(!o.has("finest_fashion_wardrobe"))return null;
            var t=new Trunk();
            if(o.has("looks"))for(var e:o.getAsJsonArray("looks")){Look l=Look.parse(e.toString(),true);if(l!=null&&l.custom()&&t.saved.size()<MOST)t.saved.put(l.id,l);}
            if(o.has("presets"))for(var e:o.getAsJsonArray("presets")){Look l=Look.parse(e.toString(),false);if(l!=null)t.adjusted.put(l.base,l);}
            if(o.has("rotation"))t.lists(o.getAsJsonArray("rotation"),o.has("favorites")?o.getAsJsonArray("favorites"):new JsonArray());
            String w=o.has("worn")?o.get("worn").getAsString():"";t.worn=w.isEmpty()||t.has(w)?w:"";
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

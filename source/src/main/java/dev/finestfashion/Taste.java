package dev.finestfashion;

import com.google.gson.*;
import java.io.IOException;
import java.nio.file.*;

/** Settings of this computer: quality, sound and motion. Stored in config/finest_fashion/settings.json. */
final class Taste {
    private Taste(){}
    /** 0 maximum, 1 fine, 2 light: smooth edges in the salon, and from which distance other players get fewer poses a second. */
    static int quality;
    static float music=.35f,sounds=.6f,motion=1,page=1;
    static boolean others=true,ambience=true,combat=true,glint=true,stylist=true,mirror=true;
    /** Whether the player wants to hear of newer versions. */
    static boolean notices=true;
    static final String[] LIGHTS={"Morning window","Candlelight","Evening rose","Neutral"};
    static int light;
    static Path folder(){var f=net.minecraft.client.Minecraft.m_91087_().f_91069_;return f==null?null:f.toPath().resolve("config").resolve("finest_fashion");}
    static void load(){
        Path f=folder();if(f==null||!Files.isRegularFile(f.resolve("settings.json")))return;
        try{
            var o=JsonParser.parseString(Files.readString(f.resolve("settings.json"))).getAsJsonObject();
            quality=whole(o,"quality",0,2,0);light=whole(o,"salon_light",0,LIGHTS.length-1,0);
            music=part(o,"music",.35f);sounds=part(o,"sounds",.6f);motion=part(o,"motion",1);page=.8f+.4f*part(o,"salon_size",.5f);
            others=flag(o,"show_other_players",true);ambience=flag(o,"salon_ambience",true);combat=flag(o,"combat_stance",true);glint=flag(o,"armor_glint",true);stylist=flag(o,"salon_stylist",true);mirror=flag(o,"salon_mirror",true);notices=flag(o,"update_notices",true);
        }catch(IOException|RuntimeException e){/* Unreadable settings start fresh. */}
    }
    static void save(){
        var o=new JsonObject();o.addProperty("quality",quality);o.addProperty("salon_light",light);o.addProperty("music",music);o.addProperty("sounds",sounds);o.addProperty("motion",motion);o.addProperty("salon_size",(page-.8f)/.4f);
        o.addProperty("show_other_players",others);o.addProperty("salon_ambience",ambience);o.addProperty("combat_stance",combat);o.addProperty("armor_glint",glint);o.addProperty("salon_stylist",stylist);o.addProperty("salon_mirror",mirror);o.addProperty("update_notices",notices);
        write("settings.json",new GsonBuilder().setPrettyPrinting().create().toJson(o));
    }
    /** Writes beside the old file first, so a crash never leaves half a file. */
    static boolean write(String name,String text){
        Path f=folder();if(f==null)return false;
        try{Files.createDirectories(f.resolve(name).getParent());Path t=f.resolve(name+".new");Files.writeString(t,text);Files.move(t,f.resolve(name),StandardCopyOption.REPLACE_EXISTING);return true;}
        catch(IOException e){return false;}
    }
    private static int whole(JsonObject o,String k,int lo,int hi,int or){return o.has(k)?Math.max(lo,Math.min(hi,o.get(k).getAsInt())):or;}
    private static float part(JsonObject o,String k,float or){return o.has(k)?Math.max(0,Math.min(1,o.get(k).getAsFloat())):or;}
    private static boolean flag(JsonObject o,String k,boolean or){return o.has(k)?o.get(k).getAsBoolean():or;}
}

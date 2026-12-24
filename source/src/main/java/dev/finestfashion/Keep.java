package dev.finestfashion;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import net.minecraft.client.Minecraft;
import static dev.finestfashion.FinestFashion.*;

/** Remembers the chosen outfit and the switches of every outfit between worlds and game starts. Whether she is dressed is not kept. */
final class Keep {
    private Keep(){}
    private static final String VIOLET="violet",CRIMSON="crimson";
    private static final Map<String,int[]> saved=new TreeMap<>();
    private static String worn=VIOLET;
    private static boolean open,read;
    private static int seenOutfit,seenState=-1,seenPose,wait;
    static Path file(){
        var folder=Minecraft.m_91087_().f_91069_;
        return folder==null?null:folder.toPath().resolve("config").resolve("finest_fashion-wardrobe.txt");
    }
    static void rejoin(){if(wait>0)write();open=false;seenState=-1;wait=0;}
    private static String name(){int i=Wardrobe.worn();return i==Wardrobe.VIOLET?VIOLET:i==Wardrobe.CRIMSON?CRIMSON:Wardrobe.ids[i];}
    private static int bits(){
        if(Events.crimson)return Wardrobe.state();
        return (Events.grand?Wardrobe.GRAND:0)|(Events.firstCurls?Wardrobe.HAIR:0)|(Events.stole?Wardrobe.OUTER:0)|(Events.fan?Wardrobe.FAN:0);
    }
    /** Called when the wardrobe is first used in a world. */
    static void resume(){
        if(open)return;
        open=true;
        if(!read){read=true;load();}
        int[] a=saved.get(VIOLET),b=saved.get(CRIMSON);
        if(a!=null){
            Events.grand=(a[0]&Wardrobe.GRAND)!=0;Events.firstCurls=(a[0]&Wardrobe.HAIR)!=0;
            Events.stole=(a[0]&Wardrobe.OUTER)!=0;Events.fan=(a[0]&Wardrobe.FAN)!=0;Events.pose=a[1];
        }
        if(b!=null)Wardrobe.apply(b[0],b[1]);
        int i=worn.equals(CRIMSON)?Wardrobe.CRIMSON:Arrays.asList(Wardrobe.ids).indexOf(worn);
        if(i>=0||worn.equals(CRIMSON))Wardrobe.wear(i);
        note();
    }
    static void fill(String id,Wardrobe w){
        int[] a=saved.get(id);
        if(a!=null&&!w.couture){w.flags=a[0];w.pose=a[1];}
    }
    private static void note(){seenOutfit=Wardrobe.worn();seenState=bits();seenPose=Events.wearingPose();}
    static void tick(){
        if(!open)return;
        if(seenOutfit!=Wardrobe.worn()||seenState!=bits()||seenPose!=Events.wearingPose()){
            note();
            if(!Couture.active()){worn=name();saved.put(worn,new int[]{seenState,seenPose});wait=40;}
        }
        // Two quiet seconds, then one small write.
        if(wait>0&&--wait==0)write();
    }
    private static void load(){
        Path f=file();
        if(f==null||!Files.isRegularFile(f))return;
        try{
            for(String line:Files.readAllLines(f)){
                String[] a=line.trim().split(" ");
                if(a.length==2&&a[0].equals("worn")&&a[1].matches("[a-z][a-z0-9_]{0,39}"))worn=a[1];
                if(a.length==3&&a[0].matches("[a-z][a-z0-9_]{0,39}")&&a[1].matches("[0-9]{1,3}")&&a[2].matches("[0-3]"))
                    saved.put(a[0],new int[]{Integer.parseInt(a[1])&255,Integer.parseInt(a[2])});
            }
        }catch(IOException|RuntimeException e){saved.clear();worn=VIOLET;}
    }
    private static void write(){
        wait=0;
        Path f=file();
        if(f==null)return;
        var lines=new ArrayList<String>();
        lines.add("worn "+worn);
        saved.forEach((k,v)->lines.add(k+" "+v[0]+" "+v[1]));
        try{Files.createDirectories(f.getParent());Files.write(f,lines);}
        catch(IOException e){/* The choice simply lasts until the game closes. */}
    }
}

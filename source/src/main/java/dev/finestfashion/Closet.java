package dev.finestfashion;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.network.chat.Component;
import dev.finestfashion.FinestFashion.*;

/** The player's side of the wardrobe: what is worn, what the server knows, and how other players look. */
final class Closet {
    private Closet(){}
    static Trunk trunk=new Trunk();
    /** The server has the mod and keeps the wardrobe with the world. */
    static boolean linked;
    private static boolean ready,read;private static int wait;
    private static StringBuilder incoming;private static int sweep;

    /** A world was entered or left. */
    static void rejoin(){
        if(wait>0)write();
        waiting=null;rest=calm=0;wait=0;linked=ready=false;incoming=null;Avatar.others.clear();Avatar.self.wear(null);Avatar.self.look=null;Avatar.self.shown=null;
        if(!read){read=true;Taste.load();}
        Salon.forget();Vitrine.clear();Composer.clear();Shade.clear();Dye.clear();Weave.clear();if(Minecraft.m_91087_().f_91074_==null)return;
        trunk=load();news.addAll(trunk.rested);
        // The file is changed once, here, with nothing but its own contents. In a world with the mod the trunk of the server replaces this one.
        boolean fresh=trunk.renewed;if(!trunk.rested.isEmpty()){trunk.rested.clear();fresh=kept;}if(fresh)write();
        Herald.enter();var line=Minecraft.m_91087_().m_91403_();
        linked=line!=null&&Mail.line!=null&&Mail.line.isRemotePresent(line.m_104910_());
        // Until the server answers, nothing is changed. Without the mod on the server the file is all there is.
        if(linked){Look l=trunk.look(trunk.worn);send(Mail.START,0,l==null?"":l.text());}else{ready=true;dress();told();}
    }
    static void tick(){
        if(rest>0&&--rest==0&&waiting!=null){String s=waiting;waiting=null;worn(s);}
        ahead();Portraits.fetch();
        Salon.idle();if(++sweep%100==0)Weave.sweep();
        if(wait>0&&--wait==0)write();
        for(var it=Avatar.others.entrySet().iterator();it.hasNext();){
            var e=it.next();var w=Minecraft.m_91087_().f_91073_;
            var p=w==null?null:w.m_46003_(e.getKey());
            if(p instanceof AbstractClientPlayer q&&e.getValue().dressed()){var a=e.getValue();a.with(()->Events.motion.tick(a.actor.of(q)));a.gait.tick(a);}
        }
    }
    /** The look that others are still to see. Whoever holds a key down changes ten times a second, and only what she stops at matters. */
    private static String waiting;private static int rest;private static final int PAUSE=5;
    /** Tells the server what is worn: at once, but not more often than four times a second. The last choice always arrives. */
    private static void worn(String text){if(rest>0){waiting=text;return;}rest=PAUSE;send(Mail.WEAR,0,text);}
    /** Sends what still waits. Before anything else is said, and before the world is left. */
    static void flush(){if(waiting==null)return;String s=waiting;waiting=null;rest=PAUSE;send(Mail.WEAR,0,s);}
    static void send(int kind,int number,String text){if(kind!=Mail.GESTURE)flush();if(linked)Mail.line.sendToServer(new Mail.Up(kind,number,text));}
    static void receive(Mail.Down m){
        switch(m.kind()){
            case Mail.TRUNK->{
                if(incoming==null)incoming=new StringBuilder();
                if(incoming.length()<Trunk.TEXT)incoming.append(m.text());
                if(m.number()>0)return;
                Trunk t=Trunk.parse(incoming.toString());incoming=null;if(t!=null){
                    // A server with an older version forgets which presets were known. Then the rotation on this computer counts, or it would start again with every visit.
                    if(t.dated&&!trunk.dated)t.turn(trunk);
                    trunk=t;ready=true;dress();told();}
            }
            case Mail.WORN->{
                var me=Minecraft.m_91087_().f_91074_;if(me!=null&&m.who().equals(me.m_20148_()))return;
                if(m.text().isEmpty()){Avatar.others.remove(m.who());return;}
                Look l=Look.parse(m.text(),true);if(l!=null)Avatar.others.computeIfAbsent(m.who(),k->new Avatar()).wear(l);
            }
            case Mail.MOVE->{var a=Avatar.others.get(m.who());if(a!=null)a.gait.play(m.number());}
            default->{}
        }
    }

    /** Outfits that rest since the last visit, and whether the wardrobe of before was put aside. */
    private static final Set<String> news=new TreeSet<>();private static boolean kept;
    /** Says once that outfits rest and what is worn instead. */
    private static void told(){
        news.addAll(trunk.rested);trunk.rested.clear();if(news.isEmpty())return;
        int n=news.size();Notice.show(worn(),n==1?news.iterator().next()+" rests for now":n+" outfits rest for now","Other pieces take their place");news.clear();
    }

    // ------------------------------------------------------------------ what the player does
    static Look worn(){return trunk.look(trunk.worn);}
    private static void dress(){Avatar.self.wear(worn());}
    /** Puts on a look and remembers it, here and on the server. null takes everything off. */
    static void wear(Look l){
        if(l==null)trunk.worn="";
        else{if(l.custom())trunk.save(l);else trunk.adjust(l);trunk.worn=Trunk.key(l);}
        calm=0;dress();worn(l==null?"":l.text());dirty();
    }
    static boolean save(Look l){
        if(l.custom()){if(!trunk.save(l))return false;send(Mail.SAVE,0,l.text());}else{trunk.adjust(l);send(Mail.ADJUST,0,l.text());}
        if(Trunk.key(l).equals(trunk.worn)){dress();worn(l.text());}
        dirty();return true;
    }
    static void delete(String id){boolean on=trunk.worn.equals("my:"+id);trunk.delete(id);send(Mail.DELETE,0,id);if(on){dress();worn("");}dirty();}
    static void lists(){send(Mail.LISTS,0,trunk.lists());dirty();}
    static void gesture(int n){Avatar.self.gait.play(n);send(Mail.GESTURE,n,"");}
    /** The way the keys were last used, and for how many ticks nothing was changed. */
    private static int way=1,calm;
    /** What a key would put on is made before it is pressed: the next outfit in the direction of the last press, then the one the other way. Never more than these two. */
    private static void ahead(){
        var me=Avatar.self;if(!ready||Minecraft.m_91087_().f_91074_==null)return;
        if(me.look!=null&&!me.finished()){calm=0;return;}
        if(!Composer.lift()||calm>30)return;
        if(++calm!=6&&calm!=30)return;
        Look l=neighbour(calm==6?way:-way);if(l!=null)Composer.ahead(l,!l.armor&&l.wood==0?Gear.NONE:me.gear);
    }
    private static Look neighbour(int step){
        var list=trunk.rotation;int n=list.size(),i=list.indexOf(trunk.worn.isEmpty()?"none":trunk.worn);if(n==0)return null;
        return trunk.look(list.get(i<0?(step>0?0:n-1):Math.floorMod(i+step,n)));
    }
    /** The next or previous look of the rotation. */
    static void cycle(int step){
        if(!ready)return;way=step<0?-1:1;
        var list=trunk.rotation.stream().filter(k->k.equals("none")||trunk.has(k)).toList();var player=Minecraft.m_91087_().f_91074_;
        if(list.isEmpty()){if(player!=null)Notice.show(null,Component.m_237115_("finest_fashion.rotation.empty").getString(),"Rotation");return;}
        int i=list.indexOf(trunk.worn.isEmpty()?"none":trunk.worn);
        i=i<0?(step>0?0:list.size()-1):Math.floorMod(i+step,list.size());
        Look l=trunk.look(list.get(i));wear(l);
        if(player!=null)Notice.show(l,l==null?Component.m_237115_("finest_fashion.own_skin").getString():l.name,l==null?"As you are":"Now wearing  ·  "+(i+1)+" of "+list.size());
    }

    // ------------------------------------------------------------------ the file
    static void dirty(){wait=40;}
    private static Trunk load(){
        Path f=Taste.folder();if(f==null)return new Trunk();
        try{
            Path now=f.resolve("wardrobe.json");
            if(Files.isRegularFile(now)&&Files.size(now)<=4L*Trunk.TEXT){
                Trunk t=Trunk.parse(Files.readString(now));
                // Pieces are about to be replaced for good. The file as it was stays beside the new one.
                if(t!=null&&!t.rested.isEmpty()){Path old=f.resolve("wardrobe-before-2.2.json");try{if(!Files.exists(old))Files.copy(now,old);kept=true;}catch(IOException e){kept=false;}}
                if(t!=null)return t;
                // Never write over something that could not be read.
                Files.move(now,f.resolve("wardrobe-unreadable-"+System.currentTimeMillis()+".json"));
            }
            Path old=f.resolveSibling("finest_fashion-wardrobe.txt");
            if(Files.isRegularFile(old))return migrate(Files.readAllLines(old));
        }catch(IOException e){/* Start with an empty wardrobe. */}
        return new Trunk();
    }
    /** Switches chosen with versions before 2.0. */
    static Trunk migrate(List<String> lines){
        Trunk t=new Trunk();
        for(String line:lines){
            String[] a=line.trim().split(" ");
            if(a.length==3&&Catalog.known(a[0])&&a[1].matches("[0-9]{1,3}")&&a[2].matches("[0-3]")){Look l=Look.preset(a[0]);l.state=Integer.parseInt(a[1])&255;l.pose=Integer.parseInt(a[2]);t.adjust(l);}
        }
        return t;
    }
    private static void write(){wait=0;Taste.write("wardrobe.json",trunk.text());}
}

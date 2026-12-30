package dev.finestfashion;

import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.regex.*;
import com.google.gson.*;
import net.minecraft.ChatFormatting;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.*;
import net.minecraftforge.client.event.RegisterClientCommandsEvent;

/**
 * Tells the player in the chat that a newer Finest Fashion is out, once per start of the game, and never again after a click on the words behind it.
 * It asks one public address for one number. Nothing about the player, the world or the computer is sent, nothing is downloaded, and nobody is led to a page.
 */
final class Herald {
    private Herald(){}
    /**
     * Where the number of the latest finished version stands: the public release list of the project. GitHub leaves out drafts and trials there.
     * As long as the project is private the answer is "not found", which is the same as no news. It needs no key, and none may ever be put here.
     */
    static final String SOURCE="https://api.github.com/repos/DerpyMeow/finest-fashion/releases/latest";
    /** Another address for tests: -Dfinest_fashion.update_source=. Only a secure one, or one on this computer. */
    static final String OTHER="finest_fashion.update_source";
    private static final String OFF="/finest_fashion updates off";
    static final int PATIENCE=5000,MOST=1<<18;
    private static boolean asked,told;private static String found;private static int due;

    /** A world was entered. */
    static void enter(){
        due=0;if(!Taste.notices||told)return;
        if(found!=null){due=40;return;}
        if(asked)return;asked=true;String from=System.getProperty(OTHER,SOURCE),mine=installed();if(mine.isEmpty())return;
        var t=new Thread(()->{
            String v=null;try{v=latest(from);}catch(IOException|RuntimeException e){/* No news. It is not worth a word, and nobody tries again before the next start. */}
            String news=v!=null&&newer(v,mine)?plain(v):null;if(news!=null)Minecraft.m_91087_().execute(()->{found=news;if(Minecraft.m_91087_().f_91074_!=null)due=40;});
        },"Finest Fashion news");t.setDaemon(true);t.start();
    }
    /** Once a tick. A moment after the world is there, so the words are not lost among those of the server. */
    static void tick(){
        if(due==0||--due>0||!Taste.notices||told||found==null||Minecraft.m_91087_().f_91074_==null)return;told=true;
        say(Component.m_237110_("finest_fashion.update.available",found,installed()).m_130946_(" ").m_7220_(Component.m_237115_("finest_fashion.update.disable").m_130948_(Style.f_131099_.m_131140_(ChatFormatting.GRAY).m_131162_(true)
            .m_131142_(new ClickEvent(ClickEvent.Action.SUGGEST_COMMAND,OFF)).m_131144_(new HoverEvent(HoverEvent.Action.f_130831_,Component.m_237115_("finest_fashion.update.hover"))))));
    }
    private static void say(Component c){Minecraft.m_91087_().f_91065_.m_93076_().m_93785_(Component.m_237113_("[Finest Fashion] ").m_130940_(ChatFormatting.GOLD).m_7220_(Component.m_237119_().m_130940_(ChatFormatting.WHITE).m_7220_(c)));}
    /**
     * A click on the words. Forge runs commands of the client only when they are typed. A clicked one would go to the server, which does not know it.
     * So the click is taken here. Where another mod draws the chat, the click writes the command into the line, and Enter does the same.
     */
    static boolean click(net.minecraft.client.gui.screens.Screen s,double x,double y,int button){
        if(button!=0||!(s instanceof net.minecraft.client.gui.screens.ChatScreen))return false;
        var style=Minecraft.m_91087_().f_91065_.m_93076_().m_93800_(x,y);var c=style==null?null:style.m_131182_();
        if(c==null||!OFF.equals(c.m_130623_()))return false;listen(false);say(Component.m_237115_("finest_fashion.update.off"));return true;
    }
    /** From the click, the command or the settings of the salon. Kept on this computer only. */
    static void listen(boolean on){
        Taste.notices=on;Taste.save();if(!on)due=0;
    }
    /** Commands of this computer. They never reach a server and need no rights there. */
    static void commands(RegisterClientCommandsEvent e){
        var updates=net.minecraft.commands.Commands.m_82127_("updates");
        for(boolean on:new boolean[]{true,false})updates.then(net.minecraft.commands.Commands.m_82127_(on?"on":"off").executes(c->{listen(on);say(Component.m_237115_("finest_fashion.update."+(on?"on":"off")));return 1;}));
        e.getDispatcher().register(net.minecraft.commands.Commands.m_82127_("finest_fashion").then(updates));
    }
    static String installed(){return FinestFashion.VERSION;}

    // ------------------------------------------------------------------ the question
    /** The version at an address, or null if there is no finished one. Waits, so it is only for a thread of its own. */
    static String latest(String from)throws IOException{
        var at=new URL(from);boolean here=at.getHost().equals("127.0.0.1")||at.getHost().equals("localhost");
        if(!at.getProtocol().equals("https")&&!(here&&at.getProtocol().equals("http")))return null;
        long end=System.nanoTime()+2L*PATIENCE*1_000_000;var c=(HttpURLConnection)at.openConnection();
        try{
            c.setConnectTimeout(PATIENCE);c.setReadTimeout(PATIENCE);c.setUseCaches(false);c.setRequestProperty("User-Agent","Finest-Fashion");c.setRequestProperty("Accept","application/json");
            if(c.getResponseCode()!=200)return null;var out=new ByteArrayOutputStream();var b=new byte[8192];
            try(var in=c.getInputStream()){for(int n;(n=in.read(b))>0;){out.write(b,0,n);if(out.size()>MOST||System.nanoTime()>end)return null;}}
            return stable(out.toString(StandardCharsets.UTF_8));
        }finally{c.disconnect();}
    }
    /** The version a text names: {"tag_name":"v3.4.1","draft":false,"prerelease":false} or {"version":"3.4.1"}. null for drafts, trials and everything that is no version. */
    static String stable(String text){
        try{
            var o=JsonParser.parseString(text).getAsJsonObject();for(String k:new String[]{"draft","prerelease"})if(o.has(k)&&o.get(k).getAsBoolean())return null;
            String v=(o.has("tag_name")?o.get("tag_name"):o.get("version")).getAsString().trim();var m=FORM.matcher(v);return m.matches()&&m.group(5)==null?v:null;
        }catch(RuntimeException e){return null;}
    }
    /** 3.4.0, v3.4.0, 3.4, 3.4.0-rc.1, 3.4.0+5 */
    private static final Pattern FORM=Pattern.compile("[vV]?(\\d{1,9})\\.(\\d{1,9})(?:\\.(\\d{1,9}))?(?:\\.(\\d{1,9}))?(-[0-9A-Za-z.-]{1,40})?(?:\\+[0-9A-Za-z.-]{1,40})?");
    /** Whether a finished version is really newer than the installed one. A trial is older than the version it leads to. */
    static boolean newer(String a,String b){
        var x=FORM.matcher(a.trim());var y=FORM.matcher(b.trim());if(!x.matches()||!y.matches()||x.group(5)!=null)return false;
        for(int i=1;i<5;i++){int p=x.group(i)==null?0:Integer.parseInt(x.group(i)),q=y.group(i)==null?0:Integer.parseInt(y.group(i));if(p!=q)return p>q;}
        return y.group(5)!=null;
    }
    /** Without the v and without what stands behind a plus. */
    private static String plain(String v){v=v.trim();if(v.startsWith("v")||v.startsWith("V"))v=v.substring(1);int i=v.indexOf('+');return i<0?v:v.substring(0,i);}
}

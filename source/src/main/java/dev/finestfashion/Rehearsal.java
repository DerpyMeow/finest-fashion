package dev.finestfashion;

import java.util.*;
import com.mojang.blaze3d.vertex.PoseStack;
import dev.finestfashion.FinestFashion.*;

/**
 * Before the first world is entered, a few figures nobody sees walk, sit and turn in very different clothes.
 * Java makes fast code only for what it has seen so far. Every outfit that did something new used to throw that code away, and the game stuttered until it was made again,
 * unless somebody had looked through all outfits first. This does it for the player, on a thread of its own, once per start of the game. It draws nothing and keeps nothing.
 */
final class Rehearsal implements Runnable {
    /** Only one may use the table of the figures. The game takes it back between two poses. */
    private static final Object TABLE=new Object();
    private static volatile Thread thread;private static volatile boolean over;private static boolean begun;
    /** Seconds it takes at most. */
    private static final int LONG=20;
    static void begin(){
        if(begun||Boolean.getBoolean("finest_fashion.unrehearsed")||Runtime.getRuntime().availableProcessors()<4)return;begun=true;
        var t=new Thread(new Rehearsal(),"Finest Fashion rehearsal");t.setDaemon(true);t.setPriority(Hands.CALM);thread=t;t.start();
    }
    /** A world is entered, or somebody real is about to be dressed. At the start of a frame, so that nothing is drawn while a figure of the rehearsal lies on the table. */
    static void end(){if(thread==null)return;over=true;synchronized(TABLE){thread=null;}}

    private record Role(Look look,Gear gear){}
    /** Clothes that differ in what they ask of the code: the first gowns, a cape, a stole, trains, short and close skirts, trousers, a hood, a fan, a bag, an umbrella, armor. */
    private static List<Role> roles(){
        var all=new ArrayList<Role>();
        for(String id:new String[]{"violet","crimson","winter","couturiere","verdant","woodland","pearlregalia","houndstoothatelier","cameltartan","rosesoiree","crimsonoperarobe","mourning"}){
            if(!Catalog.known(id))continue;Look l=Look.preset(id);int n=all.size();
            if(n%3==1)l.state|=Look.FAN;if(n%2==1)l.state^=Look.GRAND;l.pose=n%4;l.sprint=n%2;l.walk=n%3;l.idle=n%3==2?1:0;
            if(n==4||n==8)l.edit("handbag").from=new ArrayList<>(Catalog.OPTIONS.get("handbag")).get(n%4);
            if(n==5||n==7)for(String s:Catalog.sources())if(Catalog.has(s,"umbrella")){l.edit("umbrella").from=s;break;}
            // A skirt under strange cloth, a short one on another figure.
            if(n==6)l.edit("overskirt").from="verdant";if(n==9)l.edit("bodice").from="winter";if(n==10)l.edit("skirt").from="emerald";
            all.add(new Role(l,n==2?Gear.suit(Gear.IRON):Gear.NONE));
        }
        return all;
    }
    @Override public void run(){
        try{
            long end=System.nanoTime()+LONG*1_000_000_000L;var cast=new ArrayList<Figure>();
            // First a few points of everything, so that each way has been gone once before the fast code is made. Then whole poses.
            for(int lap=0;lap<5;lap++){
                if(lap==0)for(var r:roles()){
                    if(over||System.nanoTime()>end)return;var m=Composer.make(r.look,r.gear);if(m.wardrobe==null)continue;m.pressed();var f=new Figure();cast.add(f);
                    synchronized(TABLE){if(over)return;f.avatar.rehearse(m,r.look,r.gear);}play(f,cast.size(),40);play(cast.get(cast.size()/2),cast.size(),40);
                }else for(int i=0;i<cast.size();i++)play(cast.get(i),lap+i,lap==1?40:lap<4?400:Integer.MAX_VALUE);
                if(over||System.nanoTime()>end)return;
            }
        }catch(Throwable t){/* Nothing depends on it. The game does the same work a little later. */}
        finally{thread=null;}
    }
    /** All ways to move, two moments of each. grain: how many points of a panel are posed. */
    private static void play(Figure f,int turn,int grain){
        var a=f.avatar.actor;var stack=new PoseStack();
        for(int act=0;act<16;act++){
            synchronized(TABLE){
                if(over||Figure.dress()==null)return;
                f.act=act<7?act:0;a.riding=act==7||act==8;a.mounted=act==8;a.swimming=act==9;a.gliding=act==10;a.climbing=act==11;a.busy=act==12;a.free[turn&1]=act!=13;a.punch=act==14;a.swing=act==14?.4f:0;a.wings=act==10;a.wet=act==9;f.look=act*4-30;f.nod=act*3-20;
                f.avatar.grain=grain;f.avatar.loom.alone=true;
                for(int k=0;k<2;k++){for(int i=0;i<(k==0?4:3);i++)f.tick();f.draw(stack,null,15728880,.3f+.4f*k);}
            }
        }
        synchronized(TABLE){if(!over)f.act=0;}
    }
}

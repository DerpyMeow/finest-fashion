package dev.finestfashion;

import java.util.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import dev.finestfashion.FinestFashion.*;

/**
 * One dressed figure. The drawing code works on the fields of Events and Wardrobe, a table with room for one figure.
 * load() clears the table and lays out another one. All of this happens on the render thread, never while panels are being bent.
 */
final class Avatar {
    /** The figure on the table. */
    static Avatar at;
    /** The player at this computer. */
    static final Avatar self=new Avatar(Events.motion);
    static{at=self;}
    static final Map<UUID,Avatar> others=new HashMap<>();
    static Avatar of(AbstractClientPlayer p){
        if(p==Minecraft.m_91087_().f_91074_)return self;
        return Taste.others?others.get(p.m_20148_()):null;
    }

    final Motion motion;
    final Loom loom=new Loom(),sleeve=new Loom();
    final Actor actor=new Actor();
    /** What she is meant to wear, and what she already wears. They differ for the moment a new look is being made. */
    Look look,shown;private int age;
    /** The real armor over it. set: chosen for a figure that has no equipment of its own. */
    Gear gear=Gear.NONE,set;private Gear forged=Gear.NONE;private int seen=-1;
    /** Where animations and real armor are kept. */
    final Gait gait=new Gait();
    /** Her handbag. */
    final Purse purse=new Purse();
    /** Her umbrella. */
    final Parasol parasol=new Parasol();
    /** How much a hand belongs to a bag or an umbrella, and how far it closes round it. */
    float holds(int i){return Math.max(purse.holds[i],parasol.holds[i]);}
    float clasps(int i){return Math.max(purse.clasps[i],parasol.clasps[i]);}
    Object last;
    /** Where the palms are and how they are turned, in the space of the figure, for figures that show things in their hands. */
    org.joml.Matrix4f[] palms;
    private boolean worn,fan,stole,grand,crimson,gloves=true,crimsonGrand,firstCurls,crimsonCurls=true,crimsonFan,crimsonStole;
    private int pose,crimsonPose,index=-1,crimsonFlags,memoryPose;
    private Wardrobe current;private Wardrobe[] entries;
    Avatar(){this(new Motion());}
    private Avatar(Motion m){motion=m;}

    void load(){
        if(at==this)return;
        at.store();at=this;
        Events.worn=worn;Events.fan=fan;Events.stole=stole;Events.grand=grand;Events.crimson=crimson;Events.gloves=gloves;Events.crimsonGrand=crimsonGrand;Events.firstCurls=firstCurls;
        Events.crimsonCurls=crimsonCurls;Events.crimsonFan=crimsonFan;Events.crimsonStole=crimsonStole;Events.pose=pose;Events.crimsonPose=crimsonPose;Events.motion=motion;
        Wardrobe.index=index;Wardrobe.crimsonFlags=crimsonFlags;Wardrobe.crimsonPose=memoryPose;Wardrobe.current=current;
    }
    private void store(){
        worn=Events.worn;fan=Events.fan;stole=Events.stole;grand=Events.grand;crimson=Events.crimson;gloves=Events.gloves;crimsonGrand=Events.crimsonGrand;firstCurls=Events.firstCurls;
        crimsonCurls=Events.crimsonCurls;crimsonFan=Events.crimsonFan;crimsonStole=Events.crimsonStole;pose=Events.pose;crimsonPose=Events.crimsonPose;
        index=Wardrobe.index;crimsonFlags=Wardrobe.crimsonFlags;memoryPose=Wardrobe.crimsonPose;current=Wardrobe.current;
    }
    boolean dressed(){return at==this?Events.worn:worn;}
    Wardrobe outfit(){return at==this?Wardrobe.current:current;}

    /** Chooses clothes. They are put on as soon as they are ready, and what she wore stays on until then. */
    void wear(Look l){look=l==null?null:l.copy();change(false);}
    void change(boolean wait){
        if(look==null){if(dressed()){with(()->Events.worn=false);loom.key=null;}shown=null;return;}
        if(shown!=null&&age==Composer.age&&gear().equals(forged)&&look.equals(shown))return;
        // Only the way she moves is different.
        if(shown!=null&&age==Composer.age&&gear().equals(forged)&&Composer.key(look).equals(Composer.key(shown))){with(()->settle(look));shown=look.copy();return;}
        int now=Composer.age;Gear g=gear();var m=Composer.get(look,g,wait);
        if(m!=null)put(m,g,now);
    }
    /** For a figure nobody sees: how many points of a panel are posed, or 0 for a real one. Hers are never drawn. */
    int grain;
    void rehearse(Composer.Made m,Look l,Gear g){look=l;set=g;put(m,g,Composer.age);}
    private void put(Composer.Made m,Gear g,int now){
        with(()->{
            boolean fresh=!Events.worn;
            Wardrobe.current=m.wardrobe==null?null:m.wardrobe.own();
            boolean made=m.wardrobe!=null&&m.wardrobe.composed;Events.crimson=!look.base.equals("violet")||made;
            Wardrobe.index=made?-3:look.base.equals("violet")||look.base.equals("crimson")?-1:Arrays.asList(Wardrobe.ids).indexOf(look.base);
            settle(look);Events.worn=true;
            if(fresh)motion.reset((Actor)null);
        });
        dyes=m.dyes;shown=look.copy();forged=g;age=now;loom.key=null;
    }
    private Set<Dye.Slot> dyes=Set.of();
    Set<Dye.Slot> dyes(){return dyes;}
    /** Whether she already wears everything that was asked for, armor included. */
    boolean finished(){return shown!=null&&look!=null&&age==Composer.age&&gear().equals(forged)&&Composer.key(shown).equals(Composer.key(look));}
    /** Lays the switches of a look on the table. */
    private void settle(Look l){
        if(!Events.crimson){
            Events.grand=l.on(Look.GRAND);Events.firstCurls=l.on(Look.HAIR);Events.stole=l.on(Look.OUTER);Events.fan=l.on(Look.FAN);Events.pose=l.pose;return;
        }
        Wardrobe w=Wardrobe.current;int bits=l.state;
        if(w!=null&&w.composed)bits=w.flags=w.flags&~Look.FAN|l.state&Look.FAN;else if(w!=null){w.flags=l.state;w.pose=l.pose;}
        Wardrobe.apply(bits,l.pose);
    }
    void with(Runnable work){Avatar before=at;load();try{work.run();}finally{before.load();}}
    Gear gear(){return look==null||!look.armor&&look.wood==0?Gear.NONE:set!=null?set:gear;}
    /** Nanoseconds between two poses, and when the last one was made. */
    private long pause,posed;
    /** Nobody sees more than so many poses a second on somebody far away. She still moves and turns with every frame. */
    void pace(AbstractClientPlayer p){
        pause=0;var c=net.minecraft.client.Minecraft.m_91087_();if(p==c.f_91074_||c.f_91063_==null)return;
        double d=c.f_91063_.m_109153_().m_90583_().m_82554_(p.m_20182_());int q=Taste.quality;
        pause=d<(q==0?20:q==1?10:5)?0:1_000_000_000L/(q==0?60:q==1?45:30)*(d<48?1:2);
    }
    boolean rests(Loom l){
        if(pause==0||l.key==null)return false;long now=System.nanoTime();if(now-posed<pause)return true;posed=now;return false;
    }
    void refresh(AbstractClientPlayer p){if(p.f_19797_!=seen){seen=p.f_19797_;gear=Gear.of(s->p.m_6844_(s));}refresh();}
    /** Once a frame, before she is drawn. */
    void refresh(){
        if(look!=null&&(shown==null||age!=Composer.age||!gear().equals(forged)||!look.equals(shown)))change(false);
        if(!dyes.isEmpty())Dye.touch(dyes);
    }
}

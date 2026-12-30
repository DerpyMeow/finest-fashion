package dev.finestfashion;

import java.util.*;
import java.util.function.Supplier;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.network.*;
import net.minecraftforge.network.simple.SimpleChannel;

/**
 * Messages between the players. Only choices travel, as short checked texts, never meshes, pictures or poses.
 * A server without the mod and a player without it are both fine: then everyone simply sees their own.
 */
final class Mail {
    private Mail(){}
    /** Raise it only if the form of the messages changes, because players with different numbers cannot meet. An older server leaves out pieces it does not know. */
    static final String VERSION="3";
    /** To the server. */
    static final int WEAR=0,SAVE=1,DELETE=2,ADJUST=3,LISTS=4,GESTURE=5,START=6,FIGURE=7,REGAL=8;
    /** To a player. */
    static final int TRUNK=20,WORN=21,MOVE=22,WALK=23;
    static final int LONGEST=30000;
    static SimpleChannel line;
    static void open(){
        line=NetworkRegistry.newSimpleChannel(new ResourceLocation("finest_fashion","main"),()->VERSION,v->v.equals(VERSION)||NetworkRegistry.ABSENT.version().equals(v)||NetworkRegistry.ACCEPTVANILLA.equals(v),v->v.equals(VERSION)||NetworkRegistry.ABSENT.version().equals(v)||NetworkRegistry.ACCEPTVANILLA.equals(v));
        line.registerMessage(0,Up.class,Up::write,Up::read,Mail::arrive,Optional.of(NetworkDirection.PLAY_TO_SERVER));
        line.registerMessage(1,Down.class,Down::write,Down::read,Mail::deliver,Optional.of(NetworkDirection.PLAY_TO_CLIENT));
    }
    /** @param number an entity or a gesture */
    record Up(int kind,int number,String text){
        void write(FriendlyByteBuf b){b.writeByte(kind);b.m_130130_(number);b.m_130072_(text,LONGEST);}
        static Up read(FriendlyByteBuf b){return new Up(b.readByte(),b.m_130242_(),b.m_130136_(LONGEST));}
    }
    record Down(int kind,UUID who,int number,String text){
        void write(FriendlyByteBuf b){b.writeByte(kind);b.m_130077_(who);b.m_130130_(number);b.m_130072_(text,262144);}
        static Down read(FriendlyByteBuf b){return new Down(b.readByte(),b.m_130259_(),b.m_130242_(),b.m_130136_(262144));}
    }

    // ------------------------------------------------------------------ on the server
    /** Messages a player may still send. A few refill every tick, so nobody can keep a server busy with dresses. */
    private static final Map<UUID,double[]> budget=new HashMap<>();
    private static boolean allowed(ServerPlayer p){
        double now=p.f_8924_.m_129921_();var b=budget.computeIfAbsent(p.m_20148_(),k->new double[]{40,now});
        b[0]=Math.min(40,b[0]+(now-b[1])*.5);b[1]=now;if(b[0]<1)return false;b[0]--;return true;
    }
    private static void arrive(Up m,Supplier<NetworkEvent.Context> from){
        var c=from.get();ServerPlayer p=c.getSender();
        c.enqueueWork(()->{if(p!=null&&allowed(p))handle(m,p);});c.setPacketHandled(true);
    }
    private static void handle(Up m,ServerPlayer p){
        var book=Chronicle.of(p.f_8924_);UUID id=p.m_20148_();
        switch(m.kind){
            case START->{
                // The first visit to this world: the wardrobe the player brings along.
                if(book.find(id)==null){var t=book.trunk(id);var n=new Look.Notes();Look l=Look.parse(m.text,true,n);if(l!=null)t.wear(l,n);book.m_77762_();}
                send(p,id,TRUNK,0,book.trunk(id));if(!book.trunk(id).rested.isEmpty()){book.trunk(id).rested.clear();book.m_77762_();}announce(p,book.trunk(id));
                // Now the player's side is ready for the others as well. Anything sent earlier would be lost while the world loads.
                for(var q:p.f_8924_.m_6846_().m_11314_()){var o=book.find(q.m_20148_());if(q!=p&&o!=null&&!o.worn.isEmpty()){line.send(PacketDistributor.PLAYER.with(()->p),new Down(WORN,q.m_20148_(),0,worn(o)));line.send(PacketDistributor.PLAYER.with(()->p),new Down(WALK,q.m_20148_(),Regal.code(o),""));}}
                regal(p,book.trunk(id),false);
            }
            case WEAR->{
                var t=book.trunk(id);
                if(m.text.isEmpty())t.worn="";
                else{var n=new Look.Notes();Look l=Look.parse(m.text,true,n);if(l==null||!t.wear(l,n))return;}
                book.m_77762_();announce(p,t);
            }
            case SAVE->{Look l=Look.parse(m.text,true);if(l!=null&&l.custom()){book.trunk(id).save(l);book.m_77762_();}}
            case ADJUST->{var n=new Look.Notes();Look l=Look.parse(m.text,true,n);if(l!=null&&!l.custom()&&n.base==null){book.trunk(id).adjust(l);book.m_77762_();}}
            case DELETE->{if(m.text.matches("[a-z0-9]{4,24}")){var t=book.trunk(id);t.delete(m.text);book.m_77762_();}}
            case LISTS->{if(book.trunk(id).lists(m.text))book.m_77762_();}
            case GESTURE->{if(m.number>=0&&m.number<16&&!p.m_5833_())line.send(PacketDistributor.TRACKING_ENTITY.with(()->p),new Down(MOVE,id,m.number,""));}
            case REGAL->{var t=book.trunk(id);Regal.set(t,m.number);book.m_77762_();regal(p,t,false);}
            case FIGURE->Mannequin.edit(p,m.number,m.text);
            default->{}
        }
    }
    private static boolean here(ServerPlayer p){return line.isRemotePresent(p.f_8906_.f_9742_);}
    private static void send(ServerPlayer p,UUID who,int kind,int number,Trunk t){
        String s=t.text();
        // Long wardrobes arrive in pieces. number counts the pieces that still follow.
        int size=60000,n=(s.length()+size-1)/size;
        for(int i=0;i<n;i++){int rest=n-1-i;String part=s.substring(i*size,Math.min(s.length(),(i+1)*size));line.send(PacketDistributor.PLAYER.with(()->p),new Down(kind,who,rest,part));}
    }
    /** Tells everyone how she walks, and herself too if the game ended it. */
    static void regal(ServerPlayer p,Trunk t,boolean self){
        for(var q:p.f_8924_.m_6846_().m_11314_())if((self||q!=p)&&here(q))line.send(PacketDistributor.PLAYER.with(()->q),new Down(WALK,p.m_20148_(),Regal.code(t),""));
    }
    private static String worn(Trunk t){Look l=t==null?null:t.look(t.worn);return l==null?"":l.text();}
    private static void announce(ServerPlayer p,Trunk t){
        for(var q:p.f_8924_.m_6846_().m_11314_())if(q!=p&&here(q))line.send(PacketDistributor.PLAYER.with(()->q),new Down(WORN,p.m_20148_(),0,worn(t)));
    }
    @Mod.EventBusSubscriber(modid="finest_fashion")
    static final class Doors {
        @SubscribeEvent public static void enter(PlayerEvent.PlayerLoggedInEvent e){
            if(!(e.getEntity() instanceof ServerPlayer p))return;
            var book=Chronicle.of(p.f_8924_);var mine=book.find(p.m_20148_());
            if(mine!=null)announce(p,mine);
        }
        @SubscribeEvent public static void leave(PlayerEvent.PlayerLoggedOutEvent e){
            if(!(e.getEntity() instanceof ServerPlayer p))return;
            budget.remove(p.m_20148_());
            for(var q:p.f_8924_.m_6846_().m_11314_())if(q!=p&&here(q))line.send(PacketDistributor.PLAYER.with(()->q),new Down(WORN,p.m_20148_(),1,""));
        }
        @SubscribeEvent public static void stop(ServerStoppedEvent e){budget.clear();}
    }

    // ------------------------------------------------------------------ on the player's side
    private static void deliver(Down m,Supplier<NetworkEvent.Context> from){
        var c=from.get();c.enqueueWork(()->DistExecutor.unsafeRunWhenOn(Dist.CLIENT,()->()->Closet.receive(m)));c.setPacketHandled(true);
    }
}

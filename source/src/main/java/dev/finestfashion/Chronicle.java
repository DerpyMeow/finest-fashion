package dev.finestfashion;

import java.util.*;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.saveddata.SavedData;

/** The wardrobes of all players, stored with the world in data/finest_fashion.dat. */
final class Chronicle extends SavedData {
    private final Map<UUID,Trunk> trunks=new HashMap<>();
    /** Records that could not be read stay as they are, so a newer version can still open them. */
    private final Map<UUID,String> foreign=new HashMap<>();
    static Chronicle of(MinecraftServer s){return s.m_129783_().m_8895_().m_164861_(Chronicle::read,Chronicle::new,"finest_fashion");}
    private static final int PART=16000;
    static Chronicle read(CompoundTag t){
        var c=new Chronicle();var all=t.m_128469_("players");
        for(String k:all.m_128431_())try{
            UUID id=UUID.fromString(k);var p=all.m_128469_(k);var b=new StringBuilder();for(int i=0;i<p.m_128451_("parts");i++)b.append(p.m_128461_("t"+i));
            Trunk trunk=Trunk.parse(b.toString());if(trunk==null)c.foreign.put(id,b.toString());else{c.trunks.put(id,trunk);if(!trunk.rested.isEmpty()||trunk.renewed)c.m_77762_();}
        }catch(IllegalArgumentException e){/* No player. */}
        return c;
    }
    @Override public CompoundTag m_7176_(CompoundTag t){
        var all=new CompoundTag();var text=new HashMap<>(foreign);trunks.forEach((k,v)->text.put(k,v.text()));
        // A single text in saved data is limited, so long wardrobes are stored in parts.
        text.forEach((k,v)->{var p=new CompoundTag();int n=0;for(int i=0;i<v.length();i+=PART)p.m_128359_("t"+n++,v.substring(i,Math.min(v.length(),i+PART)));p.m_128405_("parts",n);all.m_128365_(k.toString(),p);});
        t.m_128405_("version",Trunk.VERSION);t.m_128365_("players",all);return t;
    }
    /** null if this player has never used the wardrobe in this world. */
    Trunk find(UUID id){return trunks.get(id);}
    Trunk trunk(UUID id){return trunks.computeIfAbsent(id,k->new Trunk());}
    void put(UUID id,Trunk t){trunks.put(id,t);foreign.remove(id);m_77762_();}
}

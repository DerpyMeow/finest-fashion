package dev.finestfashion;

import java.util.*;

/** Facts about how outfits are cut that the figure below them has to know. */
final class Couturier {
    // All of these may be asked about nothing at all, when a piece is not worn.
    private Couturier(){}
    /** Close skirts and short ones: no gathered linen, tights instead of stockings, and legs that carry the cloth. */
    static final Set<String> SLENDER=Catalog.trait("slender",Set.of("maison","olive","ermine","peony","camellia","glacier","gobelin","chapel","swan","organza"));
    /** All skirts the legs carry: the close ones, and minis, which are cut for the first figure. */
    static final Set<String> CLOSE=Catalog.trait("trousers",Catalog.trait("mini",SLENDER));
    /** Two legs of cloth. Each one goes with the leg inside it, and nothing hangs round both. */
    static final Set<String> TROUSERS=Catalog.trait("trousers",Set.of());
    /** Full gowns that stand off so little that the knees of somebody who swims reach further. They are let out over them. */
    static final Set<String> NARROW=Catalog.trait("narrow",Set.of());
    /** Color of the sheer tights an outfit is shown with. */
    static final Map<String,Integer> HOSE=new HashMap<>(Map.of("maison",0xe6bc9c,"olive",0x6a4a3e,"camellia",0xb98a68,"ermine",0xe6c4ae));
    /** Outfits whose tights carry small pearls. */
    static final Set<String> PEARLED=new HashSet<>(List.of("olive"));
    /** Hems above the knee, and slits. The linen below stays short there. */
    static final Set<String> SHORT=Catalog.trait("short",Set.of("maison","olive","camellia","ermine","organza"));
    /** Close skirts that reach the floor. */
    static final Set<String> COLUMNS=Catalog.trait("column",Set.of("ermine","peony","glacier","gobelin","chapel","swan","organza"));
    /** Height of the heels an outfit has, in pixels of the model. */
    static final Map<String,Float> HEELS=new HashMap<>(Map.of("maison",1.2f,"olive",1.2f,"ermine",1.2f,"peony",1.2f,"camellia",.8f,"glacier",1.2f,"gobelin",1.2f,"chapel",1.2f,"swan",.8f,"organza",1.2f));
    /** Boots of armor are flat. */
    static float heel(Look l,Gear g){String s=l.source("shoes");return s==null||g!=null&&g.feet()!=null?0:HEELS.getOrDefault(s,0f);}
    // Shoes that belong to no outfit say it in their traits.
    static{for(String s:Catalog.trait("flat",Set.of()))HEELS.put(s,0f);for(String s:Catalog.trait("heel",Set.of()))HEELS.put(s,.8f);for(String s:Catalog.trait("highheel",Set.of()))HEELS.put(s,1.2f);}
    /** Shoes that show the foot. */
    static final Set<String> OPEN=new HashSet<>(HEELS.keySet());
    static{OPEN.removeAll(Catalog.trait("closed",Set.of()));}
}

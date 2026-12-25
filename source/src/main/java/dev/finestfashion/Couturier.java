package dev.finestfashion;

import java.util.*;

/** Facts about how outfits are cut that the figure below them has to know. */
final class Couturier {
    private Couturier(){}
    /** Close skirts and short ones: no gathered linen, tights instead of stockings, and legs that carry the cloth. */
    static final Set<String> SLENDER=new HashSet<>();
    /** Color of the sheer tights an outfit is shown with. */
    static final Map<String,Integer> HOSE=new HashMap<>();
}

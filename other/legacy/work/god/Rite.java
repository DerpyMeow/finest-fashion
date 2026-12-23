package dev.mian.ronova.ability;
import dev.mian.ronova.Ronova;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.*;
import java.util.Locale;
public enum Rite implements Ability {
 DECREE("Decree of Death","Aim at a hostile. Judgment falls in 2s."),
 THREADS("Severance","Sever up to six threads in your gaze."),
 JUDGMENT("Final Judgment","Suspend eight foes. Cast again to execute."),
 DOMAIN("The Final Silence","Bind a 14-block circle. Recast to judge."),
 END("End of All Things","Send a death wave through nearby foes."),
 EYE("The All-Seeing Eye","Reveal nearby hostiles for eight seconds."),
 CLAIM("Claim Soul","Keep the nearest lingering soul."),
 RESTORE("Reversal of Fate","Give the claimed soul a new body."),
 ECHO("Soul Manifestation","Call a harmless echo for twelve seconds."),
 RELEASE("Release Soul","Let your claimed soul depart."),
 PRESENCE("Presence of Death","Repel nearby hostile mobs."),
 SOVEREIGN("Divine Sovereignty","Ward off fire, falls, drowning and poison."),
 SIGHT("Sight of Mortality","Reveal nearby creatures."),
 PERCEPTION("Soul Perception","Witness nearby deaths and gather traces."),
 IMMORTAL("Beyond Mortality","Survive an ordinary fatal blow. 30s recovery."),
 UNDEAD("Rule of the Undead","Quiet the dead and deflect their attacks."),
 REPRIEVE("Reprieve","Spare the condemned.");
 public final String title,hint;
 private final ResourceLocation id;
 Rite(String t,String h){title=t;hint=h;id=Ronova.id("celestial_"+name().toLowerCase(Locale.ROOT));}
 public ResourceLocation id(){return id;}
 public void cast(ServerPlayer p, ServerLevel l){Authority.cast(this,p,l);}
 public static final ResourceLocation FX=Ronova.id("celestial_rite");
 public static void install(){for(Rite r:values())Abilities.register(r);}
}

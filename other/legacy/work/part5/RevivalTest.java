package dev.mian.ronova.ability;
import static dev.mian.ronova.ability.Test.*;
import static dev.mian.ronova.ability.SoulTest.*;
import static dev.mian.ronova.ability.Reversal.*;
public class RevivalTest {
 static void use(boolean echo){new Reversal(echo).cast(p,world);}
 public static void main(String[] args){
  setup();soul();claim();assert size()==1;
  world.blocked=true;use(false);advance(10);assert size()==1;
  world.blocked=false;world.reject=true;use(false);advance(10);assert size()==1;
  world.reject=false;world.voidFloor=true;use(false);advance(10);assert size()==1;world.voidFloor=false;
  use(true);assert size()==1&&shades.size()==1;var m=shades.get(p.uuid).body();assert m.noAI&&m.immune&&m.hidden&&m.glow;
  advance(239);assert !m.removed;advance(1);assert m.removed&&shades.isEmpty();
  use(true);advance(20);use(true);assert shades.isEmpty()&&size()==1;advance(10);
  use(true);advance(20);use(false);assert shades.isEmpty()&&size()==0;
  var live=(net.minecraft.world.entity.Mob)world.mobs.get(world.mobs.size()-1);
  assert !live.noAI&&!live.hidden&&live.alive&&returned(live);
  live.alive=false;Harvest.notice(p,live);assert Harvest.deaths.isEmpty();
  System.out.println("No loss on failure, echo expiry, early dismissal, revival, anti-reharvest passed");
 }
}

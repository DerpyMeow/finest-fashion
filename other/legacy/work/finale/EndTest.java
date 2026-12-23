package dev.mian.ronova.ability;
import static dev.mian.ronova.ability.Test.*;
public class EndTest {
 public static void main(String[] args){
  setup();var key=new Silence();
  for(int i=0;i<7;i++){var a=new Zombie();a.level=world;a.z=2+i;world.mobs.add(a);}
  key.cast(p,world);assert Silence.bound.size()==6;advance(160);assert Silence.bound.isEmpty()&&RonovaDeath.calls==0;
  key.cast(p,world);assert Silence.fields.isEmpty();advance(240);
  key.cast(p,world);advance(20);key.cast(p,world);assert Silence.bound.isEmpty()&&RonovaDeath.calls==0;
  advance(380);key.cast(p,world);advance(20);cast();assert Silence.bound.isEmpty();advance(10);cast();advance(60);assert RonovaDeath.calls==0;
  advance(400);key.cast(p,world);cast();advance(60);assert RonovaDeath.calls==6&&m.alive;
  advance(400);key.cast(p,world);p.z=16;advance(1);assert Silence.fields.isEmpty()&&Silence.bound.isEmpty();
  System.out.println("Domain cap, expiry, cooldown, release, reprieve, execution and leaving passed");
 }
}

package dev.mian.ronova.ability;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.monster.Enemy;
import dev.mian.ronova.config.RonovaConfig;
public class Test {
 static class Zombie extends Mob implements Enemy{}
 static class Pet extends Zombie implements OwnableEntity{}
 static final Verdict ability=new Verdict();
 static final ServerLevel world=new ServerLevel();
 static final ServerPlayer p=new ServerPlayer();
 static Zombie m;
 static void setup(){
  Verdict.forget(p);p.authorized=true;p.sight=true;p.block=99;p.level=world;RonovaConfig.enabled=true;
  m=new Zombie();m.z=10;m.level=world;world.mobs.clear();world.mobs.add(m);
 }
 static void cast(){ability.cast(p,world);}
 static void advance(int count){while(count-->0)Verdict.tick();}
 public static void main(String[] args){
  for(int i=0;i<12;i++){
   setup();
   switch(i){
    case 0->p.block=7;case 1->m.immune=true;case 2->m.allied=true;case 3->m.x=5;
    case 4->p.sight=false;case 5->p.authorized=false;case 6->m.z=44;
    case 7,8,9->{LivingEntity front=i==7?new Pet():i==8?new ServerPlayer():new Mob();front.z=3;front.level=world;world.mobs.add(front);}
    case 10->RonovaConfig.enabled=false;case 11->m.removed=true;
   }
   cast();assert Verdict.pending.isEmpty():i;
  }
  for(int i=0;i<9;i++){
   setup();cast();assert Verdict.pending.size()==1;advance(59);assert m.alive;
   switch(i){case 0->cast();case 1->p.sight=false;case 2->p.authorized=false;case 3->m.z=46;case 4->m.removed=true;case 5->m.level=new ServerLevel();case 6->RonovaConfig.enabled=false;case 7->m.allied=true;case 8->Verdict.forget(p);}
   advance(20);assert m.alive&&Verdict.pending.isEmpty():i;
  }
  setup();var front=new Zombie();front.level=world;front.z=5;world.mobs.add(front);cast();
  advance(59);assert front.alive&&dev.mian.ronova.net.RonovaNetworking.phase==0;advance(1);assert !front.alive&&m.alive&&dev.mian.ronova.net.RonovaNetworking.phase==2;cast();assert Verdict.pending.isEmpty();
  advance(100);assert RonovaDeath.calls==1;
  System.out.println("Block occlusion, exclusions, reprieve, revalidation, nearest target, 60 ticks, cooldown OK");
 }
}

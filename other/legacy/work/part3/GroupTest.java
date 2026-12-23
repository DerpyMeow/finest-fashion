package dev.mian.ronova.ability;
import static dev.mian.ronova.ability.Test.*;
import static dev.mian.ronova.ability.Verdict.chosen;import static dev.mian.ronova.ability.Verdict.weave;
public class GroupTest {
 static void bind(){weave(p,world,p.uuid);advance(4);}
 public static void main(String[] args){
  setup();var a=new Zombie[7];a[0]=m;
  for(int i=1;i<7;i++){a[i]=new Zombie();a[i].x=4;a[i].z=6+i;a[i].level=world;world.mobs.add(a[i]);}
  bind();bind();assert chosen.isEmpty();
  for(int i=0;i<7;i++){a[i].x=0;bind();a[i].x=4;}
  assert chosen.get(p.uuid).targets().size()==6;
  Test.cast();advance(25);Test.cast();advance(60);assert RonovaDeath.calls==0;
  a[0].x=0;bind();p.sneak=true;bind();p.sneak=false;assert chosen.isEmpty();
  bind();advance(245);assert chosen.isEmpty()&&m.alive;
  bind();a[0].x=4;a[1].x=0;bind();a[1].x=4;a[2].x=0;bind();Test.cast();a[1].allied=true;
  advance(60);assert !a[0].alive&&a[1].alive&&!a[2].alive&&RonovaDeath.calls==2;
  System.out.println("Cap, unbind, clear, expiry, group reprieve and protected targets passed");
 }
}

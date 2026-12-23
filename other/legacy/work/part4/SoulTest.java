package dev.mian.ronova.ability;
import static dev.mian.ronova.ability.Test.*;
import static dev.mian.ronova.ability.Harvest.*;
public class SoulTest {
 static int size(){return inventory(p.data.m_128469_(ROOT)).size();}
 static void claim(){new Harvest().cast(p,world);advance(7);}
 static void soul(){var a=new Zombie();a.level=world;a.z=6;a.alive=false;notice(p,a);notice(p,a);advance(1);}
 public static void main(String[] a){
  setup();notice(p,m);advance(1);assert free.isEmpty();
  cast();advance(61);assert free.get(p.uuid).size()==1;
  p.z=35;claim();assert size()==0;p.z=0;claim();assert size()==1;
  claim();assert size()==1;soul();assert free.get(p.uuid).size()==1;
  advance(301);claim();assert size()==1;
  for(int i=0;i<6;i++){soul();claim();}
  assert size()==6;assert free.get(p.uuid).size()==1;
  p.sneak=true;claim();assert size()==5;Verdict.forget(p);assert size()==5&&free.isEmpty();
  System.out.println("Collection, duplicate prevention, canceled death, range, expiry, capacity, release and stored inventory passed");
 }
}

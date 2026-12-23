package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import net.minecraftforge.client.event.*;
import static java.lang.Math.*;
public class FlowCheck extends VVCheck {
 static float tip(int side,int axis){
  int i=(side==1?148:1)*32+7;
  return data[(emitted-Dress.crimsonMeshes[18].index.length+4*i)*8+axis];
 }
 static void pass(String f)throws Exception{step();render(f);}
 public static void main(String[] args)throws Exception{
  Setup.layers(new EntityRenderersEvent.AddLayers());d=Events.active.get(EntityRenderersEvent.AddLayers.current);
  step();Events.toggle.clicks++;step();Events.outfitKey.clicks++;step();Events.stoleKey.clicks++;
  pass(null);
  float rest=tip(1,2);float restX=tip(1,0);
  for(int j=0;j<16;j++){p.z+=.124;pass(j==15?"stride14":null);}
  float walk=tip(1,2);assert walk>rest+.48f;
  p.run=true;
  for(int j=0;j<22;j++){p.z+=.287;pass(j==21?"sprint14":null);}
  assert tip(1,2)>walk+.55f&&d.furGrip[0]==1&&d.furGrip[1]==1;
  System.out.printf("Forward run trail %.2f. Walk trail %.2f.%n",tip(1,2)-rest,walk-rest);
  p.run=false;pass(null);assert tip(1,2)>rest+.45;
  for(int j=0;j<52;j++)pass(null);
  assert abs(tip(1,2)-rest)<.26&&abs(tip(1,0)-restX)<.45;
  for(int j=0;j<5;j++){p.f_20883_-=19;pass(j==4?"spin14":null);}
  assert abs(tip(1,2)-tip(-1,2))>2;
  for(int j=0;j<44;j++)pass(null);
  assert abs(tip(1,2)-rest)<.26;
  p.f_20883_=0;p.z+=10;pass(null);
  assert abs(d.furPose[5])<.01;
  Events.fanKey.clicks++;Events.poseKey.clicks++;
  for(int j=0;j<16;j++)pass(j==4?"opening14":null);
  p.main.empty=false;
  for(int j=0;j<19;j++)pass(j==18?"swap14":null);
  assert d.arm==1&&d.carry==1&&d.furGrip[0]==0&&d.furGrip[1]==0;
  p.main.empty=true;Events.gloveKey.clicks++;Events.styleKey.clicks++;
  for(int j=0;j<19;j++)pass(null);
  p.run=true;
  for(int j=0;j<16;j++){p.z+=.27; pass(j==15?"glove14":null);}
  assert d.arm==-1&&d.carry==1&&d.furGrip[0]==1&&d.furGrip[1]==0;
  p.run=false;p.crouch=true;pass("low14");p.crouch=false;
  for(int j=0;j<8;j++){p.x+=.12;p.f_20883_+=18;p.y+=j<4?.17:-.17;pass(null);}
  Events.stoleKey.clicks++;pass(null);for(Spring s:Events.motion.fur)assert s.value==0&&s.rate==0;
  System.out.println("PASS: walk, run, coast, turn, settling, teleport, fan switch, bare grip, crouch, reset");
 }
}

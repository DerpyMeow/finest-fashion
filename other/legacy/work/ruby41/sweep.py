from pathlib import Path
s=Path('Check.java').read_text().replace('public class Check','class Stretch').replace('shot("still");','shot("still");measure(true);')
s=s.replace(' public static void main',''' static float[] rest;
 static double peak=0;static int frames;
 static void measure(boolean idle) {
  if(idle){rest=data.clone();return;}
  int start=base+extra;
  for(int i=13;i<16;i++)start-=Dress.meshes[i].index.length;
  double err=0,sum=0;
  for(int i=start;i<base+extra;i++) {
   int a=i*8,b=((i&~3)+((i+1)&3))*8;
   if(rest[a+2]<4||rest[b+2]<4)continue;
   double initial=0,now=0;
   for(int j=0;j<3;j++){
    double r=rest[a+j]-rest[b+j],m=data[a+j]-data[b+j];
    initial+=r*r;now+=m*m;
   }
   if(initial<.18*.18)continue;
   err+=Math.abs(Math.sqrt(now)-Math.sqrt(initial));sum+=Math.sqrt(initial);
  }
  frames++;
  peak=Math.max(peak,err/sum);
 }
 public static void main''')
s=s[:s.index('  Events.fanKey.clicks=1;')] + '''  p.run=true;
  for(int j=0;j<82;j++){p.z+=.287;step();render(false);if(j>=12)measure(false);}
  System.out.println("Max weighted mean absolute edge length change over "+frames+" consecutive sprint frames behind waist: "+peak);
 }
}'''
Path('Stretch.java').write_text(s)

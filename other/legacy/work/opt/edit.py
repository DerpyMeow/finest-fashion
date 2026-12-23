from pathlib import Path
for name in ['Presence','Aether','CelestialMotion']:
 s=Path('../divine/'+name+'.java').read_text()
 if name=='Presence':
  s=s.replace('actors.clear();active=neutral;', 'actors.clear();active=neutral;Fast.clear();').replace('active=style.celestial()?', 'Fast.begin(style.celestial(),a.distanceToCameraSq);\n        active=style.celestial()?')
 if name=='Aether':
  s=s.replace('int count=close?17:7;', 'int count=Fast.quality==0?(close?17:7):Fast.quality==2?(close?5:0):(close?12:4);').replace('if(p.air*p.move>.055)','if(Fast.quality!=2&&p.air*p.move>.055)')
 if name=='CelestialMotion':
  s=s.replace('private static float time;', '''static float time;
    static final float[] waves=new float[8193];
    static { for(int i=0;i<waves.length;i++)waves[i]=(float)sin(i*(2*PI/8192)); }
    static double wave(double angle){
        double t=angle*(8192/(2*PI));
        int n=(int)t;
        if(t<n)n--;
        int index=n&8191;
        return waves[index]+(t-n)*(waves[index+1]-waves[index]);
    }
    private static final float[][] sources=new float[3][];
    private static final Presence[] previous=new Presence[3];
    private static final float[] stamp=new float[3];
    private static final double[] sequence=new double[3];
''')
  s=s.replace('System.arraycopy(src,0,out,0,src.length);\n        Presence p=Presence.active;', '''Presence p=Presence.active;
        int key=out==wingPoints?0:out==sparklePoints?1:2;
        if(sources[key]==src && previous[key]==p && stamp[key]==time && sequence[key]==p.age)return out;
        if(sources[key]!=src) System.arraycopy(src,0,out,0,src.length);
        sources[key]=src;previous[key]=p;stamp[key]=time;sequence[key]=p.age;''')
  s=s.replace('double sun=','double flex=.67*sin(beat*1.24-1.12)+.82*p.vertical;\n        double sun=').replace('.67*sin(beat*1.24-1.12)+.82*p.vertical+side','flex+side')
  s=s.replace('double wave=sin(t*rate-z*.153-x*.046);','double wave=wave(t*rate-z*.153-x*.046);').replace('ripple=sin(2.41*t','ripple=wave(2.41*t').replace('double lift=cos((rate+.19)*t','double lift=wave(PI/2+(rate+.19)*t').replace(')*sin(rate*t-z*.18',')*wave(rate*t-z*.18')
 Path(name+'.java').write_text(s)

from pathlib import Path
p=Path('Render.java')
s='import dev.mian.ronova.client.look.CelestialMotion;\n'+Path('../Render.java').read_text()
s=s.replace('  public static void main',Path('export.java.part').read_text()+'  public static void main')
s=s.replace('    int S=Arrays','''    initialize();
    if(args.length>0 && (args[0].equals("video")||args[0].equals("stills"))){
        video(args[0].equals("stills"));return;
    }
    for(int f=0;f<=40;f++)update(f);
    int S=Arrays''')
s=s.replace('mesh.material==2?1.12f','mesh.material==2?(float)(1.11*(CelestialMotion.illuminate("eye_core",-1)&255)/255.)')
s=s.replace('double h=(double)j/height,w=(double)i/width;','double h=(double)j/height,w=(double)i/width;')
s=s.replace('double lum=.44+.46*h+.25*exp(-pow((w-.5)*3,2)-pow((h-.45)*2,2));','double lum=.41+.43*h+.27*max(0,1-3*(w-.5)*(w-.5)-1.9*(h-.45)*(h-.45));')
s=s.replace('18.1*S,0,1.25','18.1*S,0,.72').replace('11.4*S,0,1.4','11.4*S,0,1.16').replace('11.5*S,0,1.31','11.5*S,0,1.07')
p.write_text(s)

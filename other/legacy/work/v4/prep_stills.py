from pathlib import Path
s=Path('../v3/preview.py').read_text()
s=s.replace('for label in [','limbs=[]\nfor label in [').replace("        mesh(p,faces,2 if",'''        if name.startswith(('sleeve','boot')):
            side=1 if name.endswith("L") else -1
            p[:,:3]+=[5*side,2.,0] if name.startswith("sleeve") else [1.9*side,12.,0]
            limbs.append((p,faces,1))
            continue
        mesh(p,faces,2 if''')
s=s.replace('def box(', 'for layer in limbs:mesh(*layer)\ndef box(')
s=s.replace('box(-4,12,-2,4,12','box(-3.9,12,-2,4,12').replace('box(0,12,-2,4,12','box(-.1,12,-2,4,12')
Path('preview.py').write_text(s)
s=Path('../v3/Render.java').read_text()
s=s.replace("image.setRGB(i,j,pixel(0x18263e,(float)lum));","image.setRGB(i,j, (j<height*.52)?0x80aafa:0x4c6040);")
s=s.replace('(.8+.24*max','(.57+.26*max').replace('+.12*max(0,.82*nx','+.11*max(0,.82*nx')
s=s[:s.index('  static void video')]+s[s.index('  public static void main'):]
s=s[:s.index('    if(args.length>0 &&')]+'''    for(int f=0;f<=40;f++)update(f);
    ImageIO.write(view(1220,1450,0,0,36,0,6.73,0),"png",new File("front.png"));
    ImageIO.write(view(960,940,34,6,42,0,.26,0),"png",new File("angled.png"));
    ImageIO.write(view(950,840,83,4,45,0,-1.24,0),"png",new File("side.png"));
    ImageIO.write(view(950,840,166,5,44,0,-2,3),"png",new File("rear.png"));
    ImageIO.write(view(1720,920,0,1,17.3,0,.72,0),"png",new File("full.png"));
  }
}
'''
Path("Render.java").write_text(s)

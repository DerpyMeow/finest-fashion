from pathlib import Path
s=Path('../ruby3/Render.java').read_text().replace('skin=atlas;', 'skin=ImageIO.read(new File("out/assets/rudbeckia/textures/aubergine.png"));')
s=s.replace('meshes.add(new Mesh(p,q,tex));','''int limit=n>80000?1536:0;
      meshes.add(new Mesh(p,Arrays.copyOf(q,m-limit),1));
      if(limit>0)meshes.add(new Mesh(p,Arrays.copyOfRange(q,m-limit,m),0));''').replace('image.setRGB(x,y,pixel(color,a[5]*u+b[5]*v+c[5]*w));','''int rgb=pixel(color,a[5]*u+b[5]*v+c[5]*w);
            if(mesh.material==0){
             int bg=image.getRGB(x,y),alpha=color>>>24;
             int mixed=0;
             for(int ch=0;ch<=16;ch+=8)mixed|=((((bg>>ch)&255)*(255-alpha)+((rgb>>ch)&255)*alpha)/255)<<ch;
             rgb=mixed;
            }
            image.setRGB(x,y,rgb);''')
s=s.replace('0x18263e','0x517662')
Path('Render.java').write_text(s)

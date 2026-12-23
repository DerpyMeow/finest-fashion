from pathlib import Path
p=Path('Render.java')
s=Path('../v2/Render.java').read_text()
s=s.replace('    int S=Arrays','''    if(args.length>0&&args[0].equals("focus")){
       var details=new BufferedImage(2004,1904,BufferedImage.TYPE_INT_RGB);
       var brush=details.createGraphics();
       brush.drawImage(view(1000,950,180,3,73,0,-4.7,4.6),0,0,null);
       brush.drawImage(view(1000,950,144,8,70,0,-4.52,2.9),1004,0,null);
       brush.drawImage(view(1000,950,0,0,71,0,-4.8,-3.4),0,954,null);
       brush.drawImage(view(1000,950,0,0,38,0,11.8,0),1004,954,null);
       brush.dispose();
       ImageIO.write(details,"png",new File("focus.png"));
       return;
    }
    int S=Arrays''')
p.write_text(s)
p=Path('package_mod.py')
s=Path('../v2/package_mod.py').read_text().replace('Celestial-V2','Celestial-V3').replace("((256,256) if path.endswith('ronova_skin.png') else (1024,1024))","(1024,1024)")
p.write_text(s)

from pathlib import Path
s=Path("Render.java").read_text().replace("1280,920","1200,830").replace('{"stole","run","both","fanrun","stolefan","stolecover","both","item"}','{"stole","stolecover","stolefan","stole","fanrun","fanrun","run","both"}')
s=s[:s.index(' int i=frame;')]+''' int i=frame; double angle=new double[]{80,0,30,175,0,80,0,82}[i];
 double center=i<4?(i==0?-5:i==3?9:4):21;
 g.drawImage(view(300,415,angle,0,i<4?25:31,0,center,i==3?6:0),(i%4)*300,i/4*415,null);
'''+s[s.index(' in.close();'):]
Path('Sides.java').write_text(s.replace('poses.png','details.png'))

from pathlib import Path
s=Path('../ruby3/Rudbeckia.java').read_text()
s=s[:s.index('    if(slot==11){')]+'''    if(slot==11){
     weight[i]=f.readFloat();edge[i]=f.readFloat();flow[i]=f.readFloat();
     continue;
    }
'''+s[s.index('    float u=switch(slot)'):]
s=s.replace('new Mesh[12]','new Mesh[13]').replace('  final ModelPart[] parts;', '''  static final RenderType veilLayer=RenderType.m_110473_(new ResourceLocation("rudbeckia","textures/aubergine.png"));
  final ModelPart[] parts;''')
s=s.replace('6.14f+.79f','5.57f+.68f').replace('9.64f+1.4f','10.02f+1.3f').replace('float restZ=-2.46f','float restZ=-2.38f')
s=s.replace('float sx=5.95f*r','float sx=5.62f*r').replace('float dot=.47f*r*dx+dy;', 'float pole=mix(.047f,.28f,f);\n   float dot=pole*r*dx+dy;').replace('float ux=.47f*r-dx*dot','float ux=pole*r-dx*dot')
s=s.replace('float blend=amount;', 'float blend=amount;')
s=s.replace('  final Vector3f[] elbows={new Vector3f(),new Vector3f()};','')
s=s[:s.index('  // Capture the elbow')]+Path('attachment').read_text()+s[s.index('  void drawFan('):]
s=s.replace('   if(Events.stole)stole(root,buf,light);','   legs(root,buf,light,stride,move,who);\n   if(Events.stole)stole(root,buffers.m_6299_(veilLayer),light);')
s=s.replace('    mat.transformPosition(x,y,z,p);','''    float inset=(slot==3||slot==4)?(slot==3?1:-1)*.33f/16*(1-ease((y*16-6.05f)/4.21f)):0;
    mat.transformPosition(x-inset,y,z,p);''')
s=s.replace('transformPosition(x+side*h*.041f','transformPosition(x-inset+side*h*.041f')
s=s.replace('pull*(.53f+.33f*ridge)','pull*(.21f+.25f*ridge)').replace('(2.65f+.53f*ridge)','(2.36f+.48f*ridge)')
s=s.replace('      pull*=1-.32f*hold;',"""      pull*=1-.32f*hold;
      // Keep the moving front lining clear of the stride.
      float front=ease((-z*16-1.5f)/3.4f);
      pull*=1-front*(.19f+.275f*run);""")
s=s.replace('float dx=fall*(wind*.38f','float dx=fall*(wind*.38f')
Path('Rudbeckia.java').write_text(s)

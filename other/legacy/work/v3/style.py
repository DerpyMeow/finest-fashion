from pathlib import Path
s=Path('../v2/Materials.java').read_text()
s=s[:s.index('  static int bodyColor')]+Path('wardrobe.part').read_text()
s=s[:s.index('    if(m==6)')]+'''    if(m==6)return hairTone(u,v,false);
    if(m==15)return (u>.986&&v>.986)?0xc78b85:hairTone(u,v,true);
'''+s[s.index('    if(m==7'):]
s=s.replace('0x162340,0x3c5699,0x6b9de4,0xb6e0ff,0xe3f3ff','0x1d2f53,0x425b99,0x8db5ec,0xc6e6ff,0xb7dbff')
s=s.replace('0x503b3a,0x997453,0xd3b684,0xffedc7,0x84614c,0xbe9368,0x5c4236','0x534342,0x8e7965,0xcbb495,0xffefcf,0x816b50,0xc5aa87,0x675348')
s=s.replace('0x91623c,0xe0bb7b','0x91623c,0xe0bb7b')
Path('Materials.java').write_text(s)

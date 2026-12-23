from pathlib import Path
s=Path('../vv11/Rudbeckia.java').read_text()
s=s.replace('static int pose;', '''static int pose,crimsonPose;
  static boolean crimsonFan,crimsonStole;
  static int wearingPose(){return crimson?crimsonPose:pose;}''')
s=s.replace('return fan&&!crimson;', 'return crimson?crimsonFan:fan;').replace('return stole&&!crimson;', 'return crimson?crimsonStole:stole;')
s=s.replace('stole=false;pose=0;', 'stole=crimsonFan=crimsonStole=false;pose=crimsonPose=0;')
s=s.replace('if(worn&&!crimson)fan=!fan;', 'if(worn){if(crimson)crimsonFan=!crimsonFan;else fan=!fan;}').replace('if(worn&&!crimson)stole=!stole;', 'if(worn){if(crimson)crimsonStole=!crimsonStole;else stole=!stole;}')
s=s.replace('if(worn&&wearingFan())pose=(pose+1)%4;', 'if(worn&&wearingFan()){if(crimson)crimsonPose=(crimsonPose+1)%4;else pose=(pose+1)%4;}').replace('Events.pose!', 'Events.wearingPose()!').replace('Events.pose==','Events.wearingPose()==')
s=s.replace('Mesh[] list=new Mesh[16];','Mesh[] list=new Mesh[23];',1).replace('9,10,13,14,15})','9,10,13,14,15,16,17,18,19,20,21,22})')
s=s.replace('case 15 -> 1;','case 15,19,22 -> 1;case 16,17 -> 0;case 18 -> 11;case 20 -> 6;case 21 -> 7;')
s=s.replace('Events.wearingCurls()?crimsonMeshes[slot]:meshes[slot]', 'Events.wearingCurls()?crimsonMeshes[Events.crimson?slot:slot==1?19:slot==6?20:21]:meshes[slot]').replace('Mesh drops=crimsonMeshes[15]', 'Mesh drops=crimsonMeshes[Events.crimson?15:22]')
s=s.replace('if(!Events.crimson&&carry>.02f','if(carry>.02f').replace('Mesh mesh=meshes[k];float[] v=mesh.v;','Mesh mesh=Events.crimson?crimsonMeshes[k+7]:meshes[k];float[] v=mesh.v;')
s=s.replace('Mesh m=meshes[11];','Mesh m=Events.crimson?crimsonMeshes[18]:meshes[11];').replace('stole(root,buffers.m_6299_(veilLayer)','stole(root,buffers.m_6299_(Events.crimson?crimsonFabric:veilLayer)')
s=s.replace('if(follow==1 && s==arm', 'if(!Events.crimson && follow==1 && s==arm')
s=s.replace('    // Feed the hanging ends', '''    if(Events.crimson){
     float fold=ease((16*y-6.35f)/6.8f);
     float outer=fold*ease((abs(x)*16-5.72f)/1.9f);
     // Broad rear fold floats over the hair, with separate lag in the hanging velvet.
     dx=fall*(wind*.26f+walk*.18f+lateral*.32f)+overturn*fall*.072f
        +s*outer*(.034f+.102f*run+.07f*abs(overturn));
     dy=fall*(-.24f*air-.086f*abs(trail)-raise*.32f+s*walk*.16f)+back*flutter*.57f;
     dz=fall*(.31f*swish+.17f*trail+.026f*s*wind+lean*.42f)
        +back*(.74f*drift+.25f*trail+flutter+.08f*abs(overturn));
     dy+=shoulderDrop/16*(1-follow)*(.88f-.24f*fall);
     dz+=lean*back*.49f;
     if(s==arm&&carry>0){
      float cuff=follow*carry;
      float bend=ease((-z*16-.31f)/1.05f);
      float inside=ease((6.91f-s*x*16)/1.87f);
      dx+=s*cuff*bend*inside*(.078f+.043f*open);
      dz+=cuff*bend*(.035f+.035f*veil);
     }
    }
    // Feed the hanging ends''')
s=s.replace('float rotate=follow*follow;', '''float rotate=follow*follow;
    if(Events.crimson){
     // The anchored folds rotate with the upper arm. The ends still hang vertically.
     rotate*=1-.58f*ease((y*16-5.35f)/2.3f);
    }''')
Path('Rudbeckia.java').write_text(s)
p=Path('out/META-INF/mods.toml');p.write_text(p.read_text().replace('5.1.0','5.2.0').replace('On Outfit I, V toggles','Each outfit has its own accessories. V toggles'))
p=Path('package.py');p.write_text(p.read_text().replace('VV1.1-Forge','VV1.2-Forge'))
p=Path('release');p.write_text(p.read_text().replace('VV1.1-Forge','VV1.2-Forge').replace('VV1.0.1-Forge','VV1.1-Forge').replace("Path('../vv101').glob('*.bin')","Path('../vv11').glob('*.bin')").replace("if not f.name.startswith('red'):","if f.stem in ['both','fanrun','item','run','still','stole','stolefan','stolecover','turn','walk','firstcurls'] or f.name.startswith('pose'):"))

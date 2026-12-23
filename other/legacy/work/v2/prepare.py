from pathlib import Path
p=Path('package_mod.py')
s=Path('../package_mod.py').read_text().replace('../Ronova-Celestial-','../../Ronova-Celestial-V2-').replace('../upload/','../../upload/')
s=s.replace("    manifest=","""    renderer='dev/mian/ronova/client/look/'
    added=renderer+'CelestialMotion.class'
    edited={renderer+name+'.class' for name in ['CustomDress','CustomVeil','WingMesh','RonovaLookLayer']}
    for n in edited|{added}:
        assets[n]=pathlib.Path('build',n).read_bytes()
        assert assets[n][:8]==bytes.fromhex('cafebabe0000003d')
    manifest=""")
s=s.replace('        for n in order:', '        for n in order+[added]:')
s=s.replace('==set(index)','==set(index)|{added}').replace('==len(index)','==len(index)+1').replace('changed==set(assets)','changed==set(assets)-{added}')
s=s.replace('not changed.intersection(classes)','changed.intersection(classes)==edited')
s=s.replace("print(len(classes),'identical","print(len(classes)-len(edited),'identical")
s=s.replace('(64,64)','(256,256)').replace('(512,1024)','(1024,1024)')
p.write_text(s)
p=Path('Motion.java')
s=Path('../Motion.java').read_text().replace('for(int i=0;i<=360;i++){','''var video=new DataOutputStream(new BufferedOutputStream(new FileOutputStream("sim/"+name+".frames")));
      for(int i=0;i<1080;i++){''').replace('double elevation=', '''double elevation=''')
s=s.replace('        sim.step','''        if(i>=120&&i%2==0) {
          // Record the next static pose below, with contact forces and settling from the original engine.
        }
        if(args.length==0){x=0;z=0;elevation=0;}
        final double groundHeight=elevation;
        sim.step''').replace('24f+(float)elevation*16','24f+(float)groundHeight*16')
s=s.replace('        if(i==0||i==120||i==210)', '''        if(i>=120&&i%2==0){
          float[][] result={output,sim.normals()};
          dev.mian.ronova.client.look.CelestialMotion.frame(i/3f);
          dev.mian.ronova.client.look.CelestialMotion.cloth(result,veil);
          for(float val:output){
             if(!Float.isFinite(val)||Math.abs(val)>140)throw new IllegalStateException("Invalid motion");
             video.writeFloat(val);
          }
        }
        if(i==0||i==120||i==210)''').replace('      }\n    }\n  }\n}', '      }\n      video.close();\n    }\n  }\n}')
p.write_text(s)
p=Path('test_motion.py')
s=Path('../test_motion.py').read_text().replace("'-cp','sim'","'-cp','build:sim'").replace("subprocess.run(['java','-cp','build:sim','Motion'],check=True)","""subprocess.run(['java','-cp','build:sim','Motion','movement'],check=True)
subprocess.run(['java','-cp','build:sim','Motion'],check=True)""")
p.write_text(s)
p=Path('preview.py')
s=Path('../preview.py').read_text().split('subprocess.run')[0]
s=s.replace("        if name in ('dress','veil') and 'rest' not in sys.argv:\n            p[:,:3]=np.fromfile('sim/'+name+'idle.xyz',dtype='>f4').reshape(-1,3)","        print(name,len(p))")
p.write_text(s)

from pathlib import Path
def patch(name,pairs):
 s=Path('../part5/'+name).read_text()
 for a,b in pairs:
  assert a in s,a
  s=s.replace(a,b)
 Path(name).write_text(s)
patch('Verdict.java',[('Abilities.register(new Harvest());','Abilities.register(new Harvest());Abilities.register(new Silence());'),('Harvest.register();','Harvest.register();Silence.register();'),('Harvest.reset();','Harvest.reset();Silence.clear();'),('Harvest.forget(p);','Harvest.forget(p);Silence.forget(p);'),('clock++;Harvest.tick();','clock++;Harvest.tick();Silence.tick();'),('  if(weaving){weave','  if(!Silence.prepare(p,weaving))return;\n  if(weaving){weave'),('if(reserved(m)){','if(reserved(m)||Silence.bound.contains(m)){'),('if(reserved(target)){','if(reserved(target)||Silence.bound.contains(target)){'),('m->!eligible(p,l,m)||reserved(m)','m->!eligible(p,l,m)||reserved(m)||Silence.bound.contains(m)')])
patch('VerdictKey.java',[('collect,echo,restore;','collect,echo,restore,seal;\n static boolean sealHeld;'),('  bus.onClientTick','  seal=bus.registerKey(new KeyMapping("key.ronova.final_silence",InputConstants.Type.KEYSYM,71,"key.category.ronova.ronova"));\n  bus.onClientTick'),('  echoHeld=press','''  if(seal!=null){
   boolean tap=seal.m_90859_(),prior=sealHeld;sealHeld=seal.m_90857_();while(seal.m_90859_()){}
   if(tap&&!prior&&mc.f_91074_!=null&&mc.f_91080_==null&&ClientRonovaStatus.is(mc.f_91074_))
    CameraAim.send(mc,new AbilityRequestPayload(dev.mian.ronova.ability.Silence.SEAL,false));
  }
  echoHeld=press''')])
patch('Threads.java',[('until=t+(op==5','until=t+(op==9?160:op==10?12:op==5'),('  if(op==0)', '''  if(op==10){
   Threads seal=lights.get(id);if(seal==null||seal.phase!=9)return;
   lights.put(id,new Threads(p,m,10,l.m_46467_(),seal.at));return;
  }
  if(op==0)'''),('  if(phase>=5)', '''  if(phase==9||phase==10){
   double x=(at.f_82479_-c.f_82479_)*16,y=(at.f_82480_-c.f_82480_)*16+.9,z=(at.f_82481_-c.f_82481_)*16;
   boolean fade=phase==10;
   double u=fade?1-age/12:min(1,age/13),r=227*(fade?1+.07*age/12:1-pow(1-u,3));
   double a=fade?u:Math.min(u,(160-age)/10);
   if(a<=0)return;
   d.floor(x,y,z,r,age*.004,2,0xffcd79,.76*a);
   if(Fast.quality!=2)d.floor(x,y+.15,z,r*.78,-age*.007,2,0x9edfff,.42*a);
   int n=Fast.quality==2?6:12;
   for(int i=0;i<n;i++){
    double t=i*2*PI/n+age*.004;
    d.star(x+r*.845*cos(t),y+4+2*sin(t*3+age*.12),z+r*.845*sin(t),6,0xffe8ad,.9*a,true);
   }
   return;
  }
  if(phase>=5)''')])
patch('compile',[('Harvest.java VerdictKey.java Reversal.java','Silence.java VerdictKey.java Threads.java')])
patch('pack.py',[('Part-5','Final'),('len(patch)==8','len(patch)==5'),('data["key.ronova.echo"]="Summon / Dismiss Spectral Echo";data["key.ronova.reversal"]="Reversal of Fate (Consuming Soul)"','data["key.ronova.final_silence"]="The Final Silence / Release";data["key.ronova.reversal"]="Reversal of Fate (Uses One Soul)"')])
patch('check',[('Part-5','Final')])

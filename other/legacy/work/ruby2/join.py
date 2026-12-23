from pathlib import Path
def read(f):return Path(f).read_text()
s=read('../ruby/Rudbeckia.java')
s=s.replace('e.register(Events.toggle);','e.register(Events.toggle);e.register(Events.fanKey);e.register(Events.poseKey);')
s=s[:s.index('  static boolean worn')]+read('motion')+s[s.index('  @SubscribeEvent(priority'):]
s=s.replace(' static final class Mesh',read('dynamics')+' static final class Mesh').replace('new Mesh[8]','new Mesh[11]').replace('i<8;i++)list','i<list.length;i++)list')
s=s.replace('final float[] weight;', 'final float[] weight,flow,edge;').replace('weight=new float[n];','weight=new float[n];flow=new float[n];edge=new float[n];').replace('case 5 ->','case 3,4 -> (y-4.83f)/1.92f;\n     case 5,8 ->')
s=s.replace('float u=switch(slot){','''if(slot==5||slot==8){
     float x=v[i*8],z=v[i*8+2];
     float rip=(float)cos(7*atan2(x,-z));
     edge[i]=rip;flow[i]=.89f+.59f*z+.067f*rip;
    }
    float u=switch(slot){''')
s=s.replace('  float wind,','  final boolean[] relax=new boolean[2];\n'+read('pose')+'  float wind,')
s=s.replace('   float move=', '''   animate(who,partial,time,speed);
   boolean right=who.m_5737_()==net.minecraft.world.entity.HumanoidArm.RIGHT;
   relax[right?1:0]=who.m_21205_().m_41619_();relax[right?0:1]=who.m_21206_().m_41619_();
   float move=''')
s=s.replace('draw(5,body,root,buf,light,false);','draw(5,body,root,buf,light,false);draw(8,body,root,buf,light,false);')
s=s.replace('draw(k,stack.m_85850_(),null,buf,light,false);','draw(k,stack.m_85850_(),root,buf,light,false);\n     if(carry>.02f&&(k==3?1:-1)==arm)drawFan(root,stack.m_85850_(),buf,light);')
s=s[:s.index('    if(w>0){')]+read('fabric')+s[s.index('    n.normalize();\n    temp'):]
s=s.replace('float offset=closed?.75f:0;', 'emit(mesh,out,light,closed?.75f:0);\n  }\n  void emit(Mesh mesh,VertexConsumer out,int light,float offset){\n   float[] v=mesh.v;')
Path('Rudbeckia.java').write_text(s)

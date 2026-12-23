from pathlib import Path
def src(k):return Path('../part3/'+k).read_text()
def write(k,s):Path(k).write_text(s)
s=src('Verdict.java').replace('Abilities.register(new Verdict(true));','Abilities.register(new Verdict(true));Abilities.register(new Harvest());').replace('var bus=Services.SERVER;','var bus=Services.SERVER;Harvest.register();').replace('s->{chosen.clear();','s->{Harvest.reset();chosen.clear();').replace('forget(ServerPlayer p){','forget(ServerPlayer p){Harvest.forget(p);').replace('  clock++;','  clock++;Harvest.tick();').replace('deaths++;light(p,3,m);','deaths++;Harvest.notice(p,m);light(p,3,m);')
write('Verdict.java',s)
s=src('VerdictKey.java').replace('key,thread;','key,thread,collect;\n static boolean collectHeld;').replace('  bus.onClientTick','  collect=bus.registerKey(new KeyMapping("key.ronova.souls",InputConstants.Type.KEYSYM,72,"key.category.ronova.ronova"));\n  bus.onClientTick')
s=s.replace('  if(thread!=null){','''  if(collect!=null){
   boolean press=collect.m_90859_(),prior=collectHeld;collectHeld=collect.m_90857_();
   while(collect.m_90859_()){}
   if(press&&!prior&&mc.f_91074_!=null&&mc.f_91080_==null&&ClientRonovaStatus.is(mc.f_91074_))
    CameraAim.send(mc,new AbilityRequestPayload(dev.mian.ronova.ability.Harvest.COLLECT,false));
  }
  if(thread!=null){''')
write('VerdictKey.java',s)
s=src('Threads.java').replace('until=t+(op==1','until=t+(op==5?300:op==6?18:op==7?38:op==1').replace('a->a.owner==p','a->a.owner==p&&a.phase<5').replace('if(op==4)','if(op==4||op==8)')
s=s.replace(' void draw(Aether d,Vec3 c,float pt,double age){',''' void soul(Aether d,Vec3 c,float pt,double age){
  double x=(at.f_82479_-c.f_82479_)*16,y=(at.f_82480_-c.f_82480_)*16,z=(at.f_82481_-c.f_82481_)*16;
  double t=age*.12+target*2.4,alpha=1;
  if(phase==5){
   double up=min(1,age/23);
   y+=5+16*(1-pow(1-up,3))+1.6*sin(t);
   alpha=min(1,min(age/9,(300-age)/24));
  }else if(phase==6){
   Entity p=world.m_6815_(owner);if(p==null)return;
   double a=min(1,age/18),u=a*a*(3-2*a);
   x+=(local(p.f_19790_,p.m_20185_(),pt,c.f_82479_)-x)*u;
   y+=21+(local(p.f_19791_,p.m_20186_(),pt,c.f_82480_)-y-2)*u+11*sin(a*PI);
   z+=(local(p.f_19792_,p.m_20189_(),pt,c.f_82481_)-z)*u;
   alpha=1-pow(a,5);
  }else{
   double a=min(1,age/38);y+=21+54*a*a;x+=5*sin(t);z+=5*cos(t);alpha=1-a*a;
  }
  if(x*x+y*y+z*z>640*640||alpha<=0)return;
  d.star(x,y,z,6.3+.7*cos(t),0x80dfff,.61*alpha,false);
  d.star(x,y,z,3.7,0xfff1bc,alpha,true);
  if(Fast.quality!=2)for(int i=0;i<2;i++){
   double u=t+i*PI;d.star(x+3.25*cos(u),y+1.8*sin(u),z+3.25*sin(u),.94,0xffd37a,.88*alpha,true);
  }
 }
 void draw(Aether d,Vec3 c,float pt,double age){
  if(phase>=5){soul(d,c,pt,age);return;}''')
write('Threads.java',s)
s=src('pack.py').replace("Part-3.jar","Part-4.jar").replace('len(patch)==6','len(patch)==8').replace('data["key.ronova.mortality_threads"]="Threads of Mortality"','data["key.ronova.souls"]="Claim Soul / Release Soul"').replace('len(changed)==5','len(changed)==4')
write('pack.py',s)
write('compile',src('compile').replace('DecreePose.java','Harvest.java'))

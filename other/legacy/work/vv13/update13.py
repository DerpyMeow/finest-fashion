from pathlib import Path
s=Path('../vv12/Rudbeckia.java').read_text()
s=s.replace('   amount=clamp(take+fan,0,1);','''   boolean wrap=Events.crimson&&Events.crimsonStole;
   float support=wrap&&relax[i]&&!busy(Minecraft.m_91087_().f_91074_)?
      max(0,1-take-fan):0;
   amount=clamp(take+fan+support,0,1);''')
s=s.replace('float f=fan/(take+fan);','float f=fan/amount;')
s=s.replace('   float r=side;\n   float sx=', '''   if(support>0){
    float balance=.10f*(float)sin(fanTime*.098f)+walk*side*2.4f;
    float h=support/amount;
    hx+=h*(side*(1.61f+.18f*side+.20f*walk)-restX);
    hy+=h*(8.34f+.38f*side+balance-restY);
    hz+=h*(-4.64f+.21f*side-.32f*walk-restZ);
   }
   float r=side;
   float sx=''')
s=s.replace('float pole=mix(.047f,.28f,f);','float pole=mix(.047f,.28f,f)+.053f*support;')
# use only elbow translation for the suspended portion, back rests on torso
start=s.index('  void stole(PoseStack.Pose root')
s=s[:start]+'''  void crimsonWrap(PoseStack.Pose root,VertexConsumer out,int light){
   Mesh m=crimsonMeshes[18];
   var mat=root.m_252922_();var normal=root.m_252943_();
   float swing=.018f*(float)sin(fanTime*.097f);
   float drop=shoulderDrop/16, rearSwing=.25f*lateral+.055f*twist;
   for(int i=0,j=0,t=0;i<m.weight.length;i++,j+=8,t+=6){
    float x=m.v[j],y=m.v[j+1],z=m.v[j+2],elbow=m.weight[i],fall=m.edge[i],back=m.flow[i];
    int side=x>0?1:-1,ix=x>0?0:1;
    float fan=side==arm?carry:0,hold=grips[ix];
    float drape=ease((y*16-8.25f)/5.95f);
    float front=ease((-z*16-.15f)/3.5f);
    float dx=fall*(.19f*wind+.30f*walk+.33f*sideLag+.08f*sweepLag+swing)
             +back*rearSwing*.18f+side*(.081f*hold*front+.035f*fan*front);
    float dy=fall*(-.29f*air-.10f*abs(trail)-raise*.30f+.18f*side*walk)
             +drop*(1-elbow)*(.88f-.49f*fall);
    float dz=fall*(.085f*swish+.058f*trainLag+side*wind*.072f)
             +back*(.052f*trail+.049f*drift+.49f*lean);
    // Elbows rise with the fan. A little extra length feeds out over the skirt on a stride.
    dx+=side*drape*(.088f*run+.043f*abs(sweepLag)+drop*.32f);
    dz-=front*(.057f*hold+.032f*run+.41f*drop)*drape;
    dy-=.031f*elbow*fan*open;
    mat.transformPosition(x+dx,y+dy,z+dz,p);
    var a=anchors[ix];
    float r=elbow*(1-.55f*front);
    p.x+=r*a[0].x;
    p.y+=elbow*a[0].y;
    p.z+=r*a[0].z;
    normal.transform(m.v[j+5],m.v[j+6],m.v[j+7],n).normalize();
    temp[t]=p.x;temp[t+1]=p.y;temp[t+2]=p.z;temp[t+3]=n.x;temp[t+4]=n.y;temp[t+5]=n.z;
   }
   emit(m,out,light,0);
  }
''' +s[start:]
s=s.replace('   Mesh m=Events.crimson?crimsonMeshes[18]:meshes[11];','   if(Events.crimson){crimsonWrap(root,out,light);return;}\n   Mesh m=meshes[11];')
s=s.replace('Events.crimson?.48f+.23f*open+.15f*veil:','')
a=s.index('    if(Events.crimson){\n     float fold=');b=s.index('    // Feed the hanging ends',a);s=s[:a]+s[b:]
a=s.index('    if(Events.crimson && fall>0)');b=s.index('    mat.transformPosition',a);s=s[:a]+s[b:]
a=s.index('    if(Events.crimson){\n     // The anchored folds');b=s.index('    p.x+=follow',a);s=s[:a]+s[b:]
s=s.replace('        dx-=.135f*x*sweep;\n        dz-=sweep*(.019f+.075f*max(0,trail));','''        dz+=sweep*(.045f+.33f*max(0,lean));
        dx-=.035f*x*sweep;''')
Path('Rudbeckia.java').write_text(s)
s=Path('../vv12/Render.java').read_text().replace('"velvet1","velvet0","redgrand","redgrand","redrun","velvet2","stoleonly","redstill"','"stoleonly","stoleonly","stoleonly","stoleonly","redrun","velvet2","redgrand","velvet1"').replace('0,48,97,179,0,0,142,0','0,52,90,176,0,0,132,0').replace('i==2||i==6','i==6').replace('angle,3,scale','angle,i==3?21:3,scale')
Path('Render.java').write_text(s)
for file in ['package.py','release','out/META-INF/mods.toml']:
 p=Path(file);s=p.read_text().replace('VV1.2','VV1.3').replace('VV1.1','VV1.2').replace('../vv11','../vv12').replace('version="5.2.0"','version="5.3.0"')
 p.write_text(s)

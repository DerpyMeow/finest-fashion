from pathlib import Path
s=Path('../ruby42/Rudbeckia.java').read_text().replace('float run,amount;', '''float run,amount,shoulderDrop;
  // Project the body pivot displacement onto model-down, independent of camera and scale.
  float crouchDrop(PoseStack.Pose root, PoseStack.Pose body){
   root.m_252922_().transformPosition(0,0,0,p);
   root.m_252922_().transformPosition(0,1,0,other);
   body.m_252922_().transformPosition(0,0,0,armPoint);
   float x=other.x-p.x,y=other.y-p.y,z=other.z-p.z;
   float down=16*((armPoint.x-p.x)*x+(armPoint.y-p.y)*y+(armPoint.z-p.z)*z)/max(.000001f,x*x+y*y+z*z);
   return down>1.5f&&down<5.5f?down:0;
  }''')
s=s.replace('transformPosition(vx/16,vy/16,vz/16,armPoint)','transformPosition(vx/16,(vy+shoulderDrop)/16,vz/16,armPoint)')
s=s.replace('float r=arm;','float r=arm;\n   float handY=hy+shoulderDrop;').replace('(hy+oy)/16','(handY+oy)/16').replace('hx/16f,hy/16f,hz/16f','hx/16f,handY/16f,hz/16f')
s=s.replace('    draw(2,body,null', '''    shoulderDrop=riding?0:crouchDrop(root,body);
    if(shoulderDrop==0&&!riding&&who.m_6047_())shoulderDrop=3.2f;
    draw(2,body,null''').replace('   legs(root,buf,light,stride,move,who);','   if(shoulderDrop==0)legs(root,buf,light,stride,move,who);')
Path('Rudbeckia.java').write_text(s)
s=Path('../ruby42/Check.java').read_text().replace('assert emitted==(fan?total:base)','assert emitted==(fan?total:base)-(p.crouch&&!p.ride?2*Dress.meshes[12].index.length:0)')
s=s.replace('   shot("pose"+i);','''   shot("pose"+i);
   float[] upright=data.clone();
   int end=emitted-(Events.grand?extra+Dress.meshes[8].index.length:0)-2*Dress.meshes[12].index.length;
   p.crouch=true;render(true);
   assert Math.abs(d.shoulderDrop-3.2f)<.001f;
   for(int j=end-Dress.meshes[9].index.length-Dress.meshes[10].index.length;j<end;j++){
    assert Math.abs(data[j*8+1]-upright[j*8+1]-3.2f)<.001f;
   }
   Events.stole=true;render(true);Events.stole=false;
   p.crouch=false;render(true);assert d.shoulderDrop==0;
   assert java.util.Arrays.equals(data,0,8*emitted,upright,0,8*emitted);''')
Path('Check.java').write_text(s)

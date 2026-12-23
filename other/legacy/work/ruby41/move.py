from pathlib import Path
s=Path('../ruby4/Rudbeckia.java').read_text().replace(', organza=RenderType.m_110473_(grandTexture)','').replace('draw(15,waist,root,buffers.m_6299_(organza)','draw(15,waist,root,heavy')
i=s.index('    var movement=Events.motion;')
j=s.index('    stack.m_85836_();',i)
s=s[:s.index('   stack.m_85836_();\n   try{\n    parts[2]')]+ '   if(Events.grand){\n'+s[i:j]+'   }\n'+s[s.index('   stack.m_85836_();\n   try{\n    parts[2]'):i]+s[j:]
i=s.index('      float overhang=')
j=s.index('      float turnX=',i)
s=s[:i]+s[j:]
i=s.index('      if(slot>=13){')
j=s.index('     }else if(slot==6)',i)
s=s[:i]+'''      float tilt=0, yawAmount=theta*w;
      if(Events.grand){
       // At the sides, blend out the hand-gather motion into a pendulum arc.
       // The arc keeps each rear vertex at its original distance from the yoke.
       float rear=ease((z+.23f)/.36f);
       float softness=slot==15?1:slot==14?.68f:.20f;
       float follow=slot==15?.23f:slot==14?.52f:.86f;
       float drive=mix(trail,trainLag,follow);
       float wave=(billow*edge+flutter*x)*softness;
       float hip=ease((y-.62f)/.33f);
       float thetaRear=clamp(mix(twist,sweepLag,follow)+walk*.18f,-.46f,.46f);
       float yaw=thetaRear*hip;
       float h=y-.68f,back=z-.282f;
       float pitch=clamp(drive*(.37f+.062f*softness)+wave+.025f*abs(thetaRear),-.049f,.196f)*hip;
       // Taylor rotations normalized to unit length, no trigonometric calls in the vertex loop.
       float sy=yaw*(1-yaw*yaw/6),cy=1-yaw*yaw*(.5f-yaw*yaw/24);
       float sp=pitch*(1-pitch*pitch/6),cp=1-pitch*pitch*(.5f-pitch*pitch/24);
       float distance=sp*h+cp*back+.282f;
       float shift=mix(lateral,sideLag,follow)*.51f+walk*.15f;
       float tx=cy*x+sy*distance-x+w*(shift+wave*.22f);
       float ty=cp*h-sp*back-h-w*(raise+.72f*air+.48f*step+.11f*max(0,drive)+wave*.32f);
       float tz=cy*distance-sy*x-z+w*lean;
       float inv=1/max(.00001f,w);
       dx=mix(dx,tx*inv,rear);
       dy=mix(dy,ty*inv,rear);
       dz=mix(dz,tz*inv,rear);
       dy=min(dy,(1.484f-y)*inv);
       yawAmount=mix(yawAmount,yaw,rear);
       tilt=pitch*rear;
      }
      base.m_252943_().transform(v[j+5]+yawAmount*v[j+7],v[j+6]-((pull*v[j+7]+lateral*v[j+5])*1.14f*w*(1-(Events.grand?ease((z+.23f)/.36f):0))+tilt*v[j+7]),v[j+7]-yawAmount*v[j+5]+tilt*v[j+6],armNormal);
''' +s[j:]
# Keep Classic normal calculation identical.
s=s.replace('      base.m_252943_().transform(v[j+5]+yawAmount','''      if(!Events.grand)base.m_252943_().transform(v[j+5]+theta*v[j+7]*w,v[j+6]-(pull*v[j+7]+lateral*v[j+5])*1.14f*w,v[j+7]-theta*v[j+5]*w,armNormal);
      else base.m_252943_().transform(v[j+5]+yawAmount''')
s=s.replace('(Events.grand?ease((z+.23f)/.36f):0)','ease((z+.23f)/.36f)')
Path('Rudbeckia.java').write_text(s)

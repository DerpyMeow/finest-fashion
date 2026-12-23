from pathlib import Path
s=Path('Render.java').read_text()
s=s[:s.index("    ImageIO.write(view(1220")]+'''
    for(int pose=0;pose<2;pose++){
      double[] pitch=(pose==0?new double[]{-.58,.58,.64,-.64}:new double[]{-1.76,-.22,-.11,.12});
      int[] slots={7,8,9,10,13,14,15,16};
      for(int i:slots){
        int k=(i<11?i-7:i-13);
        double angle=pitch[k],cy=k<2?2:12;
        for(float[] v:meshes.get(i).p){
          double y=v[1]-cy,z=v[2];
          v[1]=(float)(cos(angle)*y-sin(angle)*z+cy);
          v[2]=(float)(sin(angle)*y+cos(angle)*z);
          double ny=v[6],nz=v[7];
          v[6]=(float)(cos(angle)*ny-sin(angle)*nz);
          v[7]=(float)(sin(angle)*ny+cos(angle)*nz);
        }
      }
      ImageIO.write(view(850,1080,pose==0?24:-35,5,29,0,7.5,0),"png",new File("pose"+pose+".png"));
    }
  }
}
'''
Path('PoseCheck.java').write_text(s.replace('class Render {','class PoseCheck {'))

from pathlib import Path
s=Path('../ruby/Silk.java').read_text()
s=s.replace('0x191423,0x3b2c44,0x171c32,0x605670,0x2b1827','0x243152,0x436590,0x283d61,0x718999,0x233355').replace('i==7||i==6?23:150','i==7||i==6?24:i==11?68:i==12?94:105').replace('0x684356,0xd9bbc9,0xf0daec,0x845a72','0x91697d,0xc7aec0,0xb497af,0xb49bb6').replace('0x684032,0xb57b47,0xffedb8,0xd7a364,0x93633d','0x875c3c,0xc39767,0xffeac2,0xd8ad73,0x9c7152')
s=s.replace('if(i==12||i==11||i==14){','''if(i==13){
    Color thread=c(0xfff4e3,205),shadow=c(0x795464,114);
    for(int pass=0;pass<2;pass++){
     g.translate(pass==0?3:-3,pass==0?4:-4);
     var ink=pass==0?shadow:thread;
     for(int k=0;k<=512;k+=256){
      for(int y=-128;y<640;y+=256){
       for(int d:new int[]{-1,1}){
        line(10,ink,k,y,k+d*29,y+53,k+d*136,y+47,k+d*128,y+128,k+d*119,y+225,k+d*20,y+197,k,y+256);
        line(6,ink,k,y+89,k+84*d,y+41,k+103*d,y+152,k+d*50,y+129,k+29*d,y+95,k+78*d,y+91,k+62*d,y+112);
        line(5,ink,k,y+203,k+111*d,y+152,k+d*38,y+130,k,y+203);
       }
       for(int j=0;j<6;j++){
        var t=g.getTransform();g.translate(k,y);g.rotate(PI*j/3);line(7,ink,0,0,-51,-79,51,-79,0,0);g.setTransform(t);
       }
      }
      for(int x=k;x<k+256;x+=64){
       line(8,ink,x,440,x+8,519,x+56,519,x+64,440);
       line(6,ink,x,76,x+12,-5,x+56,-5,x+64,76);
      }
     }
    }
    for(int x=0;x<=512;x+=128)for(int y=0;y<=512;y+=256){
     dot(x,y+(x%256==0?0:128),14,0xb7895a);dot(x,y+(x%256==0?0:128),9,0xffefd1);
    }
   }
   if(i==12||i==11||i==14){''')
s=s.replace('tile(14,','tile(14,')
Path('Silk.java').write_text(s)

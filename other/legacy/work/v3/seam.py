from pathlib import Path
s=Path('revision4.py').read_text()
s=s.replace('    faces=[]\n    for i in range(rows-1):', '''    if name=='clip' and cols==65 or name=='veil' and cols==33:
        # Root and drape use one lighting profile across the pinned rows.
        x,y,z=pts.transpose(2,0,1)
        u=x/4.56
        if name=='veil':
            # Undo the pre-shift used by the veil at the stiff root.
            u=u*(1-.054*np.clip((-1.3-y)/3.3,0,1))
        soft=unit(np.stack((.216*u+1.29*u**9+.125*np.sin(7*pi*u),-.259-.038*np.cos(7*pi*u),np.ones_like(x)),axis=-1))
        strength=np.clip((2.03-abs(y+4.96))/1.25,0,1)*np.clip(z-2,0,1)
        strength=strength**2*(3-2*strength)
        norms=unit(norms*(1-strength[...,None])+soft*strength[...,None])
    faces=[]
    for i in range(rows-1):''')
s=s.replace('.6522+.335*r/11','.6522+.328*r/11')
# sharpen the inner shadow only on the tips of the tiny hairpins
s=s.replace('uv(16,(1+s*u)*.5,.6522+.328*r/11)','uv(16,(1+s*u)*.5,.6522+.328*r/11)')
# match the outer side of the cap to the warm locks wrapping over it
s=s.replace('    # Soft, swept sideburns', '''    # Little strand passing over the edge of the tucked temple.
    h([(4.25,-8.33,3.59,.005),(4.59,-7.85,3.43,.56),
       (4.84,-6.53,3.35,.9),(5.12,-4.14,3.69,1.0),
       (5.63,-1.71,5.17,.79),(6.21,-.28,6.77,.37),(7.58,1.97,8.84,.005)],
       hair,n=23,tex=(.02,.57),rounding=1,thick=.31,axis=[.15,0,1])
    # Soft, swept sideburns''')
Path("model.py").write_text(s)

from pathlib import Path
p=Path('generators/build.py')
s=p.read_text().replace('groups.setdefault(alpha,[]).append(m)','groups.setdefault(alpha,[]).append(m)\n            if slot==16 and True in groups and False in groups:\n                groups[True].extend(groups.pop(False))')
s=s.replace("if key in ('boots','fan','handle') and (len(active)!=1 or active[0].transparent)","if key in ('boots','fan','handle') and (len(active)!=1 or (key!='fan' and active[0].transparent))").replace("Use a single opaque panel for ","Use one panel (opaque except for fan) for ")
s=s.replace('    result=struct.pack(','''    total=sum(len(p.mesh.vertices) for p in panels)
    if total>520000:raise ValueError('Split the asset or reduce tessellation (520,000 vertices per entry)')
    result=struct.pack(''')
p.write_text(s)
p=Path('src/Wardrobe.java')
s=p.read_text().replace('    Mesh single(int slot,Mesh fallback){','''    RenderType surface(int slot){
        for(Part p:parts)if(p.slot==slot&&p.visible(state()))return p.alpha?transparent:solid;
        return solid;
    }
    Mesh single(int slot,Mesh fallback){''').replace('        if(alternate&&slot!=1)return;','')
p.write_text(s)
p=Path('src/Rudbeckia.java')
s=p.read_text().replace('replaces(k+7)?Wardrobe.current.solid','replaces(k+7)?Wardrobe.current.surface(k+7)')
p.write_text(s)
p=Path('examples/fit.json')
s=p.read_text().replace('   "pile":','   "net":{"kind":"lace","color":"#c2aa67"},\n   "pile":').replace('"kind":"fan","bone":"fan","material":"liner"','"kind":"fan","bone":"fan","material":"net"')
p.write_text(s)
p=Path('tests/WardrobeCheck.java')
s=p.read_text().replace('     press(Wardrobe.veil);assert frame()>start&&alpha>0;','''     press(Wardrobe.veil);assert frame()>start&&alpha>0;
     int veiled=alpha;press(Events.hairKey);frame();assert alpha==veiled;press(Events.hairKey);
     press(Events.stoleKey);frame();assert alpha==veiled;press(Events.stoleKey);frame();''')
p.write_text(s)
p=Path('generators/patterns.py')
s=p.read_text().replace("    elif kind=='braid':","    elif kind=='braid':")
# A separate cuffed sleeve option for testing actual wardrobe pieces on a VV1.4 hand.
s=s.replace("@pattern('flower'", """@pattern('puff','cuff','bell_sleeve')
def cuff(kind,material,start=0.,length=3.,radius=1.25,fullness=.48,folds=12,hem=None,segments=40):
    u,t=field(segments,13)
    fullness_curve=sin(pi*t) if kind=='puff' else t**1.6
    r=radius+fullness_curve*fullness+.073*sin(2*pi*folds*u+.44*t)
    y=start+t*length
    p=polar(2*pi*u,y,r,r)
    yield material,grid(p,True)
    if hem:yield hem,trim(p[-1],.57,folds,.12)

@pattern('flower'""")
p.write_text(s)

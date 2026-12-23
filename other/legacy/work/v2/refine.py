from pathlib import Path
s=Path('../model.py').read_text()
s=s.replace('def wings(s):',Path('additions.py').read_text()+'''
ranges={}
def mark(key,part):
    table=ranges.setdefault(key,[])
    end=len(group(key)['v'])//8
    if (not table and end) or (table and table[-1][0]!=end):
        table.append([end,part])

def wings(s):''')
s=s.replace('    # Three interwoven','''    upper_detail(s)
    for k in ['wing','wing_glow','eye_core']:mark(k,1)
    # Three interwoven''').replace('    # Fine floating','''    symbol_detail(s)
    for k in ['wing','eye_core']:mark(k,2)
    # Fine floating''')
s=s[:s.index('def crest():')]+'''    for k in ['wing','eye_core']:mark(k,3)

'''+s[s.index('def panels(s):'):]
s=s.replace('def locks(s):','    skirt_detail(s,gate,inner,fringe)\n\ndef locks(s):')
s=s.replace('def diadem(s):','    hair_detail(s,main,inner,twist,ribbon)\n\ndef diadem(s):')
s=s.replace('    crest()', '''        regalia(s)
    halo()
    for k in ['wing','eye_core']:mark(k,4)
    PathRanges=pathlib.Path('ranges.json')
    PathRanges.write_text(json.dumps(ranges))''')
s=s.replace('(.31 if outer else .445)','(.35 if outer else .455)').replace('(.12 if outer else .045)','(.095 if outer else .035)')
s=s.replace('    for face in [-1,1]:\n        m=', '''    bevel=material in (gold,pearl,ivory,bronze,straw,azure,ice,lining) and max(radii)>.45
    for face in [-1,1]:
        m=''')
s=s.replace('        surface=centers', '''        if bevel:
            xs=np.array([-1,-.79,.23,.78,1])
            profile=np.array([0,.64,1,.54,0])
        surface=centers''')
s=s.replace('n=14,thick=.46,roll=(-10,9)','n=18,thick=.27,roll=(-10,9)')
s=s.replace('(.51,-6.18,4.15,.86)','(.51,-6.18,4.15,1.16)')
s=s.replace('(8.22,13.81,22.92,2.34),(9.02,17.36,27,1.71),(7.78,20.64,30.53,.01)','(10.22,13.81,22.92,2.23),(11.81,16.09,27,1.63),(9.54,18.74,30.53,.01)')
s=s.replace('(.62,.24,8.59,.86)','(.29,.24,8.59,.98)')
s=s.replace('(7.45,10.5,22.54,.91),(6.39,14.74,28.68,1.07)','(7.92,10.5,22.54,.91),(6.39,14.74,28.68,.82)')
s=s.replace('(.67,4.92,15.57,.63)','(.88,4.92,15.57,.63)')
s=s.replace('(1.6,9.94,23.86,.87)','(2.13,9.94,23.86,.87)')
s=s.replace('(1.01,-2.57','(1.01,-2.57')
s=s.replace('[(2.5,7.85','[(2.5,7.85')
s=s.replace('(20.85,24.48,20.63,.002)','(20.23,23.47,20.63,.002)')
s=s.replace('(22.84,23.16,23,.01)','(22.84,23.41,23,.01)')
Path('model.py').write_text(s)

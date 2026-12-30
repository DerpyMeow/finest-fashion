"""Two players in one world: the host's game opens it, the guest's game joins, and each compares what it shows of the other.

python asset-library/engine/compatibility-engine/duet.py [--jar X.jar] [--guest-jar Y.jar] [--shots FOLDER] [-o report.txt]

Both are test games on the graphics card and the monitor of testbed.py. The world takes guests from this computer only, not from the network, and nobody signs in anywhere.
The guest comes twice, so somebody who comes back is tested as well."""
from pathlib import Path
import argparse,shutil,subprocess,sys,tempfile,time,zipfile
here=Path(__file__).resolve().parent;root=here.parents[2]
sys.path[:0]=[str(here),str(here.parent/'other-engine'),str(root/'instruct/showcase')]
import showcase,stress
DOOR=25599
A='{"finest_fashion":1,"base":"rose","switches":98,"components":{"umbrella":{"from":"asset","asset":"8-4-11"},"fan":{"from":"asset","asset":"8-2-46"}}}'
B='{"finest_fashion":1,"base":"reverie","switches":55,"components":{"handbag":{"from":"asset","asset":"8-3-9","color":"#6a2036"}},"walk":"stately"}'
HOST=f'''camera 1
command gamerule sendCommandFeedback false
command tp Showcase 0 -60 0 0 0
put {A}
host {DOOR}
await in 120
people
command tp Guest 2 -60 0 0 0
say placed
expect {B}
orbit 0 10 5 1.2
sleep 2500
reel host_still 1 100
say seen
await walks
reel host_walk 6 250
await curtsy
reel host_curtsy 6 250
put mourning
say changed
await changed2
expect nocturne
put
say bare
await bare2
expect nobody
put scarletregent
say dressed
await turned
expect @worn1
say saw1
await turned2
expect @worn2
turn next 9 0
sleep 1200
tell worn3
say turned3
await saw3
chat
put scarletregent
say dressed2
await gone 60
sleep 3000
expect nobody
people
say free
await in2 170
people
expect @worn2
command tp Guest 2 -60 0 0 0
sleep 1500
say placed2
await over 90
watch host_with_guest 4
state host
quit
'''
GUEST=f'''camera 1
put {B}
say in
await placed
people
expect {A}
orbit 0 10 5 1.2
sleep 2500
reel guest_still 1 100
await seen
say walks
keys forward
sleep 1800
keys back
sleep 1800
keys
gesture 1
say curtsy
await changed
expect mourning
put nocturne
say changed2
await bare
expect nobody
put
say bare2
await dressed
expect scarletregent
turn next 7 90
sleep 1200
tell worn1
say turned
await saw1
turn previous 23 0
sleep 1200
tell worn2
say turned2
await turned3
expect @worn3
notices off
chat
say saw3
await dressed2
expect scarletregent
watch guest_with_host 4
state guest
quit
'''
AGAIN='''camera 1
say in2
await placed2
expect scarletregent
people
say over
quit
'''
# Saved looks of every age and with everything a look can hold. Those with ~ name what no longer exists, or never did, and become something else for both.
SPECIAL=[A,B,'{"finest_fashion":1,"base":"teal","switches":127,"components":{"headwear":{"from":"asset","asset":"2-1-42"}}}',
'{"finest_fashion":1,"base":"houndstoothatelier","switches":55,"figure":"1-1-4","walk":"classic","sprint":"gathered","ride":"astride","expression":"stern","components":{"skirt":{"dye":{"0":"#203a6a"}},"handbag":{"from":"asset","asset":"8-3-12"}},"bag":{"carry":"crossbody","strap":1.2,"strike":true}}',
'{"finest_fashion":1,"base":"glacialprocession","switches":55,"components":{"umbrella":{"from":"asset","asset":"8-4-7","color":"#3a6a50"}},"parasol":{"carry":"closed"}}',
'{"finest_fashion":1,"base":"sunsetcascade","switches":118,"figure":"1-1-3","fan_pose":2,"idle":"classic","components":{"hair":{"from":"rose","move":[0.1,0.2,0],"size":1.05,"turn":[4,0,0]},"fan":{"from":"asset","asset":"8-2-49"}},"parasol":{"hand":"left"}}',
'{"finest_fashion":1,"name":"Of 3.0","base":"verdant","switches":55,"components":{"skirt":{"dye":{"1":"#6a2040"}}}}','{"finest_fashion":1,"base":"rose","switches":3,"armor":false,"visor":"combat","components":{"bodice":{"from":"-"},"sleeves":{"from":"teal"},"hosiery":{"from":"net"},"nails":{"from":"pearl"}}}',
'~{"finest_fashion":1,"base":"maison","switches":55}','~{"finest_fashion":1,"base":"noSuchOutfit","switches":9999,"components":{"skirt":{"from":"nowhere","asset":"5-2-9999"},"wings":{"from":"rose"}}}']
def tour(texts):
    """Host and guest take turns with every look. Each has to see the other's, some gestures and two reloads of all resources in between."""
    host=[f'camera 1','command gamerule sendCommandFeedback false','command tp Showcase 0 -60 0 0 0','put rose',f'host {DOOR}','await in 120','command tp Guest 2 -60 0 0 0','say placed','await met'];guest=['camera 1','put reverie','say in','await placed','expect rose','say met']
    # Whoever loads all resources again says so only afterwards, or the other would have changed by then.
    for i,t in enumerate(texts):
        u=texts[-1-i];host+=[f'put {t}',f'say h{i}',f'await g{i} 120',f'expect {u}'];guest+=[f'await h{i} 120',f'expect {t}',*(['reload',f'expect {t}'] if i==len(texts)//3 else []),f'put {u}',f'say g{i}']
        if i%9==4:host+=[f'gesture {1+i//9%4}'];guest+=['sleep 900']
        if i==len(texts)//2:host+=['reload',f'expect {u}']
    return '\n'.join(host+['say all','await gone 120','sleep 3000','expect nobody','people','state host','say free','quit',''])+'\n','\n'.join(guest+['await all 120','people','state guest','quit',''])+'\n'
def play(work,number,name,jar,helper,plan,share,join):
    make=subprocess.Popen
    def ready(cmd,cwd,**k):
        (cwd/'plan.txt').write_text(plan,encoding='utf8');(cwd/'presets.txt').write_text('rose');(cwd/'looks.txt').write_text('')
        cmd=[name if c=='Showcase' else c for c in cmd];cmd=[cmd[0],f'-DstressShare={share}',*([f'-DstressJoin={DOOR}'] if join else []),*cmd[1:]]
        return make(cmd,cwd=cwd,**k)
    showcase.subprocess=type('S',(),dict(Popen=staticmethod(ready),STDOUT=subprocess.STDOUT))
    try:return showcase.start(work,number,jar.resolve(),helper,[],None)
    finally:showcase.subprocess=subprocess
def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);p.add_argument('--jar',type=Path,default=root/'latest-jar/Finest-Fashion.jar');p.add_argument('--guest-jar',type=Path);p.add_argument('--shots',type=Path);p.add_argument('--tour',nargs='?',const='',help='every preset and special looks instead of the short meeting, and the looks of this file, one in a line');p.add_argument('--logs',type=Path,help='keeps everything both games wrote here');p.add_argument('-o','--output',type=Path);o=p.parse_args();games=[]
    with tempfile.TemporaryDirectory(prefix='duet',ignore_cleanup_errors=True) as t:
        work=Path(t);share=work/'share';share.mkdir();helper=stress.helper(work);begin=time.time();bad=False;text=[];old=o.guest_jar and 'dev/finestfashion/Herald.class' not in zipfile.ZipFile(o.guest_jar).namelist()
        # A version from before the update notice has none to switch off.
        plans=HOST,''.join(l for l in GUEST.splitlines(True) if not (old and l.split()[0] in ('chat','notices')));most=300
        if o.tour is not None:
            import json;names=json.loads((root/'asset-library/other/wardrobe-order.json').read_text(encoding='utf8'));plans=tour([*names,*SPECIAL,*(filter(None,Path(o.tour).read_text(encoding='utf8').split('\n')) if o.tour else [])]);most=1500
        try:
            games.append(('host',*play(work,0,'Showcase',o.jar,helper,plans[0],share,False)));games.append(('guest',*play(work,1,'Guest',o.guest_jar or o.jar,helper,plans[1],share,True)))
            games[1][2].wait(most);(share/'gone').write_text('')
            while not (share/'free').exists() and games[0][2].poll() is None and time.time()-begin<most:time.sleep(.2)
            if (share/'free').exists() and o.tour is None:games.append(('again',*play(work,2,'Guest',o.guest_jar or o.jar,helper,AGAIN,share,True)))
            for g in games:g[2].wait(300)
        except subprocess.TimeoutExpired:bad=True
        finally:
            for g in games:
                if g[2].poll() is None:g[2].kill();g[2].wait()
        for who,game,run in games:
            log=(game/'log.txt').read_text(errors='replace');rows=[l[l.index('STRESS ')+7:] for l in log.splitlines() if 'STRESS ' in l];mine=[l for l in log.splitlines() if 'finestfashion' in l and ('Exception' in l or 'at dev.' in l) and 'stress.Stress' not in l]
            if o.logs:o.logs.mkdir(parents=True,exist_ok=True);(o.logs/f'{who}.txt').write_text(log,encoding='utf8')
            wrong='DONE' not in rows or any('NOT SEEN' in r or 'FAIL' in r for r in rows) or bool(mine);bad|=wrong;text+=[f'== {who} ended={run.returncode}',*rows,*mine[:20],*(log.splitlines()[-25:] if 'DONE' not in rows else [])]
            if o.shots and (game/'shots').is_dir():o.shots.mkdir(parents=True,exist_ok=True);[shutil.copy(f,o.shots) for f in (game/'shots').glob('*.rgba')]
        text+=[f'{"FAILED" if bad else "passed"} after {time.time()-begin:.0f} s'];print('\n'.join(text))
        if o.output:o.output.write_text('\n'.join(text)+'\n',encoding='utf8')
        sys.exit(bad)
if __name__=='__main__':main()

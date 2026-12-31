"""Labeled photos and a 360 film of outfits, taken in the salon of the real game.

python instruct/showcase/showcase.py rose                 a preview of one outfit: four photos and a film
python instruct/showcase/showcase.py all                  photos and one film of every preset
python instruct/showcase/showcase.py rose winter --jar asset-library/engine/build/candidate.jar --name garden
python instruct/showcase/showcase.py all --presets        six pictures of every preset for the asset library, without a film
python instruct/showcase/showcase.py --hair 1-3-2 1-3-24 --name hair       one film of single hairstyles, 20 seconds each, on one plain outfit and without headwear

Results go to reference/showcase/<name>, which Git ignores. With --presets they go to asset-library/full-outfit-presets/outfit-preset-pictures. Read instruct/showcase/README.md first.
"""
from pathlib import Path
import argparse, glob, json, os, re, shutil, subprocess, sys, tempfile, time, unicodedata, zipfile
here=Path(__file__).resolve().parent;root=here.parents[1]
sys.path[:0]=[str(root/'asset-library/engine/compatibility-engine'),str(root/'asset-library/engine/other-engine')]
FORGE='1.20.1-forge-47.4.0'
PHOTO=(1728,2160);FILM=(1920,1080)
TURN,MIX=270,24                    # frames of one turn (4.5 s at 60 a second) and of a dissolve
# name, then yaw pitch distance height side. Yaw 0 is the front.
VIEWS=[('Front','0 4 4.8 1.0 0'),('Side','90 4 5.1 1.0 0'),('Back','180 5 4.85 1.0 0'),('Close-up','-22 3 1.95 1.55 0')]
# The preset pictures of the asset library.
ANGLES=[('Front','0 4 4.8 1.0 0'),('Right','-90 4 5.1 1.0 0'),('Back','180 5 4.85 1.0 0'),('Left','90 4 5.1 1.0 0'),('Three-quarter','-35 6 4.9 1.0 0'),('Close-up','-22 3 1.95 1.55 0')]
STAGE='0 4 4.6 1.06 0'

# Single hairstyles: one slow turn, the same plain outfit and hair color for all, the camera as close as the length allows.
SLOW,WEARS=20,('moonwatersatin','-grand','-gloves','-stole','-headwear','-jewelry','-fan','-extra')
COLOR='#a8703c'
def hairstyles(ids):
    """Name, highest and lowest point of hairstyles, in the order of the salon: first those of the presets, then by number."""
    import assemble,assetlib,numpy as np
    reg=assemble.presets(True);first=list(dict.fromkeys(i for p in reg for f in('style1','style0','') for i in [p['wears'].get('1-3',{}).get(f)] if i));out={}
    names=json.loads((root/'asset-library/asset-library-formatting/registry.json').read_text(encoding='utf8'))['assets']
    for i in sorted(dict.fromkeys(ids),key=lambda i:(first.index(i) if i in first else 999,int(i.split('-')[2]))):
        if i not in names or not i.startswith('1-3-'):sys.exit(f'{i} is no hairstyle')
        f=next(p for p in (root/f'asset-library/pending/pending-assets/character/hair/{i}/{i}.npz',root/f'asset-library/asset-storage/character/hair/{i}/{i}.npz') if p.exists());z=np.load(f)
        v=[z[k][:,1] for k in z.files if k.endswith('.vertices')];out[i]=(names[i]['name'],float(min(y.min() for y in v)),float(max(np.percentile(y,99.5) for y in v)))
    return out
def hair_view(high,low):
    """The camera for one length: from a little above the head, or the hair piled on it, to a little below the tips, with room for the name."""
    top,end=min(-10.6,high-.8),max(low,.5)+3.6;return f'0 4 {max(1.5,(end-top)*.113):.3f} {(24-(top+end)/2)/16*.94+.045:.3f} 0'
def hair_look(i,jar):
    """The hairstyle over the plain dress, all of its cloths in one color. Their numbers differ from file to file, so they come from the JAR."""
    import look_at
    with zipfile.ZipFile(jar) as z:text=[z.read(f'assets/finest_fashion/wardrobe/{n}.txt').decode() for n in ('assets','components')]
    homes={a[-1] if len(a)>6 and a[6] else a[1] for a in (l.split('|')[:7] for l in text[0].split('\n')) if a[0]==i};dye,at={},None
    for a in map(str.split,text[1].split('\n')):
        if a and a[0] in ('sheet','outfit'):at=a[1]
        elif a and a[0]=='t' and a[3]=='h' and at in homes:dye[a[1]]=COLOR
    d=json.loads(look_at.look(' '.join((*WEARS,f'hair={i}'))));d['components']['hair']['dye']=dye or {'0':COLOR};return json.dumps(d)

def catalog():
    """Ids, titles and characters in the order of the wardrobe."""
    import assemble
    return {p['id']:(p['title'],p['character']) for p in assemble.presets(True)}
def slug(s):return re.sub('[^a-z0-9]+','-',unicodedata.normalize('NFD',s).encode('ascii','ignore').decode().lower()).strip('-')
def java(version,tool):
    for p in sorted(glob.glob(f'C:/Program Files/*/jdk-{version}*/bin/{tool}.exe'),reverse=True):return p
    p=shutil.which(tool)
    if p and re.search(rf'\b{version}\.',subprocess.run([p,'-version'],capture_output=True,text=True).stderr+subprocess.run([p,'-version'],capture_output=True,text=True).stdout):return p
    sys.exit(f'A JDK {version} is needed ({tool}).')
def ffmpeg():
    for p in (os.getenv('SHOWCASE_FFMPEG'),shutil.which('ffmpeg'),'C:/Program Files/Krita (x64)/bin/ffmpeg.exe'):
        if p and Path(p).exists() and 'libopenh264' in subprocess.run([p,'-hide_banner','-encoders'],capture_output=True,text=True).stdout:return str(p)
    sys.exit('No ffmpeg with libopenh264 was found. Krita brings one. Or set SHOWCASE_FFMPEG, or use --no-film.')
def camera(work):
    """Compiles the helper mod against the installed game."""
    import forge_check
    libs=forge_check.libraries()
    if not libs:sys.exit('Minecraft 1.20.1 with Forge 47 is not installed on this computer.')
    out=work/'camera';out.mkdir()
    args=work/'javac.txt';args.write_text('-proc:none -nowarn -encoding UTF-8 --release 17 -d "%s" -cp "%s"\n'%(out.as_posix(),';'.join(p.as_posix() for p in libs)),encoding='utf8')
    r=subprocess.run([java(17,'javac'),f'@{args}',str(here/'Camera.java')],capture_output=True,text=True)
    if r.returncode:sys.exit('The camera could not be compiled:\n'+(r.stdout+r.stderr)[-3000:])
    jar=work/'camera.jar'
    with zipfile.ZipFile(jar,'w') as z:
        for c in out.rglob('*.class'):z.write(c,c.relative_to(out).as_posix())
        z.writestr('META-INF/mods.toml','modLoader="javafml"\nloaderVersion="[47,)"\nlicense="none"\n[[mods]]\nmodId="showcase_camera"\nversion="1"\ndisplayName="Showcase camera"\n')
        z.writestr('pack.mcmeta','{"pack":{"pack_format":15,"description":"camera"}}')
    return jar
OPTIONS='''version:3465
enableVsync:false
fullscreen:false
renderDistance:2
simulationDistance:5
maxFps:260
graphicsMode:1
guiScale:2
narrator:0
tutorialStep:none
onboardAccessibility:false
joinedFirstServer:true
pauseOnLostFocus:false
skipMultiplayerWarning:true
soundCategory_master:0.0
'''
def start(work,number,jar,cam,lines,ff,saved=None):
    """One isolated game in a folder of its own. The player's own game, worlds and mods are only read, never touched."""
    M=Path(os.environ['APPDATA'])/'.minecraft';game=work/f'game{number}';(game/'mods').mkdir(parents=True);(game/'config').mkdir()
    shutil.copy(jar,game/'mods/Finest-Fashion.jar');shutil.copy(cam,game/'mods')
    (game/'config/fml.toml').write_text('earlyWindowControl = false\nversionCheck = false\n');(game/'options.txt').write_text(OPTIONS);(game/'script.txt').write_text('\n'.join(lines)+'\n',encoding='utf8')
    if saved:(game/'config/finest_fashion').mkdir();shutil.copy(saved,game/'config/finest_fashion/wardrobe.json')
    load=lambda n:json.loads((M/f'versions/{n}/{n}.json').read_text(encoding='utf8'));f=load(FORGE);v=load('1.20.1');cp=[];seen=set()
    for d in f['libraries']+v['libraries']:
        ok=True
        for r in d.get('rules',[]):ok=(r['action']=='allow')==(r.get('os',{}).get('name','windows')=='windows')
        q=d['name'].split(':');key=':'.join(q[:2]+q[3:])
        if not ok or key in seen or 'arm64' in d['name'] or 'x86' in q[-1]:continue
        seen.add(key);cp.append(str(M/'libraries'/d['downloads']['artifact']['path']))
    cp.append(str(M/f'versions/{FORGE}/{FORGE}.jar'))
    import testbed;place=testbed.prepare();exe,more,env=place or (java(17,'java'),[],{})   # the graphics card and the monitor a test game may use
    def fill(x):return x.replace('${library_directory}',str(M/'libraries')).replace('${classpath_separator}',';').replace('${version_name}',FORGE)
    cmd=[exe,'-Dfinest_fashion.update_source=http://127.0.0.1:9/',*more,'-Xms1G','-Xmx4G',*(fill(x) for x in f['arguments']['jvm']),'-cp',';'.join(cp),f['mainClass'],*(fill(x) for x in f['arguments']['game']),
         '--username','Showcase','--version','1.20.1','--gameDir',str(game),'--assetsDir',str(M/'assets'),'--assetIndex',v['assetIndex']['id'],'--uuid','0'*32,'--accessToken','0','--userType','legacy','--width','1280','--height','720']
    return game,subprocess.Popen(cmd,cwd=game,stdout=open(game/'log.txt','w'),stderr=subprocess.STDOUT,env=dict(os.environ,SHOWCASE_FFMPEG=ff or '',**env))
def main():
    cards=catalog();a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('outfits',nargs='*',help='ids, or: all');a.add_argument('--jar',default=root/'latest-jar/Finest-Fashion.jar',type=Path)
    a.add_argument('--name',help='folder and file name of the result');a.add_argument('--no-film',action='store_true');a.add_argument('--no-photos',action='store_true')
    a.add_argument('--presets',action='store_true',help='six pictures for the asset library');a.add_argument('--games',type=int,default=2,help='games at the same time, about 3.5 GB of graphics memory each');a.add_argument('--hair',nargs='+',metavar='ID',help='single hairstyles instead of outfits, 20 seconds each');o=a.parse_args();o.no_film|=o.presets;VIEWS=ANGLES if o.presets else globals()['VIEWS']
    global TURN
    heads=hairstyles(o.hair) if o.hair else {}
    if heads:TURN=SLOW*60;o.no_photos=True;cards={i:(n,i) for i,(n,*_) in heads.items()};o.outfits=list(heads);o.name=o.name or 'hair'
    if not o.outfits:a.error('Name an outfit, all, or --hair')
    ids=[]
    for x in o.outfits:ids+=list(cards) if x=='all' else [x]
    ids=list(dict.fromkeys(ids));bad=[i for i in ids if i not in cards]
    if bad:sys.exit(f'Unknown: {", ".join(bad)}. Known: {", ".join(cards)}')
    if not o.jar.is_file():sys.exit(f'{o.jar} is missing. Build it or give another with --jar.')
    name=o.name or (slug(cards[ids[0]][0]) if len(ids)==1 else o.outfits[0] if len(o.outfits)==1 else 'selection')
    ff=None if o.no_film else ffmpeg();out=root/'reference/showcase'/name;began=time.time();count=lambda i:f'{i+1} / {len(ids)}' if len(ids)>1 else ''
    with tempfile.TemporaryDirectory(prefix='showcase',ignore_cleanup_errors=True) as t:
        work=Path(t);cam=camera(work);runs=[]
        for g in range(min(o.games,len(ids))):
            lines=[]
            # Film and photos are separate rounds, because every change of size costs a moment.
            if not o.no_film:lines+=['set Taste ambience false',f'size {FILM[0]*2} {FILM[1]*2}',f'view {STAGE}']+[l for i in ids[g::o.games] for l in (*((f'look {hair_look(i,o.jar)}',f'view {hair_view(*heads[i][1:])}') if heads else (f'pick {i}',)),f'film {i} {TURN} {TURN+MIX}')]
            if not o.no_photos:lines+=['set Taste ambience true',f'size {PHOTO[0]*2} {PHOTO[1]*2}']+[l for i in ids[g::o.games] for l in (f'pick {i}',*(x for n,(_,v) in enumerate(VIEWS) for x in (f'view {v}',f'photo {i}_{n+1}')))]
            runs.append(start(work,g,o.jar,cam,lines+['exit'],ff))
        try:
            for game,p in runs:
                if p.wait(240+(150 if heads else 60)*len(ids)) or 'SHOWCASE DONE' not in (game/'log.txt').read_text(errors='replace'):
                    log=(game/'log.txt').read_text(errors='replace').splitlines();sys.exit('The game stopped:\n'+'\n'.join([l for l in log if 'SHOWCASE FAIL' in l or 'Exception' in l or 'Caused' in l][:12] or log[-15:]))
        finally:
            for _,p in runs:
                if p.poll() is None:p.kill();p.wait()
        shot=lambda f:next(q for q in (g/'shots'/f for g,_ in runs) if q.exists())
        rows=[];(work if o.presets else out/'photos').mkdir(parents=True,exist_ok=True);shelf=root/'asset-library/full-outfit-presets/outfit-preset-pictures'
        for n,i in enumerate(ids):
            title,who=cards[i]
            if not o.no_photos:rows+=['\t'.join(['photo',str(shot(f'{i}_{k+1}.rgba')),*map(str,PHOTO),str(shelf/title/f'{title} {k+1} {v}.jpg' if o.presets else out/'photos'/f'{n+1:02d}_{slug(title)}_{k+1}-{v.lower()}.png'),title,who,v,count(n)]) for k,(v,_) in enumerate(VIEWS)]
            if ff:rows.append('\t'.join(['card',str(work/f'{i}.png'),*map(str,FILM),title,who,count(n)]))
        (work/'list.txt').write_text('\n'.join(rows)+'\n',encoding='utf8')
        if o.presets:
            for i in ids:(shelf/cards[i][0]).mkdir(parents=True,exist_ok=True)
        subprocess.run([java(17,'java'),'-Xmx8g','-Djava.util.concurrent.ForkJoinPool.common.parallelism=7',str(here/'Label.java'),str(work/'list.txt')],check=True)
        if ff:
            film=out/f'Finest-Fashion_{name}_360.mp4';new=work/'film.mp4'
            subprocess.run([java(17,'java'),str(here/'Film.java'),ff,str(new),str(TURN),str(MIX),'Finest Fashion, '+(cards[ids[0]][0] if len(ids)==1 else f'{len(ids)} {"hairstyles" if heads else "outfits"}'),*(x for i in ids for x in (str(shot(f'{i}.mp4')),str(work/f'{i}.png')))],check=True);shutil.move(new,film)
        if not o.presets and not any((out/'photos').iterdir()):(out/'photos').rmdir()
    print(f'{len(ids)} {"hairstyles" if heads else "outfits"} in {time.time()-began:.0f} s:',shelf if o.presets else out)
if __name__=='__main__':main()

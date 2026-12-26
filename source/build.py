"""Make the playable JAR and publish it only after it has been checked.

python source/build.py            every check, for a release
python source/build.py --quick    only the most important checks, to try something out
"""
from pathlib import Path
import hashlib, os, subprocess, sys, shutil, zipfile, tempfile
here=Path(__file__).resolve().parent
root=here.parent
VERSION='2.1.1'
NAME='Finest-Fashion.jar'
IDS=b'winter rose emerald celestial accused empress couturiere sapphire porcelain rosempress reverie rosarium nocturne verdant mourning woodland burgundy sovereign frost blossom maison olive ermine peony camellia glacier gobelin chapel swan organza'.split()

def aside(latest):
    """Two copies in a mods folder would stop the game, so latest-jar holds one. Others are moved, never deleted."""
    for f in latest.glob('*.jar'):
        if f.name==NAME:continue
        shelf=root/'other/previous-jars';shelf.mkdir(exist_ok=True)
        target=shelf/f.name
        if target.exists():target=shelf/f'{f.stem}-{hashlib.sha256(f.read_bytes()).hexdigest()[:8]}.jar'
        shutil.move(f,target)
        print('An older JAR was moved to',target.relative_to(root))
def build(quick=False):
    output=here/f'build/libs/Finest-Fashion-{VERSION}-Forge-1.20.1.jar'
    latest=root/'latest-jar'
    latest.mkdir(exist_ok=True)
    subprocess.run([sys.executable,'-u',str(root/'library/wardrobe.py'),'build','-o',str(output),*(['--quick'] if quick else [])],cwd=root/'library',check=True)
    with zipfile.ZipFile(output) as jar:
        if jar.testzip() or f'version="{VERSION}"'.encode() not in jar.read('META-INF/mods.toml'):raise ValueError('Broken mod or version')
        if jar.read('assets/finest_fashion/wardrobe/index.txt').splitlines()!=IDS:raise ValueError('Catalog missing or reordered')
    sys.path.insert(0,str(root/'library'))
    import forge_check
    count=forge_check.check(output)
    print('Not compared with Forge, because no Minecraft 1.20.1 with Forge 47 was found on this computer.' if count is None else f'All {count} outside references and all classes match Forge',flush=True)
    # The last good JAR stays in place until this moment.
    with tempfile.TemporaryDirectory(dir=latest) as d:
        stage=Path(d)/'candidate'
        shutil.copyfile(output,stage)
        os.replace(stage,latest/NAME)
    aside(latest)
    print('Published',latest/NAME,f'({(latest/NAME).stat().st_size/1e6:.1f} MB)')
    print('SHA-256',hashlib.sha256((latest/NAME).read_bytes()).hexdigest())
if __name__=='__main__':
    try:build('--quick' in sys.argv[1:])
    except subprocess.CalledProcessError as e:sys.exit(f'The build stopped with code {e.returncode}. The cause is printed above.')

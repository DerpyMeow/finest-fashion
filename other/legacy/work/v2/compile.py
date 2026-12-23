import pathlib,json,subprocess
path=pathlib.Path
source=path('CelestialMotion.in').read_text()
for name,ranges in json.loads(path('ranges.json').read_text()).items():
    source=source.replace('@'+name+'@','{'+','.join(str(v) for pair in ranges for v in pair)+'}')
    source=source.replace('@'+name+'Size@',str(ranges[-1][0]*8))
path('CelestialMotion.java').write_text(source)
subprocess.run(['java','-m','jdk.compiler/com.sun.tools.javac.Main','-source','17','-target','17','-d','build','CelestialMotion.java'],check=True)
subprocess.run(['java','--add-exports','java.base/jdk.internal.org.objectweb.asm=ALL-UNNAMED','Patch.java'],check=True)

"""Readable names for editing. The sources in source/src use the names of the running game, such as m_91087_.

  python names.py readable [folder]   write the sources with official names, default engine/build/readable
  python names.py srg [folder]        check that folder with the compiler and write it back to source/src/main/java
  python names.py api                 refresh tests/api.jar after the mod uses new parts of the game
  python names.py find Entity.setPos  look a name up

readable, srg and find read the installed Forge 1.20.1 and change nothing there. A normal build needs none of this:
tests/api.jar names the classes and members that the mod uses, without any code of the game.
"""
import os,re,struct,subprocess,sys,tempfile
from pathlib import Path
from zipfile import ZipFile
here=Path(__file__).resolve().parent;root=here.parents[2];sys.path.insert(0,str(here.parent/'compatibility-engine'))
import forge_check
TESTS=here.parent/'compatibility-engine/tests';work=here.parent/'build/names';SOURCES=root/'source/src/main/java'
def java():return os.getenv('WARDROBE_JAVA','java')
def rows():
    L=forge_check.folder();R=lambda p:(L/p).read_text(encoding='utf8').splitlines();F={};M={};c=None
    for l in R('de/oceanlabs/mcp/mcp_config/1.20.1-20230612.114412/mcp_config-1.20.1-20230612.114412-mappings-merged.txt')[1:]:
        if l.startswith('\t\t'):continue
        p=l.split()
        if l[0]!='\t':c=p[0]
        elif len(p)==2:F[c,p[0]]=p[1]
        elif len(p)==3:M[c,p[0],p[1]]=p[2]
    off=R('net/minecraft/client/1.20.1-20230612.114412/client-1.20.1-20230612.114412-mappings.txt')
    cls={l[:-1].split(' -> ')[0]:l[:-1].split(' -> ')[1].replace('.','/') for l in off if l[0] not in ' #'}
    P=dict(void='V',int='I',float='F',double='D',boolean='Z',long='J',byte='B',short='S',char='C')
    def d(t):
        n=t.count('[]');t=t.replace('[]','');return '['*n+(P.get(t) or 'L'+cls.get(t,t).replace('.','/')+';')
    for l in off:
        if l[0]=='#':continue
        if l[0]!=' ':a,b=l[:-1].split(' -> ');c=a;o=b.replace('.','/');continue
        m=re.match(r' +(?:\d+:\d+:)?(\S+) (\S+?)(\((.*)\))? -> (\S+)',l)
        if not m:continue
        r,n,h,a,b=m.groups()
        s=F.get((o,b),b) if h is None else M.get((o,b,'('+''.join(d(t) for t in (a.split(',') if a else []))+')'+d(r)),b)
        yield c,n,None if h is None else a,r,s
def tables():
    work.mkdir(parents=True,exist_ok=True);to,back=work/'srg.txt',work/'plain.txt'
    if not to.exists() or not back.exists():
        A={};B={}
        for c,n,a,r,s in rows():
            if s==n or not re.fullmatch('[mf]_\\d+_',s):continue
            A[c.replace('$','.')+'.'+n+('' if a is None else '('+a.replace('$','.')+')')]=s;B[s]=n
        for f,t in ((to,A),(back,B)):f.write_text(''.join(f'{k}\t{v}\n' for k,v in t.items()),encoding='utf8')
    return to,back
def asm():
    L=forge_check.folder()/'org/ow2/asm';return ';'.join(str(sorted((L/n).rglob('*.jar'))[-1]) for n in ('asm','asm-commons','asm-tree'))
def run(*a):subprocess.run([java(),'-cp',asm(),str(here/'names/Names.java'),*map(str,a)],check=True)
def libraries():
    libs=forge_check.libraries()
    if not libs:raise SystemExit('Forge 1.20.1 is not installed here')
    return libs
def classpath():
    # The patched classes of the newest installed Forge 47 come first, as in the running game.
    libs=libraries();newest=max(p.parent.name for p in libs if 'net/minecraftforge/forge/' in p.as_posix());libs=[p for p in libs if 'net/minecraftforge/forge/' not in p.as_posix() or p.parent.name==newest]
    game=[p for p in libs if 'net/minecraft/client/' in p.as_posix() or 'net/minecraftforge/forge/' in p.as_posix()];out=work/'jars'
    if not all((out/p.name).exists() for p in game):run('jars',tables()[1],out,*game)
    return os.pathsep.join(map(str,[*(out/p.name for p in game),*[p for p in libs if p not in game]]))
def readable(folder):
    plain=dict(l.split('\t') for l in tables()[1].read_text(encoding='utf8').splitlines())
    for f in SOURCES.rglob('*.java'):
        t=folder/f.relative_to(SOURCES);t.parent.mkdir(parents=True,exist_ok=True)
        t.write_text(re.sub(r'"(?:\\.|[^"\\])*"|\b[mf]_\d+_\b',lambda m:plain.get(m[0],m[0]),f.read_text(encoding='utf8')),encoding='utf8',newline='\n')
def api():
    """Classes and members named by the compiled mod, with everything their declarations need."""
    libs=libraries()
    with tempfile.TemporaryDirectory() as t:
        t=Path(t);args=t/'args';out=t/'classes'
        args.write_text('-proc:none -nowarn -encoding UTF-8 --release 17 -d "%s" -cp "%s"\n'%(out.as_posix(),os.pathsep.join(map(str,libs)).replace('\\','/')),encoding='utf8')
        subprocess.run([java(),'-m','jdk.compiler/com.sun.tools.javac.Main','@'+str(args),*map(str,sorted(SOURCES.rglob('*.java')))],check=True)
        index={}
        for p in libs:
            with ZipFile(p) as z:
                for n in z.namelist():
                    if n.endswith('.class') and not n.startswith('META-INF'):index.setdefault(n[:-6],p)
        jars={};raw=t/'raw'
        def read(n):
            p=index[n]
            if p not in jars:jars[p]=ZipFile(p)
            return jars[p].read(n+'.class')
        want={};todo=[];seen={}
        def info(n):
            if n not in seen:
                b=read(n);seen[n]=parse(b);f=raw/(n+'.class');f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
            return seen[n]
        def need(n):
            n=n.lstrip('[')
            if n.startswith('L') and n.endswith(';'):n=n[1:-1]
            if n in want or n not in index:return
            want[n]=set();sup,_,sig=info(n)
            for s in sup:need(s)
            for s in re.findall(r'L([\w/$]+)',sig):need(s)
            while '$' in n:n=n.rsplit('$',1)[0];need(n)
        def types(d):
            for s in re.findall(r'L([\w/$]+)',d):need(s)
        ours={}
        for f in out.rglob('*.class'):ours[f.relative_to(out).as_posix()[:-6]]=parse(f.read_bytes())
        def member(owner,name,desc):
            """Kept where it is declared, and in every parent that declares it too, so overriding stays correct."""
            if owner in ours:
                for s in ours[owner][0]:member(s,name,desc)
                return
            if owner not in index:return
            need(owner);sup,members,_=info(owner)
            for (n,d),sig in members.items():
                if n==name and d==desc:want[owner].add((n,d));types(d);types(sig)
            for s in sup:member(s,name,desc)
        for f in out.rglob('*.class'):
            b=f.read_bytes();own,members,sig=parse(b);types(sig)
            for s in own:need(s)
            for r in constants(b):
                if len(r)==1:
                    if r[0][0]=='[' :types(r[0])
                    else:need(r[0])
                else:member(*r);types(r[2])
            for (n,d),s in members.items():
                types(d);types(s)
                if n!='<init>':
                    for parent in own:member(parent,n,d)
            # Annotations are only named as text.
            for x in pool(b)[0]:
                if isinstance(x,str) and re.fullmatch(r'L[\w/$]+;',x):need(x)
        words=set(re.findall(r'\w+',' '.join(p.read_text(encoding='utf8') for p in SOURCES.rglob('*.java'))))
        # A class of the mod must still be told about abstract methods, and an interface for a lambda needs its one method.
        size=0
        while size!=(size:=sum(map(len,want.values()))+len(want)):
         open_={m for n in want for m,d in want[n] if (n,m,d) in ABSTRACT}
         for n in list(want):
            for (m,d),sig in list(info(n)[1].items()):
                # Constants are copied into the classes, so only the source still names them.
                if (n,m,d) in ABSTRACT or m in open_ or d=='L'+n+';' or m in words and d in ('I','J','F','D','Z','B','S','C','Ljava/lang/String;'):member(n,m,d)
        lines=[]
        for n,m in sorted(want.items()):lines.append(n);lines+=[f'{n} {a} {b}' for a,b in sorted(m)]
        (t/'want.txt').write_text('\n'.join(lines),encoding='utf8')
        run('api',raw,TESTS/'api.jar',t/'want.txt')
    print('api.jar',len(want),'classes',(TESTS/'api.jar').stat().st_size,'bytes')
ABSTRACT=set()
def pool(b):
    n=struct.unpack('>H',b[8:10])[0];c=[None]*n;i,p=1,10
    while i<n:
        t=b[p]
        if t==1:s=struct.unpack('>H',b[p+1:p+3])[0];c[i]=b[p+3:p+3+s].decode('utf8','replace');p+=3+s
        elif t in (7,8,16,19,20):c[i]=(t,*struct.unpack('>H',b[p+1:p+3]));p+=3
        elif t in (9,10,11,12,17,18):c[i]=(t,*struct.unpack('>HH',b[p+1:p+5]));p+=5
        elif t in (3,4):p+=5
        elif t in (5,6):p+=9;i+=1
        elif t==15:p+=4
        i+=1
    return c,p
def constants(b):
    c,_=pool(b)
    for e in c:
        if isinstance(e,tuple):
            if e[0]==7:yield (c[e[1]],)
            elif e[0] in (9,10,11):yield c[c[e[1]][1]],c[c[e[2]][1]],c[c[e[2]][2]]
            elif e[0]==16:yield ('['+c[e[1]],)
def parse(b):
    """Parents, members with their signatures, and the class signature."""
    c,p=pool(b);name=c[struct.unpack('>H',b[p+2:p+4])[0]][1];name=c[name];s,k=struct.unpack('>HH',b[p+4:p+8]);p+=8
    sup=[c[c[s][1]]] if s else [];sup+=[c[c[x][1]] for x in struct.unpack(f'>{k}H',b[p:p+2*k])];p+=2*k;members={}
    def attributes(p):
        n=struct.unpack('>H',b[p:p+2])[0];p+=2;sig=''
        for _ in range(n):
            a,l=struct.unpack('>HI',b[p:p+6]);p+=6
            if c[a]=='Signature':sig=c[struct.unpack('>H',b[p:p+2])[0]]
            p+=l
        return p,sig
    for kind in range(2):
        n=struct.unpack('>H',b[p:p+2])[0];p+=2
        for _ in range(n):
            a,x,d=struct.unpack('>HHH',b[p:p+6]);p,sig=attributes(p+6);members[c[x],c[d]]=sig
            if kind and a&0x400:ABSTRACT.add((name,c[x],c[d]))
    _,sig=attributes(p);return sup,members,sig
if __name__=='__main__':
    a=sys.argv[1:]
    if not a:raise SystemExit(__doc__)
    folder=Path(a[1]).resolve() if len(a)>1 else here.parent/'build/readable'
    if a[0]=='readable':readable(folder);print(folder)
    elif a[0]=='srg':(work/'classpath.txt').write_text(classpath(),encoding='utf8');run('srg',tables()[0],folder,SOURCES,work/'classpath.txt')
    elif a[0]=='api':api()
    elif a[0]=='find':
        for c,n,p,r,s in rows():
            if a[1].lower() in f'{c}.{n}'.lower():print(f'{c}.{n}'+('' if p is None else f'({p})'),':',r,'->',s)
    else:raise SystemExit(__doc__)

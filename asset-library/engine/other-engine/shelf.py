"""Finished pieces of the JAR are kept here, so that a build only makes what has changed.

A piece is one file of the JAR, already compressed, under the SHA-256 of its unpacked bytes. A record says which pieces a job made, and
from what: the bytes of every file it read and of the Python that made it. Nothing goes by date or size. If one byte of a source, a plan or
the code differs, the job runs again. The finished JAR is read back and compared with these checksums, so a damaged piece never gets out.

The shelf lies in the folder for temporary files and may be deleted at any time. Then the next build makes everything anew.
FINEST_FASHION_SHELF names another folder. What no build has used for a month is thrown away."""
import ast,hashlib,json,os,sys,tempfile,threading,time,zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy
ENGINE=Path(__file__).resolve().parents[1];LIBRARY=ENGINE.parent
SHELF=Path(os.getenv('FINEST_FASHION_SHELF') or Path(tempfile.gettempdir())/'finest-fashion-shelf')
LEVEL=6
# Another zlib may pack the same bytes differently.
PIECES=SHELF/f'pieces-{zlib.ZLIB_RUNTIME_VERSION}-{LEVEL}';RECORDS=SHELF/'records'
VARIANTS=6;MONTH=30*86400
sha=lambda b:hashlib.sha256(b).hexdigest()

def write(path,data):
    """All or nothing. Two builds at once may write the same piece, and then either one will do."""
    path.parent.mkdir(parents=True,exist_ok=True);t=path.with_name(f'{path.name}.{os.getpid()}.{threading.get_ident()}.new');t.write_bytes(data)
    try:os.replace(t,path)
    except PermissionError:
        t.unlink(missing_ok=True)
        if not path.is_file():raise

class Piece:
    """One file of the JAR: SHA-256 and CRC of its bytes, its size, and how long it is packed."""
    __slots__=('sha','crc','size','packed')
    def __init__(self,sha,crc,size,packed):self.sha,self.crc,self.size,self.packed=sha,crc,size,packed
    @property
    def path(self):return PIECES/self.sha[:2]/self.sha
    def there(self):
        try:return self.path.stat().st_size==self.packed
        except OSError:return False
    def raw(self):return self.path.read_bytes()
    def bytes(self):
        try:b=zlib.decompress(self.raw(),-15)
        except zlib.error:b=b''
        if sha(b)!=self.sha:self.path.unlink(missing_ok=True);raise ValueError(f'A piece on the shelf was damaged and has been removed. Start the build again ({self.path})')
        return b
    def facts(self):return [self.sha,self.crc,self.size,self.packed]
def piece(data):
    """Puts bytes on the shelf, unless they lie there already."""
    data=bytes(data);name=sha(data);path=PIECES/name[:2]/name
    try:os.utime(path);return Piece(name,zlib.crc32(data),len(data),path.stat().st_size)
    except FileNotFoundError:pass
    q=zlib.compressobj(LEVEL,zlib.DEFLATED,-15);packed=q.compress(data)+q.flush();write(path,packed);return Piece(name,zlib.crc32(data),len(data),len(packed))

# ---------------------------------------------------------------------- what a job depends on
_files={};_code={}
def fresh(path):
    """SHA-256 of a file as it is now. A file that is not there counts as well. How a text ends its lines does not, because Git changes that by itself."""
    try:b=Path(path).read_bytes()
    except (FileNotFoundError,NotADirectoryError):return 'none'
    return sha(b.replace(b'\r\n',b'\n') if str(path).endswith(('.py','.java','.json')) else b)
def content(path):
    """The same, but every file is read only once in a build."""
    k=str(path);d=_files.get(k)
    if d is None:d=_files[k]=fresh(path)
    return d
def unchanged(paths,sums):
    """Stops the build if a file is no longer what it was when its job began. Otherwise the result would be kept under the wrong checksum."""
    with ThreadPoolExecutor(16) as pool:changed=[str(p) for p,d,n in zip(paths,sums,pool.map(fresh,paths)) if d!=n]
    if changed:raise ValueError('Changed while the build was running, start it again: '+', '.join(changed[:9]))
def contents(paths):
    with ThreadPoolExecutor(16) as pool:return list(pool.map(content,paths))
def forget():_files.clear()
def _find(name,near):
    """The files of this engine behind the name of a module."""
    parts=name.split('.');folders=[near,ENGINE/'other-engine',ENGINE/'compatibility-engine',ENGINE/'creation-engine',LIBRARY/'unintegrated/creation-engine']
    return [f for d in folders for f in((d/Path(*parts)).with_suffix('.py'),d/Path(*parts)/'__init__.py') if f.is_file()]
def sources(*files,without=()):
    """These Python files and all of the engine that they import, however deep and wherever in the file."""
    todo=[Path(f).resolve() for f in files];found=set();without={Path(f).resolve() for f in without}
    while todo:
        f=todo.pop()
        if f in found or f in without:continue
        found.add(f);names=set()
        for n in ast.walk(ast.parse(f.read_text(encoding='utf8'))):
            if isinstance(n,ast.Import):names|={a.name for a in n.names}
            elif isinstance(n,ast.ImportFrom):
                base=n.module or ''
                if base:names.add(base)
                names|={(base+'.' if base else '')+a.name for a in n.names if a.name!='*'}
        for n in names:todo+=[p.resolve() for p in _find(n,f.parent)]
    return sorted(found)
def code(*files,alone=(),without=()):
    """One checksum for the Python behind a job. alone: files that count without what they import. without: files that have no say in what is made."""
    k=(tuple(map(str,files)),tuple(map(str,alone)),tuple(map(str,without)))
    if k not in _code:_code[k]=sha(repr((sys.version,numpy.__version__,zlib.ZLIB_RUNTIME_VERSION,LEVEL,[(f.name,content(f)) for f in sources(*files,without=without)],[(Path(f).name,content(f)) for f in alone])).encode())
    return _code[k]

# ---------------------------------------------------------------------- the records
def _record(job,made_by):return RECORDS/(sha(json.dumps([job,made_by],sort_keys=True,ensure_ascii=False).encode())[:40]+'.json')
def _read(path):
    try:
        head,body=path.read_text(encoding='utf8').split('\n',1);return json.loads(body) if sha(body.encode())==head else []
    except (OSError,ValueError):return []
def lookup(job,made_by,digest):
    """What the job made when everything it read was as it is now, or nothing. digest: name of something it read -> its checksum now."""
    f=_record(job,made_by)
    for v in _read(f):
        if all(digest(k)==d for k,d in v['read'].items()) and all(Piece(*p).there() for p in v['pieces'].values()):
            os.utime(f)
            for p in v['pieces'].values():
                try:os.utime(Piece(*p).path)
                except OSError:return None
            return {k:Piece(*p) for k,p in v['pieces'].items()},v['told']
    return None
def keep(job,made_by,read,pieces,told):
    """read: what the job read, with the checksums. told: whatever else it found out, as JSON."""
    f=_record(job,made_by);new=dict(read=read,pieces={k:p.facts() for k,p in pieces.items()},told=told)
    body=json.dumps([new]+[v for v in _read(f) if v['read']!=read][:VARIANTS-1],ensure_ascii=False)
    try:write(f,(sha(body.encode())+'\n'+body).encode())
    except OSError:pass  # Another build holds it open. The job then runs once more next time.
def tidy():
    """Throws away what no build has used for a month, once a day."""
    mark=SHELF/'tidied'
    try:
        if mark.is_file() and time.time()-mark.stat().st_mtime<86400:return
        SHELF.mkdir(parents=True,exist_ok=True);mark.write_text('')
        for d in (RECORDS,*SHELF.glob('pieces-*')):
            for f in d.rglob('*'):
                if f.is_file() and time.time()-f.stat().st_mtime>MONTH:f.unlink(missing_ok=True)
    except OSError:pass

# ---------------------------------------------------------------------- the JAR
def pack(entries,dest,date):
    """Writes the JAR as zipfile would, from pieces that are packed already, reads it back and compares every file."""
    from zipfile import BadZipFile,ZipFile,ZipInfo,ZIP_DEFLATED
    names=sorted(entries)
    with ThreadPoolExecutor(8) as pool,ZipFile(dest,'w',compression=ZIP_DEFLATED) as z:
        # Read ahead a little, but never the whole mod at once.
        for at in range(0,len(names),32):
            some=names[at:at+32]
            for name,raw in zip(some,pool.map(lambda n:entries[n].raw(),some)):
                p=entries[name];info=ZipInfo(name,date);info.compress_type=ZIP_DEFLATED;info._compresslevel=LEVEL;info.external_attr=0o600<<16;info.CRC,info.file_size,info.compress_size=p.crc,p.size,len(raw);info.header_offset=z.fp.tell()
                z.fp.write(info.FileHeader(False));z.fp.write(raw);z.filelist.append(info);z.NameToInfo[name]=info;z.start_dir=z.fp.tell();z._didModify=True
    many=min(12,os.cpu_count() or 4)
    def same(z,n):
        try:return sha(z.read(n))==entries[n].sha
        except (BadZipFile,zlib.error,EOFError):return False
    def proof(k):
        with ZipFile(dest) as z:
            if k==0 and z.namelist()!=names:return ['the list of files']
            return [n for n in names[k::many] if not same(z,n)]
    with ThreadPoolExecutor(many) as pool:wrong=[n for l in pool.map(proof,range(many)) for n in l]
    if wrong:
        for n in wrong:
            if n in entries:entries[n].path.unlink(missing_ok=True)
        raise ValueError('Corrupt output, start the build again: '+', '.join(wrong[:9]))

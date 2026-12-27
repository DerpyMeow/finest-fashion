"""How the assets of version 2.1.1 were found. Reads the released JAR and takes every outfit apart into the forms a player can wear.

A form is what one place shows for a setting of the switches a player chooses: day or grand gown, first or second hairstyle, sleeves with
or without gloves. What depends on other pieces instead (waves under a cape, a clip that sits elsewhere on pinned hair) stays inside one
asset as a panel with a condition. This tool ran once and is kept as the record of the migration."""
import sys,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'engine/other-engine'))
from assetlib import *
from generators.build import load as recipe
GRAND,HAIR,GLOVES,OUTER,HAT,VEIL,FAN,EXTRA=1,2,4,8,16,32,64,128
W='assets/finest_fashion/wardrobe/';T='assets/finest_fashion/'
APPROVED='violet crimson winter rose emerald celestial accused empress couturiere sapphire porcelain rosempress reverie rosarium nocturne verdant mourning woodland burgundy sovereign frost blossom'.split()
ASIDE='maison olive ermine peony camellia glacier gobelin chapel swan organza'.split()
PAIRED=('empress','couturiere');STYLED=('reverie','verdant','woodland','glacier','chapel');CLASSIC=('violet','crimson')
BARE=('crimson','winter','rose','couturiere','porcelain','reverie','verdant','woodland','glacier','chapel')
SHEETS=dict(violet=('vespers','fkhhttttmpgvvttf','face skin hair hair_light lining lining_light trim trim_light silver pearls gems velvet velvet_dark skirt skirt_light closed_eyes'),
    crimson=('crimson','ukssvvttmpgsssts','fur skin satin satin_light velvet velvet_dark trim trim_light gold pearls gems silk silk_dark brocade lining ribbon'),
    grand=('grand','s','satin'),aubergine=('aubergine','o','lace'),fur=('noir_fur','u','fur'))
SILK,LOOSE,FIXED=(1,.19,.57,1,.65,9.6,23.4),(.9,.2,.61,.83,.75,-3,10),(1,.3,.32,0,0,0,8)
def inherited(o,style):
    """Which hair an outfit wears that brings none of its own for a style."""
    if style==0 and (o=='couturiere' or o in STYLED) or style==1 and (o=='porcelain' or o in CLASSIC):return 'rose',1
    if style==0 and o in ('winter','rose','crimson'):return 'violet',0
    return o,style
class Sheet:
    def __init__(self,key,pixels,letters,names,colors):
        self.key,self.pixels=key,pixels;self.side=1 if len(names)==1 else 4;s=pixels.shape[0]//self.side;self.cloths=[]
        for i,n in enumerate(names):
            x,y=i%self.side,i//self.side;l=letters*4 if self.side==1 else ''.join(letters[(2*y+b)*8+2*x+a] for b in (0,1) for a in (0,1))
            self.cloths.append(Cloth(n,pixels if self.side==1 else pixels[y*s:(y+1)*s,x*s:(x+1)*s],l if len(set(l))>1 else l[0],[[c[0],c[1],*c[2:]] for c in colors.get(i,())]))
class Found:
    """A panel where it was found: container, its number there, sheet, component and flags."""
    def __init__(self,box,index,sheet,slot,name,on,off,raw=None,v=None,motion=None,alpha=False,bone=0,f=None,extra=None):
        self.box,self.index,self.sheet,self.slot,self.name,self.on,self.off=box,index,sheet,slot,name,on,off
        if raw:v,f,motion,alpha,bone,self.effect=raw['v'],raw['f'],raw['motion'],raw['alpha'],raw['bone'],raw['effect']
        else:self.effect=0
        self.local,self.tiles=to_local(np.asarray(v),sheet.side);self.f,self.motion,self.alpha,self.bone,self.extra=np.asarray(f,'<u2'),tuple(motion),alpha,bone,extra
        self.bare=all(sheet.cloths[t].fabric=='k' for t in np.unique(self.tiles))
    def visible(self,state):return state&self.on==self.on and not state&self.off
def opened(z,name,size=None):
    """Opening the pictures of the released JAR takes a minute, so they are kept beside the temporary files."""
    import tempfile;d=z.read(name);f=Path(tempfile.gettempdir())/'finest-fashion-sheets'/(hashlib.sha256(d).hexdigest()[:24]+'.npy')
    if not f.is_file():f.parent.mkdir(exist_ok=True);np.save(f,pack.pixels(d)[1])
    return np.load(f)
class World:
    def __init__(self,jar):
        z=zipfile.ZipFile(jar);self.zip=z;import foundation
        letters={l.split()[1]:l.split()[0] for l in z.read(W+'surfaces.txt').decode().splitlines() if l};self.lines={};at=None
        for l in z.read(W+'components.txt').decode().splitlines():
            a=l.split()
            if a and a[0] in('outfit','sheet'):at=self.lines.setdefault(a[1],dict(p=[],t={}))
            elif a and a[0]=='p':at['p'].append((a[2],a[3]))
            elif a and a[0]=='t':n=int(a[1]);at['t'].setdefault(0 if n==99 else n if n<100 else (n-100)//4,[]).append([n if n<100 else 100+(n-100)%4,a[2],a[4],a[5]])
        self.sheets={};self.heads={};self.found={};self.recipes={p.stem:p for p in (CREATION/'outfits').rglob('*.json')}
        for k,(file,l,names) in SHEETS.items():self.sheets[k]=Sheet(k,opened(z,f'{T}textures/{file}.png'),l if len(l)==1 else ''.join(l[y//2*4+x//2] for y in range(8) for x in range(8)),names.split(),self.lines[k]['t'])
        rgba=lambda p:p if p.shape[2]==4 else np.dstack((p,np.full(p.shape[:2],255,'u1')))
        for o in APPROVED[2:]+ASIDE:
            self.sheets[o]=Sheet(o,rgba(opened(z,f'{W}{o}.png')),letters[o],list(recipe(self.recipes[o])['materials']),self.lines[o]['t']);self.heads[o],ps=read_container(z.read(f'{W}{o}.bin'))
            self.found[o]=[Found(o,i,self.sheets[o],*self.lines[o]['p'][i],p['on'],p['off'],p) for i,p in enumerate(ps)]
        from generators.figure import MATERIALS;from generators import handbags
        for o,names,slot in(('figure',MATERIALS,None),('handbags',list(handbags.MATERIALS),'handbag')):
            self.sheets[o]=Sheet(o,rgba(opened(z,f'{W}{o}.png')),letters[o],list(names)+[f'spare_{i}' for i in range(len(names),16)],self.lines[o]['t']);self.heads[o],ps=read_container(z.read(f'{W}{o}.bin'))
            self.found[o]=[Found(o,i,self.sheets[o],*self.lines[o]['p'][i],0,0,p) for i,p in enumerate(ps)]
        self.old={n:foundation.slots(n,z.read(f'{T}{n}.bin')) for n in('vespers','crimson')};self.heads['renewal'],ps=read_container(z.read(W+'renewal.bin'))
        for o in CLASSIC:self.found[o]=self.classic(o)+[Found('renewal',i,self.sheets[o],s,n,p['on'],p['off'],p) for i,(p,(s,n)) in enumerate(zip(ps,self.lines['renewal']['p'])) if n.startswith(o)]
    def classic(self,o):
        """The same list as Composer.classic. The hair of these two is one style each, see inherited."""
        def part(slot,name,box,k,on=0,off=0,sheet=None,motion=FIXED,alpha=False,bone=None,change=None):
            v,f,tail=self.old[box][k];v=np.asarray(v,'f4').copy()
            if change:v=change(v)
            x=Found(box,k,self.sheets[sheet or ('violet' if box=='vespers' else 'crimson')],slot,name,on,off,v=v,f=f,motion=motion,alpha=alpha,bone=k if bone is None else bone,extra=np.frombuffer(tail,'>f4').reshape(-1,3).astype('<f4') if tail else None)
            x.derived=bool(change);return x
        def tucked(v):
            e=lambda a:(lambda c:c*c*(3-2*c))(np.clip(a,0,1));y,z=v[:,1].astype(float),v[:,2].astype(float);v[:,2]=np.where(z>0,z*(1-.415*e(z/.184)*e((y-.565)/.127)*e((1.115-y)/.158)),z);return v
        def fur(v):v[:,3:5]*=4;return v
        a,b,G,L='vespers','crimson',GRAND,GLOVES
        if o=='violet':return [part('face','face',a,0),part('bodice','bodice',a,2),part('sleeves','left',a,3),part('sleeves','right',a,4),part('skirt','skirt',a,5,0,G,motion=SILK),part('skirt','skirt_tucked',a,5,G,0,motion=SILK,change=tucked),
            part('overskirt','overskirt',a,8,0,G,motion=SILK),part('overskirt','grand_front',a,13,G,0,'grand',SILK,bone=8),part('overskirt','grand_back',a,14,G,0,'grand',SILK,bone=8),part('drapery','grand_drapery',a,15,G,0,'grand',SILK,bone=8),
            part('shoes','shoes',a,12),part('fan','fan',a,9,bone=16),part('fan','handle',a,10,bone=17),part('hair','head',a,1,0,HAIR),part('hair','fringe',a,6,0,HAIR,motion=LOOSE),part('hair','lengths',a,7,0,HAIR,motion=LOOSE),
            part('earrings','earrings',b,22,bone=1),part('stole','stole',a,11,OUTER,0,'aubergine',SILK,True,9)]
        return [part('bodice','bodice',b,2),part('sleeves','left_gloved',b,3,L),part('sleeves','right_gloved',b,4,L),part('sleeves','left',b,9,0,L,bone=3),part('sleeves','right',b,10,0,L,bone=4),part('skirt','skirt',b,5,0,G,motion=SILK),part('overskirt','overskirt',b,8,0,G,motion=SILK),
            part('skirt','skirt_grand',b,13,G,0,motion=SILK,bone=5),part('overskirt','overskirt_grand',b,14,G,0,motion=SILK,bone=8),part('shoes','shoes',b,12),part('fan','fan',b,16),part('fan','handle',b,17),part('earrings','earrings',b,15,bone=1),part('stole','stole',b,18,OUTER,0,motion=SILK,bone=9)]
    def pieces(self,o,slot):
        if slot=='stole' and o=='empress':
            v,f,tail=self.old['crimson'][18];v=np.asarray(v,'f4').copy();v[:,3:5]*=4
            x=Found('crimson',18,self.sheets['fur'],'stole','stole',OUTER,0,v=v,f=f,motion=SILK,bone=9,extra=np.frombuffer(tail,'>f4').reshape(-1,3).astype('<f4'));x.derived=True;return [x]
        return [p for p in self.found[o] if p.slot==slot]
    def forms(self,o,slot):
        """(form, [(panel, condition)], switch, source) of a place. A source is the outfit whose piece this really is."""
        if slot=='face':
            who='violet' if o in BARE else o;return [('',[(p,{}) for p in self.pieces(who,'face')],0,who)]
        if slot=='hair':
            out=[]
            for style in (1,0):
                who,s=inherited(o,style);bit=HAT if who in PAIRED else HAIR;st=(bit if s else 0)|(HAIR if who in PAIRED else 0);rest=255&~(bit|(HAIR if who in PAIRED else 0));ps=[]
                for p in self.pieces(who,'hair'):
                    if (p.on&~rest)&~st or p.off&~rest&st:continue
                    ps.append((p,self.when(p.on&rest,p.off&rest)))
                out.append((f'style{style}',ps,0,who))
            return out
        ps=self.pieces(o,slot)
        if not ps:return []
        def shown(st,bits):return [p for p in ps if not (p.on&bits)&~st and not p.off&bits&st]
        # Bare arms and shoulders are drawn by the figure now, so they do not make another form.
        cut=[p for p in ps if not p.bare];bits=GRAND if any((p.on|p.off)&GRAND for p in cut) else 0
        if slot=='sleeves' and any((p.on|p.off)&GLOVES for p in cut):bits|=GLOVES
        out=[]
        for st in sorted({s&bits for s in range(8)}):
            mine=shown(st,bits)
            if not [p for p in mine if not p.bare]:continue
            common=255&~bits
            for p in mine:common&=p.on
            form='_'.join(x for x in ('grand' if st&GRAND else 'day' if bits&GRAND else '','gloved' if st&GLOVES else 'bare' if bits&GLOVES else '') if x)
            out.append((form,[(p,self.when(p.on&~bits&~common,p.off&~bits)) for p in mine],common,o))
        return out
    @staticmethod
    def when(on,off):
        w={};name={OUTER:'stole',HAT:'headwear',VEIL:'jewelry',EXTRA:'extra',GLOVES:'gloves',HAIR:'first hairstyle',GRAND:'grand'}
        a=[n for b,n in name.items() if on&b];b=[n for b,n in name.items() if off&b]
        if a:w['with']=a
        if b:w['without']=b
        return w
def alike(a,b):
    """Whether two panels are the same work, wherever their cloths lie in an atlas."""
    if (a.bone,a.effect,a.alpha,len(a.local),len(a.f))!=(b.bone,b.effect,b.alpha,len(b.local),len(b.f)) or (a.f!=b.f).any() or not np.allclose(a.motion,b.motion,atol=1e-6):return False
    # Mesh files round every panel in its own range. Only that rounding is forgiven: 0.0005 pixels of the model, a hundredth of a pixel of the cloth, a thousandth of a normal.
    if np.abs(a.local[:,:3]-b.local[:,:3]).max()>5e-4 or np.abs(a.local[:,3:5]-b.local[:,3:5]).max()>6.4e-5 or np.abs(a.local[:,5:]-b.local[:,5:]).max()>1e-3:return False
    # The same cloth, vertex by vertex.
    pairs={(int(x),int(y)) for x,y in np.unique(np.stack((a.tiles,b.tiles),1),axis=0)}
    return all(np.array_equal(a.sheet.cloths[x].pixels,b.sheet.cloths[y].pixels) for x,y in pairs)
def collect(world):
    """Every distinct form, in the order of the wardrobe: (slot, form, panels, switch, source, the outfits that wear it)."""
    out=[];table={}
    for o in APPROVED+ASIDE:
        for kind,t in TYPES.items():
            slot=t['slot']
            if slot in('body','hosiery','nails','handbag'):continue
            for form,ps,switch,who in world.forms(o,slot):
                if not ps:continue
                same=next((e for e in out if e['slot']==slot and len(e['panels'])==len(ps) and all(c==d and (p is q or alike(p,q)) for (p,c),(q,d) in zip(e['panels'],ps))),None)
                if not same:same=dict(slot=slot,form=form,panels=ps,switch=switch,source=who,worn=[],seats=[]);out.append(same)
                same['worn'].append((o,form));same['seats'].append(ps);table[o,slot,form]=same
    return out,table
if __name__=='__main__':
    import collections
    w=World(ROOT/'latest-jar/Finest-Fashion.jar');got,table=collect(w);n=collections.Counter();m=collections.Counter()
    for e in got:(n if any(o in APPROVED for o,_ in e['worn']) else m)[e['slot']]+=1
    print('approved',sum(n.values()),dict(n));print('aside',sum(m.values()),dict(m))
    for e in got:
        who={o for o,_ in e['worn']}
        if len(who)>1:print(e['slot'],e['form'],e['worn'])
    for e in got:
        c=[(p.name,k) for p,k in e['panels'] if k]
        if c:print('  condition',e['slot'],e['form'],e['source'],c)

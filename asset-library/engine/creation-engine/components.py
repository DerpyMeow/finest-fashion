"""Which component of a look every recipe piece belongs to. The packager writes the result into the JAR as components.txt.

One line per outfit, then one per panel and one per cloth:
  outfit <id>
  p <panel> <slot> <piece>
  t <tile> <material> <fabric letter> <typical color> <light color>
The slots are those of Look.SLOTS. A piece without a rule stops the build, so a new outfit is always editable."""
import re
SLOTS=('face','hair','headwear','veil','earrings','necklace','bodice','collar','waist','ornament','sleeves','gloves','underskirt','skirt','overskirt','drapery','flourish','bow','stole','handpiece','ribbons','fan','shoes','jacket','handbag')
RULES=dict(
    face='face',
    hair='parting forelocks cape_waves indoor_waves fringe curl waves head bangs wave tucked twist chignon sweep temples pinned nape crown fringe_soft longwaves temple_waves facelocks facelocks_tucked updo tendrils sides fall knot curls wisps scalp coils side_curls back_curls hairline long_curls framing heart gathered tail lengths locks low_cap low_back low_lowroll low_pinktwist lowroll nape_curls temple_curls crown_blonde coil plait hat_waves',
    headwear='headband bonnet spray comb headpiece millinery hat clip_waves clip_updo bow_tail bow_loose pins_up pins_down comb_up comb_down flower bonnet_ties',
    veil='veil',earrings='earrings drops',necklace='pendant necklace choker',
    bodice='court bodice blouse corset skin shoulders back straps',collar='collar jabot',waist='sash waist belt belt_hips waistcoat lacing',
    ornament='ribbons pearls fire bow posy brooch',
    sleeves='sleeve_left sleeve_right bare_left bare_right left right left_gloved right_gloved arm_l arm_r satin_l satin_r left_skin right_skin left_sleeve right_sleeve left_shoulder right_shoulder left_bare right_bare left_arm right_arm',
    gloves='left_opera right_opera left_glove right_glove',
    underskirt='under base base_stars petticoat lining',skirt='bell train classic grand silk silk_train middle middle_stars skirt gown tiers front ruffles pleats frontpanel panel',
    overskirt='mantle mantle_stars peplum overskirt basque flounces',drapery='tails cascade long_cascade falls drapery bustle drapes swags swagged',
    flourish='flowers bows emblem garlands roses trimming ribbons',bow='rear_sash hipbow hipknot',stole='cape cloak cravat capelet stole',
    handpiece='left_wrap right_wrap rope muff bouquet',ribbons='streamers',fan='folding_fan fan_grip fan handle',shoes='boots slippers shoes',jacket='jacket left_jacket right_jacket',handbag='handbag')
TABLE={}
for slot,names in RULES.items():
    for n in names.split():TABLE.setdefault(n,slot)
# The same word means another layer in these recipes.
OWN={'winter':{'collar':'stole'},'emerald':{'ribbons':'ornament','front':'hair'},'reverie':{'tiers':'overskirt'},'rosarium':{'train':'overskirt'},'nocturne':{'train':'overskirt','bow@overskirt':'bow'},
     # The ivory front lies under an open gown, which is the skirt.
     'verdant':{'front':'underskirt'},'sapphire':{'front':'underskirt','overskirt':'skirt'},'rosempress':{'front':'underskirt','overskirt':'skirt'},
     'swan':{'train':'overskirt'},
     'mourning':{'sash@overskirt':'bow','ribbons@overskirt':'flourish'},'couturiere':{'sweep':'hair'}}
MODERN=('maison','olive','ermine','peony','camellia','glacier','gobelin','chapel','swan','organza')
COATS=('woodland','burgundy','sovereign','frost','blossom')
OUTFITS=('winter','rose','emerald','celestial','accused','empress','couturiere','sapphire','porcelain','rosempress','reverie','rosarium','nocturne','verdant','mourning',*COATS,*MODERN,'obsidian')
# Trial recipes may name their pieces freely.
BONES=dict(face='face',head='hair',fringe='hair',hair='hair',body='bodice',left='sleeves',right='sleeves',skirt='skirt',overskirt='overskirt',cape='stole',rope='handpiece',fan='fan',fan_handle='fan',boots='shoes')
# A name can fit two places. The bone shows whether the right one was found: hair never hangs from a skirt.
SEATS={'jacket':'body left right',**{k:'head hair fringe' for k in('hair','headwear')},'face':'face','bodice':'body','sleeves':'left right','gloves':'left right','shoes':'boots',**{k:'skirt overskirt' for k in('underskirt','skirt','overskirt','drapery')}}
def slot(outfit,piece,bone):
    found=find(outfit,piece,bone)
    if outfit in OUTFITS and found in SEATS and bone not in SEATS[found].split():raise ValueError(f'{outfit}/{piece}: a {found} on the {bone}. Correct engine/creation-engine/components.py')
    return found
def find(outfit,piece,bone):
    n=re.sub(r'_(day|grand|long|b|net)(?=$|_stars$)','',piece);own=OWN.get(outfit,{})
    if n+'@'+bone in own:return own[n+'@'+bone]
    if n in own:return own[n]
    if n=='front' and bone=='body':return 'bodice'
    if n=='fringe' and bone in('head','fringe'):return 'hair'
    if n not in TABLE and outfit not in OUTFITS:return BONES.get(bone,'ornament')
    if n not in TABLE:raise ValueError(f'{outfit}/{piece}: no component slot. Add a rule to engine/creation-engine/components.py')
    return TABLE[n]
def tiles(png,materials,cloth):
    """Typical and light color of every cloth, for swatches and for dyeing. materials: name -> recipe entry.
    A cloth is a whole atlas tile, or a quarter of one where a recipe sews four cloths into a sheet: then its number is 100+4*tile+quarter."""
    import numpy as np
    from generators import pack
    _,p=pack.pixels(png);side=4 if len(materials)>4 else 2 if len(materials)>1 else 1;s=p.shape[0]//side;out=[]
    if len(materials)>16:raise ValueError('Dyes need an atlas of up to 16 tiles')
    def add(i,name,x0,y0,size):
        t=p[y0+8:y0+size-8,x0+8:x0+size-8].reshape(-1,p.shape[2]).astype(float);rgb=t[:,:3];a=t[:,3] if p.shape[2]==4 else np.full(len(t),255.)
        rgb=rgb[a>127] if (a>127).any() else rgb
        y=rgb@[.299,.587,.114];lo,mid,hi=np.quantile(y,[.35,.65,.93]);m=rgb[(y>=lo)&(y<=mid)].mean(0);l=rgb[y>=hi].mean(0)
        cell=lambda v:min(7,(v*8)//p.shape[0]);letter=cloth[cell(y0+size//4)*8+cell(x0+size//4)] if len(cloth)==64 else '.'
        out.append((i,name,letter,'%02x%02x%02x'%tuple(int(v+.5) for v in m),'%02x%02x%02x'%tuple(int(v+.5) for v in l)))
    for i,(name,spec) in enumerate(materials.items()):
        x0,y0=i%side*s,i//side*s;cells=spec.get('cells')
        if cells:
            for q in range(4):add(100+4*i+q,re.sub(r'^.._|_vine$','',cells[min(q,len(cells)-1)]['kind']),x0+q%2*s//2,y0+q//2*s//2,s//2)
        else:add(i,name,x0,y0,s)
    return out
# The atlases of the two outfits that predate the recipes. Their panels are listed in Composer.classic.
CLASSIC=dict(violet=('vespers.png','fkhhttttmpgvvttf','face skin hair hair_light lining lining_light trim trim_light silver pearls gems velvet velvet_dark skirt skirt_light closed_eyes'),
    crimson=('crimson.png','ukssvvttmpgsssts','fur skin satin satin_light velvet velvet_dark trim trim_light gold pearls gems silk silk_dark brocade lining ribbon'),
    grand=('grand.png','s','satin'),aubergine=('aubergine.png','o','lace'),fur=('noir_fur.png','u','fur'))
def classic(folder):
    out=['']
    for name,(file,letters,names) in CLASSIC.items():
        names=names.split();whole=len(names)==1;out.append(('sheet ' if whole else 'outfit ')+name)
        for i,n,letter,*colors in tiles((folder/file).read_bytes(),{k:{} for k in names},letters if whole else ''.join(letters[y//2*4+x//2] for y in range(8) for x in range(8))):out.append('t %d %s %s %s %s'%(99 if whole else i,n,letters if whole else letter,*colors))
    return '\n'.join(out)[1:]+'\n'
def listing(content):
    """content: outfit id -> (panels, tiles) as returned by the bake."""
    lines=[]
    for name,(panels,cloths) in content.items():
        lines.append('outfit '+name)
        for i,(piece,bone) in enumerate(panels):lines.append(f'p {i} {slot(name,piece,bone)} {piece}')
        for t in cloths:lines.append('t %d %s %s %s %s'%t)
    return '\n'.join(lines)+'\n'

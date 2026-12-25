"""Writes the ten recipes in outfits/ad1 and their characters. Change a color or a piece here, then run: python collection.py"""
import json
from pathlib import Path
L=Path(__file__).resolve().parent
def dump(f,d):
    f.parent.mkdir(exist_ok=True);f.write_text(json.dumps(d,indent=1,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')
PRO={"loose":[.95,.155,.64,1.0,.7],"sidecurl":[.88,.214,.57,.66,.6],"guipure":[.85,.21,.6,.85,.55],"close":[1.55,.30,.64,.40,.12],"gala":[1.18,.205,.6,.86,.34],"ribbonfall":[1.1,.19,.62,.9,.4],"heavy":[1.62,.25,.66,.62,.16],"veil":[.55,.10,.66,1.2,.9]}
def hair(style,where):
    """Pieces of one hairstyle. where: require or exclude."""
    o=[]
    for i,(id,kind,part,bone,mo,*more) in enumerate(style):
        d=dict(id=id+('' if where=='require' else '_b'),kind=kind,part=part,bone=bone)
        if mo:d.update(motion=mo[0],span=mo[1])
        d.update({k:list(v) for m in more for k,v in m.items()});d[where]=d.get(where,[])+['hair'];o.append(d)
    return o
SS='salonstyles'
WAVES=[('crown',SS,'waves_top','head',None,dict(exclude=['hat'])),('low_cap',SS,'waves_flat','head',None,dict(require=['hat'])),('waves',SS,'waves_back','hair',('loose',[-2.6,9.5])),('facelocks',SS,'waves_front','fringe',('sidecurl',[-2.6,5.5]))]
BOB=[('updo',SS,'bob_top','head',None),('curls',SS,'bob_curls','hair',('sidecurl',[-3.2,3.0])),('sweep',SS,'bob_front','head',None)]
KNOT=[('scalp',SS,'smoothhead','head',None),('knot',SS,'lowbun','head',None),('tendrils',SS,'strands','fringe',('sidecurl',[-2.6,2.6]))]
PILE=[('updo',SS,'pile','head',None),('fringe',SS,'pilefringe','head',None),('tendrils',SS,'pilesides','fringe',('sidecurl',[-2.6,1.6]))]
FLIP=[('crown',SS,'flip_top','head',None),('curls',SS,'flip_ends','hair',('sidecurl',[-3.0,2.4])),('sweep',SS,'flip_front','head',None)]
SET=[('crown',SS,'set_top','head',None),('curls',SS,'set_curls','hair',('sidecurl',[-3.0,2.4])),('sweep',SS,'set_front','head',None)]
LONG=[('crown',SS,'straight_top','head',None),('lengths',SS,'straight_lengths','hair',('loose',[-2.6,9.8])),('facelocks',SS,'straight_front','fringe',('sidecurl',[-2.6,6.2]))]
ROLL=[('scalp',SS,'romantic','head',None),('tendrils',SS,'framed','fringe',('sidecurl',[-2.6,1.8]))]
def person(name,style,color,skin,wine,berry,on,off,face=('suits','face')):
    k='at_face';m={'portrait':dict(kind='at_face',color=color,style=style),'skin':dict(kind='skin',color=skin),'wine':dict(kind='at_hair',color=wine[0],deep=wine[1],lit=wine[2]),'berry':dict(kind='at_hair',color=berry[0],deep=berry[1],lit=berry[2]),'blink':dict(kind='at_blink',color=color,style=style)}
    dump(L/'characters'/(name+'.json'),dict(replace=['face','head','fringe','hair'],profiles={k:PRO[k] for k in('loose','sidecurl')},hair=['berry','wine'],materials=m,pieces=[dict(id='face',kind=face[0],part=face[1],bone='face')]+hair(on,'require')+hair(off,'exclude')))
BRUNETTE=(('#2f1d16','#150b08','#6b4636'),('#442b20','#21130d','#8f6450'));AUBURN=(('#4b2316','#220d08','#8a4a30'),('#663222','#33160d','#b06a48'));PLATINUM=(('#dcc9a4','#a68d66','#fff3d8'),('#efe0c0','#bda57e','#fffaea'))
def old(name):return [p for p in json.loads((L/'characters'/(name+'.json')).read_text(encoding='utf8'))['pieces']]
person('vivienne','vivienne','#fbe3d6','#fbe1d3',*BRUNETTE,WAVES,BOB);person('vivienne_bob','vivienne','#fbe3d6','#fbe1d3',*BRUNETTE,BOB,WAVES)
person('amara','amara','#d9a583','#d7a280',*AUBURN,FLIP,KNOT)
person('marcelle','marcelle','#ffe9df','#fee6da',*PLATINUM,SET,FLIP);person('marcelle_flip','marcelle','#ffe9df','#fee6da',*PLATINUM,FLIP,SET)
def other(name,base,on,drop=()):
    """An existing person in a new style. The long style stays."""
    d=json.loads((L/'characters'/(base+'.json')).read_text(encoding='utf8'));keep=[]
    for p in d['pieces']:
        if 'hair' in p.get('require',[]) or p['id'] in drop:continue
        if p['bone']!='face' and 'hair' not in p.get('exclude',[]):p['exclude']=p.get('exclude',[])+['hair']
        if p['id'] in {h[0] for h in on}:p['id']+='_b'
        keep.append(p)
    d['pieces']=keep+hair(on,'require');dump(L/'characters'/(name+'.json'),d)
other('isolde_knot','isolde',KNOT);other('seraphina_pile','seraphina_salon',PILE);other('rosalie_roll','rosalie_winter',ROLL,('low_back','low_pinktwist'))
def cl(c,d,l,s):return dict(kind='at_cloth',color=c,deep=d,lit=l,shadow=s)
def plate(c,d,l):return dict(kind='at_plate',color=c,deep=d,lit=l)
def gem(c,l='#ffffff'):return dict(kind='at_gem',color=c,lit=l)
def leather(c,l):return dict(kind='at_leather',color=c,lit=l)
def petal(c,d,l,a):return dict(kind='at_petal',color=c,deep=d,lit=l,accent=a)
def sheet(*c):return dict(kind='at_sheet_vine',cells=list(c))
def fan(c,d,l,a,p):return dict(kind='at_art_fan',color=c,deep=d,lit=l,accent=a,petal=p)
GOLD=plate('#cfa85a','#6d4d1e','#ffeebc');SILVER=plate('#c5c8d1','#767b8a','#ffffff');PEARL=gem('#f3ebe0')
def recipe(id,module,mats,pieces,character=None,defaults=(),replace=('body','left','right','skirt','overskirt','boots','fan','handle')):
    P=[]
    for q in pieces:
        if isinstance(q,dict):P.append(dict(q));continue
        id_,part,bone=q[:3];d=dict(id=id_,kind=module,part=part if '@' not in part else part.split('@')[1],bone=bone)
        if part.startswith('@'):pass
        for e in q[3:]:d.update(e)
        P.append(d)
    spec=dict(id=id)
    if character:spec['character']=character
    n=11 if character else 16
    i=0
    while len(mats)<n:mats['spare%d'%i]=cl('#808080','#404040','#c0c0c0','#303030');i+=1
    assert len(mats)==n,(id,len(mats))
    spec.update(tile=512,defaults=list(defaults),replace=list(replace),profiles=PRO,materials=mats,pieces=P,budget=80000,grid=True);dump(L/'outfits/ad1'/(id+'.json'),spec)
def req(*k):return dict(require=list(k))
def exc(*k):return dict(exclude=list(k))
def mo(m,a,b):return dict(motion=m,span=[a,b])
def arms(id,part,**k):return [('left_'+id,part,'left',dict(side=1),k),('right_'+id,part,'right',dict(side=-1),k)]
CLOSE=mo('close',10.0,20.0)

recipe('maison','suits',dict(tweed=dict(kind='md_tweed',color='#f2ebdc',deep='#a8987c',lit='#fff4cf',accent='#e2cfa2',petal='#fffdf7'),silk=cl('#f1eadc','#b8ab95','#fffdf6','#a0937e'),
    chain=dict(kind='md_chain',color='#d3ab5a',deep='#6b4a1b',lit='#fff0bf',accent='#f1e8d6'),fan=fan('#f3ecdd','#c8bb9f','#fffdf4','#cfa85a','#e6d3a6'),
    cloths=sheet(cl('#efe6d6','#b4a68f','#fffaf0','#9b8d77'),cl('#f4eee1','#c3b79f','#fffdf6','#ab9e86'),leather('#d8b878','#fff0c4'),leather('#8d6b4c','#c9a27c')),trims=sheet(GOLD,PEARL,gem('#e8b79c','#fff1e4'),gem('#8e2a34','#f2a9a4'))),
  [('bodice','maison_bustier','body'),('jacket','maison_jacket','body',req('outer')),*arms('jacket','maison_sleeve',require=['outer']),*arms('bare','arm'),('skirt','maison_skirt','skirt',CLOSE),('belt_hips','maison_belt','skirt',CLOSE),
   ('necklace','maison_necklace','body',req('veil')),('earrings','maison_earrings','head',req('veil')),('hat','maison_hat','head',req('hat')),('shoes','maison_shoes','boots'),('fan','maison_fan','fan'),('handle','maison_handle','handle')],
  'vivienne',('hair','outer','hat','veil'))

recipe('olive','suits',dict(twill=dict(kind='md_twill',color='#58542f',deep='#302e17',lit='#8b8558',shadow='#23210f'),eyelet=dict(kind='md_eyelet_vine',color='#ecdcbd',deep='#b0966c',lit='#fdf4df'),chiffon=cl('#efe2c9','#c4ad87','#fffaee','#ad9670'),
    fan=fan('#5d5933','#38361d','#908b5e','#cfa85a','#ecdcbd'),cloths=sheet(cl('#4d4a29','#2c2a15','#75714a','#201e0e'),cl('#e6d5b4','#b59c74','#fbf0d8','#a0875f'),cl('#3b391f','#1c1b0d','#77734a','#131208'),leather('#6b4a30','#a57c58')),
    trims=sheet(GOLD,PEARL,petal('#d9b978','#8d6a32','#fff0c4','#a8854a'),petal('#b08d4e','#6b4f22','#e6c98a','#8f6f38'))),
  [('blouse','olive_blouse','body'),('collar','olive_frills','body'),('posy','olive_bow','body'),('jacket','olive_jacket','body',req('outer')),*arms('jacket','olive_sleeve',require=['outer']),*arms('sleeve','olive_blousesleeve'),*arms('bare','arm'),
   ('skirt','olive_skirt','skirt',CLOSE),('peplum','olive_peplum','overskirt',CLOSE),('necklace','olive_necklace','body',req('veil')),('earrings','olive_earrings','head',req('veil')),('shoes','olive_shoes','boots'),('fan','olive_fan','fan'),('handle','olive_handle','handle')],
  'isolde_knot',('hair','outer','veil'))
recipe('camellia','suits',dict(check=dict(kind='md_tweed',style='check',color='#fbfaf5',deep='#93a7c6',lit='#ffffff',accent='#6fa6e0',petal='#eec3d0',count=24),knit=dict(kind='md_knit',color='#fbf8f1',deep='#cbc4b8'),
    fan=fan('#f7f5ee','#cfd3dc','#ffffff','#16141a','#8db9ea'),cloths=sheet(cl('#e9e8e6','#b0b2ba','#fdfdfb','#9a9ca6'),cl('#f8f5ee','#c9c5bb','#ffffff','#b5b0a5'),cl('#a9c4e6','#7d9cc6','#e2eefb','#6d8bb4'),cl('#1b181d','#060507','#57525c','#020202')),
    trims=sheet(GOLD,PEARL,leather('#8d6b4c','#c9a27c'),leather('#17141a','#625d6b')),leathers=sheet(leather('#f6f2ea','#ffffff'),leather('#f1ebdf','#ffffff'),petal('#fbf7ee','#cfc6b8','#ffffff','#e8e0d0'))),
  [('bodice','camellia_top','body'),('ribbons','camellia_bow','body'),('jacket','camellia_jacket','body',req('outer')),*arms('jacket','camellia_sleeve',require=['outer']),*arms('bare','arm'),*arms('glove','camellia_glove',require=['gloves']),
   ('skirt','camellia_skirt','skirt',CLOSE),('belt_hips','camellia_belt','skirt',CLOSE),('earrings','camellia_earrings','head',req('veil')),('shoes','camellia_shoes','boots'),('fan','camellia_fan','fan'),('handle','camellia_handle','handle')],
  'amara',('hair','gloves','outer','veil'))

def longs(id,part,bone,m,a=9.8,b=24.9):
    """A length with a short and a long train."""
    return [(id+'_day',part,bone,dict(grand=0),exc('grand'),mo(m,a,b)),(id+'_grand',part,bone,dict(grand=1),req('grand'),mo(m,a,b))]
def golden(on,off):return [dict(p,gold=1) for p in hair(on,'require')+hair(off,'exclude')]
BLONDE=dict(skin=dict(kind='skin',color='#ffe8de'),flax=dict(kind='rc_hair',color='#f3dcae'),honey=dict(kind='rc_hair',color='#e2c08c'))
def furs(c,d,l):return dict(fur=dict(kind='nd_fur',color=c,deep=d,lit=l),tuft=dict(kind='nd_tuft_vine',color=c,deep=d,lit=l))
CRYSTAL=gem('#dfe8f4')
recipe('ermine','soiree',dict(**furs('#f4eee4','#d3c8b8','#ffffff'),net=dict(kind='md_net_vine',color='#f3ede2',deep='#c9bda9',lit='#ffffff'),fan=fan('#f7f1e6','#cdbfa9','#ffffff','#c5c8d1','#efe3d0'),
    cloths=sheet(cl('#f3ebdd','#bdae97','#fffdf7','#a89a84'),cl('#ecd3c0','#c49f8a','#fbeade','#b08b77'),cl('#f1eadd','#c2b6a2','#ffffff','#aea28f'),cl('#f5eee1','#bcae98','#ffffff','#a69883')),trims=sheet(PEARL,SILVER,CRYSTAL,leather('#8d6b4c','#c9a27c')),leathers=sheet(leather('#f8f3ea','#ffffff'))),
  [('bodice','ermine_corset','body'),('collar','ermine_band','body'),*arms('sleeve','ermine_sleeve'),*arms('bare','arm'),*arms('glove','ermine_glove',require=['gloves']),('skin','skin','body'),*longs('skirt','ermine_skirt','skirt','close'),
   ('necklace','ermine_necklace','body',req('veil')),('earrings','ermine_earrings','head',req('veil')),('shoes','ermine_shoes','boots'),('fan','ermine_fan','fan'),('handle','ermine_handle','handle')],'vivienne_bob',('grand','hair','gloves','veil'))
recipe('peony','soiree',dict(satin=dict(kind='md_satin',color='#eeb4bc',deep='#c07c8b',lit='#ffeef0',shadow='#a5616f'),**furs('#f3c3cc','#d795a6','#ffeaf0'),net=dict(kind='md_net_vine',color='#f3e6e8',deep='#d3b4bb',lit='#ffffff'),fan=fan('#f2bcc4','#c58290','#fff0f2','#c5c8d1','#fbe1e4'),
    cloths=sheet(cl('#e3a5ae','#b17280','#f8d6da','#985b69'),cl('#efb6be','#c27e8d','#ffeef0','#a76675'),cl('#eeb4bc','#c07c8b','#ffeaed','#a5616f'),leather('#8a5c52','#c99c8f')),trims=sheet(PEARL,SILVER,gem('#f1e3ea'))),
  [('bodice','peony_bodice','body'),('skin','skin','body'),('collar_net','peony_yoke','body',req('veil')),*arms('bare','arm'),*arms('glove','peony_glove',require=['gloves']),*longs('skirt','peony_skirt','skirt','close'),('stole','peony_stole','capelet',req('outer'),mo('guipure',.5,5.5)),
   ('earrings','peony_earrings','head',req('veil')),('shoes','peony_shoes','boots'),('fan','peony_fan','fan'),('handle','peony_handle','handle')],'seraphina_pile',('grand','hair','gloves','outer','veil'))
recipe('glacier','soiree',dict(**BLONDE,chiffon=cl('#7fb0cc','#2f6288','#d8eef6','#1f4a70'),silverlace=dict(kind='md_lace_vine',style='beaded',color='#dfe3ea',deep='#8d94a5',lit='#ffffff',accent='#ffffff'),bluelace=dict(kind='md_lace_vine',color='#c9dfea',deep='#7fa5bf',lit='#ffffff',seed=4),
    **furs('#f5e3e4','#dcbcc1','#ffffff'),fan=fan('#a9cbdc','#4f7f9f','#eefaff','#c5c8d1','#eef4f8'),cloths=sheet(cl('#9cc0d2','#5b87a3','#d5ebf3','#456f8c'),cl('#cfe3e4','#93b4be','#f8fffd','#7a9fac'),cl('#e6e6e8','#aab0bd','#ffffff','#979eae'),cl('#a9cbdc','#6793ae','#eaf7fc','#527e9a')),
    trims=sheet(gem('#eef1f6'),SILVER,CRYSTAL,gem('#1f3f86','#8fb6ff')),leathers=sheet(leather('#6f7f8c','#b9c8d4'))),
  [*golden(KNOT,WAVES),('bodice','glacier_bodice','body'),('skin','skin','body'),('necklace','glacier_chains','body',req('veil')),*arms('bare','arm'),*arms('glove','glacier_sleeve',require=['gloves']),*longs('skirt','glacier_skirt','skirt','close'),*longs('overskirt','glacier_over','overskirt','gala'),*longs('trimming','glacier_pearls','overskirt','gala'),
   ('stole','glacier_stole','capelet',req('outer'),mo('guipure',.5,5.5)),('earrings','glacier_earrings','head',req('veil')),('shoes','glacier_shoes','boots'),('fan','glacier_fan','fan'),('handle','glacier_handle','handle')],None,('grand','hair','gloves','outer','veil'))
recipe('gobelin','soiree',dict(flora=dict(kind='md_flora',color='#b58f9f',deep='#6d2039',accent='#4f2c55',petal='#a34a62',lit='#d9a48f'),taffeta=dict(kind='md_satin',color='#a2607a',deep='#5f2c44',lit='#dba6b8',shadow='#431c30'),fan=fan('#a2607a','#5f2c44','#dba6b8','#cfa85a','#6d2039'),
    cloths=sheet(cl('#8a4f66','#532a3d','#bd8397','#3f1e2d'),cl('#ae7d90','#74485b','#dcb4c3','#5c3647'),cl('#a2607a','#5f2c44','#dba6b8','#4a2134'),leather('#5a3a3f','#94686e')),trims=sheet(GOLD,gem('#dfeef0'),gem('#8a1f45','#f0a2be')),
    petals=sheet(petal('#4a2350','#1f0a26','#8a5a94','#6b3a74'),petal('#7c1f3a','#3c0a1a','#b9546f','#93314d'),petal('#27525c','#0f262c','#5f929c','#3a6b76'),petal('#d9a3a0','#9a6064','#f8dcd4','#c98a88')),leaves=sheet(petal('#b9965a','#6a4d26','#ecd6a0','#8f7440'))),
  [('bodice','gobelin_bodice','body'),('skin','skin','body'),('posy','gobelin_blooms','body'),('straps','gobelin_straps','body'),*arms('bare','arm'),*longs('skirt','gobelin_skirt','skirt','close'),*longs('drapery','gobelin_wings','overskirt','heavy'),*longs('flowers','gobelin_hem','overskirt','heavy'),
   ('earrings','gobelin_earrings','head',req('veil')),('shoes','gobelin_shoes','boots'),('fan','gobelin_fan','fan'),('handle','gobelin_handle','handle')],'marcelle',('grand','hair','veil'))

LACE=dict(kind='md_lace_vine',style='beaded',color='#f6f0e6',deep='#c4b8a6',lit='#ffffff',accent='#ffffff')
def tulle(c='#fffaf2'):return dict(kind='rose_veil',color=c)
IVORY=[cl('#efe8dc','#b9ad9c','#fffdf8','#a69a8a'),cl('#f6f0e5','#c5baa9','#ffffff','#b1a695')]
BLOOMS=[petal('#fdf9f1','#e2d7c8','#ffffff','#efe6d8'),petal('#f3e3da','#c9a99d','#fff8f3','#dcc3b7'),petal('#6f8560','#35472f','#a9bd92','#53684a'),petal('#7d935f','#45572f','#b4c795','#647a4c')]
def bride(id,flora_,extra=()):
    return [('earrings',id+'_earrings','head',req('veil')),('bouquet',id+'_bouquet','rope',req('outer')),('shoes',id+'_shoes','boots'),('fan',id+'_fan','fan'),('handle',id+'_handle','handle'),*extra]
recipe('chapel','bridal',dict(**BLONDE,satin=dict(kind='md_satin',color='#ece5d9',deep='#a89c8b',lit='#ffffff',shadow='#8e8272'),lace=LACE,tulle=tulle(),fan=fan('#f3ede2','#c8bca9','#ffffff','#c5c8d1','#e9dfd0'),
    cloths=sheet(*IVORY,cl('#f1eadf','#b9ad9c','#ffffff','#a69a8a'),cl('#f6efe4','#c0b39f','#ffffff','#aca08f')),trims=sheet(PEARL,SILVER,CRYSTAL,leather('#8d6b4c','#c9a27c')),petals=sheet(*BLOOMS)),
  [*golden(LONG,WAVES),('bodice','chapel_bodice','body'),('skin','skin','body'),*arms('bare','arm'),*arms('glove','chapel_sleeve',require=['gloves']),*longs('skirt','chapel_skirt','skirt','close'),('basque','chapel_basque','overskirt',CLOSE),*longs('overskirt','chapel_over','overskirt','heavy'),*longs('hipbow','chapel_bow','overskirt','heavy'),
   ('veil','chapel_veil','hair',req('hat'),mo('veil',-7.5,10.5)),*bride('chapel','')],None,('grand','hair','gloves','hat','veil'))
recipe('swan','bridal',dict(baroque=dict(kind='md_bead',style='allover',color='#efe8db',accent='#fbf7ef',lit='#ffffff'),tulle=tulle(),fan=fan('#f3ede2','#c8bca9','#ffffff','#c5c8d1','#e9dfd0'),
    cloths=sheet(*IVORY,cl('#f1eadf','#b9ad9c','#ffffff','#a69a8a'),cl('#f6efe4','#c0b39f','#ffffff','#aca08f')),trims=sheet(PEARL,SILVER,CRYSTAL,leather('#8d6b4c','#c9a27c')),petals=sheet(BLOOMS[0],petal('#faf4ea','#dfd2c0','#fffdf9','#ece1d0'),*BLOOMS[2:])),
  [('bodice','swan_bodice','body'),('skin','skin','body'),*arms('sleeve','swan_sleeve'),*arms('bare','arm'),*longs('skirt','swan_skirt','skirt','close'),*longs('train','swan_train','overskirt','heavy'),('cape','swan_cape','capelet',req('extra'),mo('guipure',.5,6.5)),
   ('veil','swan_veil','hair',req('hat'),mo('veil',-7.5,12)),*bride('swan','')],'rosalie_roll',('grand','hair','outer','veil','extra'))
recipe('organza','bridal',dict(lace=LACE,organza=cl('#f4eee4','#c3b8a8','#ffffff','#aea393'),net=dict(kind='md_net_vine',color='#f3e6de',deep='#d3bfb3',lit='#ffffff'),tulle=tulle(),fan=fan('#f3ede2','#c8bca9','#ffffff','#c5c8d1','#ecd2cc'),
    cloths=sheet(IVORY[0],cl('#ecccc4','#c09489','#fbe8e2','#ab7f75'),cl('#ece5da','#b8ac9b','#fffefb','#a39786'),cl('#f6efe4','#c0b39f','#ffffff','#aca08f')),trims=sheet(PEARL,SILVER,CRYSTAL,leather('#8d6b4c','#c9a27c')),petals=sheet(*BLOOMS)),
  [('bodice','organza_bodice','body'),('skin','skin','body'),('collar_net','organza_yoke','body'),*arms('sleeve','organza_sleeve')[:1],*arms('bare','arm'),*longs('skirt','organza_skirt','skirt','close'),*longs('overskirt','organza_over','overskirt','gala'),*longs('trimming','organza_pearls','overskirt','gala'),
   ('headband','organza_band','head',req('hat')),('veil','organza_veil','hair',req('extra'),mo('veil',-7.5,13)),*bride('organza','')],'marcelle_flip',('grand','hair','hat','veil'))

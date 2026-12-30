"""Writes vesper.json, the recipe of the vampire queen: materials and pieces of every asset. python recipe.py"""
import json
from pathlib import Path
C=lambda k,**a:dict(kind=k,**a)
G=dict(color='#bd944a',deep='#5e4219',lit='#ead08c')
mats=dict(
 velvet=C('nd_velvet',color='#a3122c',deep='#430716',lit='#c82a42',shadow='#22030b'),
 cloths=C('at_sheet_vine',cells=[C('at_cloth',color='#b8142f',deep='#560817',lit='#e4505f',shadow='#2a030b'),C('at_cloth',color='#1c1016',deep='#0c0509',lit='#483039',shadow='#060204'),C('at_cloth',color='#5d0f22',deep='#2a0610',lit='#8a2440',shadow='#170309'),C('at_cloth',color='#b98f45',deep='#694b1c',lit='#e4c67f',shadow='#45300f')]),
 trims=C('at_sheet_vine',cells=[C('at_plate',color='#bd944a',deep='#63461b',lit='#f3dc9e'),C('at_gem',color='#8f1024',lit='#f7a0ab'),C('at_gem',color='#efe6da',lit='#ffffff'),C('at_plate',color='#9a7436',deep='#4a3411',lit='#e2c37c')]),
 silks=C('at_sheet_vine',cells=[C('at_cloth',color='#efe4d3',deep='#b7a4a8',lit='#fffaf0',shadow='#87748a'),C('at_cloth',color='#d9cbbf',deep='#94818c',lit='#fbf3e8',shadow='#6d5b6d'),C('at_cloth',color='#a5182f',deep='#54091b',lit='#d23c50',shadow='#30050f'),C('at_cloth',color='#6d1025',deep='#30060f',lit='#9c2a42',shadow='#1a0308')]),
 threads=C('at_sheet_vine',cells=[C('vq_thorn_vine',**G),C('vq_wing_vine',**G),C('vq_band',accent='#160a10',**G),C('vq_lattice_vine',color='#8a0c22',petal='#8a0c22',lit='#c93a50')]),
 soft=C('at_sheet_vine',cells=[C('vq_wing_vine',color='#c9ad84',deep='#8a7058',lit='#efdcb8'),C('vq_lattice_vine',color='#b48c46',petal='#b48c46',lit='#e4c884')]),
 device=C('vq_device_vine'),
 hair=C('tr_hair',color='#8a0f1f',deep='#2e040b',lit='#e25a58'),
 # The game puts its own skin in the place of whatever is called skin, except on the ears, which belong to the hair.
 skin=C('skin',color='#f8edeb'),ear=C('at_cloth',color='#f8edeb',deep='#dcc4cb',lit='#fffaf8',shadow='#c3a5b1'),
 portrait=C('at_face',color='#fcf1ed',style='vesper'),blink=C('at_blink',color='#fcf1ed',style='vesper'))
def P(i,part,bone,**k):return dict(id=i,kind='vesper',part=part,bone=bone,**k)
arms=lambda i,p,**k:[P('left_'+i,p,'left',side=1,**k),P('right_'+i,p,'right',side=-1,**k)]
A={
 '1-1':dict(figure='figure.json'),
 '1-2':dict(pieces=[dict(id='face',kind='penelope',part='face',bone='face')],materials=['portrait','blink']),
 '1-3':dict(pieces=[P('crown','crown','head'),P('coil','coil','head'),P('ears','ears','head'),P('falls','falls','fringe',motion='falls',span=[-2.,8.6])],materials=['hair','ear','trims']),
 '2-1':dict(pieces=[P('headdress','headdress','head')],materials=['trims']),
 '2-3':dict(pieces=[P('earrings','earrings','head')],materials=['trims']),
 '3-1':dict(pieces=[P('shoulders','skin','body'),P('bodice','bodice','body'),P('insert','insert','body'),P('closing','closing','body'),P('waist','waist','body')],materials=['skin','cloths','silks','trims']),
 '3-2':dict(pieces=[P('collar','collar','body')],materials=['velvet','silks','trims']),
 '3-3':dict(pieces=[P('necklace','necklace','body')],materials=['trims']),
 '5-1':dict(pieces=[P('under','under','skirt',motion='gala',span=[9.8,23.7])],materials=['cloths']),
 '5-2':dict(pieces=[P('skirt','skirt','skirt',motion='gala',span=[9.8,23.7])],materials=['cloths','trims']),
 '5-3':dict(pieces=[P('overskirt','overskirt','overskirt',motion='gala',span=[9.8,23.7]),P('train','train','overskirt',motion='gala',span=[9.8,23.7])],materials=['cloths','silks','trims']),
 '5-4':dict(pieces=[P(k,k,'overskirt',motion='gala',span=[9.8,23.7]) for k in('hips','girdle','bustle')],materials=['cloths','trims']),
 '4-1':dict(pieces=arms('shoulder','shoulder')+arms('petals','petals')+arms('sleeve','sleeve')+[P('left_hanging','hanging','capelet',side=1),P('right_hanging','hanging','capelet',side=-1)],materials=['velvet','cloths','trims']),
}
json.dump(dict(id='vesper',materials=mats,profiles=dict(falls=[.95,.17,.62,.9,.5],gala=[1.18,.205,.6,.86,.34]),assets=A),open(Path(__file__).with_name('vesper.json'),'w'),indent=1)

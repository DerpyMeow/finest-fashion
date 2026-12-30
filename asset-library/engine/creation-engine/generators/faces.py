"""Painted portraits for new characters. The brushwork is that of the Crimson Empress. Every feature that makes a person is a parameter."""
import numpy as np
from numpy import sin,cos,exp,pi
from .core import path
from .materials import rgb
from .empress import bell,ease
# a is the distance from the middle of the face in model pixels, Y runs down. Lists follow a feature from the nose outwards.
ISOLDE=dict(upper=[(.92,5.09),(1.22,4.83),(1.64,4.60),(2.14,4.475),(2.62,4.49),(2.96,4.60),(3.16,4.70)],
    lower=[(.92,5.09),(1.26,5.19),(1.72,5.245),(2.22,5.205),(2.66,5.06),(2.97,4.87),(3.16,4.70)],shut=[(.94,5.05),(1.28,5.13),(1.72,5.165),(2.22,5.12),(2.66,4.99),(2.97,4.83),(3.16,4.72)],
    crease=[(1.22,4.60),(1.66,4.385),(2.16,4.265),(2.66,4.285),(3.08,4.42)],wing=(3.47,4.47),brow=[(.80,3.98),(1.32,3.74),(1.98,3.53),(2.60,3.48),(3.08,3.61),(3.44,3.86)],browsize=.92,
    brown=('#4d4a55','#23222b'),iris=('#1d2d42','#50708f','#9dbdd2','#d4e6ee','#0c121d'),eye=(1.96,4.86,.50),lash='#17161e',warm='#6f5560',cheek=.17,lid='#7b7f98',lashes=.92,
    mouth=('#c4757d','#a4505f','#bf6872','#5f2438'),smile=.004,half=.52)
ROSALIE=dict(upper=[(.88,5.13),(1.14,4.78),(1.56,4.47),(2.06,4.33),(2.56,4.36),(2.92,4.54),(3.12,4.73)],
    lower=[(.88,5.13),(1.22,5.27),(1.70,5.345),(2.20,5.30),(2.64,5.12),(2.94,4.92),(3.12,4.73)],shut=[(.90,5.10),(1.24,5.20),(1.70,5.25),(2.20,5.20),(2.64,5.05),(2.94,4.88),(3.12,4.76)],
    crease=[(1.16,4.52),(1.58,4.25),(2.08,4.115),(2.58,4.145),(3.00,4.31)],wing=(3.46,4.42),brow=[(.86,3.86),(1.34,3.68),(1.96,3.52),(2.56,3.50),(3.02,3.62),(3.34,3.83)],browsize=.80,
    brown=('#b98290','#8d5a69'),iris=('#4c2a56','#9a68a4','#dba6cc','#f6dbe8','#241026'),eye=(1.95,4.87,.555),lash='#3a2130',warm='#a35d6c',cheek=.33,lid='#c98a9c',lashes=1.12,
    mouth=('#e08c92','#c25f70','#dd7f88','#8a3a4e'),smile=.034,half=.50)
VIVIENNE=dict(upper=[(.90,5.10),(1.18,4.83),(1.60,4.57),(2.10,4.44),(2.60,4.47),(2.95,4.61),(3.15,4.76)],
    lower=[(.90,5.10),(1.24,5.21),(1.71,5.27),(2.21,5.225),(2.65,5.075),(2.96,4.90),(3.15,4.76)],shut=[(.92,5.06),(1.26,5.15),(1.71,5.19),(2.21,5.14),(2.65,5.00),(2.96,4.86),(3.15,4.78)],
    crease=[(1.20,4.60),(1.62,4.36),(2.12,4.24),(2.62,4.27),(3.06,4.43)],wing=(3.42,4.55),brow=[(.78,3.86),(1.30,3.70),(1.96,3.58),(2.58,3.56),(3.06,3.67),(3.42,3.90)],browsize=1.06,
    brown=('#5c4033','#35231c'),iris=('#33231a','#7b5a3a','#b58f5c','#e6cf9d','#170e0a'),eye=(1.95,4.87,.525),lash='#1f1512',warm='#86594e',cheek=.20,lid='#b08878',lashes=.96,
    mouth=('#d58079','#b5534f','#cf726c','#74302f'),smile=.006,half=.54)
AMARA=dict(tone=1,upper=[(.90,5.09),(1.18,4.80),(1.60,4.53),(2.10,4.40),(2.62,4.42),(2.98,4.55),(3.19,4.68)],
    lower=[(.90,5.09),(1.24,5.21),(1.71,5.275),(2.22,5.22),(2.68,5.05),(3.00,4.85),(3.19,4.68)],shut=[(.92,5.05),(1.26,5.14),(1.71,5.19),(2.22,5.13),(2.68,4.98),(3.00,4.81),(3.19,4.70)],
    crease=[(1.20,4.56),(1.62,4.31),(2.12,4.19),(2.66,4.21),(3.12,4.36)],wing=(3.52,4.38),brow=[(.82,3.92),(1.32,3.66),(1.98,3.44),(2.60,3.38),(3.10,3.52),(3.46,3.80)],browsize=1.02,
    brown=('#4a2c20','#26150f'),iris=('#24120b','#5d3520','#9a6238','#dcab6c','#0f0705'),eye=(1.96,4.86,.53),lash='#160c0a',warm='#70392a',cheek=.30,lid='#8f5846',lashes=1.06,
    mouth=('#b85a4e','#8c3a35','#b0564c','#4c1a1a'),smile=.016,half=.57)
MARCELLE=dict(upper=[(.92,5.08),(1.20,4.80),(1.62,4.55),(2.12,4.43),(2.62,4.44),(2.98,4.55),(3.20,4.67)],
    lower=[(.92,5.08),(1.26,5.19),(1.72,5.25),(2.22,5.205),(2.68,5.05),(2.99,4.85),(3.20,4.67)],shut=[(.94,5.04),(1.28,5.13),(1.72,5.17),(2.22,5.12),(2.68,4.97),(2.99,4.81),(3.20,4.69)],
    crease=[(1.20,4.53),(1.64,4.29),(2.14,4.16),(2.66,4.18),(3.12,4.34)],wing=(3.66,4.32),brow=[(.86,3.78),(1.34,3.50),(1.98,3.28),(2.58,3.27),(3.08,3.47),(3.44,3.79)],browsize=.74,
    brown=('#a98d72','#7a5f48'),iris=('#2c3f3c','#5d857c','#a5c7b6','#dcefdd','#101a19'),eye=(1.97,4.86,.515),lash='#17131a',warm='#7d5a5a',cheek=.24,lid='#a78f97',lashes=1.16,
    mouth=('#cf3f45','#a61f2c','#c8323b','#5c0f1a'),smile=.010,half=.50)
STYLES=dict(isolde=ISOLDE,rosalie=ROSALIE,vivienne=VIVIENNE,amara=AMARA,marcelle=MARCELLE)

# ------------------------------------------------------------------ twenty more
def eyes(xi=.92,yi=5.09,xo=3.16,yo=4.70,top=4.47,peak=.55,low=5.24,sink=.36,fold=.21,open_=.75):
    """The lines of an eye from its corners. top and low: highest and lowest point, peak and sink: where they lie between the corners, fold: height of the crease over the lid."""
    X=lambda t:xi+t*(xo-xi);line=lambda t:yi+(yo-yi)*t;hump=lambda t,p:sin(pi/2*min(t/p,(1-t)/(1-p)))**open_ if 0<t<1 else 0.
    up=lambda t:line(t)+(top-line(peak))*hump(t,peak);dn=lambda t,k=1.:line(t)+(low-line(sink))*k*hump(t,sink);P=lambda f,T,*a:[(round(X(t),3),round(float(f(t,*a)),3)) for t in T]
    return dict(upper=P(up,(0,.13,.32,.545,.76,.91,1)),lower=P(dn,(0,.15,.36,.58,.78,.92,1)),shut=P(dn,(.01,.16,.36,.58,.78,.92,1),.73),crease=[(round(X(t),3),round(float(up(t)-fold*k),3)) for t,k in((.13,.95),(.33,1.),(.555,1.02),(.78,1.06),(.965,1.35))])
def brow(y=3.92,arch=.42,peak=.66,tail=.30,x0=.80,x1=3.44):
    """Six points: y at the nose, arch: how far it rises to its peak, tail: how far it falls behind it."""
    return [(round(x0+t*(x1-x0),3),round(float(y-arch*sin(pi/2*min(1,t/peak))**.85+tail*max(0,(t-peak)/(1-peak))**1.5),3)) for t in(0,.20,.45,.68,.86,1)]
def one(name,skin,e,b,wing,**k):
    d=dict(brows=b,wing=wing);return dict(name=name,skin=skin,**{**eyes(**e),'brow':brow(**b)},wing=wing,**k)
BROWN=('#24150d','#5a3a22','#946239','#d5a66a','#0f0805');DARK=('#190e0a','#3d2518','#6f4629','#b98450','#0a0504');HAZEL=('#3a2c1a','#7a6338','#a99a58','#e3d79c','#191109');GREEN=('#24382c','#53795a','#9dbb86','#dfeabf','#101a13');GREY=('#2d333d','#66717f','#a7b2bd','#e0e6ea','#12151b');BLUE=('#1b3454','#4a7aa8','#94c0dd','#d6ecf5','#0b1420');AMBER=('#46260d','#94591e','#cf9440','#f5d791','#1c0e05');VIOLET=('#302a4c','#6a62a0','#a9a0d2','#e2ddf4','#131022');TEAL=('#17383b','#3d7a7c','#86bdb5','#d3efe5','#0a1819')
PIECES=[dict(id='face',kind='sapphire',part='face',bone='face')]
NEW=dict(
 # Light complexions.
 odette=one("Odette's Face",'#fff0e9',dict(top=4.40,peak=.50,low=5.31,yo=4.80,fold=.24),dict(y=3.76,arch=.22,peak=.55,tail=.24,x0=.90,x1=3.28),(3.36,4.66),browsize=.72,brown=('#c9a27a','#9c7650'),iris=BLUE,eye=(1.96,4.87,.55),lash='#3b2a24',warm='#a0705f',cheek=.30,lid='#d7a59a',lashes=.94,mouth=('#e59a94','#cb6f70','#e48a86','#93454a'),smile=.022,half=.46,lips=(.95,1.),nose=.88),
 maeve=one("Maeve's Face",'#ffe9dd',dict(top=4.46,peak=.60,low=5.22,yo=4.62,fold=.20),dict(y=3.96,arch=.46,peak=.70,tail=.22),(3.50,4.42),browsize=.98,brown=('#b56b42','#8a4826'),iris=GREEN,eye=(1.97,4.86,.52),lash='#2c1913',warm='#94563f',cheek=.24,lid='#c58a70',lashes=.98,mouth=('#d97f6c','#b8574a','#d2735f','#7a332a'),smile=.030,half=.55,lips=(.85,.92),nose=.95,freckles=.62),
 katya=one("Katya's Face",'#fdeae3',dict(top=4.53,peak=.62,low=5.17,yi=5.10,yo=4.58,fold=.17),dict(y=3.90,arch=.50,peak=.72,tail=.26,x0=.84,x1=3.52),(3.62,4.26),browsize=.86,brown=('#6d625c','#3f3835'),iris=GREY,eye=(1.98,4.84,.49),lash='#15131a',warm='#6f5059',cheek=.12,lid='#8d7f8c',lashes=1.14,mouth=('#b8606a','#8e3548','#ad4c5b','#4d1726'),smile=-.012,half=.50,lips=(1.12,1.05),nose=.90,bone=.40),
 beatrice=one("Beatrice's Face",'#f8e2d5',dict(top=4.50,peak=.48,low=5.25,yi=5.04,yo=4.84,fold=.27),dict(y=3.66,arch=.14,peak=.50,tail=.36,x0=.82,x1=3.40),(3.36,4.74),browsize=1.12,brown=('#6a5040','#42302a'),iris=HAZEL,eye=(1.95,4.87,.50),lash='#291a15',warm='#86604f',cheek=.18,lid='#b99584',lashes=.82,mouth=('#cd8a7e','#a9635a','#c37c70','#703a35'),smile=.002,half=.58,lips=(.80,.95),nose=1.06,mole=(-.95,6.32)),
 freya=one("Freya's Face",'#ffe6d6',dict(top=4.36,peak=.56,low=5.27,yo=4.72,fold=.16),dict(y=3.84,arch=.32,peak=.60,tail=.30),(3.44,4.54),browsize=.66,brown=('#dcbb8e','#b28d5c'),iris=TEAL,eye=(1.96,4.85,.555),lash='#4a3426',warm='#ab7156',cheek=.36,lid='#e0a88c',lashes=1.0,mouth=('#ef9a84','#d56f5e','#ec8870','#9a4438'),smile=.038,half=.52,lips=(.92,1.08),nose=.92,freckles=.28),
 # Light to medium.
 hana=one("Hana's Face",'#f6d8c2',dict(top=4.42,peak=.52,low=5.27,yi=5.08,yo=4.80,fold=.15,open_=.72),dict(y=3.78,arch=.16,peak=.60,tail=.20,x0=.86,x1=3.36),(3.42,4.64),browsize=.94,brown=('#4a3a34','#2a201d'),iris=BROWN,eye=(1.96,4.88,.52),lash='#18100e',warm='#8c5a4a',cheek=.28,lid='#c78f7c',lashes=.90,crease_=.45,mouth=('#dd8078','#c0565a','#d96f6c','#7e2f36'),smile=.018,half=.47,lips=(1.02,1.05),nose=.92,tone=1),
 lucia=one("Lucia's Face",'#efcdb2',dict(top=4.41,peak=.54,low=5.26,yo=4.70,fold=.22),dict(y=3.94,arch=.44,peak=.62,tail=.34,x0=.76),(3.54,4.44),browsize=1.18,brown=('#3f2a20','#1f1410'),iris=AMBER,eye=(1.95,4.86,.53),lash='#140d0b',warm='#80503c',cheek=.25,lid='#a8765f',lashes=1.12,mouth=('#c9564e','#a2323a','#c24a48','#5c161f'),smile=.012,half=.56,lips=(1.08,1.12),nose=1.02,mole=(.74,6.18),tone=1),
 noor=one("Noor's Face",'#e9c4a4',dict(top=4.44,peak=.50,low=5.28,yi=5.13,yo=4.66,fold=.25),dict(y=3.80,arch=.34,peak=.56,tail=.40,x0=.74,x1=3.50),(3.64,4.40),browsize=1.24,brown=('#2d1d18','#160d0b'),iris=GREEN,eye=(1.96,4.88,.525),lash='#0e0908',warm='#5f3b30',cheek=.17,lid='#7a5548',lashes=1.20,mouth=('#c07a6a','#96504a','#b56a5d','#5a2726'),smile=.004,half=.53,lips=(1.,1.14),nose=1.08,shadow=('#4f3430',.34),tone=1),
 elena=one("Elena's Face",'#f1d0b4',dict(top=4.49,peak=.46,low=5.23,yi=5.02,yo=4.90,fold=.24),dict(y=3.72,arch=.24,peak=.48,tail=.46,x0=.88,x1=3.38),(3.34,4.82),browsize=.80,brown=('#8a6244','#5e3f2a'),iris=BROWN,eye=(1.94,4.88,.515),lash='#2a1912',warm='#97644e',cheek=.32,lid='#c08a70',lashes=.88,mouth=('#d98876','#b85f55','#d27a69','#79362f'),smile=.026,half=.60,lips=(.86,1.0),nose=1.12,freckles=.16,tone=1),
 mei=one("Mei's Face",'#f2d3b6',dict(top=4.44,peak=.57,low=5.22,yi=5.09,yo=4.69,fold=.17,open_=.74),dict(y=3.98,arch=.40,peak=.74,tail=.14,x0=.84,x1=3.46),(3.54,4.47),browsize=.78,brown=('#5b463c','#35271f'),iris=DARK,eye=(1.97,4.86,.52),lash='#120c10',warm='#8b4d4c',cheek=.20,lid='#b87672',lashes=1.10,crease_=.7,mouth=('#d3464f','#a92236','#cf3a47','#5e0d1e'),smile=.006,half=.45,lips=(1.10,.98),nose=.96,shadow=('#c25a52',.22),tone=1),
 # Medium to deep.
 priya=one("Priya's Face",'#c9966e',dict(top=4.38,peak=.53,low=5.29,yi=5.11,yo=4.70,fold=.21),dict(y=3.88,arch=.42,peak=.58,tail=.42,x0=.78),(3.52,4.46),browsize=1.10,brown=('#2a1a13','#130b08'),iris=DARK,eye=(1.95,4.87,.545),lash='#0c0706',warm='#5b3325',cheek=.24,lid='#7d5140',lashes=1.16,mouth=('#b65a55','#8b343c','#ab4d4c','#46141c'),smile=.016,half=.54,lips=(1.05,1.12),nose=1.02,tone=1),
 marisol=one("Marisol's Face",'#c58d66',dict(top=4.50,peak=.57,low=5.21,yo=4.62,fold=.19),dict(y=3.86,arch=.28,peak=.66,tail=.18,x1=3.38),(3.42,4.46),browsize=1.30,brown=('#35231a','#1b110c'),iris=HAZEL,eye=(1.96,4.86,.50),lash='#160d0a',warm='#7a4530',cheek=.34,lid='#9e664c',lashes=.92,mouth=('#cf7462','#a84c42','#c56553','#602420'),smile=.036,half=.60,lips=(.96,1.05),nose=1.14,freckles=.42,tone=1),
 leila=one("Leila's Face",'#bb845c',dict(top=4.48,peak=.60,low=5.20,yi=5.12,yo=4.55,fold=.23),dict(y=3.98,arch=.56,peak=.68,tail=.34,x0=.82,x1=3.52),(3.74,4.22),browsize=.92,brown=('#33211a','#1a100c'),iris=AMBER,eye=(1.99,4.84,.505),lash='#0b0708',warm='#5e3428',cheek=.16,lid='#6d4238',lashes=1.24,mouth=('#a04a48','#76262f','#963f40','#3a0d15'),smile=-.004,half=.51,lips=(1.16,1.16),nose=.98,bone=.45,shadow=('#5a3042',.30),tone=1),
 tala=one("Tala's Face",'#c2906c',dict(top=4.43,peak=.48,low=5.27,yi=5.06,yo=4.80,fold=.14,open_=.70),dict(y=3.74,arch=.14,peak=.52,tail=.26,x0=.84,x1=3.32),(3.38,4.64),browsize=.88,brown=('#2f1f1a','#170e0b'),iris=BROWN,eye=(1.95,4.88,.54),lash='#170e0b',warm='#80493a',cheek=.40,lid='#a86d58',lashes=.92,crease_=.6,mouth=('#cf6f6c','#a7454c','#c75f5f','#5c1c26'),smile=.024,half=.50,lips=(1.04,1.18),nose=1.10,tone=1),
 inez=one("Inez's Face",'#a9704b',dict(top=4.54,peak=.52,low=5.21,yi=5.05,yo=4.78,fold=.28),dict(y=3.68,arch=.30,peak=.60,tail=.44,x0=.80,x1=3.46),(3.40,4.66),browsize=.74,brown=('#3a241b','#1e120d'),iris=GREEN,eye=(1.95,4.87,.49),lash='#150c09',warm='#653727',cheek=.18,lid='#875240',lashes=.86,mouth=('#a95f50','#824036','#9d5245','#451c18'),smile=.008,half=.57,lips=(1.0,1.02),nose=1.04,bone=.30,mole=(1.35,5.98),tone=1),
 # Deep.
 adaeze=one("Adaeze's Face",'#8a5638',dict(top=4.40,peak=.56,low=5.27,yi=5.11,yo=4.66,fold=.23),dict(y=3.90,arch=.48,peak=.64,tail=.32,x0=.80,x1=3.50),(3.60,4.36),browsize=.98,brown=('#22130d','#0f0806'),iris=BROWN,eye=(1.97,4.86,.535),lash='#080404',warm='#40211a',cheek=.34,lid='#6a3a4a',lashes=1.20,mouth=('#a4464c','#74202e','#99393f','#35090f'),smile=.018,half=.58,lips=(1.18,1.26),nose=1.16,bone=.25,shadow=('#7a3a5a',.30),tone=1),
 josephine=one("Josephine's Face",'#7b4a30',dict(top=4.52,peak=.50,low=5.22,yi=5.06,yo=4.80,fold=.24),dict(y=3.72,arch=.20,peak=.54,tail=.36,x0=.84,x1=3.40),(3.40,4.68),browsize=1.08,brown=('#24150f','#110907'),iris=DARK,eye=(1.95,4.88,.505),lash='#0a0605',warm='#3f2219',cheek=.24,lid='#5c3527',lashes=.84,mouth=('#9a5848','#6e3029','#8f4a3c','#331210'),smile=.010,half=.61,lips=(1.08,1.20),nose=1.22,freckles=.30,tone=1),
 zuri=one("Zuri's Face",'#693c27',dict(top=4.36,peak=.52,low=5.31,yi=5.10,yo=4.74,fold=.18),dict(y=3.82,arch=.30,peak=.58,tail=.28,x0=.88,x1=3.36),(3.46,4.54),browsize=.82,brown=('#1d100b','#0c0604'),iris=AMBER,eye=(1.95,4.87,.56),lash='#070403',warm='#381c14',cheek=.44,lid='#7a4330',lashes=1.06,mouth=('#b4564c','#86302f','#a94740','#3d0f12'),smile=.040,half=.53,lips=(1.12,1.24),nose=1.12,tone=1),
 celeste=one("Celeste's Face",'#5b3424',dict(top=4.49,peak=.62,low=5.18,yi=5.12,yo=4.55,fold=.20),dict(y=3.96,arch=.54,peak=.72,tail=.24,x0=.84,x1=3.52),(3.70,4.24),browsize=.90,brown=('#1b0f0b','#0a0504'),iris=HAZEL,eye=(1.99,4.84,.505),lash='#060303',warm='#331a14',cheek=.18,lid='#8a5a34',lashes=1.22,mouth=('#7e2f3e','#561426','#733040','#26060e'),smile=-.006,half=.52,lips=(1.20,1.18),nose=1.02,bone=.50,shadow=('#9a6a36',.34),tone=1),
 imani=one("Imani's Face",'#4a2a1e',dict(top=4.45,peak=.54,low=5.25,yi=5.08,yo=4.72,fold=.26),dict(y=3.86,arch=.36,peak=.62,tail=.38,x0=.78,x1=3.46),(3.52,4.50),browsize=1.16,brown=('#160c09','#070403'),iris=BROWN,eye=(1.96,4.87,.52),lash='#040202',warm='#28130e',cheek=.26,lid='#542c26',lashes=1.00,mouth=('#8d4540','#5e1f22','#813a38','#280a0c'),smile=.020,half=.59,lips=(1.10,1.28),nose=1.18,mole=(-1.62,5.92),tone=1))
STYLES.update(NEW)
# The vampire queen: the face of Seraphina, line by line, grown colder. The upper lid rests a little lower on the iris, the brows lie closer and run out
# longer, the lips are fuller and deeper in color. veil: how much of the warmth in her skin turns to porcelain.
STYLES['vesper']=dict(name="Vesper's Face",skin='#fcf1ed',upper=[(.90,5.105),(1.20,4.865),(1.62,4.635),(2.12,4.480),(2.60,4.435),(2.95,4.470),(3.17,4.515)],
    lower=[(.90,5.105),(1.24,5.200),(1.70,5.250),(2.20,5.185),(2.64,5.000),(2.97,4.750),(3.17,4.515)],shut=[(.92,5.045),(1.26,5.120),(1.70,5.150),(2.20,5.085),(2.64,4.925),(2.97,4.710),(3.17,4.540)],
    crease=[(1.22,4.620),(1.64,4.390),(2.14,4.225),(2.64,4.190),(3.08,4.260)],wing=(3.60,4.170),brow=[(.76,4.060),(1.28,3.855),(1.94,3.625),(2.60,3.480),(3.12,3.520),(3.54,3.700)],browsize=1.04,
    brown=('#5a2a35','#2c1119'),iris=('#4a0613','#8e1426','#c93a48','#f39a94','#1c0308'),eye=(1.95,4.855,.530),lash='#150c12',warm='#7d4656',cheek=.09,lid='#a26a80',lashes=1.14,crease_=1.05,
    mouth=('#c0606c','#8f2038','#b23a4c','#4c0f1f'),smile=-.006,half=.58,lips=(1.18,1.18),nose=.94,bone=.24,shadow=('#7b4560',.26),veil=.55)
def recipes():
    return {k:dict(type='1-2',name=s['name'],pieces=PIECES,materials=dict(portrait=dict(kind='at_face',color=s['skin'],style=k),blink=dict(kind='at_blink',color=s['skin'],style=k))) for k,s in NEW.items()}
# Colors of light on skin. On a darker complexion they are deepened with it.
SKINS=set('#ffe6da #ea8f93 #f4b3a6 #d99a94 #c98a94 #d18d86 #e39a8f #fff9f0 #a65c5c #ffe9e2 #bd7a74 #d79a92 #fff0e6 #fff3ea'.split())

COLD={'#ffe6da':'#fdf8fb','#ea8f93':'#dda0b4','#f4b3a6':'#e6c0d2','#d99a94':'#bda6cf','#c98a94':'#a78fc0','#d18d86':'#b39bc6','#e39a8f':'#d6b2c8','#a65c5c':'#7b4b68','#bd7a74':'#a588b4','#ffe9e2':'#fdeef2','#d79a92':'#cfb6d2'}
def portrait(n,color,closed,S):
    y,x=np.mgrid[:n,:n]/(n-1);X=(x-.5)*8;Y=y*8;a=abs(X);cold=bool(S.get('veil'))
    def mix(c,b,t):return c+(b-c)*np.clip(t,0,1)[...,None]
    tone=np.minimum(1,rgb(color)/rgb('#ffeee4'))**.92 if S.get('tone') else 1.
    base=mix(rgb(color),rgb('#e3a7a0')*tone,.18*(a/4)**4+.18*(1-y)**3+.14*y**12)
    def paint(c,t):
        nonlocal base
        base=mix(base,((rgb(c)+(rgb(COLD.get(c,c))-rgb(c))*S['veil'] if cold else rgb(c))*tone if c in SKINS else rgb(c)) if isinstance(c,str) else c,t)
    def spot(dx,dy,w,h):return exp(-(dx/w)**2-(dy/h)**2)
    def cut(t,soft=1):return np.clip(.5+t*62/soft,0,1)
    def curve(points,m=48):return path(np.array([[p[0],p[1],0] for p in points],float),m)[:,:2]
    def brush(points,width,c,opacity=1,soft=1,across=None,fade=(0,0)):
        q=curve(points);t=np.linspace(0,1,len(q));w=np.interp(t,np.linspace(0,1,len(width)),width);H=a if across is None else across;pad=max(width)+.05*soft
        box=(H>q[:,0].min()-pad)&(H<q[:,0].max()+pad)&(Y>q[:,1].min()-pad)&(Y<q[:,1].max()+pad)
        if not box.any():return
        P=np.stack([H[box],Y[box]],1);best=np.full(len(P),9.);at=np.zeros(len(P))
        for k in range(len(q)-1):
            d=q[k+1]-q[k];f=np.clip(((P-q[k])@d)/max(1e-9,d@d),0,1);gap=np.hypot(*(P-q[k]-f[:,None]*d).T)-(w[k]+(w[k+1]-w[k])*f);near=gap<best;best[near]=gap[near];at[near]=(t[k]+(t[k+1]-t[k])*f)[near]
        ink=np.clip(.5-best*62/soft,0,1)*opacity
        if fade[0]:ink*=ease(at/fade[0])
        if fade[1]:ink*=ease((1-at)/fade[1])
        layer=np.zeros((n,n));layer[box]=ink;paint(c,layer)
    if cold:
        # Porcelain: the warm edges of the wash turn cool, and the light lies on forehead, cheekbones and chin.
        base=mix(rgb(color),rgb('#d9bfcb'),.15*(a/4)**4+.10*(1-y)**3+.14*y**12);base=mix(base,rgb('#ffffff'),.40*spot(X+.3,Y-3.3,1.5,.8)+.30*spot(a-2.45,Y-5.36,.60,.18)+.25*spot(X+.05,Y-7.2,.45,.22))
    # Washes, nose.
    paint('#ffe6da',.50*spot(X,Y-5.2,1.5,2.2));paint('#ea8f93',S['cheek']*spot(a-2.62,Y-5.55,.98,.44));paint('#f4b3a6',.6*S['cheek']*spot(a-2.30,Y-5.90,1.2,.60))
    paint('#d99a94',.14*spot(a-3.95,Y-6.9,.85,1.5));paint('#c98a94',.20*bell(Y-3.02,.62));paint(S['lid'],.26*spot(a-2.15,Y-4.18,1.10,.34));paint(S['lid'],.18*spot(a-2.95,Y-4.34,.52,.28))
    paint('#d18d86',.20*spot(X-.23,Y-5.15,.12,.50));paint('#e39a8f',.40*spot(X-.03,Y-5.77,.33,.20));paint('#fff9f0',.58*spot(X+.05,Y-5.34,.070,.38)+.70*spot(X+.05,Y-5.67,.095,.105))
    w=S.get('nose',1.)
    if w==1.:brush([(-.02,5.905),(.075,5.940),(.18,5.895)],[.004,.015,.004],'#a65c5c',.75,1.5,X)
    else:
        # A nose of its own width: the shadow under its tip and the soft wings beside it.
        brush([(.08-.10*w,5.905),(.08,5.940),(.08+.10*w,5.895)],[.004,.015,.004],'#a65c5c',.75,1.5,X)
        for q in(-1,1):paint('#d18d86',.34*w*spot(X-.04-q*.30*w,Y-5.80,.065*w,.115));paint('#a65c5c',.42*(w-.55)*spot(X-.04-q*.17*w,Y-5.915,.070*w,.028))
        paint('#d18d86',.16*w*spot(X-.04,Y-6.12,.10,.16))
    if S.get('bone'):paint('#c98a94',.42*S['bone']*exp(-((a-3.05+(Y-5.9)*.55)/.42)**2-((Y-6.05)/.55)**2));paint('#fff3ea',.40*S['bone']*spot(a-2.85+(Y-5.42)*.9,Y-5.36,.50,.13))
    if S.get('freckles'):
        g=np.random.default_rng(int(1000*S['half'])+7)
        for q in range(84):
            u=g.normal(0,1.9);v=5.55+.21*g.normal()-.05*abs(u);z=g.uniform(.018,.036)
            if abs(u)<3.3:paint('#a65c5c',S['freckles']*g.uniform(.45,1.)*spot(X-u,Y-v,z,z))
    if 'nose' in S and S.get('tone'):
        # Light still lies on a deep complexion, only warmer and softer.
        G=rgb('#fff0e2')*tone**.45;d=1-tone.mean();paint(G,d*(.30*spot(X+.05,Y-5.34,.075,.40)+.34*spot(X+.05,Y-5.67,.10,.11)+.10*spot(a-2.5,Y-5.42,.70,.20)+.07*spot(X,Y-3.0,1.4,.8)))
    if S.get('mole'):paint(S['brown'][1],.85*cut(.036-np.hypot(X-S['mole'][0],Y-S['mole'][1]),1.6))
    if S.get('shadow'):paint(S['shadow'][0],S['shadow'][1]*(spot(a-2.25,Y-4.34,.95,.22)+.55*spot(a-3.05,Y-4.50,.40,.24)))
    # Mouth.
    m0,m1,m2,m3=S['mouth'];h=S['half'];s=np.clip(a/h,0,1);seam=6.506+.026*cos(8.2*a*.56/h)*ease((h-.10-a)/.2)-(.012+S['smile'])*s*s;lu,ld=S.get('lips',(1.,1.));top=seam-.092*lu*(1-s*s)**.75*(1-.30*bell(a,.075));low=seam+.140*ld*(1-s*s)**.80
    paint(m0,.30*spot(X,Y-6.53,.56,.17));paint(m1,.70*cut(Y-top,4)*cut(seam-Y,2)*ease((h-a)/.28));paint(m2,(.82 if 'nose' in S and S.get('tone') else .64)*cut(Y-seam,2)*cut(low-Y,6)*ease((h-.04-a)/.32));paint('#ffe9e2',.62*spot(X+.05,Y-6.578,.140,.022))
    brush([(0,6.523),(.10*h/.56,6.498),(.24*h/.56,6.503),(.40*h/.56,6.496-.5*S['smile']),(h-.01,6.488-S['smile'])],[.016,.016,.014,.011,.003],m3,.94);paint('#bd7a74',.30*spot(X,Y-6.765,.25,.050))
    # Brows.
    k=S['browsize'];brush(S['brow'],np.array([.030,.066,.074,.062,.036,.004])*k,S['brown'][0],.52,3,None,(.30,.10));brush(S['brow'],np.array([.018,.050,.058,.047,.024,.003])*k,S['brown'][1],.90,1.4,None,(.26,0))
    def level(points):q=curve(points,90);return np.interp(a,q[:,0],q[:,1])
    x0,x1=S['upper'][0][0],S['upper'][-1][0];hi=level(S['upper']);lo=level(S['lower']);brush(S['crease'],[.004,.013,.016,.013,.003],S['warm'],.70*S.get('crease_',1.),1.5)
    if closed:paint('#d79a92',.40*cut(Y-hi,8)*cut(level(S['shut'])-Y,3)*cut(a-x0-.02,6)*cut(x1-.06-a,6));paint('#fff0e6',.32*spot(a-1.95,Y-4.70,.52,.16));lid=S['shut']
    else:
        inside=cut(Y-hi)*cut(lo-Y)*cut(a-x0)*cut(x1-a);depth=np.maximum(0,Y-hi)
        paint(mix(mix(rgb('#fffbf6'),rgb('#ead0cf'),.42*spot(a-x0-.08,Y-5.05,.22,.16)+.32*bell(a-x1+.14,.22)),rgb('#978aa2'),.74*exp(-depth*6.2)),inside)
        c0,c1,c2,c3,c4=S['iris'];ex,ey,size=S['eye'];dx=a-ex;dy=Y-ey;r=np.hypot(dx/.96,dy)/size;th=np.arctan2(dy,dx);fibre=.5+.5*cos(th*37+2.6*sin(5*th)+3*r);wide=.5+.5*cos(th*13+1.1+1.7*sin(3*th));z=size/.525
        iris=mix(rgb(c0),rgb(c1),(dy/z+.40)*1.75);iris=mix(iris,rgb(c2),.88*ease((dy/z-.02)/.44)*(.72+.28*wide));iris=mix(iris,rgb(c0),.30*fibre*ease((r-.36)/.22)*ease((1.02-r)/.24));iris=mix(iris,rgb(c3),.60*wide**3*fibre*bell(r-.63,.20)*ease((dy/z+.10)/.34))
        iris=mix(iris,rgb(c0),.55*bell(r-.44,.085));iris=mix(iris,rgb(c4)*.6+rgb(c0)*.4,.90*ease((r-.80)/.17));iris=mix(iris,rgb(c4),cut((.350-r)*size,1.6));paint(iris,inside*cut((1-r)*size,1.3))
        paint(c3,.75*inside*bell(r-.735,.050)*ease((sin(th)-.42)/.40));paint(c4,inside*(.66*exp(-depth*7.5)+.18*exp(-depth*2.6))*cut((1-r)*size,1.3))
        side=dx*np.sign(X);paint('#fffdfa',inside*cut(1-np.hypot((side+.185)/.115,(dy+.170)/.135),9));paint('#ffffff',.95*inside*cut(.046-np.hypot(side+.045,dy+.045),1.2));paint(c3,.90*inside*cut(.058-np.hypot(side-.215,dy-.185),1.4))
        L=S['lower'];brush([(1.30,L[1][1]+.015)]+[(p[0]-.02,p[1]+.008) for p in L[2:6]],[.003,.012,.017,.020,.012],S['warm'],.80,1.4,None,(.35,0));paint('#fff3ea',.36*bell(Y-lo-.060,.034)*(a>1.2)*(a<2.7))
        for u,v,w in ((2.38,.115,.125),(2.60,.145,.115),(2.80,.165,.090)):f=np.interp(u,[p[0] for p in L],[p[1] for p in L]);brush([(u,f),(u+.55*v,f+.45*w),(u+v,f+w)],[.013,.009,.002],S['lash'],.70)
        lid=S['upper']
    end=S['wing'] if not closed else (S['wing'][0]-.02,S['wing'][1]+.16);k=S['lashes'];tail=(lid[-1][0]+.03,lid[-1][1]-.035)
    brush(lid[:-1]+[tail,end],np.array([.010,.024,.041,.050,.056,.060,.048,.003])*k,S['warm'],.70,2.4);brush([(p[0],p[1]-.016) for p in lid[:-1]]+[(tail[0]+.01,tail[1]-.01),end],np.array([.006,.021,.036,.044,.050,.052,.038,.002])*k,S['lash'])
    top=curve(lid,90)
    for u,dx1,dy1,w in ((2.02,.035,-.100,.015),(2.24,.075,-.155,.019),(2.45,.125,-.190,.022),(2.64,.180,-.215,.024),(2.82,.240,-.215,.024),(2.98,.300,-.180,.022)):
        v=np.interp(u,top[:,0],top[:,1])-.020;dx1*=k;dy1*=k
        if closed:dx1,dy1=dx1*1.05,.36*abs(dy1)+.045
        brush([(u,v),(u+.62*dx1+(.030 if not closed else -.02),v+.46*dy1),(u+dx1,v+dy1)],[w,.70*w,.002],S['lash'])
    return np.dstack((base,np.full_like(x,255))).clip(0,255).astype('uint8')

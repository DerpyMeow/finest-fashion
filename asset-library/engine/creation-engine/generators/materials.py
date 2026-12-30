"""Procedural game texture atlas, seeded and generated entirely from material parameters."""
import numpy as np
import zlib,struct
KINDS='silk satin velvet brocade fur lace organza gold silver gem pearl skin hair linen'.split()
def encoded(pixels):
    """A PNG file of an RGBA picture."""
    def chunk(tag,b):
        return struct.pack('>I',len(b))+tag+b+struct.pack('>I',zlib.crc32(tag+b))
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',pixels.shape[1],pixels.shape[0],8,6,0,0,0))
        +chunk(b'IDAT',zlib.compress(b''.join(b'\0'+p.tobytes() for p in pixels),6))+chunk(b'IEND',b''))

def rgb(color):
    if not isinstance(color,str) or len(color)!=7 or color[0]!='#': raise ValueError('Expected #rrggbb')
    return np.array(list(bytes.fromhex(color[1:])),float)

def tile(kind,color,res,seed=7,accent='#e2c995',embroidery=0.,opacity=None,grain=1.):
    if kind not in KINDS:raise ValueError('Unknown material '+kind)
    if opacity is None:opacity={'organza':.29,'lace':.85}.get(kind,1.)
    if not 0<=opacity<=1 or not 0<=embroidery<=1 or not 0<=grain<=5:raise ValueError('Material setting outside limits')
    rng=np.random.default_rng(seed)
    x,y=np.meshgrid(np.arange(res)/res,np.arange(res)/res)
    X,Y=x*np.pi*2,y*np.pi*2
    cos,sin,exp=np.cos,np.sin,np.exp
    noise=rng.normal(0,.011,x.shape)*grain
    ripple=X*4+.6*sin(Y*2)+.33*sin(X*2+Y)
    sheen=np.maximum(0,cos(ripple))**6
    vine=sin(6*X+1.7*sin(3*Y))
    leaf=exp(-22*(abs(vine)-.52-.25*sin(Y*12))**2)*(.5+.5*cos(12*Y))
    motif=np.minimum(1,leaf+exp(-250*vine**2))
    alpha=np.full_like(x,opacity)
    if kind=='fur' or kind=='hair':
        a=X+.095*sin(4*X+3*Y)+.06*cos(7*X-2*Y)
        g=.98+.11*cos(5*a)+.1*cos(9*a-Y)
        for i in range(13,min(105,res//2),3):
            g+=.035*cos(i*a+rng.uniform(0,6.28)+.8*sin(Y*(i%4+1)+i))
        if kind=='hair':g+=.17*cos(Y*2+.42*cos(5*X))**16
    elif kind=='lace':
        mesh=np.maximum(abs(cos(18*X+15*Y)),abs(cos(18*X-15*Y)))
        alpha*=np.clip(.08+.84*motif+np.clip((mesh-.91)*10,0,1)*.68,0,1)
        g=.91+.25*motif+.13*sheen
    elif kind in ('gold','silver','pearl','gem'):
        g=.83+.19*cos(X)+.41*cos(X+.43*Y)**12+.14*cos(3*X-Y)
        if kind=='gem':g=.56+np.floor(g*5)*.13
        if kind=='pearl':g=1+.12*np.cos(X)*sin(Y)
    elif kind=='velvet':g=.85+.16*cos(ripple)+.095*sin(3*Y)+.08*sheen
    elif kind=='brocade':g=.93+.14*motif+.18*sheen+.065*cos(ripple)
    elif kind=='skin':g=1+.025*cos(X)
    elif kind=='linen':g=.94+.036*(cos(X*49)+cos(Y*55))
    else:g=.95+.076*cos(ripple)+(.24 if kind=='satin' else .135)*sheen
    rgb0=rgb(color)*(g+noise)[:,:,None]
    thread=(embroidery*motif*np.exp(-((y-.85)/.112)**4))[:,:,None]
    result=rgb0*(1-thread)+rgb(accent)*thread
    return np.dstack([result,alpha*255]).clip(0,255).astype('uint8')

def atlas(materials,res):
    if res not in (128,256,512) or not 1<=len(materials)<=64:raise ValueError('Choose 128, 256 or 512 and 1–64 materials')
    side=next(i for i in [1,2,4,8] if i*i>=len(materials))
    pixels=np.zeros((side*res,side*res,4),dtype='uint8');mapping={}
    for i,(name,spec) in enumerate(materials.items()):
        x,y=i%side*res,i//side*res
        if spec["kind"].startswith("pe_"):
            from .penelope import textile
            piece=textile(res=res-8,**spec)
        elif spec["kind"].startswith("an_"):
            from .anok import textile
            piece=textile(res=res-8,**spec)
        elif spec["kind"].startswith("ob_"):
            from .obsidian import textile
            piece=textile(res=res-8,**spec)
        elif spec["kind"].startswith("at_"):
            from .atelier import textile
            piece=textile(res=res-8,**spec)
        elif spec["kind"].startswith("nd_"):
            from .needle import textile
            piece=textile(res=res-8,**spec)
        elif spec["kind"].startswith("md_"):
            from .modern import textile
            piece=textile(res=res-8,**spec)
        elif spec["kind"].startswith("fn_"):
            from .fans import paint
            piece=paint(res=res-8,**spec)
        elif spec["kind"].startswith("um_"):
            from .umbrellas import paint
            piece=paint(res=res-8,**spec)
        elif spec["kind"].startswith("zp_"):
            from .zephyrs import paint
            piece=paint(res=res-8,**spec)
        elif spec["kind"].startswith("ml_"):
            from .milliner import paint
            piece=paint(res=res-8,**spec)
        elif spec["kind"].startswith("hl_"):
            from .heirlooms import paint
            piece=paint(res=res-8,**spec)
        elif spec["kind"].startswith("cp_"):
            from .canopies import paint
            piece=paint(res=res-8,**spec)
        elif spec["kind"].startswith("bg_"):
            from .purses import paint
            piece=paint(res=res-8,**spec)
        elif spec["kind"].startswith("hb_"):
            from .handbags import textile
            piece=textile(res=res-8,**spec)
        elif spec["kind"].startswith("st_"):
            from .styles import textile
            piece=textile(res=res-8,**spec)
        elif spec["kind"].startswith("vq_"):
            from .vesper import textile
            piece=textile(res=res-8,**spec)
        elif spec["kind"].startswith("tr_"):
            from .tresses import textile
            piece=textile(res=res-8,**spec)
        elif spec["kind"].startswith("sn_"):
            from .season import textile
            piece=textile(res=res-8,**spec)
        elif spec["kind"].startswith("ct_"):
            from .city import textile
            piece=textile(res=res-8,**spec)
        elif spec["kind"].startswith("rc_"):
            from .couturiere import textile
            piece=textile(res=res-8,**spec)
        elif spec["kind"].startswith("sv_"):
            from .empress import textile
            piece=textile(res=res-8,**spec)
        elif spec["kind"].startswith("ac_"):
            from .accused import textile
            piece=textile(res=res-8,**spec)
        elif spec["kind"].startswith("sky_"):
            from .celestial import textile
            piece=textile(res=res-8,**spec)
        elif spec["kind"].startswith("em_"):
            from .emerald import textile
            piece=textile(res=res-8,**spec)
        elif spec["kind"].startswith("rose_"):
            from .rose import textile
            piece=textile(res=res-8,**spec)
        elif spec["kind"].startswith("vv_"):
            from .winter import textile
            piece=textile(res=res-8,**spec)
        else:piece=tile(res=res-8,**spec)
        pixels[y:y+res,x:x+res]=np.pad(piece,((4,4),(4,4),(0,0)),mode='edge')
        mapping[name]=((np.array([x,y])+4.5)/(side*res),(res-9)/(side*res),bool((piece[:,:,3]<255).any()) and not spec['kind'].endswith('_vine'))
    return encoded(pixels),mapping

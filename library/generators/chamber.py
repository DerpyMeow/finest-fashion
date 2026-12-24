"""Files of the dressing salon for the JAR. Lighting the room takes a while, so the result is kept until a generator changes."""
import hashlib,os,tempfile
import numpy as np
from pathlib import Path
from . import salon,salon_paint,salon_ui,materials
HERE=Path(__file__).parent
def files():
    stamp=hashlib.sha256(b''.join((HERE/(n+'.py')).read_bytes() for n in ('chamber','salon','salon_paint','salon_ui','core','armory','materials'))).hexdigest()[:20]
    kept=Path(tempfile.gettempdir())/'finest-fashion-salon'/stamp;names=('salon.bin','salon.png','ui.png','ui.txt')
    if not all((kept/n).is_file() for n in names):
        kept.mkdir(parents=True,exist_ok=True);sheet=salon_paint.sheet();image,places=salon_ui.sheet()
        for n,b in zip(names,(salon.pack(sheet),materials.encoded(np.dstack((sheet,np.full(sheet.shape[:2],255,np.uint8)))),materials.encoded(image),places.encode())):
            t=kept/(n+'.new');t.write_bytes(b);os.replace(t,kept/n)
    return {'assets/finest_fashion/salon/'+n:(kept/n).read_bytes() for n in names}

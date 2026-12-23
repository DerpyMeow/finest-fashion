from pathlib import Path
s=Path("fourth.py").read_text().replace('            y=yp+extend*(1.19*lobe+.55*cos(3*pi*u))','''            # Keep the edge inside the long locks at the transition.
            x-=4.56*u**2.7*np.clip((r-4.6)/6.4,0,1)**1.63
            z+=3.21*u**4*extend
            y=yp+extend*(1.19*lobe+.55*cos(3*pi*u))''')
Path('model.py').write_text(s)

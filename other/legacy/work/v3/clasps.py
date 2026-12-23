from pathlib import Path
s=Path('revision6.py').read_text()
s=s.replace('(4.99,-6,-3.13),(.58,1.05,.29)','(5.27,-6.02,-3.38),(.69,1.03,.44)').replace('(5.71,-5.69,-2.54),(.32,.55,.12)','(6.22,-5.69,-2.54),(.37,.58,.17)').replace('(5.08,-5.43,-2.82,.081),(5.56,-5.69,-2.51,.07)','(5.73,-5.43,-2.82,.081),(6.22,-5.69,-2.51,.07)').replace('(5.97,-6.31,-2.24,.008)','(6.48,-6.31,-2.24,.008)')
s=s.replace('(4.42,-6.63,-2.91,.29),(4.52,-7.16,-.43,.4),(3.61,-7.41,4,.03)','(5.24,-6.63,-2.91,.29),(5.41,-7.16,-.43,.4),(5.27,-7.61,1.62,.25),(4.46,-7.41,4,.03)')
s=s.replace('(4.02,-6.02,-2.3,.02),(4.81,-7.15,-1.5,.36),(5.35,-8.98,.36,.01)','(5.09,-6.02,-2.3,.02),(5.56,-7.15,-1.5,.36),(5.82,-8.98,.36,.01)')
s=s.replace('    # Jewel sits directly', '''        # Reflected light follows the curve around the shoulder of the cap.
        blade('clip',[(4.53,-7.04,3.98,.003),(5.18,-7.31,2.88,.072),
                (5.48,-6.49,.33,.114),(5.48,-6.72,-1.91,.139),
                (5.42,-7.25,-2.59,.006)],ivory,side,axis=[0,1,0],n=17,thick=.56)
        blade('clip',[(5.19,-7.46,1.91,.015),(5.42,-7.2,.44,.25),
                (5.46,-6.74,-1.37,.31),(5.38,-6.42,-3.41,.008)],
                gold,side,axis=[0,1,0],n=14,thick=.48)
        facet('clip',(5.5,-6.8,.36),(.19,.45,.34),navy,side,.4)
    # Jewel sits directly''')
s=s.replace('    if name==\'clip\' and cols==65 or name==\'veil\' and cols==33:', '''    if name=='clip' and cols in (65,28):
        # Rounded normal field across the shared edge of the top and temples.
        x,y,z=pts.transpose(2,0,1)
        seam=unit(np.stack((np.sign(x)*.86,-.68*np.ones_like(x),.21*z),axis=-1))
        if cols==65:
            mask=np.clip((abs(x)-4.16)/.54,0,1)*np.clip((-y-6.5)/1.0,0,1)
        else:
            mask=np.clip(1.-np.arange(rows)[:,None]/4.,0,1)*np.clip((-y-6.5)/1.0,0,1)
        norms=unit(norms*(1-mask[...,None])+seam*mask[...,None])
    if name=='clip' and cols==65 or name=='veil' and cols==33:''')
Path("model.py").write_text(s)

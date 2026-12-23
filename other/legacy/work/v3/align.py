from pathlib import Path
s=Path("revision3.py").read_text()
s=s.replace("            row.append([x,yp,zp])","""            zp-=.56*min(1,max(0,(v-12.56)/1.31))
            row.append([x,yp,zp])""")
s=s.replace('np.linspace(0,1,37)','np.linspace(0,1,33)')
s=s.replace('            if y<-1.3:', '''            # Continue the same profiles and texture phase at the crown seam.
            if r<4:
                rowv=11.74+r*.535
                strand=cos(7*pi*u+.25*sin(rowv*.9)*u)
                crownZ=5.24+.242*(rowv-12)+.087*(rowv-12)**2
                crownX=u*(4.56+.066*(rowv-12)**2)-.27*sin(u*pi*1.3)*np.exp(-((rowv-12.6)/2.7)**2)
                crownZ+=.048*strand+.067*sin(5*pi*s*u+1.2)-.72*u**9-.49*u**2
                f=1-np.clip((r-1.26)/2.74,0,1)
                f=f*f*(3-2*f)
                x=f*crownX+(1-f)*x
                z=f*(crownZ-.055+.053*r)+(1-f)*z
                y=f*(-5.28+.78*(rowv-12))+(1-f)*y
            if y<-1.3:''')
s=s.replace('.639+.355*r/11','.6522+.335*r/11')
s=s.replace('(0,-2.78,6.73,.01),(.65,2.31,11.94,.18)','(0,-4.95,6.39,.006),(.079,-3.59,7.29,.115),(.06,-1.13,9.32,.133),(.65,2.31,12.61,.18)')
s=s.replace('(.105,-3.63,7.08,.194),(.08,-.74,9.89,.32)','(.132,-3.63,7.37,.138),(.08,-.74,10.28,.271)')
s=s.replace('(.01,-5.11,6.3,.004)','(.01,-5.11,6.21,.004)')
s=s.replace('[(3.82,-8.23,-2.59+3.56*u,.02),(4.81,-7.08,-2.4+3.65*u,.58)','[(4.08,-8.08,-2.56+3.56*u,.01),(4.78,-7.71,-2.39+3.65*u,.265),(4.92,-7.06,-2.4+3.65*u,.72)')
Path("model.py").write_text(s)
s=Path("Materials.second").read_text().replace("return m==12?mix(hairTone(u,v,false),color,x*x*(3-2*x)):color;", "return mix(hairTone(u,v,false),color,x*x*(3-2*x));")
Path("Materials.java").write_text(s)

exec(open('inspect_mesh.py').read().split('for f in [')[0])
counts={int(l.split()[0]):int(l.split()[2]) for l in open('counts')}
for f in ['velvet0','velvet1','velvet2','velvet3','stoleonly','redrun','redturn','redcrouch','redgrand']:
 a,b,c=readout(f)
 w=c[-counts[18]:];c=c[:-len(w)]
 legs=c[-698:] if f!='redcrouch' else None
 if legs is not None:c=c[:-698]
 d=a[counts[2]:counts[2]+counts[5]];o=a[counts[2]+counts[5]:-counts[15]]
 hair=b[-counts[7]:]
 # fan in right hand when both empty
 arms=c[:counts[3]+counts[4]]
 print(f,'arms',count(arms,w)[0],'back hair',count(hair,w)[0],'skirt',count(w,o)[0],'base',count(w,d)[0],flush=True)

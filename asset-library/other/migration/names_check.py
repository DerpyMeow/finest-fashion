import pickle
from gather import *;from friendly_names import *
w=World(ROOT/'latest-jar/Finest-Fashion.jar');got,table=collect(w);miss=[]
for e in got:
    k=(e['source'],e['slot'])
    if e['slot']=='hair':
        if (e['source'],int(inherited(e['worn'][0][0],int(e['form'][-1]))[1])) not in HAIRS:miss.append((k,e['form'],e['worn']))
    elif e['slot']=='face':
        if e['source'] not in FACES:miss.append(k)
    elif k not in NAMES:miss.append((k,e['form'],[p.name for p,_ in e['panels']]))
print(miss)

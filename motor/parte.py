# python3 parte.py K N MUESTRAS ANCHO -> renderiza 1 de cada N cuadros (empezando en K) y los deja en f/*.jpg
import sys,json,os,subprocess; sys.path.insert(0,os.getcwd()); import proyecto as PR
M=os.path.dirname(os.path.abspath(__file__)); K,N,SP,W=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]; F=getattr(PR,'FPS',12); L={}; n=0
for s in PR.ELENCO:
    for p in json.load(open('plan.json')):
        if p['set']!=s: continue
        for i in range(round(p['dur']*F)):
            if n%N==K: L.setdefault(s,[]).append(f"{p['id']}_{i:03d}")
            n+=1
from PIL import Image
for s,x in L.items():
    open('lista.txt','w').write('\n'.join(x)); print(s,len(x),flush=True)
    for intento in range(2):
        subprocess.run([sys.executable,M+'/reel.py',s,'all',SP,W],env={**os.environ,'LISTA':'lista.txt'},stdout=open(f'log_{s}.txt','w'),stderr=subprocess.STDOUT)
        if all(os.path.exists(f'f/{q}.png') for q in x): break
    else: print(open(f'log_{s}.txt').read()[-2500:]); sys.exit(1)
    for q in x: Image.open(f'f/{q}.png').convert('RGB').save(f'f/{q}.jpg',quality=96,subsampling=0); os.remove(f'f/{q}.png')

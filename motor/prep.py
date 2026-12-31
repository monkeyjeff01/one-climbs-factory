# voces/ID.wav + ID.json -> r/ID.wav recortado y plan.json con la linea de tiempo
import sys,os; sys.path.insert(0,os.getcwd()); os.makedirs('r',exist_ok=True)
import soundfile as sf,numpy as np,json
SR=44100
from proyecto import PLANOS as S
import proyecto as PR; FPS=getattr(PR,'FPS',12)
def cl(n,mx=.36):
    x,_=sf.read('voces/'+n+'.wav'); i=np.where(abs(x)>.012)[0]; a0=max(0,i[0]-400); b0=i[-1]+1800; keep=np.zeros(len(x),bool); keep[a0:b0]=True; w=np.convolve(abs(x),np.ones(1200)/1200,'same')<.006; a=None
    for k in range(a0,min(b0,len(x))+1):
        q=k<min(b0,len(x)) and w[k]
        if q and a is None: a=k
        if not q and a is not None:
            if k-a>mx*SR: h=int(mx*SR/2); keep[a+h:k-h]=False
            a=None
    cum=np.cumsum(keep)/SR; p=json.load(open('voces/'+n+'.json')); f=lambda t: float(cum[min(len(x)-1,max(0,int(t*SR)))])
    y=x[keep]; y=y*.15/np.sqrt((y[abs(y)>.01]**2).mean()); y=np.tanh(y/.9)*.9; return y,[[w.replace('[laughter]','').strip(),f(s),f(e)] for w,s,e in p if w.strip() not in('[laughter]','[laughter')]
out=[];T=0
for id,st,L,a,b,m in S:
    t=a; A=[]
    for n,q in L:
        y,p=cl(n); sf.write(f'r/{n}.wav',y,SR); A.append(dict(clip=n,quien=q,t0=t,dur=len(y)/SR,pal=p)); t+=len(y)/SR
    d=round(max(m,t+b)*FPS)/FPS; out.append(dict(id=id,set=st,ini=T,dur=d,audio=A)); T+=d
json.dump(out,open('plan.json','w'),ensure_ascii=False,indent=0); print('TOTAL',round(T,2)); [print(o['id'],o['set'],round(o['ini'],2),round(o['dur'],2),[a['pal'] for a in o['audio']]) for o in out]

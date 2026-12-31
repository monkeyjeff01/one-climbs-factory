import json,glob,os,sys; MOTOR=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.getcwd()); import proyecto as PR
import numpy as np,soundfile as sf,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
from scipy.signal import butter,sosfilt
P=json.load(open('plan.json')); W,H=1080,1920; FPS=getattr(PR,'FPS',12); SR=44100; FIN=P[-1]['ini']+P[-1]['dur']; NT=int(FIN*SR)
MF=MOTOR+'/Montserrat.ttf'
def mf(s): f=ImageFont.truetype(MF,s); f.set_variation_by_axes([900]); return f
B=mf(76); N=ImageFont.truetype(MOTOR+'/Poppins-Bold.ttf',44); FT=mf(70)
COL=PR.COLORES
def bloques(pal):
    out=[];c=[]
    for i,p in enumerate(pal):
        c.append(i); n=len(' '.join(pal[j][0] for j in c)); fin=p[0][-1] in '.!?…' and not p[0].startswith('¿A') 
        if n>=17 or (fin and n>=6) or i==len(pal)-1: out.append(c); c=[]
    k=1
    while k<len(out):
        if len(out[k])<=2 and pal[out[k-1][-1]][0][-1] not in '.!?…,': out[k-1]+=out.pop(k)
        else: k+=1
    return out
CAP=[]
for p in P:
    for a in p['audio']:
        b=bloques(a['pal']); T0=p['ini']+a['t0']
        for k,c in enumerate(b):
            t0=T0+a['pal'][c[0]][1]-.05; t1=T0+(a['pal'][b[k+1][0]][1]-.05 if k+1<len(b) else a['pal'][c[-1]][2]+.35); CAP.append((t0,min(t1,p['ini']+p['dur']),a['quien'],[a['pal'][j][0] for j in c],[T0+a['pal'][j][1] for j in c]))
if __name__=='__main__':
    for c in CAP: print(round(c[0],2),round(c[1],2),c[2],' '.join(c[3]))
    if len(sys.argv)>1 and sys.argv[1]=='txt': sys.exit()
d0=ImageDraw.Draw(Image.new('RGB',(10,10)))
def lineas(ws,f,mx=900):
    L=[[]]; w=0
    for i,s in enumerate(ws):
        l=d0.textlength(s,font=f)+22
        if w+l>mx and L[-1]: L.append([]); w=0
        L[-1].append(i); w+=l
    return L
os.makedirs('o',exist_ok=True); [os.remove(f) for f in glob.glob('o/*')]; z=0
FL=PR.DESTELLOS
for p in P:
    for i in range(round(p['dur']*FPS)):
        t=i/FPS; T=p['ini']+t; q=f"f/{p['id']}_{i:03d}.png"
        im=Image.open(q if os.path.exists(q) else q[:-3]+'jpg').convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2,70,2))
        g=im.resize((270,480)).point(lambda v:max(0,v-200)*3).filter(ImageFilter.GaussianBlur(9)).resize((W,H),Image.BICUBIC); im=ImageChops.screen(im,g.point(lambda v:int(v*.28)))
        if p['id'] in FL and t<FL[p['id']][1]: im=Image.blend(im,Image.new('RGB',im.size,FL[p['id']][0]),1-t/FL[p['id']][1])
        if p['id'] in PR.FUNDE and p['dur']-t<.3: im=Image.blend(im,Image.new('RGB',im.size,(255,240,215)),1-(p['dur']-t)/.3)
        d=ImageDraw.Draw(im)
        for t0,t1,q_,ws,ts in CAP:
            if t0<=T<t1:
                col=COL[q_]; L=lineas(ws,B); y=1300
                if q_: d.text((W/2,y),q_,font=N,fill=col,anchor='mm',stroke_width=6,stroke_fill=(15,10,20))
                y+=86; cur=max([j for j,a in enumerate(ts) if T>=a-.05] or [0])
                for l in L:
                    tw=sum(d.textlength(ws[j],font=B) for j in l)+22*(len(l)-1); x=(W-tw)/2
                    for j in l: d.text((x,y),ws[j],font=B,fill=col if j==cur else (255,255,255),anchor='lm',stroke_width=9,stroke_fill=(15,10,20)); x+=d.textlength(ws[j],font=B)+22
                    y+=98
                break
        if p['id']==PR.CIERRE[0] and t>.55:
            k=min(1,(t-.55)/.35); o=Image.new('RGBA',im.size,(0,0,0,0)); e=ImageDraw.Draw(o)
            for j,(s,c) in enumerate(PR.CIERRE[1]): e.text((W/2,1290+j*98),s,font=FT,fill=(*c,int(255*k)),anchor='mm',stroke_width=9,stroke_fill=(15,10,20,int(255*k)))
            im=Image.alpha_composite(im.convert('RGBA'),o).convert('RGB')
        im.save(f'o/{z:04d}.png',compress_level=1); z+=1
# audio: voces + ambiente, sin musica
R=np.random.default_rng(4); v=np.zeros((NT+SR*2,2))
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'bp',fs=SR,output='sos'),x)
for p in P:
    for a in p['audio']:
        x,_=sf.read('r/'+a['clip']+'.wav'); x=sosfilt(butter(2,80,'hp',fs=SR,output='sos'),x); i=int((p['ini']+a['t0'])*SR); v[i:i+len(x)]+=x[:,None]
        if PR.AMBIENTE.get(p['set']) in('consulta','tatuaje'): 
            for dd,g in((.017,.06),(.029,.04)): j=i+int(dd*SR); v[j:j+len(x)]+=x[:,None]*g
amb=np.zeros((NT,2))
def pon(t,x,g=1): 
    i=int(t*SR); n=min(len(x),NT-i); 
    if n>0: amb[i:i+n]+=(x[:n] if x.ndim==2 else x[:n,None])*g
def fade(x,a=.12): 
    n=int(a*SR); e=np.ones(len(x)); e[:n]=np.linspace(0,1,n); e[-n:]=np.linspace(1,0,n); return x*(e[:,None] if x.ndim==2 else e)
def ruid(d,a,b): return bp(R.standard_normal((int(d*SR),2)).T,a,b).T
grupos=[]
for p in P:
    k=PR.AMBIENTE.get(p['id'],PR.AMBIENTE.get(p['set'],''))
    if grupos and grupos[-1][0]==k: grupos[-1][2]+=p['dur']
    else: grupos.append([k,p['ini'],p['dur']])
for s,t0,d in grupos:
    n=int(d*SR); t=np.arange(n)/SR
    if s=='consulta':
        pon(t0,fade(ruid(d,120,900)),.006); m=int(.02*SR); c=np.exp(-np.arange(m)/(.0022*SR))*np.sin(2*np.pi*2300*np.arange(m)/SR)
        for i in range(int(d)): pon(t0+i+.15,c,.018)
    if s=='playa': o=ruid(d,250,3200)*(.35+.65*np.sin(np.pi*((t/3.4)%1))**2)[:,None]; pon(t0,fade(o,.3),.030)
    if s=='cuaderno':
        pon(t0,fade(ruid(d,150,700)),.005); e=(np.sin(2*np.pi*4.7*t)>-.2)*(.6+.4*np.sin(2*np.pi*1.3*t)); e=np.convolve(e,np.ones(900)/900,'same'); pon(t0,fade(ruid(d,2500,7500)*e[:,None]),.016)
    if s=='colmado': pon(t0,fade(ruid(d,200,1400)),.008); g=(np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*17*t)>0)*(np.sin(2*np.pi*1.1*t)>.1)); pon(t0,fade(g),.004)
    if s in('lluvia','lluvia_gotas'): 
        pon(t0,fade(ruid(d,700,8000),.4),.034); pon(t0,fade(ruid(d,120,500),.4),.020)
        if s=='lluvia_gotas':
            for i in range(6): m=int(.09*SR); u=np.arange(m)/SR; pon(t0+.25+i*.38,np.sin(2*np.pi*(700+900*u/.09)*u)*np.exp(-u/.018),.07)
    if s=='tatuaje':
        pon(t0,fade(ruid(d,100,600)),.006); dd=3.0; u=np.arange(int(dd*SR))/SR; bz=np.sign(np.sin(2*np.pi*118*u+2*np.sin(2*np.pi*3*u)))+.5*np.sin(2*np.pi*236*u); pon(t0,fade(bp(bz,150,3000),.1),.018)
    if s=='iglesia': pon(t0,fade(ruid(d,90,420),.05),.010)
    if s=='noche': pon(t0,fade(np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*17*t)>0)*(np.sin(2*np.pi*1.1*t)>.1),.05),.005); pon(t0,fade(ruid(d,150,700),.05),.006)
    if s=='calle': pon(t0,fade(ruid(d,120,700),.2),.012); ch=np.sin(2*np.pi*(3200+500*np.sin(2*np.pi*21*t))*t)*(np.sin(2*np.pi*.55*t)>.75); pon(t0,fade(ch),.005)
def motor(d,f0,f1,g0,g1): 
    u=np.arange(int(d*SR))/SR; f=np.linspace(f0,f1,len(u)); ph=2*np.pi*np.cumsum(f)/SR; x=sum(np.sin(k*ph)/k for k in(1,2,3,4,5))+.4*R.standard_normal(len(u)); x=bp(x,50,900); return fade(x*np.linspace(g0,g1,len(u)),.15)
I={p['id']:p['ini'] for p in P}
def golpe(d,a,b,cae): m=int(d*SR); u=np.arange(m)/SR; return bp(R.standard_normal(m),a,b)*np.exp(-u/cae)
def suena(q,t,**k):
    if q=='motor': pon(t,motor(k['dur'],k['f0'],k['f1'],k.get('g0',1),k.get('g1',1)),k.get('vol',.05))
    if q=='golpe': pon(t,golpe(.25,300,3000,.05),.10)
    if q=='portazo': m=int(1.3*SR); u=np.arange(m)/SR; pon(t,np.sin(2*np.pi*(62-14*u)*u)*np.exp(-u/.22)*1.0+bp(R.standard_normal(m),90,2600)*np.exp(-u/.10)*.9+bp(R.standard_normal(m),90,900)*np.exp(-u/.45)*.25,k.get('vol',.55))
    if q=='impacto': m=int(.9*SR); u=np.arange(m)/SR; pon(t,np.sin(2*np.pi*(70-30*u)*u)*np.exp(-u/.20),k.get('vol',.30))
    if q=='murmullo':
        m=int(k['dur']*SR); x=sum(bp(R.standard_normal(m),f,f*2.1)*np.clip(np.interp(np.arange(m),np.arange(m//4410+2)*4410,R.random(m//4410+2))-.25,0,1) for f in(230,310,420,560)); pon(t,fade(x,.25),k.get('vol',.05))
    if q=='pasos': [pon(t+n*k.get('cada',.4),golpe(.06,200,1500,.012),.06) for n in range(k.get('n',4))]
    if q=='tacones': [pon(t+n*k.get('cada',.48),golpe(.05,500,2600,.008),.05) for n in range(k.get('n',4))]
    if q=='vaso': m=int(.5*SR); u=np.arange(m)/SR; pon(t,sum(np.sin(2*np.pi*f*u)*np.exp(-u/d) for f,d in((2150,.10),(3420,.07),(5210,.04)))*.35+bp(R.standard_normal(m),200,2000)*np.exp(-u/.03),k.get('vol',.16))
    if q=='llaves': [pon(t+i*.07,np.sin(2*np.pi*f*np.arange(int(.2*SR))/SR)*np.exp(-np.arange(int(.2*SR))/SR/.04),.035) for i,f in enumerate((4100,5200,4600,5600))]
    if q=='timbre':
        for i in range(k.get('n',1)): m=int(.8*SR); u=np.arange(m)/SR; pon(t+i*1.2,fade((np.sin(2*np.pi*880*u)+np.sin(2*np.pi*1108*u))*(np.sin(2*np.pi*12*u)>0),.02),k.get('vol',.035))
    if q=='quejido': m=int(.75*SR); u=np.arange(m)/SR; f=820+260*np.sin(np.pi*u/.75)-120*u; ph=2*np.pi*np.cumsum(f*(1+.012*np.sin(2*np.pi*11*u)))/SR; pon(t,(np.sin(ph)+.35*np.sin(2*ph)+.12*np.sin(3*ph))*np.sin(np.pi*u/.75)**1.4,k.get('vol',.045))
    if q=='ladrido':
        for i in(0,.33): m=int(.17*SR); u=np.arange(m)/SR; ph=2*np.pi*np.cumsum(520-1500*(u-.05)**2*20-900*u)/SR; pon(t+i,(np.tanh(3*np.sin(ph))+.6*bp(R.standard_normal(m),500,2600))*np.sin(np.pi*u/.17)**.7,k.get('vol',.09))
    if q=='barrido': m=int(.7*SR); u=np.arange(m)/SR; pon(max(0,t-.35),bp(R.standard_normal(m),400,5000)*np.sin(np.pi*u/.7)**2,.05)
for pl,dt,q,k in PR.EVENTOS: suena(q,I[pl]+dt,**k)
x=np.tanh((v[:NT]+amb)*1.3/.86)*.86; x[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None]; sf.write('mix.wav',x,SR)
subprocess.run('ffmpeg -y -loglevel error -framerate '+str(FPS)+' -i o/%04d.png -i mix.wav -map 0:v -map 1:a -r 24 -c:v libx264 -crf 19 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart '+PR.SALIDA+'',shell=True,check=True); print('LISTO',z,FIN)

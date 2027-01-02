# python3 reel.py LUGAR test|all MUESTRAS ANCHO [planos,separados] [momento 0-1 para test]
import sys; ARG=list(sys.argv); SET=ARG[1]; what=ARG[2]; spp=int(ARG[3]); W=int(ARG[4])
from base import *; ajusta(spp,W,W*16//9)
import proyecto as PR, elenco
_p=PR.personajes(chars); E={n:_p[n]() for n in PR.ELENCO[SET]}
import os,json,numpy as np,soundfile as sf,sets,consulta as con
area=world.area; D=PROY+'/'; FPS=getattr(PR,'FPS',12); P=[p for p in json.load(open(D+'plan.json')) if p['set']==SET]
MJ=RO=DO=RI=None
globals().update(E)   # cada personaje queda como variable con su clave
ss=lambda x:max(0,min(1,x))**2*(3-2*max(0,min(1,x))); mix=lambda a,b,k:a+(b-a)*k
def bl(t,*ats): return max([0]+[max(0,1-abs(t-a)/.13) for a in ats])
def voz(p,t,q):
    m=0
    for a in p['audio']:
        if a['quien']!=q: continue
        if a['clip'] not in _w: _w[a['clip']]=sf.read(D+'r/'+a['clip']+'.wav')
        x,r=_w[a['clip']]; u=t-a['t0']; i=int((u-.03)*r); j=int((u+.05)*r)
        if j>0 and i<len(x): e=float(np.sqrt((x[max(0,i):j]**2).mean())); m=max(m,min(1,e/(np.percentile(abs(x),97)*.8))**1.2)
    return m
_w={}
EMO=dict(triste=(11,.004,-24),feliz=(0,.012,-40),frio=(-7,-.003,-20),sorp=(3,.020,-46),amor=(4,.012,-35),dolor=(15,.010,-30),risa=(2,.016,-24),pena=(8,.006,-30),susto=(6,.022,-50),furia=(-13,-.004,-37))
def cara(C,emo,talk=0,look=(0,0),head=(0,0,0),blink=0,cierre=None,sonrisa=.35):
    r,z,l=EMO[emo]; tr=emo in('triste','dolor')
    m=mix(.18,1.45,talk) if emo not in('feliz','amor','risa') else mix(sonrisa,1.5,talk)
    if tr and talk<.25: m=-.35
    if emo=='furia': m=-mix(.40,1.45,talk)
    if emo=='susto': m=-1.25
    chars.pose(C,{},look=look,lid=min(30,l+66*blink) if blink else l,mouth=m,headrot=head)
    if emo=='susto': C['mouth'].scale.x=.62
    if emo=='furia': C['mouth'].scale.x=.92
    for i,b in enumerate(C['brows']): b.rotation_euler.y=R(r if i==0 else -r); b.location.z=z
def brazos(C,d):
    for s,v in d.items():
        for o,e in zip(C['arm%+d'%s],v): o.rotation_euler=[R(a) for a in e]
def de_pie(C):
    if 'regazo' in C and not C['regazo'].hide_render: C['falda'].hide_render=False; C['regazo'].hide_render=True
def para(C,x,y,rz,z=0): de_pie(C); C['root'].location=(x,y,z); C['root'].rotation_euler=(0,0,R(rz)); C['hip'].rotation_euler=(0,0,0); C['torso'].rotation_euler=(0,0,0)
def camina(C,t,paso=1.0,amp=24,fem=False,fase=0,brz=True):
    ph=t*2*math.pi*paso+fase
    for s,k in((0,'leg+1'),(math.pi,'leg-1')): C[k][0].rotation_euler=(R(-amp*math.sin(ph+s)),0,0); C[k][1].rotation_euler=(R(amp*1.25*max(0,math.cos(ph+s))),0,0)
    C['root'].location.z=.012*abs(math.cos(ph))-.012
    if 'skirt' in C: C['skirt'].rotation_euler.x=R(4*math.sin(ph))
    if brz: brazos(C,{1:((18*math.sin(ph),-8,0),(-20,0,0),(0,0,0)),-1:((-18*math.sin(ph),8,0),(-20,0,0),(0,0,0))})
def quieto(C):
    for k in('leg+1','leg-1'): C[k][0].rotation_euler=(0,0,0); C[k][1].rotation_euler=(0,0,0)
def sienta(C,x,y,rz,z):
    e=C['root'].scale.z if not C.get('nino') else 1; para(C,x,y,rz,z-(.84 if 'skirt' in C else .86)*e)
    if 'regazo' in C and 'falda_novia' not in C: C['falda'].hide_render=True; C['regazo'].hide_render=False
    for s in('+1','-1'): l,k=C['leg'+s]; l.rotation_euler=(R(-84),0,R(-4 if s=='+1' else 4)); k.rotation_euler=(R(80),0,0)
def respira(C,t,f=0): C['torso'].location.z=.004*math.sin(t*2.3+f)
def lagrima(C):
    pr=chars.Proj(C['skinhead']); G=C['skinhead'].parent; m=mat('lagr',(.80,.92,1),.03,coat=1,emit=.15); o=[]
    for s in(1,-1):
        d=ell((0,0,0),(.0085,.006,.013),m,G,seg=12); t=tube([pr(s*.072,z,.0) for z in(-.035,-.055,-.075,-.095,-.115)],[.003,.004,.0045,.004,.003],m,G); o.append((s,d,t))
        e=C['eyes'][0 if s>0 else 1].parent; w=ell((0,-.0425,-.0215),(.021,.005,.0032),m,e,seg=16); o[-1]+=(w,)
    def pon(k,agua=1):
        for s,d,t,w in o:
            z=mix(-.035,-.118,k); d.location=pr(s*.072,z,.003); d.hide_render=t.hide_render=k<=0; t.data.bevel_factor_end=max(.02,k); w.hide_render=not agua
    pon(0,0); return pon
def mano_libre(skin,manga=None,r=.036):
    M=empty('ml'); chars.hand(M,skin,1); blend([tube([(0,0,.02),(0,0,.14),(0,0,.34)],[r*.72,r*.98,r*1.08])],.008,4,skin,M)
    if manga: blend([tube([(0,0,.17),(0,0,.30),(0,0,.75)],[.062,.066,.075])],.010,4,manga,M)
    return M
def apunta(M,p,d,arr=Vector((0,0,1))):
    M.location=p; M.rotation_mode='QUATERNION'; M.rotation_quaternion=Vector(d).to_track_quat('-Z','X')
def flores(n=7,parent=None):
    F=empty('ramo',(0,0,0),parent); random.seed(3); tl=mat('tallo',(.05,.24,.07),.6); cs=[mat('r%d'%i,c,.5) for i,c in enumerate(((.72,.015,.03),(.85,.10,.18),(.92,.80,.72)))]
    for i in range(n):
        a=i*2.4; q=.016*math.sqrt(i); d=Vector((q*2.2*math.cos(a),q*2.2*math.sin(a),.26+.03*random.random())); tube([(d.x*.2,d.y*.2,-.10),d],.0045,tl,F); c=cs[i%3]; ell(d,(.030,.030,.028),c,F,seg=14)
        for k in range(5): b=k*2*math.pi/5; ell(d+Vector((.020*math.cos(b),.020*math.sin(b),.006)),(.018,.018,.021),c,F,seg=10)
    n=18; vs=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z+(.018*(i%2) if z>.1 else 0)) for r,z in((.018,-.07),(.095,.19)) for i in range(n)]; me=bpy.data.meshes.new('pa'); me.from_pydata(vs,[],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]); link(bpy.data.objects.new('pa',me),F,mat('papelr',(.86,.78,.62),.8)); return F
def cam(l,t,f,fs=None): shot(l,t,f,fs)
exec(open(D+'planos_'+SET+'.py').read())
def frame(p,t): FN[p['id']](p,t,t/p['dur'],lambda q:voz(p,t,q))
if what=='test':
    sel=ARG[5].split(',') if len(ARG)>5 else [p['id'] for p in P]
    for p in P:
        if p['id'] in sel: frame(p,p['dur']*(float(ARG[6]) if len(ARG)>6 else .55)); render(D+f"t_{p['id']}.png")
else:
    os.makedirs(D+'f',exist_ok=True)
    LISTA=set(open(os.environ['LISTA']).read().split()) if 'LISTA' in os.environ else None
    for p in P:
        if len(ARG)>5 and p['id'] not in ARG[5].split(','): continue
        for i in range(round(p['dur']*FPS)):
            q=D+f"f/{p['id']}_{i:03d}.png"
            if LISTA is not None and os.path.basename(q)[:-4] not in LISTA: continue
            if not os.path.exists(q): frame(p,i/FPS); render(q)

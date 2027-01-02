# Utileria para historias de colmado y calle: mesas, sillas, vasos, billetes, celular, carrito de cafe, banco, pan, letrero
from lib import *
import os
PB=os.path.join(os.path.dirname(os.path.abspath(__file__)),'Poppins-Bold.ttf')
def _txt(s,size,m,loc,rot,parent,font=PB,ext=.0006):
    import sets; return sets.texto(s,size,m,loc,rot,ext,font,parent)
def silla_pl(x=0,y=0,rz=0,col=(.85,.83,.78),n='sb'):
    """silla plastica de colmado; mira a -Y, asiento z=.43"""
    S=empty('silla',(x,y,0)); S.rotation_euler.z=R(rz); m=mat('pl'+n,col,.35,coat=.2)
    box((0,0,.42),(.42,.42,.035),m,S,.015)
    for i in range(5): box((-.15+i*.075,.215,.66),(.045,.025,.42),m,S,.008,(-8,0,0))
    box((0,.245,.86),(.42,.035,.07),m,S,.015,(-8,0,0))
    for a in(1,-1):
        for b in(1,-1): tube([(a*.18,b*.18,.42),(a*.21,b*.21,0)],[.022,.016],m,S)
    return S
def mesa_pl(x=0,y=0,col=(.75,.05,.04),n='mr',r=.36,h=.70):
    M=empty('mesa',(x,y,0)); m=mat('ms'+n,col,.35,coat=.3); ell((0,0,h),(r,r,.022),m,M,seg=48); tube([(r*.97*math.cos(a),r*.97*math.sin(a),h) for a in [i*math.pi/8 for i in range(16)]],.018,m,M,True); tube([(0,0,h),(0,0,.03)],.035,m,M)
    for i in range(4): a=math.pi/4+i*math.pi/2; tube([(0,0,.10),(.26*math.cos(a),.26*math.sin(a),.015)],[.028,.018],m,M)
    return M
def vidrio(n,c,al=.35):
    m=bpy.data.materials.get(n)
    if m: return m
    m=mat(n,c,.05,coat=1); m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=al; return m
def vaso(lleno=.6,parent=None):
    V=empty('vaso',(0,0,0),parent); tube([(0,0,0),(0,0,.10)],[.030,.036],vidrio('vid',(.85,.93,1),.16),V)
    if lleno: tube([(0,0,.006),(0,0,.095*lleno)],[.027,.031],mat('ron',(.62,.24,.03),.1,emit=.25),V)
    return V
def botella(c=(.05,.30,.08),n='v',parent=None):
    B=empty('bot',(0,0,0),parent); tube([(0,0,0),(0,0,.15),(0,0,.20),(0,0,.29)],[.038,.038,.016,.014],mat('bo'+n,c,.12,coat=1),B); tube([(0,0,.05),(0,0,.12)],.0390,mat('etq',(.90,.82,.60),.7),B); tube([(0,0,.285),(0,0,.30)],.016,mat('tapa',(.8,.6,.15),.3,metal=1),B); return B
def billetes(n=5,parent=None):
    F=empty('bil',(0,0,0),parent); ms=[mat('bi%d'%i,c,.8) for i,c in enumerate(((.25,.52,.30),(.55,.42,.20),(.30,.42,.60)))]; w=mat('biw',(.86,.86,.74),.8)
    for i in range(n):
        q=empty('b',(0,0,0),F); q.rotation_euler=(0,R((i-(n-1)/2)*13),0); box((0,-.0022*i,.085),(.066,.0012,.150),ms[i%3],q); box((0,-.0022*i-.0008,.085),(.030,.0012,.060),w,q)
    return F
def celular(nombre='RAMÓN',vivo=True):
    """pantalla hacia -Y local, centro en el origen"""
    C=empty('cel'); box((0,0,0),(.078,.010,.158),mat('celm',(.012,.012,.016),.2,coat=1),C,.008); s=empty('pant',(0,-.0056,0),C)
    box((0,0,0),(.070,.001,.146),mat('celp',(.03,.09,.20),.3,emit=1.6),s)
    _txt(nombre,.0155,mat('celt',(1,1,1),emit=3),(0,-.001,.036),(90,0,0),s); _txt('llamando...',.0085,mat('celt2',(.7,.8,1),emit=2),(0,-.001,.020),(90,0,0),s)
    for x,c in((-.018,(.85,.04,.04)),(.018,(.04,.70,.16))): ell((x,-.001,-.042),(.0105,.0015,.0105),mat('cb%d'%(x>0),c,emit=2.2),s,seg=16)
    C['pantalla']=s.name; return C
def llave():
    K=empty('llave'); g=mat('oro',(.85,.55,.12),.2,metal=1); tube([(.022*math.cos(a),0,.022*math.sin(a)) for a in [i*math.pi/5 for i in range(10)]],.0035,g,K,True); box((0,0,-.045),(.030,.012,.045),mat('llp',(.012,.012,.016),.3),K,.004); tube([(0,0,-.065),(0,0,-.115)],.0052,mat('met',(.45,.46,.48),.3,metal=1),K); return K
def letrero(txt='SE VENDE',w=.95):
    L=empty('letr'); box((0,0,1.0),(w,.03,.42),mat('lb',(.92,.90,.84),.7),L,.01); box((0,.02,.5),(.06,.04,1.0),mat('wood',(.26,.12,.05),.55),L); _txt(txt,.155,mat('lrojo',(.70,.03,.03),.6),(0,-.017,1.0),(90,0,0),L,ext=.002); return L
def carrito():
    """carrito de cafe; frente a -Y"""
    K=empty('carr'); v=mat('cverde',(.02,.32,.26),.45,coat=.3); c=mat('crema',(.88,.78,.56),.6); w=mat('wood',(.26,.12,.05),.55); g=mat('gom',(.015,.015,.015),.85); mt=mat('met',(.45,.46,.48),.3,metal=1)
    box((0,0,.62),(1.15,.55,.55),v,K,.03); box((0,0,.92),(1.25,.62,.05),w,K,.01); box((0,-.285,.63),(.78,.02,.30),c,K,.01); _txt('CAFÉ',.22,mat('cmar',(.22,.08,.03),.6),(0,-.298,.63),(90,0,0),K,ext=.003)
    for x in(.40,-.40):
        W=empty('r',(x,-.31,.24),K); tube([(.20*math.cos(a),0,.20*math.sin(a)) for a in [i*math.pi/8 for i in range(16)]],.028,g,W,True)
        for q in range(6): a=q*math.pi/3; tube([(0,0,0),(.19*math.cos(a),0,.19*math.sin(a))],.010,mt,W)
    for x in(-.56,.56): tube([(x,.24,.92),(x,.24,1.98)],.018,mt,K)
    for i in range(8): o=box((-.61+i*.174,.02,2.02),(.174,.86,.02),mat('t%d'%(i%2),((.72,.06,.05),(.92,.88,.80))[i%2],.8),K); o.rotation_euler.x=R(10)
    # greca, termo y vasitos
    tube([(.36,.02,.945),(.36,.02,1.06),(.36,.02,1.10),(.36,.02,1.22)],[.075,.058,.050,.066],mt,K); tube([(.43,.02,1.18),(.48,.02,1.12),(.44,.02,1.02)],.010,mat('blk',(.015,.015,.018),.45),K)
    for i in range(4): tube([(-.40+(i%2)*.09,.0+(i//2)*.09,.945),(-.40+(i%2)*.09,.0+(i//2)*.09,1.03)],[.026,.034],mat('vas',(.93,.90,.84),.6),K)
    return K
def vasito(parent=None):
    V=empty('vst',(0,0,0),parent); tube([(0,0,0),(0,0,.085)],[.026,.034],mat('vas',(.93,.90,.84),.6),V); ell((0,0,.084),(.030,.030,.004),mat('cafe',(.06,.02,.01),.2),V); return V
def banco(x=0,y=0,w=1.7):
    """banco de parque; asiento z=.44, mira a -Y"""
    B=empty('banco',(x,y,0)); m=mat('bmad',(.20,.10,.045),.4); h=mat('hie',(.03,.035,.04),.4,metal=.6)
    for i in range(4): box((0,-.18+i*.12,.42),(w,.10,.035),m,B,.008)
    for i in range(3): box((0,.27+i*.02,.60+i*.13),(w,.03,.10),m,B,.008,(-10,0,0))
    for s in(1,-1): tube([(s*w*.42,-.20,0),(s*w*.42,-.18,.40),(s*w*.42,.20,.40),(s*w*.42,.32,.92)],.022,h,B); tube([(s*w*.42,.20,.40),(s*w*.42,.26,0)],.022,h,B)
    return B
def pan(mitad=0):
    """pan sobao; mitad: 0 entero, 1 o -1 cada pedazo"""
    P=empty('pan'); c=mat('panc',(.62,.33,.10),.6); k=(lambda v:v.x*mitad>-.004) if mitad else None
    ell((0,0,0),(.105,.042,.034),c,P,keep=(lambda v:v.x*mitad>-.05) if mitad else None)
    if mitad:
        random.seed(3+mitad); mi=mat('miga',(.92,.80,.56),.9); [ell((-mitad*.004+random.uniform(-.006,.006),.028*math.cos(i),.021*math.sin(i)),(.012,.013,.012),mi,P,seg=10) for i in range(7)]; ell((0,0,0),(.008,.038,.030),mi,P,seg=16)
    return P
def libreta(nombres):
    """hoja con nombres; devuelve (L, rayas, y de cada nombre)"""
    import sets
    L=empty('lib'); box((0,0,.004),(.36,.50,.010),mat('tapan',(.02,.05,.10),.5),L,.004); box((0,0,.012),(.33,.47,.010),mat('pag',(.90,.84,.70),.75),L,.003); ink=mat('tinta',(.02,.05,.28),.5); red=mat('raya',(.70,.02,.02),.5); R_=[];Y=[]
    for i,n in enumerate(nombres):
        c,f=divmod(i,8); x=-.080+c*.158; y=.185-f*.052; _txt(n,.034,ink,(x,y,.0175),(0,0,0),L,font=sets.PAC,ext=.0002)
        random.seed(i); t=tube([(x-.062+j*.031,y+random.uniform(-.006,.006),.0195) for j in range(5)],.0021,red,L); R_.append(t); Y.append((x,y))
    return L,R_,Y

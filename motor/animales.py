"""Animales: gatos, caballos y aves (el perro esta en perro.py). Miran hacia -Y como los personajes.
    import animales as AN
    MI=AN.crear('gato',color='naranja'); BE=AN.crear('gatito',color='calico'); RE=AN.crear('caballo',color='alazan',silla=True); GA=AN.crear('gallo')
En cada plano: AN.parado(C,x,y,giro) y luego la accion. Todo depende solo de t."""
from lib import *
import perro as DG
from perro import _pelo,_tinte,_s
from mathutils import noise
V=Vector; TAU=2*math.pi; mz=lambda a,b,k:a.lerp(b,max(0,min(1,k)))
_n=[0]
def _id(k): _n[0]+=1; return f'{k}{_n[0]}'
def _ruido(v,k,s=0): return noise.noise(V((v.x*k+s,v.y*k+s*1.7,v.z*k-s)))
def _hueco(o,p,r,rot=(0,0,0),nombre='huecoa'):
    """Hoyito excavado (nariz de los animales)."""
    m=mat(nombre,(.02,.008,.007),.8); o.data.materials.append(m); e=ell(p,r,m,o.parent,rot=rot,seg=18); b=o.modifiers.new('h','BOOLEAN'); b.operation='DIFFERENCE'; b.solver='EXACT'; b.object=e; b.material_mode='TRANSFER'
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me; bpy.data.objects.remove(e)
def _ojos(C,K,x,y,z,er,giro,iris,parp,pupila=(1,1),pest=True,ir=.72):
    C['eyes']=[];C['lids']=[];C['brows']=[]; n=C['n']; pm=mat('parp'+n,tuple(parp),.7); dark=mat('lash',(.012,.007,.006),.4); im=mat('iris'+n,iris,.12,coat=1)
    for s in(1,-1):
        E=empty('eye',(s*x,y,z),K); E.rotation_euler.z=R(s*giro); ell((0,0,0),er,mat('eyew',(.93,.92,.9),.12,coat=1),E); I=empty('iris',(0,0,0),E); C['eyes'].append(I)
        ell((0,-er*.74,0),(er*ir,er*.30,er*ir),im,I); ell((0,-er*.86,0),(er*.46*pupila[0],er*.20,er*.46*pupila[1]),mat('pup',(.005,.004,.004),.1,coat=1),I)
        ell((-er*.2,-er*1.03,er*.26),er*.12,mat('hl',(1,1,1),emit=5),I); ell((er*.2,-er*1.01,-er*.2),er*.06,mat('hl',(1,1,1)),I)
        l=empty('lid',(0,0,0),E); C['lids'].append(l); ell((0,0,0),er*1.10,pm,l,keep=lambda v:v.z>-.02)
        if pest: a=[R(q) for q in range(196,345,14)]; tube([(math.cos(q)*er*1.1,math.sin(q)*er*1.1,-.001) for q in a],[.0006]+[er*.075]*(len(a)-2)+[.0006],dark,l)
        ll=empty('ll',(0,0,0),E); ell((0,0,0),er*1.08,pm,ll,keep=lambda v:v.z<.02); ll.rotation_euler.x=R(34)
def _cejas(C,K,P,pts,rad,c):
    for s in(1,-1): b=empty('brow',(0,0,0),K); C['brows'].append(b); tube([P(s*x,z,-.001) for x,z in pts],rad,mat('cej'+C['n'],tuple(c),.8),b)
# ================= GATOS =================
GATOS=dict(naranja=((.62,.235,.055),(.34,.095,.018),(.86,.72,.54),'raya',(.20,.36,.05)),gris=((.25,.25,.26),(.075,.075,.085),(.72,.71,.69),'raya',(.42,.36,.03)),
 negro=((.022,.020,.024),)*2+((.022,.020,.024),'liso',(.55,.42,.02)),blanco=((.86,.83,.78),)*2+((.90,.88,.84),'liso',(.06,.25,.50)),
 calico=((.86,.82,.75),(.60,.21,.045),(.88,.85,.80),'mancha',(.18,.34,.06)),siames=((.74,.60,.43),(.085,.045,.030),(.80,.68,.52),'puntas',(.05,.22,.55)),
 pinto=((.028,.026,.030),(.028,.026,.030),(.88,.86,.82),'botas',(.22,.42,.05)))
def gato(color='naranja',cria=False,mojado=False,collar=None):
    if color not in GATOS: raise ValueError('Gato: '+', '.join(GATOS))
    c1,c2,c3,pat,iris=GATOS[color]; q=.55 if mojado else 1; A,O,B=(V(c)*q for c in(c1,c2,c3)); n=_id('gato'); C={'n':n,'tipo':'gato','esc':.40 if cria else .58}; pl=_pelo('pelo'+n,mojado); NE=V((.03,.025,.025))*q
    def tono(v,parte):
        if pat=='raya':
            k=_s(.25,.75,.5+.5*math.sin((v.y if parte in('t','k') else v.z)*(62 if parte=='t' else 95 if parte!='k' else 0)+3.2*_ruido(v,9)+(v.x*0))); 
            if parte=='k': k=_s(.35,.8,.5+.5*math.sin(abs(v.x)*150))*_s(.045,.075,v.z)+_s(.35,.8,.5+.5*math.sin(v.z*120))*_s(.070,.090,abs(v.x))
            return mz(A,O,.85*min(1,k))
        if pat=='mancha': a=_ruido(v,7.5,3.1+ord(parte)); b=_ruido(v,7.5,9.4+ord(parte)); return mz(mz(A,O,_s(.06,.11,a)),NE,_s(.12,.17,b))
        if pat=='puntas': return mz(A,O,{'t':0,'p':_s(-.02,-.14,v.z),'c':1,'o':1,'k':_s(-.045,-.080,v.y)*_s(.085,.045,abs(v.x))}[parte])
        return A
    C['root']=empty('G'); T=C['cuerpo']=empty('cuerpo',(0,.22,.44),C['root'])
    t=blend([ell((0,0,0),(.090,.120,.104)),ell((0,-.16,-.004),(.088,.17,.098)),ell((0,-.36,-.008),(.090,.125,.110)),tube([(0,.02,0),(0,-.2,.004),(0,-.38,0)],[.090,.092,.098]),tube([(0,-.39,.03),(0,-.465,.09),(0,-.51,.17)],[.088,.074,.066])],.009,14,pl,T)
    _tinte(t,lambda v:mz(tono(v,'t'),B,0 if pat in('liso','puntas') else max(_s(-.05,-.095,v.z)*.9,_s(-.44,-.50,v.y)*_s(.13,.05,v.z)*_s(.075,.04,abs(v.x)))))
    N=C['cuello']=empty('cuello',(0,-.505,.165),T); H=C['head']=empty('head',(0,0,0),N); K=C['cab']=empty('hg',(0,-.02,.070),H)
    h=blend([ell((0,.005,.020),(.116,.100,.098)),ell((.056,-.036,-.024),(.056,.050,.046)),ell((-.056,-.036,-.024),(.056,.050,.046)),ell((.021,-.088,-.034),(.031,.032,.025)),ell((-.021,-.088,-.034),(.031,.032,.025)),tube([(0,-.07,.03),(0,-.103,-.010)],[.024,.017]),tube([(0,.03,-.02),(0,.03,-.08)],[.080,.068])],.0055,7,pl,K)
    _tinte(h,lambda v:mz(tono(v,'k'),B,0 if pat in('liso','puntas') else max(_s(-.082,-.105,v.y)*_s(.02,0,v.z),_s(-.03,-.055,v.z)*_s(.0,-.05,v.y),_s(.020,.006,abs(v.x)-.25*max(0,.05-v.z))*_s(.075,.02,v.z)*_s(-.03,-.07,v.y)*(pat!='raya'))))
    P=Proj(h); C['piel']=h; ros=mat('narizg',(.72,.24,.24),.35,coat=.4) if color not in('negro','siames') else mat('narizg2',(.05,.03,.03),.3,coat=.5)
    y=P(0,-.012).y; blend([ell((0,y-.001,-.010),(.0145,.008,.0075)),ell((0,y-.001,-.017),(.007,.007,.007))],.002,3,ros,K)
    for s in(1,-1): ell((s*.0062,y-.0082,-.0135),(.0030,.0018,.0022),mat('huecoa',(.02,.008,.007),.8),K,seg=10)
    lb=mat('bocag'+n,tuple(NE if color!='negro' else V((.16,.07,.07))),.7); tube([P(0,-.020,.001),P(0,-.032,.001)],.0015,lb,K)
    for s in(1,-1): tube([P(s*x,z,.0008) for x,z in((0,-.032),(.012,-.041),(.026,-.040),(.036,-.033))],[.0015,.0018,.0016,.0005],lb,K)
    J=C['boca']=empty('jaw',(0,-.055,-.052),K); j=blend([tube([(0,.01,0),(0,-.022,-.004),(0,-.040,-.002)],[.026,.022,.014])],.004,4,pl,J); _tinte(j,lambda v:B if pat!='puntas' else O); ell((0,-.020,.013),(.019,.024,.007),mat('bocain',(.10,.012,.015),.6),J)
    L=C['lengua']=empty('lengua',(0,-.022,.017),J); ell((0,-.006,.002),(.012,.018,.004),mat('leng',(.72,.13,.15),.3,coat=.4),L)
    _ojos(C,K,.049,-.062,.026,.037,11,iris,A*.75 if color!='siames' else O,(.42,1.35),ir=.86); _cejas(C,K,P,((.030,.075),(.048,.083),(.068,.076)),[.002,.0042,.0015],B if color!='blanco' else A*.7)
    bi=mat('bigote',(.92,.90,.86),.5); ro=mat('orejag'+n,(.66,.30,.27) if color!='negro' else (.16,.07,.07),.7)
    for s in(1,-1):
        for i,(z,dz) in enumerate(((-.026,.020),(-.034,.002),(-.041,-.016))): a=P(s*.036,z); tube([a,a+V((s*.055,-.012,dz*.8)),a+V((s*.115,.006,dz*1.5-.010))],[.0014,.0011,.0003],bi,K)
        e=empty('ear',(s*.066,.006,.088),K); C['oreja%+d'%s]=e
        o=blend([tube([(0,0,-.022),(s*.008,0,.022),(s*.017,0,.074)],[.043,.031,.006])],.004,3,pl,e); o.scale=(1,.52,1); _tinte(o,lambda v:tono(v,'o') if pat!='raya' else mz(A,O,_s(.045,.07,v.z))); tube([(s*.001,-.0145,-.004),(s*.008,-.0125,.022),(s*.0145,-.0065,.052)],[.021,.016,.003],ro,e).scale=(1,.62,1)
    if collar: import ropa; cm=mat('collar'+n,ropa.col(collar),.5); tube([(.076*math.cos(a),-.500+.076*math.sin(a),.150+.020*math.sin(a)) for a in [i*TAU/12 for i in range(12)]],.0105,cm,T,True); ell((0,-.588,.118),.019,mat('chapa',(.85,.62,.2),.25,metal=1),T)
    bota=lambda v,z:mz(tono(v,'p'),B,_s(z,z-.05,v.z) if pat in('botas','mancha','raya') and color!='gris' else 0); pt=B if pat in('botas','mancha','raya') and color!='gris' else (O if pat=='puntas' else A)
    for s in(1,-1):
        F=empty('pd',(s*.056,-.385,-.045),T); f=empty('pdr',(0,0,-.19),F); C['del%+d'%s]=(F,f)
        _tinte(blend([ell((0,0,.015),(.036,.052,.070)),tube([(0,0,0),(0,.004,-.10),(0,0,-.19)],[.041,.034,.029])],.006,4,pl,F),lambda v:tono(v,'p') if pat!='puntas' else A)
        _tinte(blend([ell((0,0,0),.029),tube([(0,0,0),(0,0,-.09),(0,0,-.165)],[.029,.026,.027]),ell((0,0,-.165),.027)],.0048,3,pl,f),lambda v:bota(v,-.06)); m=empty('mano',(0,0,-.165),f); C['mano%+d'%s]=m
        _tinte(blend([ell((0,0,0),.026),ell((0,-.012,-.018),(.034,.042,.022))]+[ell((x,-.043,-.022),(.0125,.015,.015)) for x in(-.020,0,.020)],.0048,3,pl,m),lambda v:pt)
        F=empty('pt',(s*.056,.02,-.03),T); f=empty('ptr',(0,0,-.19),F); C['tra%+d'%s]=(F,f)
        _tinte(blend([ell((0,0,-.015),(.048,.084,.094)),tube([(0,0,-.03),(0,-.012,-.12),(0,0,-.19)],[.054,.044,.031])],.006,5,pl,F),lambda v:tono(v,'p') if pat!='puntas' else A)
        _tinte(blend([ell((0,0,0),.031),tube([(0,0,0),(0,.028,-.095),(0,.012,-.180)],[.031,.025,.025]),ell((0,.012,-.180),.026)],.0048,3,pl,f),lambda v:bota(v,-.07)); m=empty('pie',(0,.012,-.180),f); C['pie%+d'%s]=m
        _tinte(blend([ell((0,0,0),.026),ell((0,-.016,-.018),(.034,.044,.022))]+[ell((x,-.048,-.022),(.0125,.015,.015)) for x in(-.020,0,.020)],.0048,3,pl,m),lambda v:pt)
    c=C['cola']=empty('cola',(0,.100,.045),T); c2_=C['cola2']=empty('cola2',(0,.105,.115),c)
    _tinte(blend([tube([(0,-.02,-.01),(0,.055,.020),(0,.105,.115)],[.030,.027,.025]),ell((0,.105,.115),.025)],.005,3,pl,c),lambda v:tono(v,'c'))
    _tinte(blend([ell((0,0,0),.025),tube([(0,0,0),(0,.020,.105),(0,.008,.200),(0,.045,.285)],[.025,.025,.024,.015])],.005,3,pl,c2_),lambda v:mz(tono(v,'c'),B if pat in('raya','botas') and color!='gris' else tono(v,'c'),_s(.21,.25,v.z)))
    C['root'].scale=(C['esc'],)*3; K.scale=(1.55 if cria else 1.22,)*3; cara(C); return C
# ================= CABALLOS =================
CABALLOS=dict(alazan=((.33,.105,.028),(.70,.43,.17),'liso'),bayo=((.27,.10,.034),(.014,.010,.009),'puntas'),negro=((.020,.017,.017),(.010,.008,.009),'liso'),blanco=((.80,.77,.71),(.78,.75,.69),'liso'),
 tordo=((.42,.42,.43),(.10,.10,.11),'moteado'),pinto=((.30,.095,.030),(.80,.75,.66),'mancha'),palomino=((.66,.37,.12),(.86,.76,.58),'liso'))
def caballo(color='alazan',cria=False,silla=False,riendas=None,lucero=True,mojado=False):
    if color not in CABALLOS: raise ValueError('Caballo: '+', '.join(CABALLOS))
    c1,c2,pat=CABALLOS[color]; q=.6 if mojado else 1; A,M=V(c1)*q,V(c2)*q; W=V((.84,.80,.73))*q; NE=V((.022,.017,.016)); n=_id('cab'); C={'n':n,'tipo':'caballo','esc':.60 if cria else 1.}; pl=_pelo('pelo'+n,mojado); cr=mat('crin'+n,tuple(M),.55); riendas=silla if riendas is None else riendas
    def tono(v,s=0):
        if pat=='mancha': return mz(A,W,_s(-.02,.04,_ruido(v,2.6,4.2+s)))
        if pat=='moteado': return mz(A,W,.75*_s(.02,.28,_ruido(v,17,s)))
        return A
    C['root']=empty('H'); T=C['cuerpo']=empty('cuerpo',(0,.42,1.00),C['root'])
    t=blend([ell((0,.02,.02),(.225,.290,.245)),ell((0,-.36,-.035),(.232,.40,.235)),ell((0,-.76,-.005),(.205,.250,.262)),tube([(0,.05,.03),(0,-.40,.0),(0,-.78,.06)],[.215,.212,.205]),tube([(0,-.74,.08),(0,-.92,.20)],[.20,.155])],.018,12,pl,T); _tinte(t,lambda v:tono(v)); C['lomo']=t
    N=C['cuello']=empty('cuello',(0,-.84,.12),T); o=blend([ell((0,.0,.0),(.155,.17,.18)),tube([(0,.0,-.02),(0,-.13,.20),(0,-.25,.45),(0,-.29,.54)],[.165,.130,.100,.085])],.013,8,pl,N); _tinte(o,lambda v:tono(v,2))
    H=C['head']=empty('head',(0,-.285,.535),N); K=C['cab']=empty('hg',(0,0,0),H)
    h=blend([ell((0,.0,.01),(.108,.125,.118)),tube([(0,-.03,.0),(0,-.17,-.085),(0,-.31,-.180)],[.100,.080,.068]),ell((0,-.335,-.200),(.080,.085,.072)),ell((.050,-.050,-.065),(.052,.100,.082)),ell((-.050,-.050,-.065),(.052,.100,.082)),ell((.036,-.375,-.185),(.036,.036,.036)),ell((-.036,-.375,-.185),(.036,.036,.036))],.0085,7,pl,K)
    oh=V((.10,.085,.08)) if color in('blanco','tordo','palomino') else NE*1.8
    def ch(v): b=mz(tono(v,1),oh,_s(-.285,-.345,v.y)*.85); return mz(b,W,_s(.040,.022,abs(v.x)+.10*max(0,-.05-v.y)*0)*_s(-.055,-.12,v.y)*_s(-.385,-.34,v.y)*_s(-.30,-.20,v.z+.55*(v.y+.1))) if lucero and color not in('blanco','tordo') else b
    _tinte(h,ch); P=Proj(h); C['piel']=h
    for s in(1,-1): p=P(s*.040,-.178); _hueco(h,(s*.041,p.y+.004,-.180),(.0125,.020,.019),(20,0,s*-24))
    J=C['boca']=empty('jaw',(0,-.16,-.175),K); j=blend([tube([(0,.03,.0),(0,-.09,-.055),(0,-.185,-.092)],[.050,.044,.036]),ell((0,-.185,-.090),(.050,.044,.032))],.008,5,pl,J); _tinte(j,lambda v:mz(tono(v,1),oh,_s(-.08,-.15,v.y)*.85))
    ell((0,-.140,-.050),(.022,.044,.009),mat('bocain',(.10,.012,.015),.6),J).rotation_euler.x=R(26); d=mat('teeth',(.95,.93,.88),.2); box((0,-.198,-.057),(.052,.014,.020),d,J,.005); box((0,-.362,-.250),(.056,.014,.022),d,K,.005)
    L=C['lengua']=empty('lengua',(0,-.15,-.03),J); ell((0,0,0),(.024,.045,.008),mat('leng',(.72,.13,.15),.3,coat=.4),L).rotation_euler.x=R(26)
    _ojos(C,K,.078,-.082,.030,.043,34,(.12,.045,.014) if color!='blanco' else (.10,.20,.34),A*.62 if color!='negro' else A*1.6,(1.35,.95),ir=.84); _cejas(C,K,P,((.045,.088),(.066,.092),(.086,.080)),[.005,.0085,.004],mz(A,NE,.45) if color not in('negro',) else V((.09,.08,.08)))
    for s in(1,-1):
        e=empty('ear',(s*.062,.030,.100),K); C['oreja%+d'%s]=e; o=blend([tube([(0,0,-.02),(s*.006,-.002,.045),(s*.002,-.008,.105),(-s*.004,-.012,.145)],[.030,.034,.024,.005])],.0055,3,pl,e); o.scale=(1,.62,1); _tinte(o,lambda v:tono(v,1)); tube([(s*.003,-.016,.012),(s*.005,-.0185,.055),(0,-.016,.105)],[.013,.017,.004],mat('orejac'+n,tuple(mz(A,NE,.6)),.8),e)
    random.seed(4); o=[]   # crin
    for i in range(26):
        u=i/25; lm=((.115,.035),(.070,.12),(-.010,.25),(-.105,.40),(-.175,.52)); j=min(3,int(u*4)); b=V((0,*lm[j])).lerp(V((0,*lm[j+1])),u*4-j); w=.13+.05*random.random(); s=1
        o.append(tube([b+V((-.012,-.02,.0)),b+V((.045,.018,.030)),b+V((.125-.035*u,.020,-.05)),b+V((.150-.045*u,.015+.02*random.random(),-.08-w))],[.022,.028,.025,.006]))
    blend(o,.0085,1,cr,N); o=[]
    for i in range(7): x=(i-3)*.013; o.append(tube([(x*.6,.045,.118),(x*1.1,-.055,.142),(x*1.5+.006,-.115,.085),(x*1.7+.012,-.135,.030-.012*(i%3))],[.016,.021,.017,.004]))
    blend(o,.0065,1,cr,K)
    for s in(1,-1):
        F=empty('pd',(s*.118,-.76,-.10),T); f=empty('pdr',(0,0,-.40),F); C['del%+d'%s]=(F,f); _tinte(blend([ell((0,0,.02),(.085,.130,.170)),tube([(0,0,0),(0,.0,-.20),(0,0,-.40)],[.090,.066,.052]),ell((0,0,-.40),.055)],.011,5,pl,F),lambda v:tono(v,3))
        F=empty('pt',(s*.118,.02,-.08),T); g=empty('ptr',(0,.07,-.42),F); C['tra%+d'%s]=(F,g); _tinte(blend([ell((0,.0,-.03),(.105,.190,.200)),tube([(0,-.02,-.05),(0,.0,-.24),(0,.07,-.42)],[.120,.086,.052]),ell((0,.07,-.42),.053)],.011,6,pl,F),lambda v:tono(v,3))
        for k,par,y2,lar in(('mano',f,.0,.38),('pie',g,-.045,.38)):
            media=(s==1 or k=='pie') and lucero and pat!='puntas' and color!='negro'
            _tinte(blend([ell((0,0,0),.053),tube([(0,0,0),(0,y2*.5,-.19),(0,y2,-lar)],[.050,.036,.042]),ell((0,y2,-lar),.043)],.009,3,pl,par),lambda v,m=media:mz(mz(tono(v,5),NE,_s(-.02,-.14,v.z) if pat=='puntas' else 0),W,_s(-.22,-.27,v.z) if m else 0))
            m=empty(k,(0,y2,-lar),par); C[k+'%+d'%s]=m; _tinte(blend([ell((0,0,0),.042),tube([(0,0,0),(0,-.022,-.050)],[.041,.046])],.008,2,pl,m),lambda v,m=media:W if m else (NE if pat=='puntas' else A)); tube([(0,-.022,-.045),(0,-.034,-.118)],[.050,.066],mat('casco'+('c' if color in('blanco','palomino') else ''),(.045,.032,.026) if color not in('blanco','palomino') else (.20,.14,.09),.4),m)
    c=C['cola']=empty('cola',(0,.285,.115),T); random.seed(2); o=[tube([(0,-.03,-.01),(0,.055,.015),(0,.095,-.10)],[.036,.040,.040])]
    for i in range(18): a=i*2.4; r=.052*math.sqrt(i/18); x,y=r*math.cos(a),r*math.sin(a); o.append(tube([(x*.3,.03,.01),(x*.8,.090+y*.4,-.05),(x*1.25,.125+y,-.28),(x*1.1,.105+y,-.50),(x*.5,.075+y*.6,-.66-.07*random.random())],[.016,.022,.026,.022,.005]))
    blend(o,.0095,1,cr,c)
    if silla:
        cu=mat('cuerosilla',(.20,.065,.020),.38,coat=.3); mt=mat('manta'+n,(.52,.03,.035),.9); me=mat('hebilla',(.70,.70,.72),.25,metal=1)
        tr=BVHTree.FromPolygons([v.co for v in t.data.vertices],[p.vertices for p in t.data.polygons])
        def pan(y0,y1,a0,off,m,g):
            na,ny=30,10; vs=[]
            for j in range(ny):
                y=y0+(y1-y0)*j/(ny-1)
                for i in range(na): a=R(90-a0+2*a0*i/(na-1)); d=V((math.cos(a),0,math.sin(a))); hh=tr.ray_cast(V((0,y,0))+d*.7,-d); vs.append(hh[0]+hh[1]*off if hh[0] else d*.2+V((0,y,0)))
            me_=bpy.data.meshes.new('mo'); me_.from_pydata(vs,[],[(j*na+i,j*na+i+1,(j+1)*na+i+1,(j+1)*na+i) for j in range(ny-1) for i in range(na-1)]); [setattr(p,'use_smooth',True) for p in me_.polygons]; ob=link(bpy.data.objects.new('mo',me_),T,m); so=ob.modifiers.new('s','SOLIDIFY'); so.thickness=g; so.offset=0
        pan(-.66,-.14,78,.014,mt,.014); pan(-.58,-.22,62,.028,cu,.018); zt=tr.ray_cast(V((0,-.4,1)),V((0,0,-1)))[0].z
        blend([ell((0,-.38,zt+.030),(.130,.170,.035)),ell((0,-.225,zt+.075),(.125,.035,.060)),ell((0,-.545,zt+.065),(.080,.035,.045)),tube([(0,-.555,zt+.08),(0,-.580,zt+.145)],[.022,.018]),ell((0,-.585,zt+.150),(.032,.032,.016))],.009,4,cu,T); C['asiento']=V((0,-.375,zt+.055))
        for s in(1,-1): tube([(s*.190,-.40,zt-.05),(s*.275,-.42,-.10),(s*.285,-.43,-.36)],.012,cu,T); tube([(s*.285+.055*math.cos(a),-.43,-.42+.060*math.sin(a)) for a in [i*TAU/8 for i in range(8)]],.009,me,T,True)
        pts=[]
        for i in range(24): a=i*TAU/24; d=V((math.cos(a),0,math.sin(a))); hh=tr.ray_cast(V((0,-.56,0))+d*.7,-d); pts.append(hh[0]+d*.006)
        tube(pts,.014,cu,T,True)
    else: C['asiento']=V((0,-.375,.215))
    if riendas:
        cu=mat('cuerosilla',(.20,.065,.020),.38,coat=.3); hv=BVHTree.FromPolygons([v.co for v in h.data.vertices],[p.vertices for p in h.data.polygons])
        def aro(c0,nrm,r=.0075):
            nrm=V(nrm).normalized(); u=V((1,0,0)); w=nrm.cross(u); pts=[]
            for i in range(20): a=i*TAU/20; d=u*math.cos(a)+w*math.sin(a); x=hv.ray_cast(V(c0)+d*.35,-d); pts.append((x[0]+d*.005) if x[0] else V(c0)+d*.1)
            tube(pts,r,cu,K,True)
        aro((0,-.215,-.115),(0,-1,-.66)); aro((0,.025,-.01),(0,-1,.35))
        for s in(1,-1): tube([(s*.105,.02,-.02),(s*.108,-.07,-.075),(s*.082,-.20,-.125)],.0065,cu,K); tube([(s*.085,-.235,-.150),(s*.150,.02,-.20),(s*.135,.30,-.36),(s*.05,.42,-.30)],.006,cu,K)
    C['root'].scale=(C['esc'],)*3
    K.scale=(1.36 if cria else 1.12,)*3
    if cria: C['cola'].scale=(1,1,.55)
    cara(C); return C
# ================= AVES =================
# cuerpo, cuello, ala, punta del ala, cola, pecho, pico, patas
AVES=dict(gallo=dict(c=(.40,.085,.018),k=(.80,.36,.045),a=(.30,.045,.015),p=(.015,.075,.060),q=(.012,.060,.050),b=(.030,.022,.022),pico=(.80,.50,.10),pata=(.82,.52,.10),esc=1.,cresta=1,cola='gallo',lar=.155,cu=.135),
 gallina=dict(c=(.52,.20,.055),k=(.60,.26,.075),a=(.40,.135,.035),p=(.20,.060,.018),q=(.16,.050,.016),b=(.66,.38,.16),pico=(.80,.50,.14),pata=(.82,.52,.12),esc=.86,cresta=.55,cola='corta',lar=.115,cu=.085),
 gallina_blanca=dict(c=(.86,.83,.77),k=(.88,.85,.80),a=(.80,.77,.72),p=(.72,.69,.64),q=(.80,.77,.72),b=(.88,.86,.82),pico=(.85,.55,.12),pata=(.86,.56,.12),esc=.86,cresta=.6,cola='corta',lar=.115,cu=.085),
 pollito=dict(c=(.92,.66,.10),k=(.94,.70,.13),a=(.86,.55,.06),p=(.86,.55,.06),q=(.86,.55,.06),b=(.95,.76,.24),pico=(.86,.40,.06),pata=(.86,.42,.07),esc=.36,cresta=0,cola='nada',lar=.075,cu=.020,cab=1.45),
 paloma=dict(c=(.30,.33,.39),k=(.10,.20,.21),a=(.40,.43,.48),p=(.045,.050,.065),q=(.20,.22,.27),b=(.30,.24,.33),pico=(.10,.09,.09),pata=(.66,.16,.13),esc=.52,cresta=0,cola='plana',lar=.080,cu=.055,cab=1.12),
 paloma_blanca=dict(c=(.88,.87,.85),k=(.90,.89,.87),a=(.86,.85,.83),p=(.80,.79,.77),q=(.86,.85,.83),b=(.90,.89,.87),pico=(.80,.50,.38),pata=(.74,.24,.18),esc=.52,cresta=0,cola='plana',lar=.080,cu=.055,cab=1.12),
 cotorra=dict(c=(.055,.36,.045),k=(.070,.42,.055),a=(.040,.30,.040),p=(.020,.085,.46),q=(.060,.34,.050),b=(.12,.42,.07),pico=(.80,.68,.50),pata=(.36,.30,.27),esc=.56,cresta=0,cola='larga',lar=.060,cu=.030,cab=1.35,gancho=1,frente=(.88,.86,.80),panza=(.46,.030,.025)),
 cigua=dict(c=(.20,.155,.075),k=(.18,.125,.070),a=(.22,.20,.075),p=(.11,.10,.045),q=(.13,.115,.055),b=(.78,.70,.54),pico=(.12,.09,.06),pata=(.13,.10,.08),esc=.34,cresta=0,cola='larga',lar=.090,cu=.035,cab=1.32,pinta=1),
 gaviota=dict(c=(.88,.87,.85),k=(.90,.89,.87),a=(.36,.39,.43),p=(.020,.020,.024),q=(.88,.87,.85),b=(.90,.89,.87),pico=(.88,.50,.05),pata=(.82,.50,.12),esc=.70,cresta=0,cola='plana',lar=.105,cu=.070,cab=1.08))
def _pluma(p,d,largo,ancho,gr=.006):
    """Pluma plana que sale de p en direccion d."""
    d=V(d).normalized(); o=ell((0,0,0),(ancho,largo*.5,gr),seg=14); o.data.transform(d.to_track_quat('Y','Z').to_matrix().to_4x4()); o.data.transform(Matrix.Translation(V(p)+d*largo*.5)); return o
def ave(tipo='gallo',color=None):
    if tipo not in AVES: raise ValueError('Ave: '+', '.join(AVES))
    D=dict(AVES[tipo]); n=_id('ave')
    if color: import ropa; c=V(ropa.col(color)); D.update(c=c,k=c*1.12,a=c*.8,p=c*.5,q=c*.55,b=mz(c,V((.88,.86,.82)),.45))
    CC,CK,CA,CP,CQ,CB=(V(D[k]) for k in 'ckapqb'); C={'n':n,'tipo':'ave','ave':tipo,'esc':D['esc']}; pl=_pelo('pluma'+n,False); lar=D['lar']; cu=D['cu']; pm=mat('pico'+n,D['pico'],.35,coat=.3); pa=mat('pata'+n,D['pata'],.5); gor=tipo.startswith('gall') or tipo=='pollito'
    C['alto']=lar+.105; C['root']=empty('A'); T=C['cuerpo']=empty('cuerpo',(0,0,C['alto']),C['root'])
    pec=1.12 if gor else 1; t=blend([ell((0,.01,.005),(.098*pec,.150,.102),rot=(-14,0,0)),ell((0,-.070,.028),(.088*pec,.095,.098)),tube([(0,.08,.03),(0,.165,.070)],[.070,.030]),tube([(0,-.075,.05),(0,-.098,.110)],[.082,.062])],.0075,9,pl,T)
    def tc(v):
        c=mz(mz(CC,CB,_s(-.02,-.075,v.y+.45*max(0,v.z))*_s(.085,.02,v.z)),CK,_s(.055,.105,v.z)*_s(-.01,-.05,v.y))
        if 'panza' in D: c=mz(c,V(D['panza']),_s(-.045,-.085,v.z)*_s(.07,.02,abs(v.y)))
        if 'pinta' in D: c=mz(c,V((.10,.07,.04)),_s(.55,.8,.5+.5*math.sin(v.x*260+4*_ruido(v,14)))*_s(-.03,-.07,v.y))
        return c
    _tinte(t,tc)
    N=C['cuello']=empty('cuello',(0,-.092,.085),T); hz=cu+.050; H=C['head']=empty('head',(0,-.022,hz-.02),N); K=C['cab']=empty('hg',(0,0,.02),H)
    _tinte(blend([ell((0,.004,-.005),(.070,.068,.050)),tube([(0,0,-.02),(0,-.008,hz*.5),(0,-.022,hz)],[.068,.053,.043])],.006,5,pl,N),lambda v:mz(CK,CB if 'pinta' in D else CK,0))
    h=blend([ell((0,0,.0),(.052,.056,.053)),ell((0,-.018,-.012),(.043,.044,.036))],.0045,5,pl,K); rj=mat('cresta',(.68,.018,.020),.4,sss=.1)
    def hc(v):
        c=CK*1.0
        if gor and tipo!='pollito': c=mz(c,V((.62,.030,.028)),_s(-.022,-.036,v.y)*_s(.045,.02,v.z))
        if 'frente' in D: c=mz(c,V(D['frente']),_s(-.026,-.040,v.y)*_s(-.005,.012,v.z))
        return c
    _tinte(h,hc); P=Proj(h); C['piel']=h; J=C['boca']=empty('jaw',(0,-.040,-.018),K)
    if D.get('gancho'): blend([tube([(0,-.038,-.002),(0,-.066,-.002),(0,-.082,-.020),(0,-.078,-.040)],[.022,.020,.012,.002])],.003,3,pm,K); blend([tube([(0,.0,-.003),(0,-.022,-.010),(0,-.030,-.008)],[.016,.013,.006])],.003,2,pm,J); by,bz=-.066,.010
    else:
        L=.052 if not tipo.startswith('gav') else .078; blend([tube([(0,-.038,-.006),(0,-.040-L*.55,-.008),(0,-.040-L,-.018)],[.0175,.011,.0015])],.0026,2,pm,K).scale=(.9,1,1); blend([tube([(0,.004,-.001),(0,-L*.5,-.002),(0,-L*.85,-.001)],[.012,.008,.0015])],.0026,2,pm,J); by,bz=-.040-L*.38,.001
    for s in(1,-1): ell((s*.0088,by,bz),(.0022,.0052,.0026),mat('huecoa',(.02,.008,.007),.8),K,seg=10)   # hoyitos del pico
    L=C['lengua']=empty('lengua',(0,-.014,.004),J); ell((0,0,0),(.005,.014,.002),mat('leng',(.72,.13,.15),.3,coat=.4),L,seg=12)
    ic=dict(cotorra=(.30,.13,.03),paloma=(.70,.18,.03),gaviota=(.72,.55,.08)).get(tipo,(.46,.19,.03)); _ojos(C,K,.033,-.028,.012,.0215,30,ic,(CK if not gor or tipo=='pollito' else V((.55,.05,.04)))*.82 if tipo!='cotorra' else V((.80,.78,.72)),(1,1),ir=.84)
    if D['cresta']:
        k=D['cresta']; o=[ell((0,-.005,.045),(.010,.042,.016*k+.006))]+[tube([(0,y,.045),(0,y+.006,.050+z*k)],[.0125,.0075]) for y,z in((-.036,.030),(-.016,.046),(.006,.050),(.028,.038))]; blend(o,.0035,3,rj,K)
        for s in(1,-1): blend([ell((s*.011,-.044,-.040-.012*k),(.0085,.011,.012+.017*k))],.003,2,rj,K)
    # alas: plegadas y abiertas
    fm=lambda i,m:mz(CA,CP,_s(.45,.8,i/m))
    for s in(1,-1):
        w=C['ala%+d'%s]=empty('ala',(s*.080*pec,-.055,.045),T); a=empty('pleg',(0,0,0),w); b=empty('abie',(0,0,0),w); C['pleg%+d'%s]=[]; C['abie%+d'%s]=[]
        o=[ell((s*.012,.045,-.008),(.017,.085,.056),rot=(-12,0,0))]+[_pluma((s*(.018-.0015*i),.045+.010*i,.020-.013*i),(-s*.10,1,-.10+.035*i),.115+.012*(5-i),.016,.0055) for i in range(6)]; g=blend(o,.0042,1,pl,a); _tinte(g,lambda v:mz(CA,CP,_s(.085,.125,v.y))); C['pleg%+d'%s].append(g)
        o=[tube([(0,0,0),(s*.12,-.030,.004),(s*.25,-.010,.0)],[.026,.022,.010])]; Le=.34
        for i in range(17): u=i/16; ang=mix_(-86,-8,u**1.5); d=(s*math.cos(R(ang)),-math.sin(R(ang)),0); o.append(_pluma((s*(.0+.250*u),-.020+.030*(1-u)-.012*math.sin(u*3),-.002),d,.135+.055*u,.021,.0052))
        for i in range(10): u=i/9; o.append(_pluma((s*.225*u,-.022,.007),(s*.25*u,1,0),.080,.022,.006))
        g=blend(o,.0048,1,pl,b); _tinte(g,lambda v:mz(CA,CP,max(_s(.10,.135,v.y),_s(.27,.34,abs(v.x))))); g.hide_render=True; C['abie%+d'%s].append(g)
    # cola
    c=C['cola']=empty('cola',(0,.150,.066),T); o=[]; k=D['cola']
    if k=='gallo':
        for i in range(11): s=(-1)**i; u=i/10; o.append(tube([(s*.006,-.01,0),(s*(.012+.02*u),.060,.110-.05*u),(s*(.020+.045*u),.170-.02*u,.165-.13*u),(s*(.026+.055*u),.235-.05*u,.075-.16*u)],[.014,.018,.017,.004],res=5))
        g=blend(o,.005,1,pl,c); _tinte(g,lambda v:mz(CQ,V((.03,.16,.11)),.5+.5*math.sin(v.y*50)))
    elif k!='nada':
        m,ap,ln,up=dict(corta=(8,52,.105,.95),plana=(9,34,.165,-.05),larga=(7,13,.200,-.22))[k]
        for i in range(m): a=R((i/(m-1)*2-1)*ap); o.append(_pluma((0,-.02,.0),(math.sin(a),math.cos(a),up),ln,.020 if k!='larga' else .015,.006))
        o.append(ell((0,-.005,-.004),(.036,.070,.024))); g=blend(o,.0048,1,pl,c); _tinte(g,lambda v:mz(CQ,CP,_s(ln*.72,ln*.85,v.length) if k=='plana' and tipo!='gaviota' else 0))
    else: _tinte(blend([ell((0,-.02,-.01),(.028,.030,.024))],.005,2,pl,c),lambda v:CQ)
    for s in(1,-1):
        F=empty('pt',(s*.042,.010,-.070),T); f=empty('ptr',(0,.012,-.035-lar*.35),F); C['pata%+d'%s]=(F,f); _tinte(blend([ell((0,0,-.005),(.036,.046,.046)),tube([(0,0,-.01),(0,.012,-.035-lar*.35)],[.030,.012])],.005,3,pl,F),lambda v:CC if not gor else mz(CC,CB,.4))
        zf=-(lar*.65-.002); tube([(0,0,.012),(0,-.004,zf*.5),(0,-.008,zf+.006)],[.0085,.0072,.0080],pa,f); m=C['pie%+d'%s]=empty('pie',(0,-.008,zf+.006),f)
        for a,l in((-30,.046),(0,.055),(30,.046),(180,.030)): d=V((math.sin(R(a)),-math.cos(R(a)),0)); tube([(0,0,0),d*l*.55+V((0,0,.003)),d*l+V((0,0,-.004))],[.0075,.0060,.0030],pa,m)
        if tipo=='gallo': tube([(0,.004,zf+.045),(0,.030,zf+.050)],[.005,.001],pa,f)
    C['root'].scale=(C['esc']*1.25,)*3; K.scale=(D.get('cab',1.12),)*3; cara(C); return C
mix_=lambda a,b,k:a+(b-a)*k
# ================= CREAR =================
def crear(tipo,**k):
    """'gato','gatito','caballo','potro' o un ave: gallo, gallina, gallina_blanca, pollito, paloma, paloma_blanca, cotorra, cigua, gaviota"""
    if tipo in('gato','gatito'): return gato(cria=tipo=='gatito',**k)
    if tipo in('caballo','potro'): return caballo(cria=tipo=='potro',**k)
    if tipo in AVES: return ave(tipo,**k)
    raise ValueError(f'No existe {tipo}. Hay: gato, gatito, caballo, potro, '+', '.join(AVES))
# ================= CARA Y POSES =================
def cara(C,feliz=0,triste=0,boca=0,look=(0,0),head=(0,0,0),blink=0):
    """feliz, triste, boca y blink van de 0 a 1. La boca se puede mover con la voz."""
    tp=C['tipo']; C['head'].rotation_euler=[R(a) for a in head]
    for i in C['eyes']: i.rotation_euler=(R(look[1]),0,R(look[0]))
    for l in C['lids']: l.rotation_euler.x=R(min(32,-50+30*triste+14*feliz+(82-30*triste-14*feliz)*blink))
    for i,b in enumerate(C['brows']): s=1 if i==0 else -1; b.rotation_euler.y=R(s*13*triste); b.location=(0,0,.004*triste+.003*feliz)
    ab=max(boca,.35*feliz if tp=='caballo' else 0); C['boca'].rotation_euler.x=R({'gato':30,'caballo':20,'ave':26}[tp]*ab); C['lengua'].scale=(1,1,1) if ab>.2 else (.001,)*3
    for s in(1,-1):
        if 'oreja+1' in C: C['oreja%+d'%s].rotation_euler=(R((26 if tp=='caballo' else 10)*triste-6*feliz),R(s*(30 if tp=='gato' else 24)*triste),0)
def _alas(C,abiertas):
    for s in(1,-1):
        for o in C['pleg%+d'%s]: o.hide_render=abiertas
        for o in C['abie%+d'%s]: o.hide_render=not abiertas
        C['ala%+d'%s].rotation_euler=(0,0,0)
def _cab(C,x,y,rz,z=1.0,pit=0,cu=0,d=((0,0),(0,0)),t=((0,0),(0,0))):
    e=C['esc']; C['root'].location=(x,y,0); C['root'].rotation_euler=(0,0,R(rz)); C['cuerpo'].location=(0,.42,z); C['cuerpo'].rotation_euler=(R(pit),0,0); C['cuello'].rotation_euler=(R(cu),0,0); C['cola'].rotation_euler=(0,0,0)
    for s,i in((1,0),(-1,1)):
        for n,v,p in(('del',d,'mano'),('tra',t,'pie')): a,b=C[n+'%+d'%s]; a.rotation_euler=(R(v[i][0]),0,0); b.rotation_euler=(R(v[i][1]),0,0); C[p+'%+d'%s].rotation_euler=(0,0,0)
def parado(C,x,y,rz,z=0):
    """De pie. z = altura donde se posa (muro, mano, palo)."""
    if C['tipo']=='gato': DG.parado(C,x,y,rz); C['cola2'].rotation_euler=(0,0,0)
    elif C['tipo']=='caballo': _cab(C,x,y,rz)
    else:
        C['cuerpo'].location=(0,0,C['alto']); C['cuerpo'].rotation_euler=(R(-34) if C['ave'] in('cotorra','cigua') else 0,0,0); C['cuello'].rotation_euler=(R(26) if C['ave'] in('cotorra','cigua') else 0,0,0); C['cola'].rotation_euler=(0,0,0); C['root'].rotation_euler=(0,0,R(rz)); _alas(C,False); p=-C['cuerpo'].rotation_euler.x
        for s in(1,-1): a,b=C['pata%+d'%s]; a.rotation_euler=(p,0,0); b.rotation_euler=(0,0,0); C['pie%+d'%s].rotation_euler=(0,0,0)
        _suelo(C)
    C['root'].location=(x,y,z)
def _suelo(C):
    """Deja las patas del ave justo en el piso aunque el cuerpo este inclinado."""
    q=min(_zpie(C,s) for s in(1,-1)); C['cuerpo'].location.z-=q-.004
def _zpie(C,s):
    M=Matrix.Translation(C['cuerpo'].location)@C['cuerpo'].rotation_euler.to_matrix().to_4x4()
    for o in(*C['pata%+d'%s],C['pie%+d'%s]): M=M@Matrix.Translation(o.location)@o.rotation_euler.to_matrix().to_4x4()
    return M.translation.z
def sentado(C,x,y,rz,z=0):
    assert C['tipo']=='gato','sentado es para gatos'; DG.sentado(C,x,y,rz); C['cola'].rotation_euler=(R(-58),0,R(62)); C['cola2'].rotation_euler=(R(-28),0,0); C['root'].location.z=z
def echado(C,x,y,rz,z=0):
    assert C['tipo']=='gato','echado es para gatos'; DG.echado(C,x,y,rz); C['cuerpo'].location.z=.108; [setattr(C['del%+d'%s][0],'rotation_euler',(R(-88),0,0)) for s in(1,-1)]; C['cola'].rotation_euler=(R(-66),0,R(38)); C['cola2'].rotation_euler=(R(-30),0,0); C['root'].location.z=z
def trota(C,t,paso=None,amp=None):
    """Camina o corre, despues de parado(). Gato y caballo: paso 0.9 camina, 1.6 trota, 2.3 corre."""
    if C['tipo']=='gato': DG.trota(C,t,paso or 1.6,amp or 24)
    elif C['tipo']=='ave': camina(C,t,paso or 2.4,amp or 26)
    else:
        paso=paso or 1.3; amp=amp or 24; ph=t*TAU*paso; gal=paso>=2
        for n,s,f in(('del',1,0),('tra',-1,.35),('del',-1,.8 if gal else math.pi),('tra',1,(.9 if gal else math.pi)+.35)):
            if gal and n=='tra': f+=math.pi*.9
            a,b=C[n+'%+d'%s]; a.rotation_euler.x=R(-amp*math.sin(ph+f)); u=max(0,math.cos(ph+f)); b.rotation_euler.x=R((1.9 if n=='del' else 1.5)*amp*u); C[('mano' if n=='del' else 'pie')+'%+d'%s].rotation_euler.x=R(amp*1.1*u)
        C['cuerpo'].location.z=1.0+(.045*math.sin(ph) if gal else .014*math.cos(2*ph)-.014); C['cuerpo'].rotation_euler.x=R(4*math.sin(ph+.6)) if gal else 0; C['cuello'].rotation_euler.x=R((22 if gal else 0)+(5 if gal else 3)*math.sin(ph if gal else 2*ph)); C['cola'].rotation_euler.x=R(38+8*math.sin(ph) if gal else 10)
def camina(C,t,paso=2.4,amp=26):
    ph=t*TAU*paso/2; p=-C['cuerpo'].rotation_euler.x
    for s,f in((1,0),(-1,math.pi)): a,b=C['pata%+d'%s]; u=max(0,math.cos(ph+f)); a.rotation_euler.x=p+R(-amp*math.sin(ph+f)); b.rotation_euler.x=R(amp*1.7*u); C['pie%+d'%s].rotation_euler.x=R(amp*math.sin(ph+f)*(u<=0)+20*u)
    _suelo(C); q=(ph/math.pi)%1; C['head'].location.y=-.022+.020*(1-abs(2*q-1))   # la cabeza va y viene como en las aves de verdad
def pasta(C,k=1):
    """El caballo baja el cuello a comer (k 0 a 1). Despues de parado()."""
    C['cuerpo'].rotation_euler.x=R(6*k); C['cuello'].rotation_euler.x=R(110*k); C['head'].rotation_euler.x=R(-62*k)
    for n,a in(('del+1',-30),('del-1',15),('tra+1',-6),('tra-1',-6)): C[n][0].rotation_euler.x=R(a*k)
    for n,a in(('mano+1',24),('mano-1',-21)): C[n].rotation_euler.x=R(a*k)
def encabrita(C,x,y,rz,k=1,t=0):
    """El caballo se para en dos patas."""
    m=6*math.sin(t*11)*k; _cab(C,x,y,rz,1.0-.06*k,-44*k,22*k,((-58*k+m,86*k),(-36*k-m,74*k)),((40*k,-4*k),(50*k,-8*k))); C['cola'].rotation_euler.x=R(26*k)
def menea(C,t,amp=None,vel=None):
    tp=C['tipo']; w=math.sin(t*TAU*(vel or {'gato':.55,'caballo':.7,'ave':2}[tp]))
    if tp=='gato': C['cola'].rotation_euler.y=R((amp or 16)*w); C['cola2'].rotation_euler.y=R((amp or 16)*1.7*math.sin(t*TAU*(vel or .55)-.9))
    else: C['cola'].rotation_euler.z=R((amp or (20 if tp=='caballo' else 12))*w)
def picotea(C,k=1):
    """El ave baja a comer (k 0 a 1). Despues de parado()."""
    C['cuerpo'].rotation_euler.x+=R(40*k); C['cuello'].rotation_euler.x=R(62*k); C['head'].rotation_euler.x=R(-22*k); p=-C['cuerpo'].rotation_euler.x
    for s in(1,-1): C['pata%+d'%s][0].rotation_euler.x=p
    _suelo(C)
def canta(C,k=1):
    """Gallo cantando: se estira, sube el pico y abre las alas un poco."""
    C['cuerpo'].rotation_euler.x=R(-22*k); C['cuello'].rotation_euler.x=R(-6*k); C['head'].rotation_euler.x=R(-22*k); C['boca'].rotation_euler.x=R(30*k); p=-C['cuerpo'].rotation_euler.x
    for s in(1,-1): C['pata%+d'%s][0].rotation_euler.x=p; C['ala%+d'%s].rotation_euler=(0,R(-s*16*k),0)
    for l in C['lids']: l.rotation_euler.x=R(-50+60*k)
    _suelo(C)
def vuela(C,x,y,z,rz,t,vel=3.2,sube=0,plana=0):
    """En el aire. vel = aleteos por segundo; plana 1 = alas quietas; sube = grados de inclinacion."""
    parado(C,x,y,rz); _alas(C,True); f=math.sin(t*TAU*vel)*(1-plana); C['cuerpo'].location=(0,0,.012*-f); C['cuerpo'].rotation_euler=(R(-sube),0,0); C['cuello'].rotation_euler=(R(34),0,0); C['head'].rotation_euler.x=R(-26); C['root'].location=(x,y,z)
    for s in(1,-1): C['ala%+d'%s].rotation_euler=(R(-6*math.cos(t*TAU*vel)*(1-plana)),R(-s*(8+42*f)),0); a,b=C['pata%+d'%s]; a.rotation_euler.x=R(68); b.rotation_euler.x=R(12); C['pie%+d'%s].rotation_euler.x=R(60)
def monta(J,H,t=0,paso=0):
    """Sienta al personaje J sobre el caballo H (llamar despues de mover el caballo). Usar pantalon, no falda."""
    bpy.context.view_layer.update(); M=H['cuerpo'].matrix_world; p=M@H['asiento']; e=J['root'].scale.z; r=H['root'].rotation_euler.z; pit=H['cuerpo'].rotation_euler.x
    J['root'].rotation_euler=(0,0,r); J['hip'].rotation_euler=(pit*.55,0,0); J['torso'].rotation_euler=(R(5+3*math.sin(t*TAU*paso*2)) if paso else R(3),0,0); J['root'].location=p-V((0,0,(.86-.075 if 'skirt' not in J else .84-.075)*e))
    for s in(1,-1): l,k=J['leg%+d'%s]; l.rotation_euler=(R(-46),R(-s*30),0); k.rotation_euler=(R(50),R(s*18),0)
    for s in(1,-1): a=J['arm%+d'%s]; a[0].rotation_euler=(R(-34),R(-s*4),0); a[1].rotation_euler=(R(-52),0,R(-s*16)); a[2].rotation_euler=(0,0,0)
def lejos(C,n=0): C['root'].location=(40+n,0,0)
def cabeza(C):
    """Punto de la cara, para enfocar la camara."""
    bpy.context.view_layer.update(); return C['cab'].matrix_world@V({'gato':(0,-.05,.0),'caballo':(0,-.14,-.05),'ave':(0,-.02,.0)}[C['tipo']])

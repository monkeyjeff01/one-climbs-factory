# Capitan: viralata color caramelo. Mira hacia -Y como los demas. perro(viejo=, mojado=, cachorro=)
from lib import *
_s=lambda a,b,x:(lambda u:u*u*(3-2*u))(max(0,min(1,(x-a)/(b-a))))
def _pelo(n,mojado):
    m=bpy.data.materials.get(n)
    if m: return m
    m=mat(n,(1,1,1),.32 if mojado else .8,coat=.35 if mojado else 0); t=m.node_tree; b=t.nodes['Principled BSDF']
    a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='pelo'; t.links.new(a.outputs['Color'],b.inputs['Base Color'])
    co=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,.35,.35); ns=t.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=95; ns.inputs['Detail'].default_value=3
    bp=t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.006
    t.links.new(co.outputs['Object'],mp.inputs['Vector']); t.links.new(mp.outputs['Vector'],ns.inputs['Vector']); t.links.new(ns.outputs[0],bp.inputs['Height']); t.links.new(bp.outputs['Normal'],b.inputs['Normal']); return m
def _tinte(o,f):
    a=o.data.color_attributes.new('pelo','FLOAT_COLOR','POINT')
    for i,v in enumerate(o.data.vertices): a.data[i].color=(*f(v.co),1)
    return o
def perro(viejo=False,mojado=False,cachorro=False,base=(.47,.205,.065),n='cap'):
    C={'n':n}; q=.55 if mojado else 1
    A=Vector(base)*q; B=Vector((.80,.66,.47))*q; O=Vector((.17,.065,.025))*q; G=Vector((.62,.58,.53))*q
    pl=_pelo('pelo'+n+('w' if mojado else ''),mojado); mz=lambda a,b,k:a.lerp(b,k)
    nz=mat('nariz',(.012,.009,.009),.22,coat=.8); dark=mat('lash',(.012,.007,.006),.4)
    C['root']=empty('P'); T=C['cuerpo']=empty('cuerpo',(0,.22,.44),C['root'])
    # tronco (pivote en la cadera)
    t=blend([ell((0,.0,0),(.098,.125,.108)),ell((0,-.16,-.012),(.096,.17,.105)),ell((0,-.36,-.018),(.112,.145,.138)),ell((0,-.45,.01),(.085,.09,.10)),
      tube([(0,.03,.0),(0,-.2,.0),(0,-.38,.0)],[.100,.102,.118]),tube([(0,-.40,.03),(0,-.49,.11),(0,-.535,.20)],[.10,.082,.072])],.009,16,pl,T)
    _tinte(t,lambda v:mz(mz(A,O,.55*_s(.05,.11,v.z)*_s(-.40,-.3,v.y)),B,max(_s(-.055,-.115,v.z),_s(-.47,-.54,v.y)*_s(.13,.03,v.z)*_s(.085,.045,abs(v.x)))))
    N=C['cuello']=empty('cuello',(0,-.525,.20),T); H=C['head']=empty('head',(0,0,0),N); K=empty('hg',(0,-.025,.075),H)
    # cabeza
    h=blend([ell((0,.01,.02),(.103,.110,.098)),ell((0,-.05,-.022),(.078,.085,.068)),tube([(0,-.07,-.03),(0,-.13,-.038),(0,-.178,-.036)],[.058,.047,.040]),
      ell((.022,-.150,-.050),(.030,.044,.028)),ell((-.022,-.150,-.050),(.030,.044,.028)),ell((.060,-.022,-.030),(.044,.052,.046)),ell((-.060,-.022,-.030),(.044,.052,.046)),tube([(0,.03,-.02),(0,.03,-.09)],[.080,.074])],.0055,8,pl,K)
    _tinte(h,lambda v:mz(A,G if viejo else B,max(_s(-.085,-.125,v.y),_s(.030,.012,abs(v.x))*_s(-.03,-.075,v.y),_s(-.045,-.08,v.z)*_s(.02,-.03,v.y),(.85 if viejo else 0)*_s(-.02,-.07,v.y)*_s(.075,.05,v.z))))
    P=Proj(h); C['piel']=h
    blend([ell((0,-.212,-.018),(.027,.017,.018)),ell((.013,-.210,-.024),(.013,.014,.012)),ell((-.013,-.210,-.024),(.013,.014,.012))],.003,3,nz,K)
    # mandibula, boca y lengua
    J=C['boca']=empty('jaw',(0,-.075,-.066),K); j=blend([tube([(0,.01,-.004),(0,-.05,-.010),(0,-.095,-.006)],[.036,.031,.024])],.0045,5,pl,J); _tinte(j,lambda v:G if viejo else B)
    ell((0,-.045,.012),(.029,.058,.010),mat('bocain',(.10,.012,.015),.6),J); L=C['lengua']=empty('lengua',(0,-.06,.020),J)
    blend([tube([(0,.03,0),(0,-.025,.004),(0,-.052,-.012),(0,-.060,-.046)],[.013,.016,.018,.015])],.003,4,mat('leng',(.72,.13,.15),.3,coat=.4),L).scale.x=1.25
    # ojos grandes, parpados y cejas
    C['eyes']=[];C['lids']=[];C['brows']=[]; er=.035; pm=mat('parp'+n,tuple(A*.62),.7)
    for s in(1,-1):
        E=empty('eye',(s*.046,-.083,.024),K); E.rotation_euler.z=R(s*9); ell((0,0,0),er,mat('eyew',(.93,.92,.9),.12,coat=1),E)
        I=empty('iris',(0,0,0),E); C['eyes'].append(I)
        ell((0,-er*.74,0),(er*.72,er*.30,er*.72),mat('irp',(.17,.062,.014),.12,coat=1),I); ell((0,-er*.86,0),(er*.46,er*.20,er*.46),mat('pup',(.005,.004,.004),.1,coat=1),I)
        ell((-er*.2,-er*1.03,er*.26),er*.12,mat('hl',(1,1,1),emit=5),I); ell((er*.2,-er*1.01,-er*.2),er*.06,mat('hl',(1,1,1)),I)
        l=empty('lid',(0,0,0),E); C['lids'].append(l); ell((0,0,0),er*1.10,pm,l,keep=lambda v:v.z>-.02)
        a=[R(x) for x in range(196,345,14)]; tube([(math.cos(x)*er*1.1,math.sin(x)*er*1.1,-.001) for x in a],[.001]+[.0026]*(len(a)-2)+[.001],dark,l)
        ll=empty('ll',(0,0,0),E); ell((0,0,0),er*1.08,pm,ll,keep=lambda v:v.z<.02); ll.rotation_euler.x=R(34)
        b=empty('brow',(0,0,0),K); C['brows'].append(b); tube([P(s*x,z,-.001) for x,z in((.020,.066),(.040,.074),(.062,.066))],[.006,.0095,.004],mat('cej'+n,tuple((G if viejo else B)*.95),.8),b)
        # oreja: una caida, la otra a medio doblar
        e=empty('ear',(s*.070,.018,.080),K); C['oreja%+d'%s]=e
        pts=[(0,0,-.01),(s*.040,-.006,.028),(s*.072,-.022,-.008),(s*.080,-.034,-.070)] if s>0 else [(0,0,-.01),(s*.026,0,.050),(s*.050,-.016,.066),(s*.074,-.044,.028)]
        o=blend([tube(pts,[.030,.036,.034,.013])],.0045,5,pl,e); o.scale=(1,.62,1); _tinte(o,lambda v,s=s:mz(A,O,.85*_s(.01,.06,abs(v.x))))
    # collar gastado
    co=mat('collar',(.42,.02,.025),.6); tube([(.083*math.cos(a),-.522+.083*math.sin(a),.172+.022*math.sin(a)) for a in [i*math.pi/6 for i in range(12)]],.0105,co,T,True); ell((0,-.612,.128),(.017,.005,.019),mat('chapa',(.85,.62,.2),.25,metal=1),T)
    # patas: (cadera, rodilla)
    for s in(1,-1):
        F=empty('pd',(s*.070,-.385,-.045),T); f=empty('pdr',(0,0,-.19),F); C['del%+d'%s]=(F,f)
        o=blend([ell((0,0,.02),(.042,.058,.075)),tube([(0,0,0),(0,.004,-.10),(0,0,-.19)],[.046,.037,.031])],.006,4,pl,F); _tinte(o,lambda v:A)
        o=blend([ell((0,0,0),.031),tube([(0,0,0),(0,0,-.09),(0,0,-.165)],[.031,.026,.027]),ell((0,0,-.165),.028)],.0048,3,pl,f); _tinte(o,lambda v:mz(A,B,_s(-.09,-.15,v.z))); m=empty('mano',(0,0,-.165),f); C['mano%+d'%s]=m
        o=blend([ell((0,0,0),.027),ell((0,-.018,-.018),(.036,.050,.023))]+[ell((x,-.056,-.022),(.0125,.017,.016)) for x in(-.021,0,.021)],.0048,3,pl,m); _tinte(o,lambda v:B)
        F=empty('pt',(s*.066,.02,-.03),T); f=empty('ptr',(0,0,-.19),F); C['tra%+d'%s]=(F,f)
        o=blend([ell((0,0,-.015),(.054,.088,.098)),tube([(0,0,-.03),(0,-.012,-.12),(0,0,-.19)],[.058,.047,.034])],.006,5,pl,F); _tinte(o,lambda v:A)
        o=blend([ell((0,0,0),.034),tube([(0,0,0),(0,.030,-.095),(0,.012,-.180)],[.034,.026,.026]),ell((0,.012,-.180),.027)],.0048,3,pl,f); _tinte(o,lambda v:mz(A,B,_s(-.10,-.16,v.z))); m=empty('pie',(0,.012,-.180),f); C['pie%+d'%s]=m
        o=blend([ell((0,0,0),.027),ell((0,-.024,-.018),(.036,.052,.023))]+[ell((x,-.064,-.022),(.0125,.017,.016)) for x in(-.021,0,.021)],.0048,3,pl,m); _tinte(o,lambda v:B)
    q=C['cola']=empty('cola',(0,.105,.045),T); o=blend([tube([(0,0,0),(0,.075,.045),(0,.115,.13),(0,.085,.21)],[.034,.031,.026,.010])],.0055,4,pl,q); _tinte(o,lambda v:mz(A,B,_s(.14,.19,v.z)))
    if cachorro: C['root'].scale=(.52,)*3; K.scale=(1.35,)*3
    cara_p(C); return C
# feliz 0-1 (lengua y orejas), triste 0-1 (cejas y parpados)
def cara_p(C,feliz=0,triste=0,boca=0,look=(0,0),head=(0,0,0),blink=0):
    C['head'].rotation_euler=[R(a) for a in head]
    for i in C['eyes']: i.rotation_euler=(R(look[1]),0,R(look[0]))
    for l in C['lids']: l.rotation_euler.x=R(min(30,-50+24*triste+66*blink))
    for i,b in enumerate(C['brows']): s=1 if i==0 else -1; b.rotation_euler.y=R(s*13*triste); b.location=(0,0,.004*triste+.003*feliz)
    C['boca'].rotation_euler.x=R(max(24*feliz,30*boca)); C['lengua'].scale=(1,1,1) if feliz>.25 else (.001,)*3
    for s in(1,-1): C['oreja%+d'%s].rotation_euler=(0,R(s*(16*triste-8*feliz)),0)
def _pose(C,x,y,rz,z,pit,cu,d,t,cola=0,mn=0,pi=0):
    k=C['root'].scale.x; C['root'].location=(x,y,0); C['root'].rotation_euler=(0,0,R(rz)); C['cuerpo'].location=(0,.22,z); C['cuerpo'].rotation_euler=(R(pit),0,0); C['cuello'].rotation_euler=(R(cu),0,0)
    for s in(1,-1):
        for n,v in(('del',d),('tra',t)): a,b=C[n+'%+d'%s]; a.rotation_euler=(R(v[0]),0,R(-s*v[2] if len(v)>2 else 0)); b.rotation_euler=(R(v[1]),0,0)
    C['cola'].rotation_euler=(R(cola),0,0)
    for s in(1,-1): C['mano%+d'%s].rotation_euler=(R(mn),0,0); C['pie%+d'%s].rotation_euler=(R(pi),0,0)
def parado(C,x,y,rz): _pose(C,x,y,rz,.44,0,0,(0,0),(0,0))
def sentado(C,x,y,rz): _pose(C,x,y,rz,.152,-46,42,(46,0),(-70,120,14),-62,0,-4)
def echado(C,x,y,rz): _pose(C,x,y,rz,.142,0,-4,(-84,-5),(-78,160,14),-50,84,-86)
def trota(C,t,paso=1.6,amp=24):
    ph=t*2*math.pi*paso
    for n,s,f in(('del',1,0),('tra',-1,.4),('del',-1,math.pi),('tra',1,math.pi+.4)):
        a,b=C[n+'%+d'%s]; a.rotation_euler.x=R(-amp*math.sin(ph+f)); b.rotation_euler.x=R((-1 if n=='del' else 1)*amp*1.3*max(0,math.cos(ph+f)))
    C['cuerpo'].location.z=.44+.010*abs(math.cos(ph))-.012
def menea(C,t,amp=28,vel=3.2): C['cola'].rotation_euler.z=R(amp*math.sin(t*2*math.pi*vel))
def lejos(C,n=0): C['root'].location=(40+n,0,0)
def cabeza(C):
    bpy.context.view_layer.update(); return C['head'].matrix_world@Vector((0,-.10,.075))

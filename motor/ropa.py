# Guardarropa: telas, prendas y accesorios para cualquier personaje de chars.py
from lib import *
TAU=2*math.pi
COLOR=dict(blanco=(.88,.86,.82),crema=(.80,.70,.54),beige=(.58,.44,.29),gris=(.30,.31,.33),plomo=(.10,.11,.13),negro=(.014,.014,.018),
 rojo=(.62,.02,.025),vino=(.26,.012,.045),naranja=(.86,.27,.02),mostaza=(.74,.42,.03),amarillo=(.92,.66,.06),verde=(.03,.32,.12),oliva=(.14,.17,.05),menta=(.34,.70,.52),
 turquesa=(.02,.46,.48),celeste=(.28,.56,.82),azul=(.03,.15,.52),marino=(.015,.03,.10),morado=(.24,.05,.38),lila=(.55,.38,.74),rosado=(.86,.28,.42),fucsia=(.70,.03,.26),
 marron=(.15,.06,.025),cafe=(.28,.13,.055),caqui=(.42,.31,.17),jean=(.045,.10,.23),jeanclaro=(.17,.30,.48),dorado=(.85,.55,.12),plata=(.72,.73,.76),paja=(.72,.50,.22))
def col(c):
    """Acepta un nombre ('turquesa'), un codigo '#RRGGBB' o una terna lineal."""
    if isinstance(c,str):
        if c[0]=='#': return tuple(((v/12.92) if v<=.04045 else ((v+.055)/1.055)**2.4) for v in (int(c[i:i+2],16)/255 for i in(1,3,5)))
        if c not in COLOR: raise ValueError(f'Color desconocido: {c}. Hay: '+', '.join(COLOR))
        return COLOR[c]
    return tuple(c)
OJOS=dict(marron=(.20,.085,.025),oscuro=(.075,.028,.010),negro=(.016,.010,.008),miel=(.44,.21,.035),verde=(.055,.26,.085),azul=(.022,.14,.46),gris=(.115,.150,.185))
def ojo(c):
    if isinstance(c,str) and c[0]!='#':
        if c not in OJOS: raise ValueError(f'Ojos desconocidos: {c}. Hay: '+', '.join(OJOS))
        return OJOS[c]
    return col(c)
ESTAMPADOS=('liso','rayas','rayas_v','cuadros','lunares','flores','camuflaje','jean')
def tela(n,c,estampado=None,c2='blanco',rough=.8):
    """Material de tela, liso o estampado. c = fondo, c2 = dibujo."""
    c=col(c); c2=col(c2)
    if bpy.data.materials.get(n): return bpy.data.materials[n]
    if estampado not in (None,)+ESTAMPADOS: raise ValueError(f'Estampado desconocido: {estampado}. Hay: '+', '.join(ESTAMPADOS))
    m=mat(n,c,rough)
    if estampado in(None,'liso'): return m
    nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=nt.nodes['Principled BSDF']; tc=N('ShaderNodeTexCoord').outputs['Object']
    def op(o,a,q=0.):
        x=N('ShaderNodeMath'); x.operation=o
        for i,v in enumerate((a,q)):
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: L(v,x.inputs[i])
        return x.outputs[0]
    def mezcla(f,a,q):
        x=N('ShaderNodeMix'); x.data_type='RGBA'; L(f,x.inputs[0])
        for i,v in((6,a),(7,q)):
            if isinstance(v,tuple): x.inputs[i].default_value=(*v,1)
            else: L(v,x.inputs[i])
        return x.outputs[2]
    s=N('ShaderNodeSeparateXYZ'); L(tc,s.inputs[0]); X,Z=s.outputs[0],s.outputs[2]
    fr=lambda a,k: op('FRACT',op('ADD',op('MULTIPLY',a,k),50.25))
    def vor(k,semilla=0):
        v=N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=k; v.inputs['Randomness'].default_value=.55
        mp=N('ShaderNodeMapping'); mp.inputs['Location'].default_value=(semilla,)*3; L(tc,mp.inputs[0]); L(mp.outputs[0],v.inputs['Vector']); return v.outputs['Distance']
    def ruido(k,d=2):
        v=N('ShaderNodeTexNoise'); v.inputs['Scale'].default_value=k; v.inputs['Detail'].default_value=d; L(tc,v.inputs['Vector']); return v.outputs[0]
    osc=tuple(q*.45 for q in c)
    if estampado=='rayas': o=mezcla(op('GREATER_THAN',fr(Z,16),.55),c,c2)
    if estampado=='rayas_v': o=mezcla(op('GREATER_THAN',fr(X,26),.72),c,c2)
    if estampado=='cuadros': o=mezcla(op('MULTIPLY',op('ADD',op('GREATER_THAN',fr(X,15),.5),op('GREATER_THAN',fr(Z,15),.5)),.5),c,c2)
    if estampado=='lunares': o=mezcla(op('LESS_THAN',vor(22),.30),c,c2)
    if estampado=='flores':
        d=op('ADD',vor(11),op('MULTIPLY',ruido(46,1),.34)); e=op('ADD',vor(11,3.3),op('MULTIPLY',ruido(60,1),.40))
        o=mezcla(op('LESS_THAN',e,.44),c,(.05,.26,.10)); o=mezcla(op('LESS_THAN',d,.52),o,c2); o=mezcla(op('LESS_THAN',vor(11),.12),o,(.92,.62,.08))
    if estampado=='camuflaje': q=ruido(9,2); o=mezcla(op('GREATER_THAN',q,.50),c,osc); o=mezcla(op('GREATER_THAN',q,.60),o,c2)
    if estampado=='jean': o=mezcla(op('MULTIPLY',ruido(9,5),.9),osc,tuple(min(1,q*1.7) for q in c))
    L(o,b.inputs['Base Color']); return m
def escote(n,base,piel,x1,x2,zn):
    """Copia de una tela donde el pecho y los hombros se ven de piel: camisilla o blusa de tirantes."""
    m=base.copy(); m.name=n; nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=nt.nodes['Principled BSDF']; q=piel.node_tree.nodes['Principled BSDF']; s=N('ShaderNodeBsdfPrincipled')
    for i in s.inputs:
        if i.name in q.inputs and hasattr(i,'default_value') and i.name!='Normal':
            try: i.default_value=q.inputs[i.name].default_value
            except Exception: pass
    p=N('ShaderNodeSeparateXYZ'); L(N('ShaderNodeTexCoord').outputs['Object'],p.inputs[0])
    def op(o,*a):
        x=N('ShaderNodeMath'); x.operation=o
        for i,v in enumerate(a):
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: L(v,x.inputs[i])
        return x.outputs[0]
    ax=op('ABSOLUTE',p.outputs[0]); z=p.outputs[2]
    dentro=op('MULTIPLY',op('LESS_THAN',ax,x1),op('GREATER_THAN',z,op('ADD',op('MULTIPLY',op('POWER',op('DIVIDE',ax,x1),4),.05),zn)))
    fuera=op('MULTIPLY',op('GREATER_THAN',ax,x2),op('GREATER_THAN',z,op('SUBTRACT',zn+.02,op('MULTIPLY',op('SUBTRACT',ax,x2),1.6))))
    mx=N('ShaderNodeMixShader'); L(op('MAXIMUM',dentro,fuera),mx.inputs[0]); L(b.outputs[0],mx.inputs[1]); L(s.outputs[0],mx.inputs[2]); L(mx.outputs[0],nt.nodes['Material Output'].inputs[0]); return m
# ---------- piezas sobre el cuerpo
def malla(vs,fs,m,parent,grosor=0,suave=True,offset=0):
    me=bpy.data.meshes.new('pz'); me.from_pydata([tuple(v) for v in vs],[],fs); o=link(bpy.data.objects.new('pz',me),parent,m)
    for p in me.polygons: p.use_smooth=suave
    if grosor: s=o.modifiers.new('s','SOLIDIFY'); s.thickness=grosor; s.offset=offset
    return o
def anillo(rx,ry,z,r,m,parent,cy=0,n=12): return tube([(rx*math.cos(i*TAU/n),cy+ry*math.sin(i*TAU/n),z) for i in range(n)],r,m,parent,True)
def panel(P,zs,ancho,off,m,parent,g=.006,cx=0,nx=8):
    """Pieza de tela pegada al frente del torso. ancho = numero o funcion de z."""
    w=ancho if callable(ancho) else (lambda z:ancho); vs=[P(cx+w(z)*(2*i/nx-1),z,off) for z in zs for i in range(nx+1)]; k=nx+1
    return malla(vs,[(j*k+i,j*k+i+1,(j+1)*k+i+1,(j+1)*k+i) for j in range(len(zs)-1) for i in range(nx)],m,parent,g)
def cascara(C,m,z0,z1,abre,off=.014,nz=22,na=56):
    """Capa sobre el torso, abierta al frente (chaqueta, blazer). abre(z) = media abertura en metros. Devuelve los dos bordes."""
    cu=C['cuerpo']; me=cu.data; t=BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices for p in me.polygons]); vs=[]; B=([],[])
    for j in range(nz):
        z=z0+(z1-z0)*math.sin(math.pi/2*j/(nz-1)); a0=math.asin(min(.95,abre(z)/.13))
        for i in range(na+1):
            a=-math.pi/2+a0+(TAU-2*a0)*i/na; d=Vector((math.cos(a),math.sin(a),0)); h=t.ray_cast(Vector((d.x*.6,.0+d.y*.6,z)),-d)
            p=(h[0]+Vector((h[1].x,h[1].y,max(0,h[1].z)))*off) if h[0] else Vector((d.x*.1,d.y*.1,z)); vs.append(p)
            if i in(0,na): B[0 if i==0 else 1].append(p)
    k=na+1; o=malla(vs,[(j*k+i,j*k+i+1,(j+1)*k+i+1,(j+1)*k+i) for j in range(nz-1) for i in range(na)],m,C['torso'],.012)
    s=o.modifiers.new('l','SMOOTH'); s.iterations=3; s.factor=.4; return B
def manga_larga(C,m,puno=None,r=.056):
    f='skirt' in C; q=(.80 if f else 1)*C.get('gr',1)
    for s in('+1','-1'):
        el=C['arm'+s][1]; blend([tube([(0,0,.03),(0,0,-.1),(0,0,-.215)],[r*q,r*q*.95,r*q*.88]),ell((0,0,.01),r*q)],.009,4,m,el)
        anillo(.046*q*1.02,.046*q*1.02,-.219,.010,puno or m,el,n=8)
# ---------- prendas de arriba (hombre)
def cuello(C,m):
    for s in(1,-1):
        o=malla([(s*.006,-.088,.482),(s*.078,-.062,.512),(s*.092,-.095,.452),(s*.050,-.122,.405)],[(0,1,2,3)],m,C['torso'],.014,False); b=o.modifiers.new('b','BEVEL'); b.width=.005; b.segments=2
def botones(C,zs,off=.004,c=(.55,.42,.25)):
    for z in zs: ell(C['P'](0,z,off),(.008,.004,.008),mat('btn%.2f%.2f'%c[:2],c,.3),C['torso'])
def bolsillo(C,x,z,m,rz=0):
    P=C['P']; y=min(P(x-.03,z).y,P(x-.03,z-.04).y); box((x,y+.006,z-.045),(.078,.022,.085),m,C['torso'],.005,(0,0,rz)); box((x,y+.003,z-.005),(.084,.026,.022),m,C['torso'],.005,(0,0,rz))
def tapeta(C,m,a=.40,b=-.12,off=0): tube([C['P'](0,a+(b-a)*i/16,off) for i in range(17)],.0065,m,C['torso'])
def radar(C): me=C['cuerpo'].data; return BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices for p in me.polygons])
def radio(t,a,z): d=Vector((math.cos(a),math.sin(a),0)); h=t.ray_cast(Vector((d.x*.6,d.y*.6,z)),-d); return .6-h[3] if h[0] else .08
def cinta(C,z,off,g,m,n=20):
    """Tira alrededor del torso, pegada a su forma."""
    t=radar(C); return tube([(lambda a:((radio(t,a,z)+off)*math.cos(a),(radio(t,a,z)+off)*math.sin(a),z))(i*TAU/n) for i in range(n)],g,m,C['torso'],True)
def ruedo(C,m,z=-.150,minimo=(0,0),arriba=.06):
    """Falda de la camisa por fuera: baja recta desde la parte mas ancha."""
    t=radar(C); n=64; k=9; vs=[]; r=[0]*n
    for j in range(k):
        q=arriba+(z-.03-arriba)*j/(k-1); f=min(1,j/3.5)
        for i in range(n):
            a=i*TAU/n; r[i]=max(r[i],radio(t,a,q)+.001+.006*f,f*math.hypot(minimo[0]*math.cos(a),minimo[1]*math.sin(a))+C.get('gordo',0)*.045*f*bool(minimo[0])); e=r[i]+.0015*j; vs.append((e*math.cos(a),e*math.sin(a),q))
    o=malla(vs,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-1) for i in range(n)],m,C['torso'],.008,True,1); a0=C['P']; b0=Proj(o)
    C['P']=lambda x,z,off=0: min(a0(x,z,off),b0(x,z,off) if b0.t.ray_cast(Vector((x,-2,z)),Vector((0,1,0)))[0] else a0(x,z,off),key=lambda v:v.y)
def capucha(C,m):
    T=C['torso']; blend([tube([(.10*math.cos(a),.03+.105*math.sin(a),.475+.030*math.sin(a)) for a in [i*TAU/10 for i in range(10)]],[.024+.020*max(0,math.sin(i*TAU/10)) for i in range(10)],cyc=True),ell((0,.125,.42),(.095,.045,.085))],.009,5,m,T)
    w=mat('cordon',(.88,.86,.82),.6)
    for s in(1,-1): tube([C['P'](s*.032,z,.012) for z in(.425,.37,.31,.27)],.0045,w,T)
def solapas(C,m,z0,abre,off):
    P=C['P']; T=C['torso']
    for s in(1,-1):
        zs=[.445,.40,.34,.28,z0]; w=[.036,.050,.046,.030,.004]; vs=[]
        for z,q in zip(zs,w): vs+=[P(s*abre(z),z,off),P(s*(abre(z)+q),z,off)]
        malla(vs,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(4)],m,T,.008,False)
def chaqueta(C,c,estilo='jean',estampado=None,c2='blanco'):
    """estilo: 'jean', 'cuero' o 'blazer'. Va abierta encima de la prenda de abajo."""
    n=C['n']; m=tela('chaq'+n,c,'jean' if estilo=='jean' and not estampado else estampado,c2,{'cuero':.32}.get(estilo,.75)); f='skirt' in C
    ab=(lambda z:.050+.030*max(0,(z-.05)/.4)) if estilo!='blazer' else (lambda z:.001+.071*max(0,min(1,(z-.10)/.33)))
    if f: ab0=ab; ab=lambda z:ab0(z)*.85
    B=cascara(C,m,(-.13 if estilo!='blazer' else -.155) if not f else .02,.474 if not f else .418,ab,.017); T=C['torso']
    for b in B: tube(b[::3]+[b[-1]],.0075,m,T)
    if estilo=='blazer' and not f: tube([C['P'](0,.10-.25*i/8,.020) for i in range(9)],.011,m,T); solapas(C,m,.12,ab,.030); [ell(C['P'](.035,z,.030),(.009,.005,.009),mat('btnb'+n,tuple(q*.3 for q in col(c)),.3),T) for z in(.06,-.01)]
    if not f and estilo!='blazer': tube([(.108*math.cos(R(a)),.015+.108*math.sin(R(a)),.478+.022*math.sin(R(a))) for a in range(-38,219,32)],.021,m,T)
    if f: tube([(.112*math.cos(R(a)),.006+.088*math.sin(R(a)),.400+.030*math.sin(R(a))) for a in range(-42,223,33)],.015,m,T)
    manga_larga(C,m,r=.060)
    for s in('+1','-1'):
        sh=C['arm'+s][0]; q=(.82 if f else 1.07)*C.get('gr',1); blend([tube([(0,0,0),(0,0,-.13),(0,0,-.265)],[.069*q,.070*q,.064*q]),ell((0,0,0),.071*q)],.009,5,m,sh)
# ---------- accesorios
def gorra(C,c='rojo',atras=False,c2=None):
    G=C['skinhead'].parent; H=empty('gorra',(0,.03,.112),G); H.rotation_euler=(R(12 if atras else -9),0,R(180) if atras else 0); m=tela('gorra'+C['n'],c); v=tela('gorrav'+C['n'],c2 or c)
    ell((0,0,0),(.197,.200,.142),m,H,keep=lambda q:q.z>-.02); anillo(.195,.198,.0,.009,m,H,n=16)
    o=ell((0,-.228,-.010),(.138,.130,.013),v,H,rot=(17,0,0)); ell((0,0,.142),(.014,.014,.008),v,H)
def sombrero(C,c='paja',cinta='negro',ala=.335):
    G=C['skinhead'].parent; H=empty('sombrero',(0,.03,.128),G); H.rotation_euler.x=R(-7); m=tela('somb'+C['n'],c); n=64; vs=[]
    pr=[(.186,.0),(.25,-.004),(ala,.006),(ala+.004,.014),(.25,.008),(.192,.012),(.186,.07),(.170,.125),(.10,.142),(.0,.128)]
    for r,z in pr:
        for i in range(n): a=i*TAU/n; vs.append((r*math.cos(a),r*1.04*math.sin(a),z+(.040*(max(0,r-.19)/.15)**1.5*abs(math.cos(a))**2)-(.018*max(0,1-abs(r*math.cos(a))/.05) if z>.12 else 0)))
    malla(vs,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(pr)-1) for i in range(n)],m,H); anillo(.191,.198,.026,.013,tela('cinta'+C['n'],cinta),H,n=16)
def lentes_sol(C,c='negro',montura='negro'):
    G=C['skinhead'].parent; l=mat('lsol'+C['n'],tuple(q*.6 for q in col(c)),.06,coat=1); g=mat('lmon'+C['n'],col(montura),.25)
    for s in(1,-1): ell((s*.064,-.180,.014),(.056,.009,.044),l,G); tube([(s*.064+.055*math.cos(a),-.181,.014+.043*math.sin(a)) for a in [i*TAU/10 for i in range(10)]],.0045,g,G,True); tube([(s*.118,-.174,.024),(s*.152,-.10,.024),(s*.170,.01,.014)],.0042,g,G)
    tube([(-.012,-.186,.022),(0,-.190,.026),(.012,-.186,.022)],.0045,g,G)
def cadena(C,c='dorado',dije=True,largo=.10):
    P=C['P']; f='skirt' in C; T=C['torso']; m=mat('cad'+C['n'],col(c),.22,metal=1); zt=.385 if f else .455; w=.062 if f else .080
    pts=[]
    for i in range(13): a=math.pi*i/12; x=w*math.cos(a); z=zt-largo*math.sin(a)**1.3; pts.append(P(x,z,.013))
    tube(pts,.0048 if f else .0062,m,T)
    if dije: p=P(0,zt-largo-.012,.016); ell(p,(.015,.006,.015),m,T)
def collar_perlas(C,c='blanco'):
    P=C['P']; m=mat('perla'+C['n'],col(c),.18,coat=.6); w=.070; z0=.415 if 'skirt' in C else .46
    for i in range(17): a=math.pi*i/16; ell(P(w*math.cos(a),z0-.050*math.sin(a),.007),.0088,m,C['torso'],seg=12)
def aretes(C,c='dorado',r=.026):
    G=C['skinhead'].parent; m=mat('aret'+C['n'],col(c),.25,metal=1)
    for s in(1,-1): tube([(s*.176,.02+r*math.cos(a),-.066-r+r*math.sin(a)) for a in [i*math.pi/4 for i in range(8)]],.004,m,G,True)
def reloj(C,c='dorado',lado=-1):
    el=C['arm%+d'%lado][1]; m=mat('relo'+C['n'],col(c),.25,metal=1); q=C.get('gr',1)*(.80 if 'skirt' in C else 1); anillo(.036*q,.036*q,-.205,.008,m,el,n=8); ell((lado*.040*q,0,-.205),(.008,.021,.021),m,el); ell((lado*.0465*q,0,-.205),(.004,.016,.016),mat('caratula',(.9,.9,.88),.2),el)
def delantal(C,c='verde',letrero=None):
    P=C['P']; T=C['torso']; m=tela('delan'+C['n'],c); f='skirt' in C; k=.80 if f else 1; g=C.get('gordo',0)
    zs=[.34-.44*i/14 for i in range(15)]; w=lambda z:k*(.085 if z>.20 else .085+.075*min(1,(.20-z)/.10)); y=P(0,-.10,.016).y-(.05 if f else .012); nx=8; k1=nx+1
    vs=[P(w(z)*(2*i/nx-1),z,.014) for z in zs for i in range(nx+1)]
    for j,z in enumerate((-.17,-.26,-.34)): vs+=[Vector((k*(.165+.008*j)*(2*i/nx-1),y-.012*j-(.055*j if f else .010*j)+.09*abs(2*i/nx-1)**2.5,z)) for i in range(nx+1)]
    r=len(zs)+3; malla(vs,[(j*k1+i,j*k1+i+1,(j+1)*k1+i+1,(j+1)*k1+i) for j in range(r-1) for i in range(nx)],m,T,.008)
    for s in(1,-1): tube([P(s*.078*k,.335,.014),P(s*.082*k,.40,.012),(s*.080*k,.0,.50 if not f else .435),(s*.05*k,.075,.49 if not f else .43)],.008,m,T)
    cinta(C,.095,.006,.008,m)
def corbata(C,c='vino',estampado=None,c2='blanco'):
    m=tela('corba'+C['n'],c,estampado,c2,.5); zs=[.43-.40*i/16 for i in range(17)]; w=lambda z:.012+.022*(.43-z)/.34 if z>.09 else max(.001,.034*(z-.03)/.06); panel(C['P'],zs,w,.014,m,C['torso'],.008,nx=4); ell((0,-.110,.450),(.018,.013,.018),m,C['torso'])
def panuelo(C,c='rojo',estampado='lunares',c2='blanco'):
    G=C['skinhead'].parent; m=tela('panu'+C['n'],c,estampado,c2); H=empty('panu',(0,.04,.088),G); H.rotation_euler.x=R(-14); ell((0,0,0),(.193,.196,.168),m,H,keep=lambda q:q.z>-.10); anillo(.190,.193,-.012,.012,m,H,n=16)
    for s in(1,-1): ell((s*.045,-.196,.035),(.042,.018,.024),m,H,(0,s*-28,0))
    ell((0,-.204,.024),(.017,.017,.017),m,H)
def cartera(C,c='vino',lado=1):
    m=mat('carte'+C['n'],col(c),.4,coat=.3); T=C['torso']; P=C['P']; f='skirt' in C; x=(.185 if f else .235)+.04*C.get('gordo',0); box((lado*x,-.03,-.17),(.06,.19,.14),m,T,.018); box((lado*(x+.031),-.03,-.135),(.008,.17,.06),m,T,.004); ell((lado*(x+.037),-.03,-.155),.010,mat('brass',(.75,.45,.12),.25,metal=1),T)
    zt=.36 if f else .42; tube([(lado*x,-.09,-.11)]+[P(lado*q,z,.014) for q,z in((.10,.02),(.05,.14),(-.02,.26),(-.07,zt-.02))]+[(-lado*.082,0,zt+.075),(-lado*.03,.115,zt-.05),(lado*.10,.13,.08),(lado*x,.04,-.11)],.0075,m,T)
def diadema(C,c='rosado'): G=C['skinhead'].parent; m=tela('diad'+C['n'],c); tube([(.186*math.cos(a),-.020,.075+.172*math.sin(a)) for a in [math.pi*i/10 for i in range(11)]],.012,m,G)
ACCESORIOS=dict(gorra=gorra,sombrero=sombrero,lentes_sol=lentes_sol,cadena=cadena,perlas=collar_perlas,aretes=aretes,reloj=reloj,delantal=delantal,corbata=corbata,panuelo=panuelo,cartera=cartera,diadema=diadema)
def pon(C,acc):
    """acc = ['aretes', ('gorra','azul'), ('gorra',{'c':'azul','atras':True})]"""
    for a in acc or []:
        n,k=(a,()) if isinstance(a,str) else (a[0],a[1])
        if n not in ACCESORIOS: raise ValueError(f'Accesorio desconocido: {n}. Hay: '+', '.join(ACCESORIOS))
        ACCESORIOS[n](C,**k) if isinstance(k,dict) else ACCESORIOS[n](C,*([k] if isinstance(k,str) else k))
# ---------- zapatos y piernas
ZAPATOS=('zapato','tenis','bota','chancleta','tacon')
def calza(C,K,tipo,c,piel,f):
    n=C['n']; c=col(c); m=mat('zap'+n+tipo,c,.35 if tipo!='tenis' else .6,coat=.4 if tipo in('zapato','tacon') else 0); z=.02 if f else 0; k=.80 if f else 1; w=mat('suelab',(.86,.85,.82),.6); neg=mat('sole',(.02,.012,.01),.7)
    if tipo=='tenis':
        blend([ell((0,-.055*k,-.420+z),(.050*k,.105*k,.036)),ell((0,.02,-.400+z),(.045*k,.055*k,.050))],.008,4,m,K); blend([ell((0,-.055*k,-.443+z),(.054*k,.114*k,.016)),ell((0,.022,-.443+z),(.049*k,.060*k,.016))],.007,3,w,K)
        for i in range(3): tube([(-.024*k,(-.045-.024*i)*k,-.387+z-.004*i*i),(0,(-.047-.024*i)*k,-.380+z-.004*i*i),(.024*k,(-.045-.024*i)*k,-.387+z-.004*i*i)],.0045,w,K)
    elif tipo=='bota':
        blend([ell((0,-.05*k,-.422+z),(.050*k,.110*k,.036)),tube([(0,.012,-.41+z),(0,.008,-.33),(0,.004,-.24)],[.052*k,.058*k,.064*k])],.009,4,m,K); box((0,-.045*k,-.452+z),(.098*k,.220*k,.018),neg,K,.007)
    elif tipo=='chancleta':
        blend([ell((0,-.05*k,-.425+z),(.040*k,.092*k,.024)),ell((0,.02,-.40+z),(.036*k,.045*k,.042))],.008,4,piel,K); box((0,-.045*k,-.449+z),(.092*k,.215*k,.018),m,K,.007); tube([(-.043*k,-.055*k,-.440+z),(-.022*k,-.080*k,-.402+z),(.022*k,-.080*k,-.402+z),(.043*k,-.055*k,-.440+z)],.011,m,K)
    elif tipo=='tacon':
        blend([ell((0,-.075,-.424),(.033,.058,.02)),ell((0,.01,-.40),(.031,.035,.03))],.006,3,m,K); tube([(0,.025,-.40),(0,.028,-.448)],[.014,.009],m,K)
    else:
        blend([ell((0,-.05*k,-.425+z),(.045*k,.105*k,.035)),ell((0,.02,-.41+z),(.042*k,.05*k,.04))],.008,4,m,K); box((0,-.045*k,-.452+z),(.092*k,.215*k,.016),neg,K,.007)
# ---------- faldas
def regazo(C,m,tipo,g=0):
    """La falda cuando esta sentada: cubre los muslos (y las canillas si es larga). reel.sienta la muestra."""
    k=1+.25*g; y=-(.25 if tipo=='mini' else .37); o=[ell((0,-.01,-.01),(.150*k,.125*k,.095)),ell((0,y*.5,-.012),(.10*k,abs(y)*.55,.070))]
    for s in(1,-1): o.append(tube([(s*.062,.0,-.015),(s*.066,y*.5,.0),(s*.070,y,.012)],[.092*k,.092*k,.086*k]))
    z={'larga':-.33,'bata':-.20,'vuelo':-.06}.get(tipo)
    if z:
        for x in(-.095,-.05,0,.05,.095): o.append(tube([(x*.8,y+.03,.02),(x*1.1,y-.045,-.03),(x*1.25,y-.050,z*.6),(x*1.4,y-.045,z)],[.050,.048,.036,.030]))
    r=blend(o,.009,4,m,C['hip']); r.hide_render=True; return r
FALDAS=dict(vuelo=(.155,.075,.50),mini=(.115,.055,.34),larga=(.150,.045,.77),lapiz=(.012,.0,.50),bata=(.085,.030,.62))
def falda(tipo,m,SK,gordo=0):
    if tipo not in FALDAS: raise ValueError(f'Falda desconocida: {tipo}. Hay: '+', '.join(FALDAS))
    fl,ru,lar=FALDAS[tipo]; n=144;k=22; vs=[]
    for j in range(k):
        v=j/(k-1); r=(.108+.05*math.sin(min(1,v*3)*math.pi/2)+fl*v**1.25)*(1+.32*gordo)
        for i in range(n): a=TAU*i/n; q=r*(1+ru*v*math.sin(a*13)+.02*v*math.sin(a*5+1)*(ru>0)); vs.append((q*math.cos(a),q*.88*math.sin(a),-lar*v))
    return malla(vs,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-1) for i in range(n)],m,SK,.008)

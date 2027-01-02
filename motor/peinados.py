# Peinados y barbas nuevos. G = grupo de la cabeza, P = proyector sobre la cara.
from lib import *
PH=('rizos','peinado','rapado','afro','trenzas','calvo','corona'); PM=('largo','mono','corto','afro','cola','trenzas','lacio','mono_bajo','rolos','colitas')
def _g(i): return i*math.pi*(3-5**.5)
def casco(k=1.): return [ell((0,.042,.082),(.170*k,.164*k,.145*k)),ell((0,.085,-.02),(.160*k,.118*k,.115*k))]
def patillas(G,m,g=1.):
    for s in(1,-1): tube([(s*.150,-.040,.09),(s*.159,-.032,.03),(s*.153,-.030,-.02)],[.018*g,.013*g,.005],m,G)
def hombre(C,G,P,tipo,m,ch,seed):
    if tipo=='rapado':
        import chars; chars.rizos(G,m,.0135,.126,seed,rx=.169,ry=.166,rz=.143,cy=.030); patillas(G,m,.7); return
    if tipo=='afro':
        random.seed(seed); o=[ell((0,.085,.135),(.205,.185,.175)),ell((0,.095,-.01),(.190,.135,.13))]; n=420
        for i in range(n):
            z=1-1.45*(i+.5)/n; q=math.sqrt(max(0,1-z*z)); a=_g(i); p=Vector((.222*q*math.cos(a),.05+.212*q*math.sin(a),.125+.196*z))
            if p.y<-.02 and p.z<.125: continue
            if p.y<.03 and p.z<.02: continue
            o.append(ell(p,.021*random.uniform(.8,1.25),seg=10))
        blend(o,.006,1,m,G); patillas(G,m); return
    if tipo=='trenzas':
        blend(casco(.985),.0055,3,mat('cuero'+C['n'],tuple(c*.35 for c in C['sk']),.6),G); o=[]
        for i in range(9):
            u=-1+2*i/8; x=.150*math.sin(u*1.25); arc=math.sqrt(max(.05,1-(x/.176)**2)); c=[]
            for j in range(15):
                a=R(43+j*10.8); c.append((x*(1-.25*max(0,j-9)/5),.042-.170*arc*math.cos(a),.082+.152*arc*math.sin(a) if a<math.pi else .082+.10*math.sin(a)*1.6))
            c+=[(x*.7,.215,-.06),(x*.75,.205,-.13),(x*.8,.195,-.20)]; o.append(tube(c,[.0135+.0032*(j%2) for j in range(len(c)-1)]+[.007]))
        blend(o,.005,0,m,G); patillas(G,m,.7); return
    if tipo=='corona':
        random.seed(seed); o=[]
        for i in range(170):
            a=R(-28+236*random.random()); z=random.uniform(-.075,.065); k=1-.10*abs(z)/.07; o.append(ell((.167*k*math.cos(a),.040+.165*k*math.sin(a),z),.019*random.uniform(.8,1.2),seg=10))
        blend(o,.0055,1,m,G); return
    if tipo!='calvo': raise ValueError(f'Pelo de hombre desconocido: {tipo}. Hay: '+', '.join(PH))
def barba(G,cara,tipo,m,seed=2):
    """'completa', 'candado' o 'perilla'. Se siembra pareja sobre la piel de la cara."""
    if tipo not in('completa','candado','perilla'): raise ValueError('Barba: completa, candado o perilla')
    def va(p):
        x,y,z=abs(p.x),p.y,p.z
        if y>.0 or z<-.225 or (z<-.13 and y>-.050): return False
        if (x/.068)**2+((z+.110)/.036)**2<1 or (x<.05 and z>-.11): return False
        if tipo=='completa': return z<(-.084+(x-.055)*.95 if x>.055 else -.10)
        a,b=(.074,.105) if tipo=='candado' else (.036,.060); return (x/a)**2+((z+.125 if tipo=='candado' else z+.175)/b)**2<1 and z<-.082
    V=[(v.co.copy(),v.normal.copy()) for v in cara.data.vertices if va(v.co)]; random.seed(seed); random.shuffle(V); o=[]; H={}; d=.0088
    for p,n in V:
        k=tuple(int(math.floor(c/d)) for c in p)
        if any((p-q).length<d for a in(-1,0,1) for b in(-1,0,1) for c in(-1,0,1) for q in H.get((k[0]+a,k[1]+b,k[2]+c),())): continue
        H.setdefault(k,[]).append(p); o.append(ell(p+n*.002,.0098*random.uniform(.85,1.15),seg=8))
    if tipo=='completa':
        for s in(1,-1): o.append(tube([(s*.153,-.040,.05),(s*.150,-.050,-.0),(s*.142,-.055,-.035)],[.011,.014,.014]))
    blend(o,.0046,1,m,G)
def _mechones(G,m,n,largo,seed,onda=.0045,base=.0,punta=.30,gordo=1.,abre=.045,fr=-52):
    """Melena de mechones (misma receta que 'largo', con largo y onda ajustables)."""
    random.seed(seed); o=[ell((0,.05,.075),(.176,.165,.155)),ell((0,.10,-.04),(.165,.10,min(.17,largo*.45)))]
    if largo>.40: o.append(ell((0,.11,-.22),(.15,.075,.17)))
    for i in range(n):
        a=R(fr+(180-2*fr)*i/(n-1)); ca,sa=math.cos(a),math.sin(a); sd=1 if ca>0 else -1; lay=random.random(); L=largo*random.uniform(.94,1.04)
        pts=[Vector((ca*.03+.01,-.03+sa*.05,.222)),Vector((ca*.115,.03+sa*.115,.195))]; rad=[.016,.024]; ph=random.uniform(0,6.28)
        for j in range(9):
            v=j/8; z=.10-L*v; rr=.182+abre*math.sin(v*2.6)+.018*lay; w=onda*math.sin(ph+v*13)*min(1,v*3); x=rr*ca-w*sa; y=.035+rr*.92*sa+w*ca
            if sa<-.1: y=max(y,-.115+.05*abs(v-.3)); x=sd*max(abs(x),.150+.02*lay)
            pts.append(Vector((x,y,z))); rad.append((.027-.008*lay)*gordo*(1-(1-punta)*v**2.2))
        o.append(tube(pts,rad))
    return o
def _frente(o):
    for s in(1,-1):
        for i in range(8): u=i/7; o.append(tube([(s*.012+.0*u,-.075+.10*u,.222-.0*u),(s*(.075+.05*u),-.105+.12*u,.175),(s*.150,-.045+.10*u,.085),(s*.166,.05+.05*u,.0)],[.014,.024,.022,.014]))
    return o
def mujer(C,G,P,tipo,m,ch,seed,liga):
    if tipo=='corto': blend(_mechones(G,m,46,.30,6,.002,punta=.80,abre=.040),.0066,1,m,G); return
    if tipo=='lacio': blend(_mechones(G,m,54,.60,8,.0004,punta=.75,abre=.020),.0066,1,m,G); return
    if tipo=='afro':
        random.seed(seed); o=[ell((0,.105,.125),(.240,.195,.205)),ell((0,.115,.02),(.185,.13,.13))]; n=520
        for i in range(n):
            z=1-1.60*(i+.5)/n; q=math.sqrt(max(0,1-z*z)); a=_g(i); p=Vector((.262*q*math.cos(a),.065+.225*q*math.sin(a),.10+.235*z))
            if p.y<-.02 and p.z<.128 and abs(p.x)<.17: continue
            if p.y<.0 and p.z<.05: continue
            o.append(ell(p,.026*random.uniform(.8,1.25),seg=10))
        blend(o,.0066,1,m,G); return
    if tipo=='trenzas':
        random.seed(seed); blend(_frente(casco(1.0)),.006,2,m,G); k=30
        for i in range(k):
            a=R(-24+228*i/(k-1)); ca,sa=math.cos(a),math.sin(a); L=.52*random.uniform(.92,1.05); sale=.170+.012*(i%3); c=[(ca*.05,.03+sa*.05,.228),(ca*.135,.035+sa*.13,.165)]; nn=26
            for j in range(nn): v=j/(nn-1); rr=sale+.028*math.sin(v*2.4); y=.035+rr*.92*sa; c.append((rr*ca,max(y,-.075),.075-L*v))
            tube(c,[.013,.014]+[(.0142 if j%2 else .0098) for j in range(nn-1)]+[.005],m,G,res=2)
            if i%4==1: ell(c[-3],(.0135,.0135,.017),mat('cuenta',(.85,.55,.12),.25,metal=1),G,seg=12)
        return
    o=_frente(casco(1.02)) if tipo!='rolos' else []
    if tipo=='cola':
        blend(o,.006,2,m,G); tube([(.036*math.cos(a),.205+.012*math.sin(a),.155+.036*math.sin(a)) for a in [i*math.pi/5 for i in range(10)]],.013,liga,G,True); random.seed(seed); q=[]
        for i in range(16): a=i*2.4; r=.030*math.sqrt(i/16); q.append(tube([(r*math.cos(a),.19,.155+r*math.sin(a)),(1.7*r*math.cos(a),.262,.150+r*math.sin(a)),(2.0*r*math.cos(a),.285+r*math.sin(a),.02),(1.8*r*math.cos(a),.262+r*math.sin(a),-.14),(.8*r*math.cos(a),.245+.6*r*math.sin(a),-.27-.03*random.random())],[.016,.024,.026,.022,.005]))
        blend(q,.006,1,m,G)
    elif tipo=='mono_bajo':
        blend(o,.006,2,m,G); q=[ell((0,.225,.02),(.075,.058,.072))]+[tube([(.066*math.cos(a+t*.9)*(1-.55*t),.235+.040*t,.02+.062*math.sin(a+t*.9)*(1-.55*t)) for t in(0,.33,.66,1)],[.018,.018,.016,.010]) for a in [i*TAU_/7 for i in range(7)]]; blend(q,.005,1,m,G)
    elif tipo=='colitas':
        blend(o,.006,2,m,G); random.seed(seed)
        for s in(1,-1):
            tube([(s*(.158+.006*math.sin(a)),.07+.030*math.cos(a),.135+.030*math.sin(a)) for a in [i*math.pi/4 for i in range(8)]],.013,liga,G,True); q=[ell((s*.232,.07,.130),.062)]
            for i in range(70): z=1-2*(i+.5)/70; w=math.sqrt(1-z*z); a=_g(i); q.append(ell((s*.232+.066*w*math.cos(a),.07+.066*w*math.sin(a),.130+.066*z),.019*random.uniform(.8,1.2),seg=8))
            blend(q,.0055,1,m,G)
    elif tipo=='rolos':
        blend(casco(1.0),.0055,3,m,G); cs=[mat('rolo%d'%i,c,.45) for i,c in enumerate(((.86,.28,.42),(.28,.56,.82),(.34,.70,.52)))]
        for fila,(a,z0) in enumerate(((R(20),0),(R(55),0),(R(90),0),(R(125),0),(R(158),0))):
            w=.062; xs=(-1,0,1) if fila%2==0 else (-.52,.52)
            for x in xs:
                x*=.118; arc=math.sqrt(max(.1,1-(x/.20)**2)); c=Vector((x,.042-.186*arc*math.cos(a),.082+.172*arc*math.sin(a))); d=Vector((1,0,-x*3.2)).normalized(); tube([c-d*w*.78,c+d*w*.78],.036,cs[(fila+int(x*20))%3],G); tube([c-d*w*.60,c+d*w*.60],.0385,m,G)
    else: raise ValueError(f'Pelo de mujer desconocido: {tipo}. Hay: '+', '.join(PM))
TAU_=2*math.pi

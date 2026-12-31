from lib import *
def hand(parent,m,side):
    o=[ell((0,0,-.045),(.021,.034,.045))]
    for i,y in enumerate((-.026,-.009,.009,.025)):
        L=(.066,.076,.072,.056)[i]
        o.append(tube([(0,y,-.07),(-.004*side,y*1.1,-.07-L*.55),(-.016*side,y*1.1,-.07-L)],[.0115,.011,.009]))
    o.append(tube([(0,-.025,-.03),(-.008*side,-.05,-.055),(-.014*side,-.055,-.085)],[.013,.012,.01]))
    return blend(o,.0045,3,m,parent)
def arm(C,side,x,z,skin,sleeve,female):
    sh=empty('sh',(x*side,0,z),C['torso']); el=empty('el',(0,0,-.26),sh); wr=empty('wr',(0,0,-.235),el)
    r=.036 if female else .043
    blend([tube([(0,0,0),(0,0,-.14),(0,0,-.265)],[r*1.05,r,r*.88]),ell((0,0,-.26),r*.9)],.008,4,skin,sh)
    blend([tube([(0,0,.01),(0,.003,-.1),(0,0,-.24)],[r*.86,r*.95,r*.66]),ell((0,0,0),r*.88)],.008,4,skin,el)
    hand(wr,skin,side)
    if female:
        blend([ell((0,0,-.035),(.068,.07,.075)),ell((0,0,0),(.055,.055,.05))],.009,5,sleeve,sh)
        tube([(.053*math.cos(a),.053*math.sin(a),-.095) for a in [i*math.pi/4 for i in range(8)]],.009,C['trim'],sh,True)
    else:
        blend([tube([(0,0,.0),(-.0,0,-.1),(0,0,-.2)],[.062,.066,.072]),ell((0,0,0),.064)],.009,5,sleeve,sh)
        tube([(.07*math.cos(a),.07*math.sin(a),-.195) for a in [i*math.pi/4 for i in range(8)]],.0085,sleeve,sh,True)
    C['arm%+d'%side]=(sh,el,wr)
def head(C,female,skin,lipm,hairm,iris):
    H=empty('head',(0,-.01,.0),C['neck']); C['head']=H
    c=(0,0,.235)
    G=empty('hg',c,H)
    f=female
    p=[ell((0,.02,.035),(.163,.172,.172)),ell((0,-.03,-.06),(.128 if f else .134,.125,.125 if f else .14)),
       ell((0,-.075,-.158 if f else -.17),(.045 if f else .062,.045,.036 if f else .042)),
       ell((.068,-.078,-.068),(.062,.05,.055)),ell((-.068,-.078,-.068),(.062,.05,.055)),
       tube([(0,-.145,.03),(0,-.168,-.015),(0,-.185 if f else -.195,-.045)],[.012,.015,.019] if f else [.017,.022,.028]),
       tube([(0,.03,-.1),(0,.03,-.2),(0,.035,-.32)],[.055,.052,.062] if f else [.07,.068,.078])]
    n=.013 if f else .02
    for s in(1,-1):
        p+=[ell((s*n*1.25,-.165,-.052),n),ell((s*.163,.025,-.02),(.017,.03,.046),rot=(0,s*12,s*-20))]
    hd=blend(p,.006,11,skin,G); P=Proj(hd); C['skinhead']=hd
    dark=mat('lash',(.012,.007,.006),.4); white=mat('eyew',(.93,.92,.9),.12,coat=1)
    C['eyes']=[];C['lids']=[]
    for s in(1,-1):
        er=.05 if f else .046
        E=empty('eye',(s*.064,-.112,.018),G)
        ell((0,0,0),er,white,E)
        I=empty('iris',(0,0,0),E); C['eyes'].append(I)
        ell((0,-er*.80,0),(er*.55,er*.24,er*.55),mat('ir'+C['n'],iris,.15,coat=1),I)
        ell((0,-er*.90,0),(er*.30,er*.155,er*.30),mat('pup',(.005,.004,.004),.1,coat=1),I)
        ell((-er*.17,-er*1.035,er*.2),er*.09,mat('hl',(1,1,1),emit=5),I); ell((er*.15,-er*1.03,-er*.17),er*.045,mat('hl',(1,1,1)),I)
        L=empty('lid',(0,0,0),E); C['lids'].append(L)
        ell((0,0,0),er*1.09,skin,L,keep=lambda v:v.z>-.02)
        a=[R(t) for t in range(200,341,14)]
        tube([(math.cos(t)*er*1.09,math.sin(t)*er*1.09,-.001) for t in a],[.001]+[.0042 if f else .0026]*(len(a)-2)+[.001],dark,L)
        if f:
            for k,t in enumerate((325,336,347) if s>0 else (215,204,193)):
                t=R(t); d=Vector((math.cos(t),math.sin(t),0)); tube([d*er*1.08,d*er*1.25+Vector((0,0,.004)),d*er*1.42+Vector((0,0,.014))],[.003,.0022,.0005],dark,L)
        LL=empty('ll',(0,0,0),E); ell((0,0,0),er*1.07,skin,LL,keep=lambda v:v.z<.02); LL.rotation_euler.x=R(38); 
        # cejas
        B=empty('brow',(0,0,0),G); C.setdefault('brows',[]).append(B)
        xs=[.022,.05,.085,.115]; zs=[.094,.106,.104,.082] if f else [.096,.103,.098,.080]
        tube([P(s*x,z,.002) for x,z in zip(xs,zs)],[.005,.0065,.0055,.0015] if f else [.008,.0105,.009,.003],mat('br'+C['n'],C.get('brow',(.02,.01,.007)),.6),B)
    # boca
    mz=-.108; mp=P(0,mz); M=empty('mouth',(0,mp.y,mz),G); C['mouth']=M
    w=.043 if f else .048
    def mq(x,z): q=P(x,mz+z); return Vector((x,q.y-mp.y,z))
    ring=[]
    for i in range(12):
        t=i*math.pi/6; x=w*math.cos(t); z=.017*math.sin(t)+9*x*x; ring.append(mq(x,z)-Vector((0,.001,0)))
    rr=[(.0062 if f else .0045)*(1 if abs(math.cos(i*math.pi/6))<.8 else .6) for i in range(12)]
    inner=bpy.data.meshes.new('in'); c0=mq(0,.001)-Vector((0,.0015,0))
    inner.from_pydata([c0]+[v for v in ring],[],[(0,i+1,(i+1)%12+1) for i in range(12)]); link(bpy.data.objects.new('in',inner),M,mat('mouthin',(.10,.012,.015),.6))
    tube([mq(x*w,.0085+9*(x*w)**2)-Vector((0,.003,0)) for x in(-.62,-.3,0,.3,.62)],[.002,.0045,.005,.0045,.002],mat('teeth',(.95,.93,.88),.2),M)
    tube(ring,rr,lipm,M,True)
    if C.get('must'):
        for s in(1,-1):
            tube([P(s*x,z,.003) for x,z in((.004,-.079),(.022,-.079),(.042,-.087),(.054,-.097))],[.006,.0075,.0055,.001],hairm,G)
    if C.get('old'):
        w=mat('wr'+C['n'],C['old'],.6)
        for z,a in((.128,.07),(.146,.06)): tube([P(x,z-abs(x)*.10,-.0012) for x in(-a,-a/2,0,a/2,a)],[.0004,.0022,.0026,.0022,.0004],w,G)
        for s in(1,-1):
            tube([P(s*x,z,-.0012) for x,z in((.034,-.058),(.055,-.082),(.064,-.112))],[.0006,.003,.0006],w,G)
            for q in(0,1): tube([P(s*.118,.022-q*.014,-.001),P(s*.134,.030-q*.022,-.001)],[.002,.0004],w,G)
            g=mat('marco',(.02,.015,.012),.25); tube([(s*.064+.052*math.cos(a),-.176-.004*math.cos(a)*s,.014+.044*math.sin(a)) for a in [i*math.pi/5 for i in range(10)]],.0042,g,G,True)
            tube([(s*.115,-.172,.02),(s*.150,-.10,.022),(s*.166,.01,.012)],.0036,g,G)
        tube([(-.013,-.181,.018),(0,-.187,.024),(.013,-.181,.018)],.0036,g,G)
    return G,P
def rizos(G,hairm,rad,front,seed,rx=.176,ry=.170,rz=.152,cy=.042,cz=.082):
    random.seed(seed); o=[ell((0,cy,cz),(rx,ry,rz)),ell((0,.085,-.02),(.164,.12,.12))]; n=330; g=math.pi*(3-5**.5)
    for i in range(n):
        z=1-1.35*(i+.5)/n; q=math.sqrt(max(0,1-z*z)); a=i*g; d=Vector((q*math.cos(a),q*math.sin(a),z)); 
        p=Vector((d.x*rx,cy+d.y*ry,cz+d.z*rz))
        if p.y<-.04 and p.z<front: continue
        if p.y<.03 and p.z<.03: continue
        o.append(ell(p,rad*random.uniform(.8,1.2),seg=10))
    return blend(o,.0055,1,hairm,G)
def hombre(n,cs,cp,ch,old=False,must=False,hair='rizos',seed=1,sk=(.36,.155,.07),cartuchera=False):
    C={'n':n,'must':must}
    if old: C['old']=(.20,.075,.035); C['brow']=ch
    skin=mat('skinJ'+('' if sk==(.36,.155,.07) else n),sk,.42,.12); shirt=mat('cam'+n,cs,.8); pant=mat('pan'+n,cp,.85)
    hairm=mat('hair'+n,ch,.6)
    C['root']=empty('J'); C['hip']=empty('hip',(0,0,.86),C['root']); C['torso']=empty('torso',(0,0,0),C['hip']); C['neck']=empty('neck',(0,0,.52),C['torso'])
    t=blend([ell((0,0,.36),(.175,.108,.14)),ell((0,0,.18),(.15,.105,.2)),ell((0,0,.02),(.165,.118,.11)),ell((.13,0,.42),(.07,.07,.06)),ell((-.13,0,.42),(.07,.07,.06)),
      tube([(0,.01,.4),(0,.01,.5)],[.09,.062]),ell((0,0,-.06),(.196,.14,.10)),ell((0,0,-.03),(.182,.13,.10))],.011,6,shirt,C['torso'])
    tube([(.082*math.cos(R(a)),.012+.086*math.sin(R(a)),.492+.012*math.sin(R(a))) for a in range(-62,243,38)],.020,shirt,C['torso'])
    P=Proj(t); zz=lambda a,b:[a+(b-a)*i/16 for i in range(17)]
    C['P']=P
    yb=min(P(.055,.33).y,P(.055,.29).y); box((.088,yb+.006,.285),(.078,.022,.085),shirt,C['torso'],.005,(0,0,14)); box((.088,yb+.003,.325),(.084,.026,.022),shirt,C['torso'],.005,(0,0,14))
    if old:
        for s in(1,-1): tube([P(s*.075,z,.002) for z in zz(.42,-.05)],.0,shirt,C['torso'])
    be=mat('cinto',(.05,.022,.012),.4); tube([(.150*math.cos(a),.112*math.sin(a),-.150) for a in [i*math.pi/6 for i in range(12)]],.021,be,C['torso'],True)
    if cartuchera:
        box((.165,-.04,-.20),(.07,.11,.14),be,C['torso'],.012); tube([(.165,-.06,-.12),(.165,-.065,-.05)],.012,mat('mango',(.85,.12,.03),.4),C['torso']); tube([(.165,-.02,-.12),(.165,-.02,-.04)],.011,mat('mango2',(.9,.6,.02),.4),C['torso'])
    tube([P(0,z,0) for z in zz(.40,-.12)],.0065,shirt,C['torso'])
    for z in(.36,.27,.18,.09,0): ell(P(0,z,.004),(.008,.004,.008),mat('btn',(.55,.42,.25),.3),C['torso'])
    for s in(1,-1):
        me=bpy.data.meshes.new('cu'); me.from_pydata([(s*.006,-.088,.482),(s*.078,-.062,.512),(s*.092,-.095,.452),(s*.050,-.122,.405)],[],[(0,1,2,3)]); o=link(bpy.data.objects.new('cu',me),C['torso'],shirt); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.014; so.offset=0; bv=o.modifiers.new('b','BEVEL'); bv.width=.005; bv.segments=2
    for s in(1,-1):
        arm(C,s,.19,.415,skin,shirt,False)
        L=empty('leg',(s*.078,0,-.02),C['hip']); K=empty('knee',(0,0,-.39),L); C['leg%+d'%s]=(L,K)
        blend([tube([(0,0,.04),(0,0,-.2),(0,0,-.4)],[.098,.088,.074]),ell((0,0,-.39),.074)],.012,4,pant,L)
        blend([ell((0,0,0),.074),tube([(0,0,0),(0,0,-.2),(0,0,-.405)],[.074,.07,.076])],.012,3,pant,K)
        blend([ell((0,-.05,-.425),(.045,.105,.035)),ell((0,.02,-.41),(.042,.05,.04))],.008,4,mat('shoe',(.10,.035,.015),.25,coat=.6),K)
        box((0,-.045,-.452),(.092,.215,.016),mat('sole',(.02,.012,.01),.7),K,.007)
    G,P=head(C,False,skin,mat('lipJ',(.30,.10,.06),.4,.1),hairm,(.20,.085,.025))
    if hair=='rizos': rizos(G,hairm,.020 if not old else .017,.115 if not old else .15,seed)
    else:
        o=[ell((0,.042,.082),(.176,.168,.15)),ell((0,.085,-.02),(.166,.12,.13))]
        for i in range(17):
            u=-1+2*i/16; x=u*.135; z0=.125-.035*u*u; h=.05*(1-.5*u*u)
            o.append(tube([(x*.98,-.118+.06*u*u,z0+.012),(x+.01,-.125+.07*u*u,z0+.04+h*.45),(x*1.08+.012,-.03,.205+h*.45-.045*u*u),(x*1.12,.1,.2-.04*u*u),(x*1.0,.2,.07)],[.006,.018,.022,.022,.012]))
        blend(o,.0055,1,hairm,G)
    for s in(1,-1): tube([(s*.150,-.040,.09),(s*.159,-.032,.03),(s*.153,-.030,-.02)],[.018,.013,.005],hairm,G)
    if must:
        for s in(1,-1): tube([P(s*x,z,.005) for x,z in((.003,-.080),(.024,-.079),(.046,-.089),(.056,-.100))],[.009,.011,.008,.002],hairm,G)
    return C
def mujer(n,cd,ct,ch,pelo='largo',pant=None,sk=(.56,.285,.165),flor=False,iris=(.13,.055,.018),old=False):
    C={'n':n}
    if old: C['old']=(sk[0]*.62,sk[1]*.55,sk[2]*.5); C['brow']=(.30,.29,.28)
    skin=mat('skinM'+n,sk,.42,.12); dr=mat('dress'+n,cd,.7); C['dressmat']=dr; C['trim']=mat('trim'+n,ct,.5)
    hairm=mat('hair'+n,ch,.45,coat=.1)
    C['root']=empty('M'); C['hip']=empty('hip',(0,0,.84),C['root']); C['torso']=empty('torso',(0,0,0),C['hip']); C['neck']=empty('neck',(0,0,.47),C['torso'])
    t=blend([ell((0,0,.31),(.135,.09,.12)),ell((.05,-.045,.29),(.062,.058,.06)),ell((-.05,-.045,.29),(.062,.058,.06)),ell((0,0,.12),(.098,.078,.17)),ell((0,.0,-.01),(.135,.105,.09)),ell((.1,0,.375),(.055,.055,.045)),ell((-.1,0,.375),(.055,.055,.045))],.0095,6,dr,C['torso'])
    blend([ell((0,.005,.385),(.10,.062,.045)),tube([(0,.02,.38),(0,.02,.5)],[.06,.05])],.007,5,skin,C['torso'])
    tube([(.088*math.cos(a),.004+.07*math.sin(a),.402+.02*math.sin(a)) for a in [i*math.pi/6 for i in range(12)]],.010,C['trim'],C['torso'],True)
    tube([(.115*math.cos(a),.095*math.sin(a),.07) for a in [i*math.pi/6 for i in range(12)]],.020,C['trim'],C['torso'],True)
    box((0,-.112,.07),(.045,.015,.04),mat('brass',(.75,.45,.12),.25,metal=1),C['torso'],.006)
    # falda
    if pant:
        pm=mat('pan'+n,pant,.8); blend([ell((0,.005,-.02),(.150,.120,.11)),tube([(0,0,-.05),(0,0,.045)],[.14,.108]),ell((.075,0,-.06),(.09,.105,.11)),ell((-.075,0,-.06),(.09,.105,.11))],.01,4,pm,C['hip'])
    SK=empty('skirt',(0,0,.07),C['hip']); C['skirt']=SK; n=144; k=22; vs=[];fs=[]
    for j in range(k):
        v=j/(k-1); r=.108+.05*math.sin(min(1,v*3)*math.pi/2)+.155*v**1.25
        for i in range(n):
            a=2*math.pi*i/n; q=r*(1+.075*v*math.sin(a*13)+.02*v*math.sin(a*5+1)); vs.append((q*math.cos(a),q*.88*math.sin(a),-.50*v))
    for j in range(k-1):
        for i in range(n): fs.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    me=bpy.data.meshes.new('sk'); me.from_pydata(vs,[],fs); [setattr(p,'use_smooth',True) for p in me.polygons]
    o=link(bpy.data.objects.new('sk',me),SK,dr); o.hide_render=bool(pant); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.008
    for s in(1,-1):
        arm(C,s,.148,.375,skin,dr,True)
        L=empty('leg',(s*.062,0,-.02),C['hip']); K=empty('knee',(0,0,-.37),L); C['leg%+d'%s]=(L,K)
        tube([(0,0,0),(0,0,-.2),(0,0,-.37)],[.07,.06,.046],skin,L)
        blend([ell((0,0,0),.046),tube([(0,0,0),(0,.012,-.12),(0,.004,-.3),(0,0,-.39)],[.045,.047,.028,.027]),ell((0,-.05,-.415),(.027,.075,.022))],.007,4,skin,K)
        if pant:
            blend([tube([(0,0,.02),(0,0,-.2),(0,0,-.38)],[.088,.076,.058]),ell((0,0,-.37),.058)],.01,3,pm,L); blend([ell((0,0,0),.058),tube([(0,0,0),(0,.006,-.15),(0,.004,-.36)],[.058,.056,.042])],.01,3,pm,K)
        w=C['trim']; blend([ell((0,-.075,-.424),(.033,.058,.02)),ell((0,.01,-.40),(.031,.035,.03))],.006,3,w,K); tube([(0,.025,-.40),(0,.028,-.448)],[.014,.009],w,K)
    G,P=head(C,True,skin,mat('lipM',(.52,.045,.05),.28,.1),hairm,iris)
    if pelo=='largo':
        random.seed(5); o=[ell((0,.05,.075),(.176,.165,.155)),ell((0,.10,-.06),(.165,.10,.17)),ell((0,.11,-.22),(.15,.075,.17))]
        H=[]
        for i in range(46):
            u=i/45; a=R(-52+284*u)  # alrededor de la cabeza, dejando la cara libre
            ca,sa=math.cos(a),math.sin(a)
            side=1 if ca>0 else -1; lay=random.uniform(0,1)
            top=Vector((ca*.03+.01,-.03+sa*.05,.222)); L=random.uniform(.44,.56)-(.05 if sa<0 else 0)
            pts=[top,Vector((ca*.115,.03+sa*.115,.195))]; rad=[.016,.024]
            ph=random.uniform(0,6.28)
            for j in range(9):
                v=j/8; z=.10-L*v; rr=.182+.045*math.sin(v*2.6)+.018*lay
                w=.0045*math.sin(ph+v*13)*min(1,v*3); w2=.0045*math.cos(ph+v*13)*min(1,v*3)
                x=(rr+w)*ca-w2*sa; y=.035+(rr*.92+w)*sa+w2*ca
                if sa<-.1: y=max(y,-.115+.05*abs(v-.3)); x=side*max(abs(x),.150+.02*lay)
                pts.append(Vector((x,y,z))); rad.append((.027-.008*lay)*(1-.72*v**2.2))
            o.append(tube(pts,rad))
        blend(o,.0066,1,hairm,G)
    else:
        rizos(G,hairm,.021,.118,9)
        random.seed(4); o=[ell((0,.10,.285),(.125,.115,.10))]; g=math.pi*(3-5**.5)
        for i in range(150):
            z=1-1.8*(i+.5)/150; q=math.sqrt(1-z*z); a=i*g; o.append(ell((.13*q*math.cos(a),.10+.12*q*math.sin(a),.285+.105*z),.027*random.uniform(.8,1.2),seg=10))
        blend(o,.006,1,hairm,G); tube([(.085*math.cos(a),.075+.08*math.sin(a),.215-.02*math.sin(a)) for a in [i*math.pi/5 for i in range(10)]],.014,dr,G,True)
        for s in(1,-1): tube([(s*.172+.0,.02+.024*math.cos(a),-.085+.024*math.sin(a)) for a in [i*math.pi/4 for i in range(8)]],.0035,mat('brass',(.75,.45,.12),.25,metal=1),G,True)
    if flor:
        F=empty('flor',(-.182,-.075,.075),G); F.rotation_euler=(R(10),R(-25),R(-55)); fm=mat('petal',(.72,.012,.02),.45,.1)
        for i in range(6):
            a=i*math.pi/3; ell((.034*math.cos(a),-.004,.034*math.sin(a)),(.032,.010,.022),fm,F,(18*math.sin(a),-math.degrees(a),0))
        ell((0,-.012,0),.013,mat('polen',(.95,.62,.08),.5),F)
    return C
def pose(C,arms,look=(0,0),lid=-32,mouth=.2,headrot=(0,0,0)):
    for s,k in((1,'arm+1'),(-1,'arm-1')):
        if s in arms:
            for o,e in zip(C[k],arms[s]): o.rotation_euler=[R(a) for a in e]
    for I in C['eyes']: I.rotation_euler=(R(look[1]),0,R(look[0]))
    for L in C['lids']: L.rotation_euler.x=R(lid)
    C['mouth'].scale=(1,1,mouth); C['head'].rotation_euler=[R(a) for a in headrot]


exec(open(D+'comun.py').read())
sets.calle(False); area((-1,-4.5,2.6),(0,-.8,1.2),2.6,85,(1,.92,.80)); Y,rs=sets.yipeta(); lag=lagrima(RA); KR=U_.carrito(); vt=U_.vasito(); vt2=U_.vasito(); ll=U_.llave(); LT=U_.letrero('SE VENDE'); LC=U_.letrero('CERRADO')
Mg=mano_libre(mat('skc',(.52,.27,.155),.42,.12),mat('mgc',(.10,.12,.20),.7),.043); TO=(RA,CO,AM,MU)
oro=mat('oro',(.85,.55,.12),.2,metal=1); CAD=tube([(.082*math.cos(a),-.02-.105*max(0,-math.sin(a))+.07*max(0,math.sin(a)),.475-.075*max(0,-math.sin(a))) for a in [i*math.pi/8 for i in range(16)]],.008,oro,RA['torso'],True)
def carro(x,y=0): Y.location=(x,y,0); [setattr(w.rotation_euler,'y',x/.40) for w in rs]
def ocupa(C,x,y,rz=0):
    para(C,Y.location.x+x,Y.location.y+y,rz)
    for s in('+1','-1'): C['leg'+s][0].scale=(.01,)*3
    if 'skirt' in C: C['skirt'].scale=(.72,.62,.35)
def base(t,cad=0):
    lag(0,0); CAD.hide_render=not cad; fuera(Y,KR,vt,vt2,ll,LT,LC,Mg); DG.lejos(CA,30)
    for i,C in enumerate(TO):
        para(C,60+i*2,0,0); quieto(C)
        for s in('+1','-1'): C['leg'+s][0].scale=(1,1,1)
        if 'skirt' in C: C['skirt'].scale=(1,1,1)
def llena(t):
    for i,(C,x,y,rz) in enumerate(((RA,.26,-.36,0),(CO,.58,.34,-6),(MU,-.40,-.34,6),(AM,-.07,.34,0))):
        ocupa(C,x,y,rz); C['torso'].rotation_euler.y=R(4*math.sin(t*6+i)); brazos(C,{1:((-30,-8,0),(-60,0,0),(0,0,0)),-1:((-30,8,0),(-60,0,0),(0,0,0))}); cara(C,'risa' if i!=1 else 'feliz',.5+.35*math.sin(t*8+i*2),head=(-4,6*math.sin(t*5+i),0))
    brazos(RA,{1:((-50,-4,0),(-30,0,0),(0,0,0)),-1:((-50,4,0),(-30,0,0),(0,0,0))}); brazos(MU,{-1:((-165,-20+8*math.sin(t*7),0),(-14,0,0),(0,0,0))}); brazos(AM,{1:((-160,16,0),(-20,0,0),(0,0,0))})
def c01(p,t,k,v):
    base(t,1); carro(.35+mix(0,2.7,max(0,(t-2.2)/1.7)**2),-.3); Y.location.z=.008*math.sin(t*30); llena(t); cam((.55-.3*k,-4.9+.4*min(1,t/2.3),1.50),(.42,-.3,1.28),42,6)
def c02(p,t,k,v):
    base(t,1); carro(.6+.5*t+.75*t*t,.2); llena(t); q=ss((t-.7)/.5); r=ss((t-2.5)/.5); DG.sentado(CA,-.18,-2.55,mix(24,34,q)); DG.cara_p(CA,feliz=.5*(1-q),triste=q,look=(10*q-8*r,4-14*r),head=(-4+16*r,0,30*q-22*r),blink=bl(t,1.3,2.9)); DG.menea(CA,t,24*(1-q)); cam((.10,-4.35+.45*k,.62),(-.02,-2.4,.56),48,4)
def c03(p,t,k,v):
    base(t); w=0
    if t<2.05:
        LC.location=(.62,.55,0); LC.scale=(1.1,)*3; para(RA,-.18,-.35,14); respira(RA,t); q=ss((t-.7)/.4); brazos(RA,{1:((-62*q-4,-26,0),(-128*q-14,0,-18*q),(0,0,0)),-1:((-62*q-4,26,0),(-128*q-14,0,18*q),(0,0,0))}); cara(RA,'dolor',.1,look=(0,6),head=(12*q,0,0)); cam((.12,-3.35+.25*k,1.42),(.10,-.2,1.32),44,4)
    elif t<3.85:
        u=t-2.05; carro(.7,.6); q=ss((u-.35)/.4); h=Vector((mix(-.16,.0,q),-1.2,1.20)); para(RA,-.72,-1.15,82); respira(RA,t); brazos(RA,{-1:((-58-6*q,-4,0),(-26,0,0),(0,0,0))}); cara(RA,'pena',0,look=(0,8),head=(8,0,0)); en_mano(ll,RA,-1,(0,-.03,-.13)) ; apunta(Mg,Vector((.20-.05*ss((u-.2)/.3)+.22*ss((u-1.1)/.5),-1.27,1.08)),Vector((-1,0,.10)))
        if u>1.05: ll.location=Mg.location+Vector((-.09,0,.02)); ll.rotation_euler=(0,R(80),0)
        cam((-.12,-2.55+.12*u,1.36),(-.16,-1.15,1.22),50,3.5)
    else:
        u=t-3.85; LT.location=(.55,1.3,0); LT.scale=(1.25,)*3; para(RA,-.30,-.55,166); respira(RA,t); brazos(RA,BAJ); cara(RA,'dolor',0); DG.sentado(CA,.36,-.75,170); cam((-.05,-4.1+.12*u,1.25),(.08,0,1.10),42,6)
def c04(p,t,k,v):
    base(t); w=v('EL COMPADRE'); para(RA,.26,-1.0,-34); para(CO,-.28,-1.0,42); respira(CO,t); q=ss(t/.4); brazos(CO,{1:((-66*q,-14,0),(-18,0,0),(0,0,0)),-1:((-30-14*w,10,0),(-80,0,10),(0,0,0))}); brazos(RA,BAJ); cara(CO,'amor',w,look=(3,0),head=(-2,5*math.sin(t*3),4),blink=bl(t,1.15,2.5)); cara(RA,'pena' if t<1.9 else 'amor',0,look=(-3,6*(1-ss((t-1.4)/.4))),head=(8*(1-ss((t-1.4)/.4)),0,-4),blink=bl(t,1.4)); cam((-.02+.05*k,-2.85+.22*k,1.60),(-.02,-1,1.53),52,3.5)
def c05(p,t,k,v):
    base(t); w=v('RAMÓN'); para(RA,mix(-.5,-.05,k),mix(.4,-.45,k),20); camina(RA,t,1.7,30,brz=False); brazos(RA,{1:((-150,24+13*math.sin(t*12),0),(-10,0,0),(0,0,0)),-1:((-20,8,0),(-60,0,0),(0,0,0))}); cara(RA,'feliz',w,head=(-4,0,4)); cu(RA,1.55,.10,1.95,48,0)
def c06(p,t,k,v):
    base(t); w=v('EL COMPADRE'); para(RA,-.62,.35,20); brazos(RA,{1:((-50*(1-ss((t-.8)/.6)),-14,0),(-40,0,0),(0,0,0))}); cara(RA,'feliz' if t<.8 else 'pena',0,look=(5,0)); para(CO,mix(-.10,.62,k),mix(-1.05,-1.35,k),66); camina(CO,t,1.3,24,brz=False); brazos(CO,{1:((-50,-4,0),(-92,0,-34),(0,0,0)),-1:((-18*math.sin(t*8),8,0),(-20,0,0),(0,0,0))}); cara(CO,'frio',w,look=(-6 if t<.7 else 6,2),head=(0,0,(-52 if t<.8 else -30)),blink=bl(t,.75)); cam((mix(.10,.50,k),-3.25,1.52),(mix(-.08,.48,k),-1,1.42),46,4)
def c07(p,t,k,v):
    base(t); para(RA,-.16,-1.0,10); respira(RA,t); brazos(RA,{1:((-34*(1-ss(t/.8))-4,-8,0),(-18,0,0),(0,0,0)),-1:BAJ[-1]}); para(CO,.62+.15*t,.4+.75*t,164); camina(CO,t,1.05,22); lag(ss((t-1.3)/1.5)); cara(RA,'dolor',0,look=(6-6*k,2+4*k),head=(2+7*k,0,12*(1-k)),blink=bl(t,.9,2.3)); cam((.12,-2.75+.3*k,1.56),(.04,-1,1.52),52,3.6)
def cafe(t):
    KR.location=(0,-1.25,0); para(RA,.0,-.72,0); respira(RA,t); DG.sentado(CA,-.92,-1.45,22); DG.menea(CA,t,20,2.4)
def g01(p,t,k,v):
    base(t); cafe(t); u=(t%2.2)/2.2; q=ss(u/.3)-ss((u-.7)/.3); brazos(RA,{-1:((-46-24*q,2,0),(-60+34*q,0,0),(0,0,0)),1:((-40,-6,0),(-60,0,-16),(0,0,0))}); en_mano(vt,RA,-1,(0,-.045,-.12)); cara(RA,'feliz',.25,look=(-2,4),head=(3,4*math.sin(t*3),-4),blink=bl(t,1.2,3.0)); DG.cara_p(CA,feliz=.8,head=(-8,6*math.sin(t*2.4),0),blink=bl(t,1.9))
    if t<2.5: cam((-.42+.15*k,-5.1+.5*k,1.30),(-.30,-1.1,1.08),42,6)
    else: cam((-1.05,-3.35+.2*k,.80),(-.80,-1.3,.72),48,4)
def g02(p,t,k,v):
    base(t); cafe(t); fuera(CA) if 0 else None; q=ss((t-.9)/.4)
    for C,x,y,d in((CO,.95,-1.35,0),(MU,1.45,-1.05,.2),(AM,1.60,-1.75,.35)):
        u=min(1,t/2.0); xx=mix(x+1.7,x,ss(u)); para(C,xx,y,-72); 
        if u<.92: camina(C,t+d,1.25,24)
        else: brazos(C,BAJ)
        cara(C,'feliz',.35+.2*math.sin(t*6+d*9),head=(0,0,-14))
    brazos(RA,{-1:((-40,2,0),(-60,0,0),(0,0,0)),1:((-40,-6,0),(-60,0,-16),(0,0,0))}); cara(RA,'feliz' if t<.9 else 'frio',.1,look=(8*q,0),head=(0,0,34*q)); DG.cara_p(CA,triste=.2,look=(8*q,0),head=(-6,0,30*q)); cam((.42,-5.0+.3*k,1.42),(.42,-1.1,1.12),42,6)
def g03(p,t,k,v):
    base(t); cafe(t); w=v('EL COMPADRE'); para(CO,.98,-1.10,-20); respira(CO,t); q=ss(t/.3); brazos(CO,{1:((-34*q,-58*q-8,0),(-30,0,0),(0,0,0)),-1:((-34*q,58*q+8,0),(-30,0,0),(0,0,0))}); cara(CO,'risa',w,head=(-6,6*math.sin(t*5),0),blink=bl(t,1.2)); para(MU,1.42,-.35,-14); cara(MU,'risa',.4); para(AM,.62,-.25,-10); cara(AM,'risa',.4); brazos(MU,BAJ); brazos(AM,BAJ); cu(CO,1.46,.0,1.95,46,k)
def g04(p,t,k,v):
    base(t); cafe(t); w=v('RAMÓN'); q=ss((t-.05)/.25); brazos(RA,{-1:((-40,2,0),(-60,0,0),(0,0,0)),1:((-40,-6,0),(-60,0,-16),(0,0,0))}); cara(RA,'frio' if t<1.45 else 'feliz',w,look=(6-6*ss((t-1.35)/.2),5*ss((t-1.4)/.2)),head=(-2,-6*q,18-18*ss((t-1.35)/.3)),blink=bl(t,.28,1.45),sonrisa=.5); cu(RA,1.54,.12,1.5,56,k)
def g05(p,t,k,v): base(t); cafe(t); para(CO,.98,-1.10,-20); brazos(CO,{1:((-34+30*k,-58+48*k,0),(-30,0,0),(0,0,0)),-1:((-34+30*k,58-48*k,0),(-30,0,0),(0,0,0))}); cara(CO,'sorp' if t<.4 else 'pena',0,look=(0,8*ss((t-.45)/.2)),head=(4*k,0,0),blink=bl(t,.3)); para(MU,1.42,-.35,-14); cara(MU,'susto',0); para(AM,.62,-.25,-10); cara(AM,'pena',0); brazos(MU,BAJ); brazos(AM,BAJ); cu(CO,1.54,.0,1.45,52,k)
FN={n:f for n,f in list(globals().items()) if len(n)==3 and n[0] in'cg' and n[1:].isdigit()}

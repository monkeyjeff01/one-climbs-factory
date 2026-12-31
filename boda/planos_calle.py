sets.calle(False); area((-1,-4.5,2.6),(0,0,1.2),2.6,70,(1,.92,.80)); B=sets.buzon(4,-1); so=sets.sobre(); lag=lagrima(LU); Mg=mano_libre(mat('skinJ',(.36,.155,.07),.42,.12),mat('camga',(.80,.77,.70),.8),.043)
bo=[ell((0,0,0),.034,mat('bola%d'%i,c,.08,coat=1),seg=16) for i,c in enumerate(((.05,.35,.80),(.85,.10,.08),(.10,.60,.25),(.90,.65,.05),(.55,.12,.65)))]
mal=empty('mal'); box((0,0,0),(.16,.46,.32),mat('malm',(.24,.10,.04),.6),mal,.03); tube([(0,-.08,.16),(0,-.06,.22),(0,.06,.22),(0,.08,.16)],.012,mat('malm2',(.08,.04,.02),.6),mal)
T_=(NI,NA,GA,LU,CA)
def fuera_todos():
    for C in T_: para(C,30+3*T_.index(C),0,0); quieto(C)
    B.location=(30,0,0); so.location=(30,0,0); Mg.location=(30,0,0); mal.location=(30,0,0); lag(0,0)
    for o in bo: o.location=(30,0,0)
def agacha(C,x,y,rz):
    para(C,x,y,rz,-.30)
    for s in('+1','-1'): C['leg'+s][0].rotation_euler=(R(-104),0,R(-9 if s=='+1' else 9)); C['leg'+s][1].rotation_euler=(R(128),0,0)
    C['torso'].rotation_euler.x=R(20)
def bolas(t):
    P=((0,0),(.16,.07),(-.12,.10),(.08,-.12),(.0,.18)); h=max(0,t-1.15)
    for i,(o,(x,y)) in enumerate(zip(bo,P)):
        a=i*1.9; d=min(.34,.6*h)*(i>0); o.location=(x+d*math.cos(a),-1.25+y+d*math.sin(a),.036)
    if t<1.15: bo[0].location=(mix(.50,.02,ss(t/1.15)),mix(-1.42,-1.25,ss(t/1.15)),.036)
def ninos(t,gana=0):
    agacha(NI,-.42,-1.05,62); agacha(NA,.42,-1.05,-62); brazos(NI,{1:((-46,-6,0),(-40,0,0),(0,0,0)),-1:((-46,6,0),(-40,0,0),(0,0,0))}); g=gana; brazos(NA,{1:((-46-110*g,-8,0),(-40+10*g,0,0),(0,0,0)),-1:((-46-110*g,8,0),(-40+10*g,0,0),(0,0,0))})
def f01(p,t,k,v):
    fuera_todos(); ninos(t); bolas(t*.6); cara(NI,'feliz',.4,look=(0,14),head=(14,0,0),blink=bl(t,1.0)); cara(NA,'feliz',.5,look=(0,14),head=(12,4*math.sin(t*4),0),blink=bl(t,1.7)); cam((-.5+.5*k,-4.1+.7*k,.95),(0,-1.1,.62),42,5)
def f02(p,t,k,v):
    fuera_todos(); g=ss((t-1.35)/.25); ninos(t,g); bolas(t); NA['root'].location.z+=.06*abs(math.sin(t*11))*g; cara(NA,'risa' if g>.3 else 'feliz',.4+.5*g,look=(0,14*(1-g)),head=(12-20*g,5*math.sin(t*11)*g,0)); cara(NI,'sorp' if 1.2<t<1.9 else 'feliz',.45,look=(4*g,14*(1-g)),head=(12-12*g,-6*g,0))
    if t<1.35: cam((.30-.1*t,-2.05,.34),(0,-1.2,.10),42,4)
    else: cam((-.22,-2.9+.1*t,.86),(.16,-1.05,.80),44,4)
def f03(p,t,k,v):
    fuera_todos(); q=ss((t-.7)/1.2); para(LU,.02,-1.1,mix(120,-6,q)); quieto(LU); respira(LU,t); brazos(LU,{1:((-34*ss((t-2.0)/.4),-8,0),(-18-96*ss((t-2.0)/.4),0,-14),(0,0,0)),-1:((-4,8,0),(-18,0,0),(0,0,0))}); cara(LU,'amor',.15+.4*ss((t-2)/.5),look=(4*(1-q),0),head=(0,-6*q,16*(1-q)),blink=bl(t,1.35,3.4),sonrisa=.5); cam((.0,-3.1+.75*k,1.52),(.02,-1.1,1.49),56,2.6)
def f10(p,t,k,v):
    fuera_todos(); para(CA,.10,-.2,-8); quieto(CA); respira(CA,t); brazos(CA,{1:((-24,-2,0),(-92,0,-62),(0,0,0)),-1:((-24,2,0),(-92,0,62),(0,0,0))}); cara(CA,'frio',0,look=(-3,2),head=(-4,0,-6),blink=bl(t,1.1)); para(LU,.80,.55,-22); quieto(LU); cara(LU,'pena',0,look=(-6,0),head=(6,0,-10)); para(GA,-.78,-1.15,150); quieto(GA); cara(GA,'pena',0); brazos(GA,{1:((-6,-8,0),(-20,0,0),(0,0,0)),-1:((-6,8,0),(-20,0,0),(0,0,0))}); cam((-.15,-4.0+.45*k,1.42),(.08,-.3,1.36),46,5)
def f11(p,t,k,v):
    fuera_todos(); para(CA,0,-1,-4); quieto(CA); w=v('DOÑA CARMEN'); brazos(CA,{1:((-62,-6,0),(-34-8*w,0,-12),(0,0,0)),-1:((-10,16,0),(-70,0,40),(0,0,0))}); CA['torso'].rotation_euler.x=R(9); cara(CA,'furia',w,look=(0,4),head=(3+3*w,3*math.sin(t*5),0),blink=bl(t,.9)); cam((-.10,-2.35+.30*k,1.50),(.02,-1,1.47),54,3)
def f12(p,t,k,v):
    fuera_todos(); para(GA,mix(-.05,.10,k),mix(-1.5,-3.0,k),8); camina(GA,t,.95,20,brz=False); brazos(GA,{1:((-3,-9,0),(-8,0,0),(0,0,0)),-1:((12*math.sin(t*6),8,0),(-20,0,0),(0,0,0))}); cara(GA,'dolor',0,look=(0,6),head=(6,0,-10*ss((t-1.6)/.4)*(1-ss((t-2.9)/.5))),blink=bl(t,1.3,3.1)); bpy.context.view_layer.update(); mal.location=GA['arm+1'][2].matrix_world@Vector((0,0,-.28)); para(LU,.98,.1,-14); quieto(LU); lag(.6); brazos(LU,{1:((-150,-14+10*math.sin(t*7),0),(-20,0,0),(0,0,0)),-1:((-20,4,0),(-96,0,30),(0,0,0))}); cara(LU,'dolor',.2,head=(2,0,-8)); cam((-.25,-5.6,1.35),(.12,-1.6,1.24),46,4.5)
def f14(p,t,k,v):
    fuera_todos(); B.location=(0,-1.0,0); q=ss((t-.35)/.55); e=ss((t-1.0)/.25); y=mix(-1.62,-1.36,q)+.16*e; so.location=(0,y,1.178); so.rotation_euler=(R(4),0,0); so.hide_render=False; apunta(Mg,Vector((.03,min(y,-1.36)-.21,1.20)),Vector((-.10,1,-.10))); cam((-.42,-2.25+.12*k,1.62),(0,-1.2,1.15),46,4)
FN=dict(f01=f01,f02=f02,f03=f03,f10=f10,f11=f11,f12=f12,f14=f14)

import iglesia,vestuario as VV
pu=iglesia.iglesia(True); area((-1.0,-2.2,2.9),(0,1.6,1.4),1.6,75,(1,.85,.68)); area((1.8,-3.6,2.8),(0,-6,1.4),1.6,70,(1,.80,.60)); area((0,-10.2,2.4),(0,-6,1.4),2.0,260,(.75,.86,1))
lg,ln,lc=lagrima(GA),lagrima(LN),lagrima(CA); Rm=VV.ramo_novia(); so=sets.sobre(); hi=mat('hilo',(.75,.03,.05),.7); oro=mat('oro',(.85,.55,.12),.25,metal=1)
hh=[tube([(.0165*math.cos(a)-.002,-.009+.0165*math.sin(a),-.092) for a in [i*math.pi/5 for i in range(10)]],.0042,hi,LN['arm%+d'%s][2],True) for s in(1,)]
bol=empty('bolsa'); box((0,0,0),(.30,.10,.20),mat('bolca',(.10,.03,.10),.4,coat=.4),bol,.03); tube([(-.10,0,.09),(-.07,0,.20),(.07,0,.20),(.10,0,.09)],.009,oro,bol); box((0,-.052,.045),(.05,.012,.03),oro,bol,.004)
coj=empty('coj'); ell((0,0,0),(.17,.15,.05),mat('coji',(.90,.86,.78),.6),coj); 
for s in(1,-1): tube([(s*.034+.030*math.cos(a),.0+.030*math.sin(a),.054+.010*math.sin(a)*s) for a in [i*math.pi/8 for i in range(16)]],.0052,oro,coj,True)
sg=mat('skinJ',(.36,.155,.07),.42,.12); ML=mano_libre(sg,mat('camga',(.80,.77,.70),.8),.043); gm=mat('gota',(.55,.72,.95),.03,coat=1); random.seed(2); pr=chars.Proj(GA['skinhead'])
for i in range(12): ell(pr(random.choice((-1,1))*random.uniform(.055,.115),random.choice((random.uniform(.075,.115),random.uniform(-.12,-.05))),.001),(.0045,.003,.008),gm,GA['skinhead'].parent,seg=8)
PZ=.37; AL=2.35
def pon(t,ga=None):
    """posicion base: altar. ga=(x,y,giro) de Gabriel"""
    pu(1 if ga else 0); para(PA,0,3.15,0,PZ); para(LN,-.42,AL,52,.0); para(NO,.42,AL,-52,.0); para(CA,1.45,1.50,-4,.0); 
    for C in(PA,LN,NO,CA): quieto(C); respira(C,t,C is LN)
    if ga: para(GA,*ga); quieto(GA); respira(GA,t,2)
    else: para(GA,30,0,0)
    cuerpos(t); lg(0,0); ln(0,0); lc(0,0); so.location=(30,0,0); ML.location=(30,0,0); coj.location=(30,0,0); hh[0].hide_render=False
    for C in(PA,LN,NO,CA,GA): cara(C,'amor' if C in(PA,) else 'pena',0)
def en(o,C,f=(0,-.07,.02),rot=(35,0,0)):
    bpy.context.view_layer.update(); w=[C['arm%+d'%s][2].matrix_world.translation for s in(1,-1)]; q=C['root'].matrix_world.to_quaternion(); o.location=(w[0]+w[1])/2+q@Vector(f); o.rotation_euler=(R(rot[0]),R(rot[1]),C['root'].rotation_euler.z+R(rot[2]))
JUN={1:((-22,-2,0),(-64,0,-38),(0,0,0)),-1:((-22,2,0),(-64,0,38),(0,0,0))}; BAJ={1:((-4,-8,0),(-16,0,0),(0,0,0)),-1:((-4,8,0),(-16,0,0),(0,0,0))}
def cuerpos(t):
    brazos(LN,JUN); en(Rm,LN); brazos(NO,BAJ); brazos(PA,{1:((-34,-10,0),(-74,0,-10),(0,0,0)),-1:((-34,10,0),(-74,0,10),(0,0,0))}); brazos(CA,JUN); en(bol,CA,(0,-.07,-.05),(0,0,0)); brazos(GA,BAJ)
def cu(C,z,dx=-.12,d=1.05,lens=60,k=0,rz=None,ac=.10,fs=2.6,dy=0):
    """primer plano del personaje, desde su frente"""
    l=C['root'].location; a=C['root'].rotation_euler.z if rz is None else R(rz); f=Vector((math.sin(a),-math.cos(a),0)); s=Vector((math.cos(a),math.sin(a),0)); o=Vector((l.x,l.y,l.z+z)); cam(o+f*(d-ac*k)+s*dx+Vector((0,0,.03)),o+Vector((0,0,dy)),lens,fs)
def o02(p,t,k,v): pon(t); coj.location=(0,.6,1.2); coj.rotation_euler=(R(14),0,R(8*k)); cam((.05,.02+.05*k,1.50),(0,.6,1.24),56,3.5)
def o03(p,t,k,v): pon(t); para(LN,-.42,AL,12); quieto(LN); cuerpos(t); ln(0,1); cara(LN,'pena',0,look=(0,14-10*ss((t-.35)/.25)),head=(8,0,0)); cu(LN,1.565,.03,.86,72,k)
def o04(p,t,k,v): pon(t); cara(PA,'amor',v('EL PADRE'),look=(0,3),head=(3,3*math.sin(t*3),0),blink=bl(t,1.1)); cu(PA,1.60,.10,1.25,56,k)
def o06(p,t,k,v): pon(t); b=.008*math.sin(t*40); brazos(CA,{1:((-42,0,0),(-92+b*200,0,-40),(0,0,0)),-1:((-42,0,0),(-92,0,40),(0,0,0))}); en(bol,CA,(0,-.09,-.03),(0,0,0)); cara(CA,'pena',0,look=(-10+20*k,0),head=(3,0,-6+12*k)); cu(CA,1.42,.05,1.25,44,k)
def o07(p,t,k,v): pon(t); cara(PA,'frio',v('EL PADRE'),look=(-6+12*k,0),head=(0,0,-7+14*k),blink=bl(t,.95)); cu(PA,1.60,-.05,1.0,66,k,ac=.16)
def o08(p,t,k,v): 
    pon(t); q=ss(t/.17); ML.location=(0,0,0); apunta(ML,Vector((.35,mix(-9.05,-9.30,q),1.62)),Vector((.05,-1,.45))); cam((.95,-8.55,1.85),(.35,-9.42,1.62),50,4)
def abre(t): q=min(1,t/.16); return 1+.10*math.sin(min(1,max(0,t-.16)/.3)*math.pi)*-1 if t>.16 else q
def o09(p,t,k,v):
    pon(t,(0,-9.25+.5*ss(t/.9),180)); pu(abre(t)); brazos(GA,{1:((-70,-46,0),(-12,0,0),(0,0,0)),-1:((-70,46,0),(-12,0,0),(0,0,0))}); cara(GA,'dolor',.3); h=max(0,.22-t)*.12; cam((h*math.sin(t*90),-4.4-.5*k,1.42+h*math.cos(t*70)),(0,-9.2,1.40),42,8)
def o10(p,t,k,v):
    pon(t,(0,-6.2,180)); cara(GA,'furia',v('GABRIEL')*1.1,look=(0,-1),head=(-3-5*v('GABRIEL'),0,0),blink=0); GA['torso'].rotation_euler.x=R(9); brazos(GA,{1:((-10,-20,0),(-30,0,0),(0,0,0)),-1:((-10,20,0),(-30,0,0),(0,0,0))}); h=.010*v('GABRIEL'); cu(GA,1.59+h*math.sin(t*50),.04,1.18-.30*ss(t/.25),64,k,ac=.10)
def gira(C,rz,t,d=.18): C['root'].rotation_euler.z=R(mix(C['root'].rotation_euler.z*180/math.pi,rz,ss(t/d)))
def o11(p,t,k,v): pon(t,(0,-6.2,180)); para(LN,-.42,AL,4); quieto(LN); cuerpos(t); ln(0,1); cara(LN,'susto',0,look=(0,0),head=(-3,0,mix(40,0,ss(t/.16)))); cu(LN,1.555,.02,.95,68,k,rz=4)
def o12(p,t,k,v): pon(t,(0,-6.2,180)); para(NO,.42,AL,-4); quieto(NO); brazos(NO,BAJ); cara(NO,'susto',0,head=(-2,0,mix(-40,0,ss(t/.16)))); cu(NO,1.60,0,.98,68,k,rz=-4)
def o13(p,t,k,v): pon(t,(0,-6.2,180)); cara(CA,'susto',0,look=(-3,0),head=(-5,0,0)); cu(CA,1.555,0,.95,68,k)
def o14(p,t,k,v): pon(t,(0,-5.0,180)); para(NO,.30,AL-.2,-6); quieto(NO); brazos(NO,{1:((-50,-10,0),(-40,0,0),(0,0,0)),-1:((-6,8,0),(-24,0,0),(0,0,0))}); cara(NO,'frio',v('EL NOVIO'),look=(0,0),head=(-3,4*math.sin(t*8),0)); cu(NO,1.50,-.16,1.75,50,k)
def anda(t,y0,y1,d): pon(t,(0,mix(y0,y1,min(1,t/d)),180)); camina(GA,t,1.25,24); GA['torso'].rotation_euler.x=R(5)
def o15(p,t,k,v): anda(t,-6.0,-4.2,p['dur']); cara(GA,'furia',v('GABRIEL'),head=(-2,0,0),blink=bl(t,1.4)); l=GA['root'].location.y; cam((.15,l+2.35,1.50),(0,l,1.42),44,4)
def o16(p,t,k,v): anda(t,-4.2,-2.2,p['dur']); w=v('GABRIEL'); brazos(GA,{1:((-62,-8,0),(-30-10*w,0,0),(0,0,0))}); cara(GA,'furia',w,head=(-2,3*math.sin(t*5),0)); l=GA['root'].location.y; cam((-.22,l+1.75-.2*k,1.60),(.02,l,1.53),50,3)
def o17(p,t,k,v): pon(t,(0,-2,180)); para(LN,-.42,AL,8); quieto(LN); cuerpos(t); ln(0,1); cara(LN,'dolor',0,look=(0,16*ss(t/.4)),head=(11*ss(t/.4),0,-10*ss(t/.4))); cu(LN,1.55,.04,.98,64,k)
def o18(p,t,k,v): pon(t,(0,-1.5,180)); w=v('DOÑA CARMEN'); brazos(CA,{1:((-78,-6,0),(-18-10*w,0,16),(0,0,0)),-1:((-20,2,0),(-70,0,36),(0,0,0))}); bol.location=(30,0,0); cara(CA,'furia',w,look=(-4,0),head=(-3-4*w,3*math.sin(t*14),-6)); cu(CA,1.46,-.16,1.55,50,k)
def o19(p,t,k,v): pon(t,(0,-1.2,180)); w=v('GABRIEL'); q=ss((t-.95)/.3); brazos(GA,{1:((-26-20*q,-34+10*w,0),(-50+10*w,0,0),(0,0,0)),-1:((-26-20*q,34-10*w,0),(-50+10*w,0,0),(0,0,0))}); cara(GA,'furia',w,look=(8*math.sin(t*2.2),0),head=(-2,0,16*math.sin(t*2.2)),blink=bl(t,.85,2.6)); cam((.5-1.0*k,1.15,1.46),(0,-1.2,1.42),44,4)
FI=(0,.55,180)
def i01(p,t,k,v): pon(t,FI); lg(ss((t-1.2)/1.8)); w=v('GABRIEL'); brazos(GA,{1:((-26,-14,0),(-62-10*w,0,-10),(0,0,0)),-1:((-6,8,0),(-20,0,0),(0,0,0))}); cara(GA,'dolor',w,look=(-3,0),head=(2,4*math.sin(t*2),6),blink=bl(t,1.05,2.9)); cu(GA,1.57,.12,1.30,58,k,ac=.22)
def lnf(t,rz=4): pon(t,FI); para(LN,-.42,AL,rz); quieto(LN); respira(LN,t); cuerpos(t)
def i02(p,t,k,v): lnf(t); ln(0,1); cara(LN,'sorp',v('LUCÍA'),look=(2,0),head=(-1,7*ss((t-.3)/.4),0),blink=bl(t,.25,1.35)); cu(LN,1.555,.05,1.12,62,k)
def i03(p,t,k,v): lnf(t); w=v('LUCÍA'); ln(ss((t-.8)/1.6)); brazos(LN,{1:((-30,-6,0),(-96,0,-40),(0,0,0))}); cara(LN,'dolor',w,look=(2,0),head=(-2-3*w,4*math.sin(t*4),0),blink=bl(t,1.15,2.7)); cu(LN,1.55,-.06,1.10,62,k,ac=.24)
def i04(p,t,k,v): pon(t,FI); lg(.8); q=ss((t-.5)/.5); cara(GA,'sorp',v('GABRIEL'),look=(-8*q,0),head=(0,0,-16*q),blink=bl(t,.4,1.9)); cu(GA,1.57,-.05,1.15,60,k)
def i05(p,t,k,v):
    pon(t,FI); lg(.8); ln(.8); q=ss((t-.2)/.35); para(LN,-.42,AL,mix(4,58,q)); para(NO,.42,AL,mix(-20,30,q)); para(PA,0,3.15,mix(0,30,q),PZ); para(GA,0,.55,mix(180,120,q)); [quieto(C) for C in(LN,NO,PA,GA)]; cuerpos(t); para(CA,1.45,1.5,-4); en(bol,CA,(0,-.07,-.05),(0,0,0))
    for C in(LN,NO,PA,GA): cara(C,'susto',0,look=(6*q,0))
    cara(CA,'sorp',0,head=(0,0,0)); cam((.62,-2.6+.25*k,1.80),(.52,2.0,1.28),36,8)
def i06(p,t,k,v): pon(t,FI); lc(0,1); cara(CA,'pena' if t>.4 else 'susto',0,look=(-8+16*ss((t-.35)/.4),0),head=(3,0,3*math.sin(t*9)),blink=bl(t,.75,1.0)); cu(CA,1.555,.02,1.0,66,k,ac=.18)
def i07(p,t,k,v):
    pon(t,FI); b=.5*math.sin(t*34); brazos(CA,{1:((-46,0,0),(-96+b,0,-34),(0,0,0)),-1:((-46,0,0),(-96-b,0,34),(0,0,0))}); cara(CA,'pena',0,look=(0,14),head=(12,0,0)); en(bol,CA,(0,-.09,-.02),(0,0,0)); q=bol.matrix_world; bpy.context.view_layer.update(); so.location=bol.location+Vector((.02,-.01,.115+.02*ss(t/.8))); so.rotation_euler=(R(90),R(-8),R(-4)); l=bol.location; cam((l.x-.16,l.y-1.0+.12*k,l.z+.30),(l.x,l.y,l.z+.13),46,3.5)
def i08(p,t,k,v): pon(t,FI); para(NO,.42,AL,26); quieto(NO); brazos(NO,BAJ); cara(NO,'sorp',v('EL NOVIO'),look=(4,2),head=(3,3*math.sin(t*3),0),blink=bl(t,.95)); cu(NO,1.58,-.10,1.25,58,k)
def carta_en(C,al=0,rot=(62,0,0)): en(so,C,(0,-.08,.05+al),rot)
def i09(p,t,k,v): pon(t,FI); w=v('DOÑA CARMEN'); lc(ss((t-1.0)/1.6)); bol.location=(30,0,0); q=ss(t/.45); brazos(CA,{1:((-22-16*q,-2,0),(-64-8*q,0,-36),(0,0,0)),-1:((-22-16*q,2,0),(-64-8*q,0,36),(0,0,0))}); carta_en(CA); cara(CA,'dolor',w,look=(-2,9-9*ss((t-1.6)/.4)),head=(10-6*ss((t-1.6)/.4),3*math.sin(t*3),-3),blink=bl(t,.9,2.6)); cu(CA,1.43,.0,1.35,50,k,ac=.18)
def i10(p,t,k,v): lnf(t,30); w=v('LUCÍA'); ln(1); brazos(LN,{1:((-30-30*w,-20,0),(-60+20*w,0,0),(0,0,0)),-1:((-22,2,0),(-64,0,38),(0,0,0))}); cara(LN,'furia',w*1.1,look=(3,0),head=(-3-5*w,5*math.sin(t*8),0),blink=bl(t,.9)); cu(LN,1.50,-.10,1.32,54,k,ac=.22)
def i11(p,t,k,v): lnf(t,6); ln(1); Rm.location=(30,0,0); brazos(LN,{1:((-26,-2,0),(-70,0,-38),(0,0,0)),-1:((-26,2,0),(-70,0,38),(0,0,0))}); b=.4*math.sin(t*26); carta_en(LN,.03,(38+b,0,0)); cara(LN,'dolor',0,look=(0,16),head=(14,0,0)); l=so.location; cam((l.x+.03,l.y-.36+.05*k,l.z+.50-.04*k),(l.x,l.y,l.z+.0),50,4)
def i12(p,t,k,v): pon(t,FI); cara(PA,'pena',v('EL PADRE'),look=(-4,3),head=(4,5*math.sin(t*2),-6),blink=bl(t,1.0,2.7)); cu(PA,1.58,.08,1.25,58,k)
def i13(p,t,k,v): lnf(t,14); ln(1); cara(LN,'dolor',0,look=(9*ss(t/.4),0),head=(1,0,24*ss(t/.5)),blink=bl(t,1.0)); cu(LN,1.555,.02,1.05,64,k,rz=14)
def i14(p,t,k,v): pon(t,FI); para(NO,.42,AL,-30); quieto(NO); brazos(NO,{1:((-34,-6,0),(-50,0,0),(0,0,0)),-1:((-4,8,0),(-16,0,0),(0,0,0))}); cara(NO,'dolor',.1,head=(2,3*k,0),blink=bl(t,.7)); cu(NO,1.59,.05,1.12,62,k)
def i15(p,t,k,v): pon(t,FI); lg(1); cara(GA,'dolor',0,look=(0,0),head=(1,-3*k,0),blink=bl(t,.8)); cu(GA,1.58,-.02,1.08,64,k,ac=.16)
def i16(p,t,k,v): lnf(t,0); Rm.location=(30,0,0); q=ss(t/.8); brazos(LN,{1:((-30,-4,0),(-84-16*q,0,-20),(0,0,30)),-1:((-22,2,0),(-64,0,38),(0,0,0))}); cara(LN,'dolor',0,look=(0,14),head=(12,0,0)); bpy.context.view_layer.update(); w=LN['arm+1'][2].matrix_world@Vector((0,-.01,-.09)); cam(w+Vector((-.10,-.46+.05*k,.16)),w,56,3)
def i17(p,t,k,v): lnf(t,0); ln(1); a=ss((t-1.1)/.35); cara(LN,'dolor' if a<.5 else 'amor',0,look=(0,8*(1-a)),head=(7*(1-a)-2*a,0,0),blink=.9*(ss((t-.35)/.2)-ss((t-1.05)/.2)),sonrisa=.25); cu(LN,1.555,0,1.0,68,k,ac=.12)
def cae(t): return max(.12,1.02-.5*2.6*max(0,t-.25)**2)
def i18(p,t,k,v): lnf(t,0); para(GA,30,0,0); brazos(LN,BAJ); u=max(0,t-.25); z=cae(t); Rm.location=(-.30,AL-.52,z); Rm.rotation_euler=(R(20+70*min(1,u/1.1)),R(30*min(1,u/1.1)),0); cam((-.10,-.05,mix(.95,.42,ss(u/1.1))),(-.32,AL-.4,mix(.95,.22,ss(u/1.1))),44,4)
def i19(p,t,k,v): pon(t,FI); lnf(t,0); para(LN,-.55,AL+.25,0); para(GA,-.05,.2,180); brazos(LN,BAJ); Rm.location=(-.10,1.55,.12); Rm.rotation_euler=(R(88),R(24),R(20)); so.location=(.24,1.38,.022); so.rotation_euler=(0,0,R(-24)); para(GA,30,0,0); para(CA,30,0,0); cam((.02,.42+.12*k,.62-.05*k),(.02,1.62,.20),44,3.5)
FN={n:f for n,f in list(globals().items()) if len(n)==3 and n[0] in'oi' and n[1:].isdigit()}

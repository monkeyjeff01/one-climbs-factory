exec(open(D+'comun.py').read())
sets.colmado(False); area((-1.5,-3.2,2.8),(-.2,0,1.1),1.8,135,(1,.74,.50)); area((2.4,-2.2,2.3),(.4,0,1.2),1.6,62,(.50,.50,1)); area((-2.0,1.0,2.6),(0,0,1.3),1,70,(1,.42,.22)); area((2.0,1.0,2.6),(0,0,1.3),1,62,(1,.65,.2))
TA=U_.mesa_pl(-.42,-.66); TB=U_.mesa_pl(.70,-.66,(.04,.30,.13),'mv'); S1=U_.silla_pl(-.62,.06,28); S2=U_.silla_pl(.62,.10,-24,(.10,.24,.55),'az'); S3=U_.silla_pl(1.42,-.42,-78,(.10,.24,.55),'az'); S4=U_.silla_pl(-1.32,-.55,80)
va=U_.vaso(.55); vb=U_.vaso(.7); vb.location=(.55,-.62,.722); vc=U_.vaso(.4); vc.location=(.88,-.55,.722); vd=U_.vaso(.6)
b1=U_.botella(); b1.location=(-.64,-.80,.722); b2=U_.botella((.45,.18,.02),'c'); b2.location=(.78,-.80,.722); b3=U_.botella(); b3.location=(.66,-.44,.722)
oro=mat('oro',(.85,.55,.12),.2,metal=1); tube([(.082*math.cos(a),-.02-.105*max(0,-math.sin(a))+.07*max(0,math.sin(a)),.475-.075*max(0,-math.sin(a))) for a in [i*math.pi/8 for i in range(16)]],.008,oro,JU['torso'],True)
lr=lagrima(RV); GR=(BU,X1,X2)
def ram(t,mira=0,toma=0):
    sienta(RV,-.60,.02,26,.50); respira(RV,t); RV['torso'].rotation_euler=(R(9+2*math.sin(t*1.3)),R(bol_(t)),0); g=toma
    brazos(RV,{1:((-34,-10,0),(-62,0,-14),(0,0,0)),-1:((-44,6,0),(-44,0,10),(0,0,0))})
def jun(t,rz=-24): sienta(JU,.62,.06,rz,.50); respira(JU,t,1); brazos(JU,{1:((-34,-8,0),(-60,0,-20),(0,0,0)),-1:((-36,8,0),(-56,0,16),(0,0,0))})
def base(t,perro=1):
    lr(0,0); ram(t); jun(t); va.location=(-.52,-.50,.722); va.rotation_euler=(0,0,0)
    for C,(x,y,rz) in zip(GR,((1.20,.42,-40),(.12,.86,-4),(.98,.98,-22))): pie(C,x,y,rz,t,x)
    brazos(BU,BRI); en_mano(vd,BU,-1); cara(BU,'risa',.3,head=(0,0,-6)); cara(X1,'feliz',.3,head=(0,3*math.sin(t*3),0)); cara(X2,'risa',.3,head=(0,4*math.sin(t*4),6)); cara(JU,'feliz',.2); cara(RV,'pena',0,blink=.25)
    DG.lejos(CB,4)
    if perro: DG.echado(CV,-1.02,-.78,38); DG.cara_p(CV,triste=.5,blink=.35+bl(t,1.2)); CV['cuerpo'].scale=(1,1,1+.012*math.sin(t*2.2))
    else: DG.lejos(CV)
def rv(emo,t,h=0,look=(0,0),head=(0,0,0),b=0): cara(RV,emo,h,look=look,head=(head[0],head[1]+4*math.sin(t*1.9),head[2]),blink=min(1,.22+b))
def a01(p,t,k,v):
    base(t); z=.722+.34*(1-ss(t/.20)) if t<.2 else .722+.012*max(0,math.sin((t-.2)*30))*math.exp(-(t-.2)*9); va.location=(-.42,-.72,z); va.rotation_euler=(R(4*math.exp(-t*4)*math.sin(t*40)),0,0)
    RV['torso'].rotation_euler.x=R(18); f=(z-.722)/.34; brazos(RV,{-1:((-52-34*f,2,0),(-30-20*f,0,8),(0,0,0)),1:((-34,-10,0),(-62,0,-14),(0,0,0))}); rv('furia',t,.6); cam((-.30,-1.75+.12*k,.98),(-.42,-.62,.86),42,4)
def a02(p,t,k,v):
    base(t); w=v('RAMÓN'); g=ss((t-1.8)/.25)
    brazos(RV,{1:((-46-26*g-10*w,-26,0),(-62+20*g,0,-6),(0,0,0)),-1:((-44,6,0),(-44,0,10),(0,0,0))})
    if t<1.70: rv('furia',t,w,look=(0,2),head=(-6-4*w,0,0)); cu(RV,1.55,-.10,1.5,54,k)
    elif t<2.25: rv('dolor',t,w); cara(JU,'sorp',0,look=(-8,0),head=(0,0,-26*ss((t-1.72)/.2))); cu(JU,1.58,.16,1.45,52,k)
    elif t<3.55: rv('dolor',t,w,look=(3,0),head=(-3,0,8)); cu(RV,1.57,.04,1.02,64,k,ac=.2)
    else: rv('hurt' if 0 else 'dolor',t,w,head=(4,0,4)); cam((.05,-4.3+.5*k,1.42),(.02,0,1.12),40,6)
def a03(p,t,k,v): base(t); q=ss(t/.2); [cara(C,'sorp',.2,look=(-9*q,0),head=(0,0,(10 if C is X1 else -4)-22*q)) for C in GR]; brazos(X2,{1:((-30,-10,0),(-122,0,-20),(0,0,0))}); cam((.35,-1.55,1.62),(.62,.8,1.56),52,4)
def a04(p,t,k,v): base(t); CV['cuello'].rotation_euler.x=R(-4-16*ss(t/.2)); DG.cara_p(CV,triste=.7,look=(6,4),head=(0,0,14*ss(t/.2))); cup(CV,1.15,.10,54,k,baja=.04)
def a05(p,t,k,v):
    base(t); w=v('EL BURLÓN'); h=max(w,.5*abs(math.sin(t*15))*(t<1.0)); BU['torso'].rotation_euler.x=R(7*abs(math.sin(t*9))*(t<1)); cara(BU,'risa',h,look=(-6,2),head=(-6*(t<1),6*math.sin(t*6),-8)); g=ss((t-1.0)/.3); brazos(BU,{1:((-58*g-6,-14,0),(-58,0,14*g),(0,0,0))}); cara(X1,'risa',.5+.3*math.sin(t*14),head=(-4,0,16)); cu(BU,1.55,.12,1.32,50,k,rz=-22)
def a06(p,t,k,v):
    base(t); w=v('RAMÓN'); g=ss((t-1.05)/.2); brazos(RV,{1:((-58-12*g,-14,0),(-96-10*w,0,10*math.sin(t*9)),(0,0,0))}); rv('furia' if t>1 else 'pena',t,w,look=(4,0),head=(-5*g,0,12)); cu(RV,1.56,.10,1.32,58,k,ac=.16)
def a07(p,t,k,v):
    base(t); w=v('JUNIOR'); g=(1-ss((t-.75)/.3)); jun(t,-24-20*(1-g)); brazos(JU,{-1:((-36,8,0),(-56,0,16),(0,0,0)),1:((-40*g-30,22*g,0),(-60-34*g,0,0),(0,0,0))}); cara(JU,'frio' if t<.7 else 'amor',w,look=(8*g-2,0),head=(0,0,26*g-10*(1-g)),blink=bl(t,.65)); cu(JU,1.58,-.05,1.18,58,k,ac=.14,rz=-34)
def a08(p,t,k,v):
    base(t); w=v('RAMÓN'); q=ss((t-1.7)/.7); rv('amor' if t<1.7 else 'pena',t,w,look=(4,5*q),head=(5*q,0,10-6*q),b=.2*q); lr(0,1); cu(RV,1.565,.03,1.38,60,k,ac=.30)
def b05(p,t,k,v):
    base(t); w=v('RAMÓN'); rv('pena',t,w,look=(3,0),head=(2,8*ss((t-.4)/.4),8),b=bl(t,1.7)); brazos(RV,{1:((-36,-24-8*w,0),(-74,0,16),(0,0,0))}); cu(RV,1.565,-.06,1.32,58,k)
def h01(p,t,k,v): base(t); w=v('JUNIOR'); cara(JU,'frio',w,look=(-3,0),head=(-3,7*math.sin(t*4.5),-8),blink=bl(t,1.3)); cu(JU,1.58,.08,1.12,60,k)
def h02(p,t,k,v):
    base(t); w=v('RAMÓN'); RV['torso'].rotation_euler.x=R(9+9*ss(t/.6)); brazos(RV,{1:((-62,-6,0),(-34-8*w,0,-8),(0,0,0))}); rv('pena' if t<1.2 else 'frio',t,w,look=(4,0),head=(2,0,12),b=-.15); lr(0,1); cu(RV,1.53,.06,1.34,58,k,ac=.26)
def h03(p,t,k,v):
    base(t); w=v('JUNIOR'); jun(t,mix(-24,20,ss(t/.3))); cara(JU,'pena',w,look=(3,-3),head=(-4,0,14),blink=bl(t,.85)); brazos(JU,{s:((-24,-s*(16+10*w),0),(-66,0,s*18),(0,0,0)) for s in(1,-1)})
    for C in GR: cara(C,'feliz',.2,look=(0,4))
    cam((.10,-2.15+.12*k,1.42),(.64,.25,1.28),46,4)
def h04(p,t,k,v):
    base(t); jun(t,20); cara(JU,'pena',0,head=(-4,0,14)); i=0 if t<.5 else 1 if t<1.0 else 2; C=(X1,X2,BU)[i]; u=(t%.5)/.5; q=ss(u*2)
    for c in GR: cara(c,'frio',0,look=(8 if c is X1 else -8,0))
    cara(C,'frio' if C is not X2 else 'pena',0,look=((9 if C is X1 else -9)*q,4*(C is X2)),head=(0,0,(8 if C is X1 else -8)*q)); cu(C,1.59 if C is not X2 else 1.54,.02,1.05,60,u)
def h05(p,t,k,v):
    base(t); w=v('EL BURLÓN'); q=ss((t-.9)/.35); brazos(BU,{1:((-20-20*q,-8,0),(-60-44*q,0,-30),(0,0,0)),-1:((-60,8,0),(-52,0,0),(0,0,0))}); en_mano(vd,BU,-1); cara(BU,'pena',w,look=(8-14*q,6*q),head=(6*q,4*math.sin(t*3),10-18*q),blink=bl(t,.8,1.0,2.2)); cu(BU,1.55,.10,1.3,54,k,rz=-12)
def h06(p,t,k,v):
    base(t); jun(t,mix(0,-46,ss((t-.5)/1.2))); cara(JU,'sorp' if t<1.4 else 'triste',.2*(t<1),look=(-4,0),head=(-3,0,-22*ss((t-.6)/1))); vd.location=(.95,-.72,.722); vd.rotation_euler=(0,0,0)
    for C,x,y,d in((BU,1.20,.42,.0),(X2,.98,.98,.25),(X1,.12,.86,.5)):
        u=max(0,t-d); para(C,x+1.35*u*ss(u/.4),y+(.10*u if C is X1 else 0),mix(-20,92,ss(u/.35))); quieto(C); brazos(C,BAJ)
        if u>.1: camina(C,u,1.15,26)
        cara(C,'frio',0)
    cam((.35,-4.6+.3*k,1.45),(.45,.2,1.12),42,6)
def parv(t,x,y,rz): para(RV,x,y,rz); quieto(RV); respira(RV,t); brazos(RV,BAJ); RV['torso'].rotation_euler.y=R(bol_(t)*.9); RV['hip'].rotation_euler.y=R(-2.5*math.sin(t*1.55))
def solo(t):
    for C in GR: fuera(C)
    vd.location=(.95,-.72,.722); vd.rotation_euler=(0,0,0)
def h07(p,t,k,v):
    base(t); solo(t); w=v('RAMÓN'); parv(t,-.95,-1.35,34); jun(t,-40); cara(JU,'triste',0,look=(0,6),head=(8,0,0)); DG.parado(CV,-.02,-1.62,-78); DG.menea(CV,t,26,2.6); DG.cara_p(CV,feliz=.55 if t>.5 else 0,look=(0,10),head=(-24,0,-8),blink=.15); brazos(RV,{1:((-34-8*math.sin(t*3),-6,0),(-30,0,0),(0,0,0)),-1:((-4,14,0),(-20,0,0),(0,0,0))})
    lr(0,1); q=ss(t/.4)
    if t<2.15: rv('amor',t,w,look=(3,12),head=(16*q,0,8)); cam((-.28,-4.5+.2*k,1.05),(-.30,-1.45,.92),42,6)
    elif t<3.45: rv('amor',t,w,look=(2,8),head=(11,0,6)); RV['torso'].rotation_euler.x=R(12); cu(RV,1.54,.05,1.10,58,k,ac=.1,dz=-.06)
    else: rv('amor',t,0,head=(12,0,6)); DG.cara_p(CV,feliz=.8,look=(0,8),head=(-12,8*math.sin(t*3),0),blink=.1); cup(CV,1.0,.12,56,k)
def h08(p,t,k,v):
    base(t); solo(t); x=mix(-.35,-1.55,k); parv(t,x,-1.55,-74); camina(RV,t,.95,20,brz=False); RV['torso'].rotation_euler.y=R(1.6*bol_(t*1.6)); brazos(RV,{-1:((14*math.sin(t*6),14,0),(-20,0,0),(0,0,0)),1:((-16,-4,0),(-14,0,0),(0,0,0))}); rv('amor',t,0,head=(8,0,0)); DG.parado(CV,x+.42,-2.05,-84); DG.trota(CV,t,1.25,20); DG.menea(CV,t); DG.cara_p(CV,feliz=.6,head=(-10,0,-10)); jun(t,-34); cara(JU,'triste',0,look=(-6,0),head=(0,0,-14)); cam((x+.55,-5.2,1.25),(x+.50,-1.0,1.02),42,5)
def h09(p,t,k,v):
    base(t,0); solo(t); fuera(RV); jun(t,0); q=ss((t-.5)/.5)-ss((t-1.3)/.5); cara(JU,'triste',0,look=(8*q-4,4),head=(5,0,20*q-14*ss((t-1.3)/.5)),blink=bl(t,.45,1.3)); brazos(JU,{1:((-34,-6,0),(-60,0,-24),(0,0,0)),-1:((-34,6,0),(-60,0,24),(0,0,0))}); cam((.35,-5.0+.4*k,1.55),(.30,0,1.02),42,6)
def h10(p,t,k,v):
    base(t,0); solo(t); fuera(RV); [setattr(o,'location',(40,3,0)) for o in(TB,b2,b3,vb,vc,vd)]; jun(t,-14); q=ss((t-1.9)/.6); g=ss((t-2.9)/.7); JU['torso'].rotation_euler.x=R(6+16*g)
    if t<1.75: x=mix(-1.25,-.02,t/1.75); DG.parado(CB,x,-.72,96); DG.trota(CB,t,2.6,28); DG.cara_p(CB,head=(-6,0,0))
    else: DG.sentado(CB,.06,-.72,mix(96,150,ss((t-1.75)/.35))); DG.cara_p(CB,feliz=.8*g,triste=.5*(1-g),look=(0,8),head=(-26,10*math.sin(t*1.7)*g,0),blink=bl(t,2.7,3.9)); DG.menea(CB,t,30*g,3.4)
    cara(JU,'triste' if t<2.8 else 'amor',0,look=(-3*q,10*q),head=(16*q,0,-12*q),blink=bl(t,1.1,2.8),sonrisa=.45); brazos(JU,{1:((-34,-6,0),(-60,0,-24),(0,0,0)),-1:((-34-6*g,6+4*g,0),(-60+44*g,0,24*(1-g)),(0,0,0))}); cam((.12,-3.6+.3*k,1.08),(.28,-.25,.17),41,5)
FN={n:f for n,f in list(globals().items()) if len(n)==3 and n[0] in'abh' and n[1:].isdigit()}

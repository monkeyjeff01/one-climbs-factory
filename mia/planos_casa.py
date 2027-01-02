exec(open(D+'comun.py').read()); exec(open(D+'alma.py').read())
S.cycles.transparent_max_bounces=10
TQ=(.03,.42,.44); tq=sets.ruido(mat('pared',TQ,.85),6,.10); bl_=mat('blan',(.88,.84,.76),.7); wo=mat('wood',(.26,.12,.05),.55); mt=mat('met',(.45,.46,.48),.3,metal=1); pi=sets.ruido(mat('pisom',(.22,.11,.05),.45),4,.08)
sets.mundo((.3,.35,.4),.5); BG=[n for n in S.world.node_tree.nodes if n.type=='BACKGROUND'][0]
# ---- A: cuarto (x=0)
box((0,1.6,1.6),(6.4,.12,3.4),tq); box((0,0,-.05),(6.4,7,.1),pi); box((0,1.53,.08),(6.4,.03,.16),bl_); box((-3.2,0,1.6),(.12,7,3.4),tq); box((3.2,0,1.6),(.12,7,3.4),tq)
# ventana
vm=mat('vent',(.55,.62,.70),emit=1.0); VE=vm.node_tree.nodes['Principled BSDF']; box((-.95,1.52,1.72),(1.0,.05,1.15),bl_); box((-.95,1.49,1.72),(.86,.04,1.01),vm); box((-.95,1.46,1.72),(.04,.03,1.01),bl_); box((-.95,1.46,1.72),(.86,.03,.04),bl_)
# cama
sb=mat('sab',(.80,.78,.72),.9); alm=mat('almo',(.90,.66,.10),.85); box((1.55,.55,.22),(1.30,1.9,.30),wo,bev=.02); box((1.55,.52,.43),(1.24,1.84,.20),sb,bev=.06); box((1.55,1.46,.72),(1.36,.08,.95),wo,bev=.03)
for x in(1.24,1.86): ell((x,1.15,.60),(.27,.19,.085),bl_ if x<1.5 else alm)
cob=blend([tube([(1.0+.07*math.sin(j*2.1),-.25+j*.10,.535+.022*math.sin(j*1.7)),(1.35,-.20+j*.10,.56+.03*math.sin(j*2.3)),(1.62+.05*math.sin(j),-.22+j*.10,.545)],[.05,.07,.04]) for j in range(8)],.016,4,mat('cobi',(.55,.10,.14),.9))
# perchero con perchas
for x in(-.10,.62): tube([(x,1.28,0),(x,1.28,1.72)],.016,mt)
tube([(-.16,1.28,1.72),(.68,1.28,1.72)],.016,mt); PE=[]
for i in range(5):
    H_=empty('pch',(.0+i*.13,1.28,1.72)); tube([(0,0,0),(.012,0,-.02),(0,0,-.05),(0,0,-.07)],.0045,mt,H_); [tube([a_,b_],.010,wo,H_) for a_,b_ in(((0,0,-.065),(-.19,0,-.165)),((0,0,-.065),(.19,0,-.165)),((-.19,0,-.165),(.19,0,-.165)))]; H_.rotation_euler.z=R(62); PE.append(H_)
# repisa
box((-2.1,1.44,1.42),(.80,.22,.035),wo,bev=.006)
# mesa y sillas
ME=empty('mesam'); box((0,0,.72),(1.10,.66,.045),wo,ME,.01); [box((a*.48,b*.26,.35),(.06,.06,.70),wo,ME) for a in(1,-1) for b in(1,-1)]
SA=U_.silla_pl(40,0,0,(.85,.83,.78),'ma'); SBm=U_.silla_pl(40,0,0,(.92,.66,.06),'mb')
TN=taza('n',(.42,.02,.05)); TM=taza('m',(.92,.66,.06)); ll=U_.llave(); ll.scale=(1.3,)*3
GR=empty('greca'); tube([(0,0,0),(0,0,.09),(0,0,.12),(0,0,.21)],[.062,.046,.040,.054],mt,GR); tube([(.05,0,.19),(.10,0,.13),(.055,0,.04)],.010,mat('blk',(.015,.015,.018),.45),GR); tube([(-.045,0,.17),(-.085,0,.205)],[.018,.009],mt,GR); CH=tube([(0,0,0),(0,0,-.12)],.006,mat('cafe',(.06,.02,.01),.2))
# ---- B: pared a medio pintar (x=12)
gris=sets.ruido(mat('cruda',(.42,.38,.33),.95),8,.25); box((12,1.2,1.6),(6,.12,3.4),gris); box((12,0,-.05),(7,7,.1),mat('tierra',(.36,.24,.15),.95))
random.seed(5); pf=mat('pint',(.03,.46,.48),.35)
for i in range(13): x=9.6+i*.36; h=2.95-.16*abs(math.sin(i*1.7))-(.9 if i>8 else 0)*(i-8)*.28; z0=.1+.14*abs(math.sin(i*2.3))+(.35*(i-6) if i>6 else 0); box((x,1.134-.0012*((i*5)%13),(h+z0)/2),(.42,.006,max(.2,h-z0)),pf)
CU=empty('cub',(11.72,.45,0)); tube([(0,0,0),(0,0,.30)],[.13,.15],mt,CU); ell((0,0,.30),(.14,.14,.006),pf,CU)
def brocha():
    B_=empty('bro'); box((0,0,-.02),(.028,.018,.16),wo,B_,.006); box((0,0,.085),(.085,.024,.05),mt,B_,.004); box((0,0,.14),(.083,.022,.075),pf,B_,.006); return B_
br1=brocha(); br2=brocha(); pm_=chars.Proj(MI['skinhead']); pn_=chars.Proj(NE['skinhead']); MA=[ell(pm_(.0,-.045,.002),(.014,.005,.011),pf,MI['skinhead'].parent,seg=12),ell(pn_(.075,-.015,.002),(.018,.004,.009),pf,NE['skinhead'].parent,(0,30,0),seg=12)]
# ---- C: fachada con ventana (x=24)
for x,w in((22.3,2.3),(25.7,2.3)): box((x,0,1.6),(w,.16,3.4),tq)
box((24,0,.5),(1.098,.156,1.0),tq); box((24,0,2.85),(1.098,.156,.9),tq); box((24,-.06,1.02),(1.30,.26,.06),bl_,bev=.01); box((24,-.06,2.42),(1.30,.18,.07),bl_)
for s in(1,-1): box((24+s*.60,-.05,1.72),(.08,.18,1.34),bl_)
box((24,2.6,1.6),(5,.1,3.4),mat('fondo',(.34,.22,.12),.9)); PU=[]
for s in(1,-1):
    Q=empty('pu',(24+s*.55,-.10,1.72)); PU.append((Q,s)); m=mat('post',(.80,.42,.05),.6); box((-s*.27,0,0),(.54,.035,1.32),m,Q,.006); [box((-s*.27,-.022,-.54+i*.12),(.44,.018,.07),m,Q,rot=(24,0,0)) for i in range(10)]
for x,c in((23.6,(.72,.02,.04)),(24.0,(.90,.30,.45)),(24.4,(.72,.02,.04))): tube([(x-.14,-.20,1.06),(x+.14,-.20,1.06)],.05,mat('macet',(.50,.20,.09),.8)); [ell((x-.12+j*.05,-.21+.02*math.sin(j*3),1.15+.03*math.sin(j*5)),(.030,.026,.030),mat('fl%.2f'%c[1],c,.5),seg=12) for j in range(6)]; [ell((x-.13+j*.055,-.20,1.115),(.035,.03,.025),mat('hoja',(.03,.20,.08),.45),seg=8) for j in range(6)]
# ---- luces: nombre -> lista
W={'gris':[area((-1.8,-2.8,2.5),(0,0,1.1),1.8,95,(.72,.84,1)),area((-.95,1.35,1.9),(0,-1,.9),.9,45,(.75,.86,1)),area((2.4,-1.6,2.4),(.6,.2,.9),1.4,50,(.95,.88,.85))],
 'noche':[area((-1.6,-2.4,2.3),(0,0,.7),1.3,62,(.42,.58,1)),area((-.95,1.35,2.0),(.1,-1,.3),.8,60,(.45,.62,1)),area((2.0,-1.4,1.6),(.2,0,.6),.8,24,(1,.62,.34))],
 'dia':[area((-1.6,-2.8,2.5),(0,0,1.1),1.8,105,(1,.88,.72)),area((-.95,1.35,1.9),(0,-1,.9),.9,55,(1,.90,.72)),area((2.2,-1.6,2.2),(.3,.2,.9),1.4,45,(1,.80,.62))],
 'obra':[area((10.2,-3.2,3.0),(12,0,1.2),2.2,210,(1,.84,.62)),area((14.0,-2.0,2.2),(12,0,1.2),1.6,75,(.75,.85,1)),area((12.6,.9,3.0),(12,-.3,1.5),.9,60,(1,.72,.42))],
 'alba':[area((22.2,-3.2,2.6),(24,0,1.6),1.8,150,(1,.68,.38)),area((25.8,-2.6,2.0),(24,0,1.6),1.6,50,(.80,.70,1)),area((24,1.9,2.6),(24,.3,1.5),.8,40,(1,.75,.45))]}
LA=bpy.data.lights.new('la','POINT'); LAo=link(bpy.data.objects.new('la',LA)); LA.color=(.55,.80,1); LA.shadow_soft_size=.25
MB=dict(gris=((.62,.72,.85),.45,(.62,.70,.78),1.3),noche=((.08,.12,.28),.8,(.05,.11,.34),1.2),dia=((.80,.74,.62),.5,(1,.90,.66),1.6),obra=((.60,.72,.90),.7,(1,1,1),1),alba=((.90,.62,.50),.55,(1,1,1),1))
ver=espectro(AL); lag=lagrima(NE); laa=lagrima(AL); ve=vena(NE,-1,1.15)
for o in AL['skinhead'].parent.children:
    if o.data and o.data.materials and o.data.materials[0].name=='lagr': o.data.materials[0]=mat('lagA',(.75,.93,1),.1,emit=3.0)
def base(t,modo):
    for n,L_ in W.items():
        for l in L_: l.hide_render=n!=modo
    c,s,vc,ve_=MB[modo]; BG.inputs[0].default_value=(*c,1); BG.inputs[1].default_value=s; VE.inputs['Emission Color'].default_value=(*vc,1); VE.inputs['Base Color'].default_value=(*vc,1); VE.inputs['Emission Strength'].default_value=ve_
    dl=W['dia'][0]; dl.location=(-1.6,-2.8,2.5); dl.rotation_euler=(Vector((0,0,1.1))-dl.location).to_track_quat('-Z','Y').to_euler(); dl.data.energy=105
    LA.energy=0; LAo.hide_render=True; lag(0,0); laa(0,0); ve(0); ver(1); fuera(AL,MI,TN,TM,ll,GR,CH,br1,br2,SA,SBm); ME.location=(-.30,-.15,0); [setattr(m,'hide_render',True) for m in MA]
    for i,h in enumerate(PE): h.rotation_euler.y=0
    for q,s in PU: q.rotation_euler.z=0
# --- amor
def c01(p,t,k,v):
    base(t,'obra'); MA[1].hide_render=False; s=math.sin(t*7)
    if t<.95:
        para(NE,11.62,.55,172); quieto(NE); respira(NE,t); brazos(NE,{1:((-128-16*s,-6,0),(-16+10*s,0,0),(0,0,0)),-1:BAJ[-1]}); para(MI,12.30,.52,-160); quieto(MI); respira(MI,t); brazos(MI,{-1:((-122+16*s,6,0),(-16-10*s,0,0),(0,0,0)),1:BAJ[1]}); cara(MI,'feliz',.2); cara(NE,'feliz',.2)
        for b,C,sd in((br1,NE,1),(br2,MI,-1)): w=muneca(C,sd); b.location=w@Vector((0,-.02,-.13)); b.rotation_euler=(R(-10),0,0)
        CU.location=(11.95,.35,0); cam((12.0,-3.3+.2*k,1.40),(12.0,.5,1.30),44,6)
    else:
        u=t-.95; para(NE,11.74,-.20,40); quieto(NE); brazos(NE,BAJ); q=ss(u/.25); para(MI,12.22,-.24,-46); quieto(MI); MA[0].hide_render=False; MI['torso'].rotation_euler.x=R(4); brazos(NE,{1:((-56-6*q,-2,0),(-74+10*q,0,-4),(0,0,0)),-1:BAJ[-1]}); cara(NE,'risa',.55,look=(4,7),head=(5,0,6)); cara(MI,'risa',.8 if u>.3 else .2,look=(-3,-4),head=(-10*q,6*math.sin(t*10),8),blink=bl(u,.3)); br2.location=(60,0,0); cam((12.02,-2.35+.1*k,1.52),(12.0,-.2,1.44),50,4)
def llaves(t): para(NE,11.74,-.20,46); quieto(NE); respira(NE,t); para(MI,12.24,-.26,-44); quieto(MI); respira(MI,t,1); MA[0].hide_render=MA[1].hide_render=False
def c02(p,t,k,v):
    base(t,'obra'); llaves(t); w=v('NELSON'); q=ss((t-.3)/.5); brazos(NE,{-1:((-36*q-6,-4,0),(-62*q-12,0,6),(0,0,0)),1:BAJ[1]}); brazos(MI,{1:((-30*q-6,-2,0),(-52*q-12,0,-4),(0,0,0)),-1:BAJ[-1]}); ll.location=muneca(NE,-1)@Vector((0,-.02,-.10))+Vector((0,-.01,-.06)); ll.rotation_euler=(0,R(8*math.sin(t*6)),R(15)); cara(NE,'amor',w,look=(3,6),head=(4-3*w,3*math.sin(t*3),-8),blink=bl(t,1.6),sonrisa=.45); cara(MI,'sorp' if t<1.5 else 'amor',0,look=(-3,8-14*ss((t-1.5)/.3)),head=(8-14*ss((t-1.5)/.3),0,6),blink=bl(t,1.5))
    if t<1.15: l=ll.location; cam((l.x+.02,l.y-.95+.06*t,l.z+.16),(l.x,l.y,l.z-.02),52,3.5)
    else: cam((12.0,-2.30+.12*k,1.54),(12.0,-.2,1.44),50,4)
def abrazo(t,g=1):
    pie(NE,11.82,-.14,52,t); pie(MI,12.27,-.26,-50,t,0); NE['torso'].rotation_euler.x=R(7*g); MI['torso'].rotation_euler.x=R(6*g); brazos(MI,{1:((-98*g-6,-14,0),(-40,0,-40),(0,0,0)),-1:((-98*g-6,-4,0),(-46,0,44),(0,0,0))}); brazos(NE,{1:((-62*g-6,-10,0),(-44,0,-44),(0,0,0)),-1:((-54*g-6,-4,0),(-56,0,40),(0,0,0))})
def c03(p,t,k,v): base(t,'obra'); MA[0].hide_render=MA[1].hide_render=False; w=v('MÍA'); abrazo(t,ss(t/.35)); cara(MI,'amor',w,look=(-3,-8),head=(-9,0,12),sonrisa=.5,blink=bl(t,.95)); cara(NE,'amor',0,look=(3,9),head=(7,0,-8),sonrisa=.4); cam((11.95,-1.75+.08*k,1.55),(12.06,-.25,1.49),54,3.4)
def c04(p,t,k,v): base(t,'obra'); MA[0].hide_render=MA[1].hide_render=False; w=v('NELSON'); abrazo(t); cara(NE,'amor',w,look=(3,6),head=(4,-7,-6),blink=ss((t-.9)/.4),sonrisa=.6); cara(MI,'amor',0,look=(-8,0),head=(0,10,14),blink=ss((t-.5)/.4),sonrisa=.6); cam((12.18,-1.72+.14*k,1.57),(12.02,-.2,1.50),54,3.4)
# --- manana
def conTazas(): 
    for V,s in((TN,-1),(TM,1)): w=muneca(NE,s); V.location=w@Vector((0,-.075,-.075)); V.location.z-=.02; V.rotation_euler=(0,0,R(90+90*s))
CAR={s:((-34,-s*4,0),(-58,0,-s*10),(0,0,0)) for s in(1,-1)}
def d01(p,t,k,v):
    base(t,'gris'); ME.location=(-1.9,.2,0); w=v('NELSON'); u=min(1,t/1.6); para(NE,mix(-1.1,-.06,ss(u)),mix(.35,-.15,u),mix(52,16,ss(u))); 
    if u<1: camina(NE,t,1.15,18*(1-.4*u),brz=False)
    else: quieto(NE)
    brazos(NE,CAR); conTazas(); cara(NE,'feliz' if t<1.9 else 'sorp',w,look=(6,0),head=(-3*w,6*math.sin(t*4),10),blink=bl(t,.6),sonrisa=.6); cam((.02,-2.9+.2*k,1.42),(-.10+.06*k,-.1,1.30),46,5)
def d02(p,t,k,v):
    base(t,'gris'); ME.location=(-1.9,.2,0); fuera(NE)
    for i,h in enumerate(PE): h.rotation_euler.y=R(11*math.exp(-max(0,t-.3)*.35)*math.sin(t*6.5+i*.9))
    if t<.75: cam((1.25,-2.6+.15*t,1.75),(1.55,.5,.62),42,6)
    else: cam((.34,-.75-.06*(t-.75),1.50),(.27,1.28,1.52),44,4)
def d03(p,t,k,v): base(t,'gris'); ME.location=(-1.9,.2,0); w=v('NELSON'); para(NE,-.06,-.15,8); quieto(NE); brazos(NE,CAR); conTazas(); q=ss((t-.65)/.3); cara(NE,'pena' if t<.65 else 'triste',w,look=(8-16*ss(t/.3)+10*q,0),head=(0,0,12-22*ss(t/.35)+14*q),blink=bl(t,.68)); cu(NE,-.01,.0,1.12,58,k,ac=.16,rz=4)
def mesa_llave(t): ME.location=(-.10,-.55,0); ll.location=(-.02,-.66,.757); ll.rotation_euler=(R(90),0,R(38))
def d04(p,t,k,v): base(t,'gris'); mesa_llave(t); fuera(NE); cam((.10-.05*k,-1.34+.16*k,1.12-.03*k),(-.02,-.64,.76),54,2.8)
def d05(p,t,k,v):
    base(t,'gris'); mesa_llave(t); pie(NE,-.02,.05,4,t); NE['torso'].rotation_euler.x=R(12); TN.location=(-.42,-.46,.745); TM.location=(.36,-.44,.745); TM.rotation_euler.z=R(180); lag(ss((t-1.3)/1.5),1 if t>.5 else 0); g=ss((t-.25)/.4); brazos(NE,{1:((-34*g-8,-4,0),(-56,0,-22),(0,0,0)),-1:((-30,10,0),(-34,0,0),(0,0,0))}); ll.location=muneca(NE,1)@Vector((0,-.045,-.12)) if t>.3 else ll.location; ll.rotation_euler=(R(10),0,R(20)) if t>.3 else ll.rotation_euler
    if t<1.75: cara(NE,'pena',0,look=(4,11),head=(15,0,6),blink=bl(t,.9)); cam((.04,-2.55+.1*t,1.42),(.0,-.1,1.22),47,4)
    else: u=t-1.75; cara(NE,'dolor',0,look=(3,8-8*ss(u/.5)),head=(10-10*ss(u/.6),3*math.sin(t*3),4),blink=bl(u,.25,1.4)); cu(NE,-.01,.08,1.12,58,u/2,ac=.14)
# --- soledad
def suelo(t,rz=10): base(t,'noche'); ME.location=(-2.2,-1,0); piso(NE,.28,-.45,rz,t); NE['torso'].rotation_euler.x=R(14); brazos(NE,{s:((-58,-s*2,0),(-44,0,-s*14),(0,0,0)) for s in(1,-1)}); lag(.8,1)
def a01(p,t,k,v):
    suelo(t)
    if t<1.75: ve(0); cara(NE,'dolor',0,look=(0,8),head=(14,0,-4),blink=bl(t,1.0)); cam((.18,-3.7+.25*t,1.05),(.22,-.3,.74),42,6)
    elif t<3.5:
        u=t-1.75; ve(ss(u/1.5)*1.0); brazos(NE,{-1:((-66,4,0),(-52,0,10+1.2*math.sin(t*40)),(0,0,0))}); cara(NE,'dolor',0,head=(16,0,-8)); a=(muneca(NE,-1).translation+NE['arm-1'][1].matrix_world.translation)/2; cam((a.x-.34,a.y-.66,a.z+.34),(a.x,a.y+.02,a.z+.02),50,4)
    else: u=t-3.5; ve(1); q=ss((u-.2)/.6); brazos(NE,{1:((-44,14,0),(-104*q-20,0,-50*q),(0,0,0))}); cara(NE,'dolor',0,look=(0,-4*q),head=(6-14*q,4*math.sin(t*2),0),blink=max(bl(u,.3),ss((u-1.3)/.3))); cu(NE,-.03,.05,1.25,56,u/2,ac=.16)
def ilumina(x,y,z,e): LAo.hide_render=False; LAo.location=(x,y,z); LA.energy=e
def a02(p,t,k,v):
    suelo(t,24); ve(1-.55*ss((t-3.6)/2.2))
    if t<2.1:
        q=ss((t-.35)/1.5); ver(.85*ss((t-.2)/.9)); rodillas(AL,mix(.28,.60,q),mix(-.45,-.66,q),mix(24,-50,q),t); AL['root'].location.z+=mix(-.30,.02,q); AL['torso'].rotation_euler.x=R(mix(14,0,q)); brazos(AL,{s:((-24-16*q,-s*(8+16*q),0),(-34,0,0),(0,0,0)) for s in(1,-1)}); cara(AL,'dolor',0,head=(6,0,0)); laa(.7,1); ilumina(mix(.28,.5,q),-.75,.75,16*ss(t/.5)); cara(NE,'dolor' if t<1.3 else 'susto',0,look=(8*q,2-8*q),head=(10-16*q,0,20*q),blink=bl(t,.3,1.2)); cam((.36,-3.3+.2*t,1.10),(.42,-.5,.86),44,5)
    elif t<3.9:
        u=t-2.1; rodillas(AL,.60,-.66,-42,t); AL['torso'].rotation_euler.x=R(6); g=ss((u-.2)/.6); brazos(AL,{-1:((-50*g-20,-4,0),(-50,0,10),(0,0,0)),1:((-30,-16,0),(-40,0,0),(0,0,0))}); cara(AL,'dolor',0,look=(-4,4),head=(6,3*math.sin(t*3),-4),blink=bl(u,.9)); laa(.25+.65*ss(u/1.4),1); ilumina(.5,-.95,1.0,10); cara(NE,'dolor',0,look=(6,-6),head=(-8,0,16)); cam((.40,-2.15+.12*u/1.8,1.22),(.44,-.55,1.02),50,4)
    else:
        u=t-3.9; g=ss(u/.8); rodillas(AL,mix(.60,.62,g),mix(-.66,-.50,g),-66,t); AL['torso'].rotation_euler.x=R(8+10*g); brazos(AL,{1:((-34*g-20,-2,0),(-40,0,-30*g),(0,0,0)),-1:((-76*g-20,4,0),(-40,0,40*g),(0,0,0))}); cara(AL,'dolor',0,head=(6,-8*g,14*g),blink=.9*g); laa(.9,1); ilumina(.40,-1.05,1.05,9); NE['torso'].rotation_euler=(R(10),R(7*g),0); brazos(NE,{1:((-64*g-20,-14,0),(-50,0,-30*g),(0,0,0)),-1:((-50*g-20,-6,0),(-60,0,30*g),(0,0,0))}); cara(NE,'dolor',.12+.10*math.sin(t*9),look=(2,2),head=(2,12*g,-22),blink=ss((u-.5)/.5)*.95); lag(.5+.5*ss(u/1.5)); cam((.34-.06*k,-2.15+.16*u/2.4,1.12),(.42,-.55,.98),50,4)
# --- soltar
def desayuno(t): base(t,'dia'); ME.location=(0,-.62,0); SA.location=(-.28,-.02,0); SBm.location=(.56,-.15,0); SBm.rotation_euler.z=R(-52); SA.rotation_euler.z=0; sienta(NE,-.26,-.06,10,.50); respira(NE,t); TN.location=(-.34,-.70,.745); TM.location=(.26,-.74,.745); TM.rotation_euler.z=0
def g02(p,t,k,v):
    desayuno(t); g=ss((t-.25)/.4)-ss((t-1.7)/.35)
    def brazo(g): brazos(NE,{-1:((-26,8,0),(-58,0,12),(0,0,0)),1:((-62-4*g,-6,0),(-34-4*g,0,0),(0,0,0))}); w=muneca(NE,1)@Vector((0,-.01,-.07)); GR.location=w+Vector((.105,-.03,-.10+.02*(1-g))); GR.rotation_euler=(0,R(-40*g),R(180)); bpy.context.view_layer.update(); return GR.matrix_world@Vector((-.085,0,.205))
    q=brazo(1); TM.location=(q.x+.005,q.y,.745); q=brazo(g); cara(NE,'amor',0,look=(6,10),head=(13,0,14),blink=bl(t,1.1),sonrisa=.3)
    if g>.85: CH.location=q
    cam((.06,-2.55+.14*k,1.55),(.06,-.3,1.06),44,5)
def g03(p,t,k,v):
    base(t,'dia'); ME.location=(2,-3,0); dl=W['dia'][0]; dl.location=(-.7,-.7,2.3); dl.rotation_euler=(Vector((-2.2,1.2,1.5))-dl.location).to_track_quat('-Z','Y').to_euler(); dl.data.energy=70; para(NE,-2.42,.92,172); quieto(NE); respira(NE,t); q=ss((t-.05)/.6); r=ss((t-.9)/.4); F_=Vector((-2.20,1.38,1.438)); brazos(NE,{-1:((-93-4*q+60*r,-4,0),(-30+8*q,0,0),(0,0,0)),1:BAJ[1]}); w=muneca(NE,-1); TM.location=(w@Vector((0,-.05,-.10))).lerp(F_,ss((t-.2)/.45)); TM.rotation_euler.z=R(-60)
    cara(NE,'pena',0,look=(-4,6),head=(8,0,-26),blink=bl(t,.9)); cam((-1.02+.04*k,.62,1.66),(-2.22,1.18,1.52),38,4)
def z01(p,t,k,v):
    base(t,'alba'); q=ss((t-.25)/.8)
    for o,s in PU: o.rotation_euler.z=R(s*-128*q) if 0 else R(-s*-128*q)
    pie(NE,24,.42,0,t); r=ss((t-1.3)/.7); brazos(NE,{1:((-70*q*(1-r)-10-30*r,-26*q*(1-r)-4,0),(-30-74*r,0,-22*r),(0,0,0)),-1:((-70*q*(1-r)-10,26*q*(1-r)+4,0),(-30,0,0),(0,0,0))})
    if t>1.15: TN.location=muneca(NE,1)@Vector((0,-.065,-.085)); TN.location.z-=.02; TN.rotation_euler.z=R(180)
    b=ss((t-2.2)/.9)-ss((t-3.5)/.5); NE['torso'].location.z=.016*b; cara(NE,'pena' if t<1.6 else 'amor',0,look=(-4*ss((t-1.6)/.5),-3),head=(-7*b-1,3*math.sin(t*1.4),-8*ss((t-1.6)/.6)),blink=max(bl(t,1.6),.95*(ss((t-2.3)/.3)-ss((t-3.4)/.3))),sonrisa=.5); cam((23.96,mix(-3.3,-1.85,ss(k*1.1)),1.70),(24,.3,mix(1.62,1.52,k)),46,5)
FN={n:f for n,f in list(globals().items()) if len(n)==3 and n[0] in'cdagz' and n[1:].isdigit()}

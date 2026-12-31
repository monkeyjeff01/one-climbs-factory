exec(open(D+'comun.py').read())
sets.colmado(False); LU=[area((-1.5,-3.2,2.8),(0,0,1.2),2,150,(1,.74,.50)),area((2.4,-2.2,2.4),(0,0,1.2),1.6,75,(.60,.45,1)),area((-2.0,1.0,2.7),(0,0,1.4),1,80,(1,.35,.30)),area((2.0,1.0,2.7),(0,0,1.4),1,70,(1,.70,.2))]
EM={m.name:m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value for m in bpy.data.materials if m.use_nodes and m.name.startswith('bl') and 'Principled BSDF' in m.node_tree.nodes}
wbg=[n for n in S.world.node_tree.nodes if n.type=='BACKGROUND'][0]; rn=sets.lluvia(620); piso=bpy.data.materials['pisoc'].node_tree.nodes['Principled BSDF']
def noche(ll,z=1):
    rn.hide_render=not ll; piso.inputs['Roughness'].default_value=.18 if ll else .55
    for l,a,b,c0,c1 in zip(LU,(150,75,80,70),(26,46,60,60),((1,.74,.50),(.60,.45,1),(1,.35,.30),(1,.70,.2)),((.55,.68,1),(.40,.55,1),(1,.55,.30),(1,.70,.35))): l.data.energy=(b if ll else a)*z; l.data.color=c1 if ll else c0
    wbg.inputs[1].default_value=.8 if ll else 1
ME=U_.mesa_pl(0,-.72,r=.42); ob=[U_.botella(),U_.botella((.45,.18,.02),'c'),U_.vaso(.5),U_.vaso(.7),U_.vaso(.3)]
def mesa(x=0,y=-.72):
    ME.location=(x,y,0)
    for o,(a,b) in zip(ob,((-.12,.10),(.16,.14),(-.22,-.12),(.05,-.16),(.25,-.05))): o.location=(x+a,y+b,.722)
vs=[U_.vaso(.6) for _ in range(5)]; bo=U_.botella(n='m'); bil=U_.billetes(6); cel=U_.celular('RAMÓN'); SI=[U_.silla_pl(40,0,0,c,'q%d'%i) for i,c in enumerate(((.85,.83,.78),(.10,.24,.55),(.75,.05,.04),(.04,.30,.13)))]
oro=mat('oro',(.85,.55,.12),.2,metal=1); tube([(.082*math.cos(a),-.02-.105*max(0,-math.sin(a))+.07*max(0,math.sin(a)),.475-.075*max(0,-math.sin(a))) for a in [i*math.pi/8 for i in range(16)]],.008,oro,RA['torso'],True)
lp=lagrima(RP); TO=(RA,RP,CO,AM,MU,X1); gm=mat('gota',(.55,.72,.95),.03,coat=1); random.seed(2); pr=chars.Proj(RP['skinhead'])
for i in range(14): x=random.choice((-1,1))*random.uniform(.055,.115); z=random.choice((random.uniform(.075,.115),random.uniform(-.12,-.05))); ell(pr(x,z,.001),(.0045,.003,.008),gm,RP['skinhead'].parent,seg=8)
def baile(C,t,f=0,g=1): b=t*2*math.pi*1.05+f; C['hip'].rotation_euler.y=R(4*g*math.sin(b)); C['torso'].rotation_euler.y=R(-5*g*math.sin(b)); C['root'].location.z=.010*abs(math.cos(b))
LR=area((-.9,-4.1,2.2),(.1,-2.75,1.55),.8,0,(.62,.74,1))
def base(t,ll=False,z=1):
    noche(ll,z); LR.data.energy=0; lp(0,0); mesa(); fuera(bo,bil,cel,*SI,*vs); fuera(RP); DG.lejos(CA,20)
    for C,(x,y,rz) in zip((RA,CO,AM,MU,X1),((0,.02,0),(-.56,.10,24),(.56,.12,-24),(.98,-.36,-58),(-1.02,-.30,58))): pie(C,x,y,rz,t,x*3); baile(C,t,x*2); cara(C,'risa' if C in(CO,MU) else 'feliz',.35+.25*math.sin(t*7+x*5),head=(-3,5*math.sin(t*4+x*3),0))
def vaso_en(i,C,s=-1): en_mano(vs[i],C,s)
def alza(C,s=-1,u=1,t=0): b=5*math.sin(t*6); brazos(C,{s:((-30-(66+b)*u,s*-8,0),(-60+22*u,0,0),(0,0,0))})
def q01(p,t,k,v):
    base(t); q=ss(t/.2); c=Vector((0,-.80,1.40))
    for i,(C,s,a) in enumerate(((CO,-1,2.6),(RA,-1,1.57),(AM,1,.5),(MU,1,-.4),(X1,-1,3.6))): r=mix(.26,.052,q); vs[i].location=c+Vector((r*math.cos(a),r*.8*math.sin(a),-.05+.02*math.sin(i*2))); vs[i].rotation_euler=(R(-12*math.sin(a)),R(12*math.cos(a)),0)
    for C in(CO,RA,AM): alza(C,-1 if C is not AM else 1,.9)
    cam((.05,-1.65,1.36),(0,-.8,1.40),50,3)
def q02(p,t,k,v): base(t); cara(MU,'risa',.9,head=(-14,8*math.sin(t*9),0)); alza(MU,1); vaso_en(0,MU,1); cu(MU,1.55,.0,1.15,56,k)
def q03(p,t,k,v):
    base(t); q=t/.5; cara(RA,'risa',.6); brazos(RA,{1:((-62,-4,0),(-62,0,-14),(0,0,0)),-1:((-46-16*math.sin(q*3),4,0),(-60,0,20),(0,0,0))}); en_mano(bil,RA,1,(0,-.03,-.07),(-14,0,14*math.sin(t*20))); cam((.10,-1.95,1.42),(.08,-.4,1.36),52,3)
def q04(p,t,k,v): base(t); cara(CO,'risa',.95,head=(-10,9*math.sin(t*10),0)); alza(CO); vaso_en(0,CO); cu(CO,1.56,.05,1.2,56,k)
def b01(p,t,k,v):
    base(t); w=v('RAMÓN'); u=ss((t-.02)/.25); alza(RA,-1,u*1.05,t); brazos(RA,{1:((-20,-48*u-8,0),(-50*u-10,0,0),(0,0,0))}); en_mano(bo,RA,-1,(0,-.05,-.20)); cara(RA,'feliz',w,head=(-7*u,4*math.sin(t*5),0),blink=bl(t,1.1))
    for i,C in enumerate((CO,AM,MU,X1)): s=-1 if C in(CO,X1) else 1; alza(C,s,ss((t-.55-.07*i)/.25),t+i); vaso_en(i,C,s); cara(C,'risa',.7*ss((t-.5)/.2),head=(-6,5*math.sin(t*7+i),0),look=(-6*(1 if C in(AM,MU) else -1),0))
    cam((-.10,-4.0+.5*k,1.38),(0,0,1.36),44,5)
def b02(p,t,k,v):
    base(t); w=v('EL COMPADRE'); para(CO,-.36,-.02,16); para(RA,.12,-.04,-12); q=ss(t/.35); brazos(CO,{1:((-12-6*q,-64*q-8,0),(-8,0,0),(0,0,0)),-1:((-40-22*w,6,0),(-86,0,20),(0,0,0))}); brazos(RA,{-1:((-14,34,0),(-20,0,0),(0,0,0)),1:((-34,-6,0),(-66,0,0),(0,0,0))}); en_mano(bo,RA,1,(0,-.05,-.20)); cara(CO,'feliz',w,look=(6,0),head=(-2,8*math.sin(t*3),12),blink=bl(t,1.35)); cara(RA,'risa',.4,look=(-6,0),head=(0,-7,-8),blink=bl(t,.8)); cam((-.10+.05*k,-1.95+.16*k,1.60),(-.12,0,1.54),50,3.2)
def b03(p,t,k,v):
    base(t); para(AM,.50,-.42,-74); para(RA,-.34,-.38,64); mesa(1.3,.3); fuera(MU); q=ss((t-.55)/.5); r=ss((t-1.35)/.35); brazos(RA,{-1:((-26-42*q,-14,0),(-66+30*q,0,-10),(0,0,0))}); brazos(AM,{1:((-40-8*q+22*r,8,0),(-50-44*r,0,0),(0,0,0))}); a=RA if t<1.4 else AM; en_mano(bil,a,-1 if a is RA else 1,(0,-.02,-.09),(-70,0,0)); cara(RA,'feliz',.2,look=(0,8),head=(4,0,4)); cara(AM,'amor' if t<1.35 else 'risa',.4,look=(0,12*(1-r)),head=(8*(1-r),4*math.sin(t*5),0))
    cam((.06,-2.75+.25*k,1.34),(.06,-.40,1.32),46,4)
def b04(p,t,k,v): base(t); w=v('EL AMIGO'); para(AM,.45,-.4,-10); q=ss((t-.25)/.4); brazos(AM,{1:((-46+20*q,-4,0),(-100+16*q,0,-30),(0,0,0)),-1:((-30-30*w,10,0),(-86,0,0),(0,0,0))}); en_mano(bil,AM,1,(0,-.02,-.08),(-10,0,0)); cara(AM,'risa',w,look=(-4,0),head=(-2,8*math.sin(t*5),6),blink=bl(t,.95)); cu(AM,1.50,-.08,1.45,50,k)
def b06(p,t,k,v): base(t); w=v('ELLA'); para(MU,.42,-.30,-28); para(RA,-.10,-.18,30); fuera(AM); brazos(MU,{-1:((-62,-6,0),(-40,0,-6),(0,0,0)),1:((-40-16*w,-20,0),(-96,0,0),(0,0,0))}); cara(MU,'risa',w,look=(-6,-3),head=(-5,9*math.sin(t*4),-6),blink=bl(t,.6)); cara(RA,'feliz',.4,look=(4,0),head=(0,-4,6)); cam((-.05+.05*k,-2.25+.15*k,1.52),(.16,-.2,1.46),50,3.2)
def b07(p,t,k,v):
    base(t); w=v('EL COMPADRE'); fuera(X1,MU,AM); mesa(1.4,.4); para(CO,-.10,-.10,-22); para(RA,.62,.20,-30); cara(RA,'pena',0,look=(-6,8),head=(5,0,-14)); q=ss(t/.2); brazos(CO,{-1:((-34*q-6,10,0),(-14-6*w,0,0),(0,0,0)),1:((-10,-18,0),(-70,0,-30),(0,0,0))}); CO['torso'].rotation_euler.x=R(10); cara(CO,'furia',w,look=(-5,12),head=(12-4*w,0,-12)); DG.sentado(CA,-.62,-.95,-150); DG.cara_p(CA,triste=.9,look=(0,10),head=(-20,0,10))
    if t<1.05: cam((-.35,-3.7+.2*k,1.05),(-.30,-.4,1.0),42,5)
    else: DG.sentado(CA,-.62,-.95,-10); DG.cara_p(CA,triste=1,look=(0,8),head=(-12,8*ss((t-1.1)/.3),0)); cup(CA,1.05,.08,56,k)
def b08(p,t,k,v):
    base(t); mesa(1.1,.2); para(CO,.95,.55,-14); cara(CO,'risa',.6,head=(-4,5*math.sin(t*6),0)); para(MU,.45,.75,0); para(AM,.0,.85,10); fuera(X1)
    para(RA,.20,-.45,-30); brazos(RA,{-1:((-58*ss(t/.35),10,0),(-12,0,0),(0,0,0))}); u=max(0,t-.9); x=mix(-.42,-1.35,min(1,u/2.2)); DG.parado(CA,x,-1.35,-96); (DG.trota(CA,u,1.05,17) if u>0 else None); DG.cara_p(CA,triste=1,look=(0,-8),head=(22,0,mix(40,0,ss((t-.8)/.5)))); CA['cola'].rotation_euler.x=R(-70)
    cara(RA,'pena' if t>1.0 else 'frio',0,look=(-5,12),head=(12,0,-14),blink=bl(t,1.6,2.6)); cam((mix(-.28,-.95,ss((t-.8)/2)),-4.3+.2*k,1.0),(mix(-.24,-1.02,ss((t-.8)/2)),-.8,.90),42,5)
def cel_mesa(t): cel.location=(-.02+.0015*math.sin(t*110),-.98,.735); cel.rotation_euler=(R(-90),0,R(8))
def b10(p,t,k,v): base(t); [setattr(o,'location',(ME.location.x+a,ME.location.y+.22,.722)) for o,a in zip(ob,(-.2,-.05,.1,.22,.0))]; cel_mesa(t); cam((-.03,-1.36+.05*k,1.08),(-.02,-.95,.735),70,3)
def b11(p,t,k,v):
    base(t); w=v('EL COMPADRE'); fuera(RA,X1); para(CO,-.16,-.10,-4); para(AM,.45,.20,-30); para(MU,.98,.35,-26); mesa(.1,-.95); q=ss((t-.85)/.22); g=ss(t/.2)
    brazos(CO,{-1:((-40-8*g,4,0),(-88+34*q,0,-14),(0,0,0)),1:((-14,-10,0),(-50,0,-10),(0,0,0))}); en_mano(cel,CO,-1,(0,-.03,-.10),(-52+140*q,180*0,0)); cel.rotation_euler=(R(-40-60*q),R(180*q),R(-6)); cara(CO,'frio',w,look=(-5*(1-q)+9*q,14*(1-q)),head=(12*(1-q),0,-6+18*q),blink=bl(t,.75)); cara(AM,'risa',.3,look=(-6,0)); cam((-.30,-2.25+.12*k,1.42),(-.24,-.2,1.33),50,3.5)
def b09(p,t,k,v):
    base(t,True); rn.location=(0,-1.4,-((t*6.5)%6)); fuera(RA)
    for i,C in enumerate((CO,AM,MU,X1)): s=-1 if C in(CO,X1) else 1; alza(C,s,.5+.5*math.sin(t*2.2+i*.3),t+i); vaso_en(i,C,s)
    para(X1,0,.10,0); alza(X1,-1,1,t); en_mano(bo,X1,-1,(0,-.05,-.20)); para(CO,-.52,.12,34); CO['arm+1'][0].rotation_euler=(R(-14),R(-62),0)
    if t<2.25: para(RP,.33,-2.95,176); quieto(RP); brazos(RP,BAJ); cara(RP,'dolor',0); cam((-.32+.10*k,-5.5+.25*k,1.50),(.08,-.5,1.22),42,7)
    else: para(RP,.10,-2.75,8); quieto(RP); respira(RP,t); brazos(RP,BAJ); lp(ss((t-2.7)/1.5)); cara(RP,'dolor',0,look=(4,0),head=(3+5*ss((t-3)/1),0,0),blink=bl(t,2.9,4.0)); LR.data.energy=26; cu(RP,1.57,.12,1.30,56,k)
def e02(p,t,k,v):
    base(t,True); rn.location=(0,-1.9,-((t*6.5)%6)); fuera(RA); mesa(0,-.62); n=int(max(0,(t-.5)/.55)+1) if t>.5 else 0; z=1-.20*n
    for l in LU: l.data.energy*=max(.18,z)
    for i,(C,(x,y,rz)) in enumerate(zip((MU,X1,AM,CO),((.92,-.52,-70),(-.92,-.52,70),(.46,.16,-24),(-.46,.16,24)))):
        a=R(rz); SI[i].location=(x-.03*math.sin(a),y+.05*math.cos(a),0); SI[i].rotation_euler.z=a
        if i<n: fuera(C)
        else: sienta(C,x,y,rz,.50); brazos(C,{1:((-34,-8,0),(-60,0,-20),(0,0,0)),-1:((-34,8,0),(-60,0,20),(0,0,0))}); cara(C,'risa',.5+.3*math.sin(t*9+i),head=(0,5*math.sin(t*5+i),0))
    cam((0,-4.5+.55*k,1.75),(0,-.2,.82),42,6)
FN={n:f for n,f in list(globals().items()) if len(n)==3 and n[0] in'qbe' and n[1:].isdigit()}

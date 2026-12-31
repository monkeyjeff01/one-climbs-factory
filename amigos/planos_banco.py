exec(open(D+'comun.py').read())
sets.casas(); sets.mundo((.14,.19,.34),.8); sets.cielo([(0,(.10,.13,.26)),(.4,(.05,.07,.18)),(1,(.02,.03,.09))],y=34); sets.ruido(bpy.data.materials['asf'],1.6,.02,.03,.35)
area((-1.8,-4.0,3.0),(0,-1,1.0),1.6,120,(.55,.70,1)); FA=area((1.25,-.75,3.1),(0,-1.2,.6),.5,105,(1,.66,.32)); area((0,1.2,2.8),(0,-1,1.0),1.2,95,(.45,.62,1))
tube([(1.45,-.35,0),(1.45,-.35,3.0),(1.35,-.55,3.25),(1.25,-.72,3.2)],[.05,.04,.03,.03],mat('hie',(.03,.035,.04),.4,metal=.6)); ell((1.25,-.75,3.13),(.12,.12,.07),mat('faro',(1,.72,.36),emit=9))
rn=sets.lluvia(700); BA=U_.banco(0,-.62); pe=U_.pan(0); p1=U_.pan(1); p2=U_.pan(-1); lag=lagrima(RP); gm=mat('gota',(.55,.72,.95),.03,coat=1); random.seed(2); pr=chars.Proj(RP['skinhead'])
for i in range(16): x=random.choice((-1,1))*random.uniform(.055,.115); z=random.choice((random.uniform(.075,.115),random.uniform(-.12,-.05))); ell(pr(x,z,.001),(.0045,.003,.008),gm,RP['skinhead'].parent,seg=8)
def ll(t,y=1.0): rn.location=(0,y,-((t*6.5)%6))
SEN={1:((-26,-4,0),(-62,0,-30),(0,0,0)),-1:((-26,4,0),(-62,0,30),(0,0,0))}
def base(t,y=1.2): ll(t,y); lag(0,1); fuera(pe,p1,p2); DG.lejos(CW,10); sienta(RP,0,-.68,0,.50); respira(RP,t); RP['torso'].rotation_euler.x=R(13); brazos(RP,SEN)
def dos(): bpy.context.view_layer.update(); w=[RP['arm%+d'%s][2].matrix_world.translation for s in(1,-1)]; return (w[0]+w[1])/2
def perro_en(t,m=1): DG.parado(CW,-.62,-1.13,88); DG.menea(CW,t,18*m,2.2)
def e01(p,t,k,v):
    base(t,.6); x=mix(-.75,.55,k); para(RP,x,-1.9,78); camina(RP,t,.85,20,brz=False); brazos(RP,{1:((8*math.sin(t*5.3),-8,0),(-14,0,0),(0,0,0)),-1:((-8*math.sin(t*5.3),8,0),(-14,0,0),(0,0,0))}); RP['torso'].rotation_euler.x=R(10); cara(RP,'dolor',0,look=(0,10),head=(16,0,-8)); cam((x*.5+.05,-5.6,1.15),(x*.6,-1.4,1.05),42,6)
def e03(p,t,k,v): base(t); lag(ss((t-.3)/1.6)); cara(RP,'dolor',0,look=(0,2+8*k),head=(-2+10*k,0,4),blink=bl(t,.5,1.5)); cu(RP,1.56,.14,1.42,56,k,ac=.22)
def f01(p,t,k,v):
    base(t); q=ss((t-1.6)/.4); brazos(RP,{1:((-30-10*q,-4,0),(-62-18*q,0,-32),(0,0,0)),-1:((-30-10*q,4,0),(-62-18*q,0,32),(0,0,0))}); cara(RP,'triste',0,look=(0,12),head=(12,0,0),blink=bl(t,1.1,2.7)); pe.location=dos()+Vector((0,-.09,-.03)); pe.rotation_euler=(R(-14),0,0)
    if t<1.75: cam((.55-.15*k,-4.7+.3*k,1.35),(.12,-.7,.92),42,6)
    else: l=pe.location; cam((l.x-.12,l.y-.85+.1*k,l.z+.46),(l.x,l.y+.03,l.z+.05),54,3.5)
def f02(p,t,k,v):
    base(t); brazos(RP,{1:((-34,-6,0),(-66,0,-22),(0,0,0)),-1:((-22,16,0),(-40,0,20),(0,0,0))}); u=ss((t-1.0)/.75); DG.parado(CW,mix(-1.35,-.66,u),-1.16,88); (DG.trota(CW,t,1.3,16) if u<.97 else None); r=ss((t-1.75)/.3); DG.cara_p(CW,triste=1,look=(0,10),head=(-8+14*r,-10*r,6),blink=bl(t,2.4)); cara(RP,'triste' if t<1.9 else 'sorp',0,look=(-8*r,12),head=(14,0,-12*r)); cam((-.30,-3.05+.2*k,.98),(-.26,-.95,.72),46,4)
def f03(p,t,k,v):
    base(t); perro_en(t,.5); w=v('RAMÓN'); q=ss((t-1.35)/.4); DG.cara_p(CW,triste=.8,look=(4,12),head=(-22,8*ss((t-1.6)/.4),22)); brazos(RP,{s:((-24,-s*(8+16*q),0),(-58,0,-s*20*(1-q)),(0,0,0)) for s in(1,-1)}); cara(RP,'pena' if t<1.3 else 'dolor',w,look=(-6,9),head=(11-3*w,3*math.sin(t*3),-16),blink=bl(t,1.2,2.6)); lag(.7*ss((t-1.6)/1))
    if t<2.55: cam((-.30+.06*k,-2.55+.15*k,1.22),(-.12,-.85,1.12),50,3.5)
    else: DG.cara_p(CW,triste=1,look=(3,9),head=(-14,8*ss((t-2.7)/.4),16),blink=bl(t,3.2)); cup(CW,1.0,-.10,58,k)
def f04(p,t,k,v):
    base(t); perro_en(t); w=0
    if t<2.05: DG.cara_p(CW,triste=1,look=(3,9),head=(-14,10*ss((t-.6)/.5),16),blink=bl(t,1.4)); cara(RP,'dolor',0,head=(8,0,-14)); cup(CW,1.0,-.10,58,k*2,ac=.12)
    else:
        u=t-2.05; g=ss((u-.45)/.25); h=ss((u-1.0)/.6); brazos(RP,{1:((-30,-4-8*g,0),(-74,0,-34+20*g),(0,0,0)),-1:((-30-4*h,4+14*g,0),(-74+22*h,0,34-24*g),(0,0,0))}); c=dos(); a=RP['arm+1'][2].matrix_world@Vector((0,-.05,-.09)); b=RP['arm-1'][2].matrix_world@Vector((0,-.05,-.09))
        if g<.3: pe.location=(a+b)/2; pe.rotation_euler=(R(-14),0,0)
        else: p1.location=a; p2.location=b; p1.rotation_euler=p2.rotation_euler=(R(-14),0,0)
        DG.cara_p(CW,triste=.6,feliz=.45*h,look=(0,4),head=(-6,0,14)); cara(RP,'amor',0,look=(-3,12),head=(13,0,-10),blink=bl(t,3.4)); cam((-.26,-2.75+.15*k,1.10),(-.20,-.95,.90),48,3.8)
def f05(p,t,k,v):
    base(t); perro_en(t); w=v('RAMÓN'); q=ss(t/.6); RP['torso'].rotation_euler=(R(13+15*q),R(-9*q),0); brazos(RP,{-1:((-46*q-20,26,0),(-46,0,10),(0,0,0)),1:((-58*q-14,14*q,0),(-56,0,-34),(0,0,0))}); r=ss((t-1.7)/.35); DG.cara_p(CW,feliz=.0,triste=.35,head=(-10,-10*q,20),blink=max(bl(t,.9),r)); cara(RP,'dolor',w,look=(-4,8),head=(14,-10*q,-22*q),blink=max(bl(t,1.2),r*.95)); lag(ss((t-.6)/1.8)); cam((-.34,-2.75+.35*k,1.12),(-.24,-.95,.96),50,3.6)
FN={n:f for n,f in list(globals().items()) if len(n)==3 and n[0] in'ef' and n[1:].isdigit()}

exec(open(D+'comun.py').read())
sets.mundo((.05,.07,.14),.8); wa=mat('wa',(.10,.20,.24),.9); wb=mat('wb',(.50,.16,.24),.9); box((-3,1.6,1.6),(6,.12,3.4),wa); box((8,1.6,1.6),(6,.12,3.4),wb); box((2,0,-.05),(20,6,.1),mat('pis',(.16,.09,.06),.5))
# ventana con luna, cama y caja: la casa ya casi vacia
box((-.62,1.52,1.95),(.95,.05,1.05),mat('blan',(.88,.84,.76),.7)); box((-.62,1.49,1.95),(.82,.04,.92),mat('noch',(.05,.10,.30),emit=1.2)); ell((-.42,1.46,2.18),(.10,.01,.10),mat('luna',(.95,.95,.80),emit=5)); [box((-.62+x,1.45,1.95),(.03,.03,.92),mat('blan',(.88,.84,.76),.7)) for x in(0,)]
ca=mat('carton',(.46,.29,.14),.85); box((.62,1.05,.22),(.60,.46,.44),ca,None,.01); box((.66,1.08,.60),(.46,.40,.32),ca,None,.01); box((.62,.81,.24),(.60,.012,.06),mat('cinta2',(.70,.55,.32),.5)); S1=U_.silla_pl(0,.12,0)
area((-1.6,-1.8,2.6),(0,0,1.2),1.2,62,(.50,.65,1)); area((1.3,-1.2,1.5),(0,0,1.2),.5,20,(1,.66,.36)); area((.6,1.2,2.6),(0,0,1.4),.8,45,(.45,.60,1))
# el cuarto de ella
box((8.6,1.50,1.7),(.8,.05,1.2),mat('oro',(.85,.55,.12),.3,metal=.6)); box((8.6,1.46,1.7),(.68,.03,1.08),mat('espj',(.55,.62,.72),.15)); area((6.6,-2.4,2.6),(8,0,1.3),1.4,120,(1,.76,.60)); area((9.6,-1.2,2.0),(8,0,1.3),1,60,(1,.40,.70)); sets.bombillitos((6.2,1.4,2.75),(9.8,1.4,2.75),13,.25)
c1=U_.celular('COMPADRE'); c2=U_.celular('RAMÓN'); lag=lagrima(RA)
def oreja(C,c,s=1,t=0):
    brazos(C,{s:((-84,s*8,0),(-132,0,0),(0,0,0))}); bpy.context.view_layer.update(); H=C['head'].matrix_world; c.location=H@Vector((s*(.176 if C is RA else .222),-.055,.185)); c.rotation_euler=(R(-12),0,C['root'].rotation_euler.z+C['head'].rotation_euler.z+R(s*-84))
def d01(p,t,k,v):
    para(MU,40,0,0); fuera(c2); sienta(RA,0,.05,10,.50); RA['torso'].rotation_euler.x=R(10); q=ss((t-1.6)/.4); brazos(RA,{-1:((-26,4,0),(-60,0,26),(0,0,0))}); cara(RA,'pena' if t<1.6 else 'triste',0,look=(-4+4*q,2+8*q),head=(2+7*q,0,-4),blink=bl(t,.8,1.9)); oreja(RA,c1,1); lag(0,1); cam((-.10+.12*k,-2.55+.3*k,1.30),(-.04,.1,1.20),46,4)
def d05(p,t,k,v):
    para(RA,40,0,0); fuera(c1); para(MU,7.95,0,-10); quieto(MU); respira(MU,t); w=v('ELLA'); brazos(MU,{-1:((-40,-4,0),(-112-10*w,0,-10),(0,0,0))}); cara(MU,'frio' if t>.8 else 'pena',w,look=(8*math.sin(t*2),-3),head=(-3,8*math.sin(t*2.4),-6),blink=bl(t,.75,1.7)); oreja(MU,c2,1); cam((7.90+.06*k,-2.15+.15*k,1.55),(7.98,0,1.44),50,3.5)
FN=dict(d01=d01,d05=d05)

sets.playa(); hi=mat('hilo',(.75,.03,.05),.7); sg=mat('skinJ',(.36,.155,.07),.42,.12); sl=mat('skinMlu',(.48,.235,.13),.42,.12)
A=mano_libre(sl); Bm=mano_libre(sg); 
def anillo(M,y=-.009): return tube([(.0165*math.cos(a)-.002,y+.0165*math.sin(a),-.092) for a in [i*math.pi/5 for i in range(10)]],.0042,hi,M,True)
an=anillo(A); an2=anillo(LU['arm+1'][2]); an3=anillo(LU['arm-1'][2]); an3.hide_render=True; hl=tube([(0,0,0),(.03,0,.05),(.07,-.01,.03),(.11,-.02,.09)],.0030,hi)
def lejos(b): 
    for M in(A,Bm): M.location.x=30 if b else M.location.x
    hl.hide_render=b
def f07(p,t,k,v):
    lejos(False); para(GA,.42,1.4,-20); para(LU,-.42,1.4,20); quieto(GA); quieto(LU); cara(GA,'amor',0); cara(LU,'amor',0); q=ss((t-.3)/1.8)
    apunta(A,Vector((-.12,-1.0,1.16)),Vector((1,.05,-.10))); apunta(Bm,Vector((.135-.03*q+.01*math.sin(t*6),-1.035,1.225+.012*math.sin(t*8))),Vector((-.92,.10,-.40))); an.hide_render=q<.55; hl.hide_render=q>.9; hl.location=(-.07,-1.01,1.165); hl.rotation_euler=(0,0,R(20*math.sin(t*5))); hl.scale=(1-.5*q,)*3; cam((.02,-1.62+.10*k,1.36),(.0,-1.0,1.175),56,4)
def juntos(t):
    lejos(True); para(GA,-.33,.05,62); para(LU,.22,0,-48); quieto(GA); quieto(LU); respira(GA,t); respira(LU,t,1)
def f08(p,t,k,v):
    juntos(t); an2.hide_render=False; para(GA,-.20,0,42); para(LU,.42,-.12,-70); brazos(GA,{1:((-34,-8,0),(-62,0,-10),(0,0,0)),-1:((-34,6,0),(-62,0,20),(0,0,0))}); brazos(LU,{1:((-34,-6,0),(-64,0,-20),(0,0,0)),-1:((-34,8,0),(-64,0,10),(0,0,0))}); cara(GA,'pena',v('GABRIEL'),look=(-3,2),head=(2,4,0),blink=bl(t,.25,1.35)); cara(LU,'amor',0); cam((.36-.05*k,-1.85+.18*k,1.62),(-.12,0,1.56),58,3)
def f09(p,t,k,v):
    juntos(t); u=ss((t-.85)/.35); brazos(LU,{1:((-40,-18,0),(-100+0*u,0,-6),(0,0,0)),-1:((-34,8,0),(-64,0,10),(0,0,0))}); brazos(GA,{1:((-34,-8,0),(-62,0,-10),(0,0,0)),-1:((-34,6,0),(-62,0,20),(0,0,0))}); cara(LU,'risa',v('LUCÍA'),look=(2,-6),head=(-5,-6,2),blink=bl(t,1.2)); cara(GA,'feliz',.4,look=(2,2),head=(3,4,8)); cam((-.36+.06*k,-1.95+.18*k,1.52),(.04,0,1.47),50,3.4)
FN=dict(f07=f07,f08=f08,f09=f09)

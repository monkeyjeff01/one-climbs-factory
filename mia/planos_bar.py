exec(open(D+'comun.py').read())
sets.colmado(True); rn=sets.lluvia(520); LU=[area((-1.5,-3.2,2.6),(-.2,0,1.3),1.5,105,(1,.76,.54)),area((2.4,-2.2,2.3),(.4,0,1.4),1.4,60,(.40,.52,1)),area((-2.0,1.0,2.6),(0,0,1.5),1,80,(1,.28,.18)),area((2.0,1.0,2.6),(0,0,1.5),1,62,(.45,.60,1))]
# mostrador delante de ellos, tope en z=1.0
w_=sets.ruido(mat('barra',(.30,.14,.055),.35),4,.08); box((0,-.62,.965),(3.4,.50,.07),w_,bev=.012); box((0,-.50,.47),(3.3,.30,.94),mat('barraf',(.03,.26,.30),.6),bev=.01)
for i in range(9): box((-1.5+i*.375,-.66,.47),(.03,.03,.90),mat('barral',(.80,.62,.30),.5),bev=.006)
ZT=1.0; va=U_.vaso(.45); vb=U_.vaso(.7); b1=U_.botella(); b1.location=(-.66,-.60,ZT); ll=U_.llave(); lag=lagrima(NE); ve=vena(NE,-1); pa=mat('trapo',(.86,.82,.74),.9)
def base(t,llueve=1,seco=0):
    rn.location=(0,2.5,-((t*6.5)%6)) if llueve else (60,0,0); lag(.75*(1-seco),1); ve(1 if seco else 0,.40)
    pie(NE,-.30,-.10,14,t); pie(PA,.42,-.08,-26,t,1); NE['torso'].rotation_euler.x=R(9); brazos(NE,{1:((-48,-8,0),(-52,0,-30),(0,0,0)),-1:((-50,6,0),(-46,0,16),(0,0,0))}); brazos(PA,{1:((-40,-10,0),(-58,0,-20),(0,0,0)),-1:((-46,8,0),(-52,0,10),(0,0,0))})
    va.location=(-.02,-.62,ZT); vb.location=(.66,-.66,ZT); vb.rotation_euler=(0,0,0); ll.location=(-.20,-.68,ZT+.014); ll.rotation_euler=(R(90),0,R(64)); ll.scale=(1.35,)*3
    cara(PA,'pena',0,look=(-4,0),blink=bl(t,1.1)); cara(NE,'dolor',0)
def b01(p,t,k,v):
    base(t); q=ss(t/.12); z=mix(.30,0,q); w=Vector((-.10,-.66,ZT+.014+z)); ll.location=w; ll.rotation_euler=(R(90),R(0),R(64+30*(1-q))); brazos(NE,{1:((-66-20*(1-q),-4,0),(-18-10*(1-q),0,-22),(0,0,0))}); cam((-.02,-1.55+.1*k,1.42),(-.10,-.64,1.06),50,3.5)
def b02(p,t,k,v): base(t); cara(NE,'dolor',0,look=(2*math.sin(t*20),2),head=(4,2*math.sin(t*26),0),blink=bl(t,.42)); cu(NE,.045,0,.74,60,k,ac=.06,dz=.0,fs=3.4)
def b03(p,t,k,v):
    base(t); q=ss(t/.18); brazos(PA,{1:((-60,-16,0),(-70-20*q,0,0),(0,0,0)),-1:((-60,16,0),(-70-20*q,0,0),(0,0,0))}); u=max(0,t-.02); vb.location=(.46,-.52,max(ZT+.03,1.30-4.9*u*u)); vb.rotation_euler=(R(-80*min(1,u/.25)),R(30*min(1,u/.25)),0); cara(PA,'susto',0,look=(-8*q,-4),head=(-5*q,0,-16*q)); cam((.30,-1.95,1.50),(.40,-.15,1.44),50,4)
def b04(p,t,k,v):
    base(t); brazos(NE,{-1:((-56,2,0),(-34,0,6+1.5*math.sin(t*45)),(2*math.sin(t*52),0,2*math.sin(t*60)))}); a=muneca(NE,-1).translation; va.location=(a.x+.02,a.y-.11,ZT); va.rotation_euler=(R(2*math.sin(t*50)),0,0); cam((a.x+.25,a.y-.95,ZT+.34),(a.x+.01,a.y-.05,ZT+.07),56,3.5)
def b05(p,t,k,v):
    base(t); w=v('NELSON'); g=ss((t-1.5)/.25)
    brazos(NE,{1:((-52-16*w-20*g,-18,0),(-66+30*g,0,-10),(0,0,0))}); NE['torso'].rotation_euler.x=R(9+5*g)
    if t<1.45: lag(.5,1); cara(NE,'dolor',w,look=(6,0),head=(-4-5*w,3*math.sin(t*9),10)); cam((.02-.02*k,-2.25+.25*k,1.60),(.02,-.1,1.50),50,4)
    elif t<2.55: lag(.7,1); cara(NE,'dolor',w,look=(3,2),head=(-3*w,4*math.sin(t*6),4)); cu(NE,.0,.08,1.0,60,(t-1.45),ac=.12)
    else: lag(.9,1); cara(NE,'dolor',w,look=(2,10),head=(10-4*w,0,2)); cam((-.24,-1.72+.05*(t-2.5),1.62),(-.24,-.35,1.36),46,5)
def b06(p,t,k,v):
    base(t); w=v('PAPO'); q=ss(t/.35); brazos(PA,{-1:((-62*q-10,28*q,0),(-30,0,10),(0,0,0))}); cara(PA,'pena',w,look=(-6,0),head=(3*w,4*math.sin(t*4),-14),blink=bl(t,.75)); NE['torso'].rotation_euler.x=R(14); lag(.95,1); cara(NE,'dolor',0,look=(0,12),head=(16,0,-4),blink=.3); cam((.10-.06*k,-2.45+.12*k,1.58),(.06,-.1,1.42),48,4)
def b07(p,t,k,v):
    base(t); w=v('NELSON'); q=ss((t-1.15)/.4); lag(.8,1); cara(NE,'amor' if t<1.15 else 'dolor',w,look=(-5+8*q,-4+5*q),head=(-4+7*q,6*q-4,-8+14*q),blink=bl(t,1.15,2.4),sonrisa=.3); cu(NE,.01,.05,1.25,58,k,ac=.34)
def g01(p,t,k,v):
    base(t,0,1); w=v('PAPO'); cara(PA,'pena',w,look=(-6,0),head=(0,5*math.sin(t*3),-12),blink=bl(t,.3,1.5)); cara(NE,'pena',0,look=(4,8),head=(8,0,6),blink=bl(t,1.0)); cam((.06+.05*k,-2.50+.15*k,1.58),(.05,-.1,1.42),48,4)
def g04(p,t,k,v): base(t,0,1); w=v('PAPO'); cara(PA,'amor',w,look=(-4,0),head=(0,6*ss(t/.5),-8),blink=bl(t,1.2)); cu(PA,-.01,.06,1.2,58,k)
def g05(p,t,k,v):
    base(t,0,1); w=v('NELSON')
    if t<2.55:
        q=ss(t/.45); brazos(NE,{-1:((-62,-4,0),(-62*q-20,0,26),(0,0,0))}); cara(NE,'pena',w,look=(-6,9),head=(12-4*w,0,-12),blink=bl(t,1.5))
        if t<1.15: cu(NE,-.10,.0,1.45,54,k)
        else: a=(muneca(NE,-1).translation+NE['arm-1'][1].matrix_world.translation)/2; u=t-1.15; cam((a.x-.10,a.y-.80+.05*u,a.z+.30),(a.x,a.y,a.z),56,4)
    else:
        u=t-2.55; q=ss(u/.5); brazos(NE,{1:((-40,-10,0),(-98*ss((u-.9)/.4)-20,0,-46*ss((u-.9)/.4)),(0,0,0))}); cara(NE,'pena' if u<1.2 else 'amor',w,look=(6-6*ss((u-1.5)/.4),6-7*q),head=(6-8*q,4*math.sin(u*1.8),8),blink=bl(u,.1,1.9,3.2),sonrisa=.3); cu(NE,-.01,.06,1.28,58,u/3.6,ac=.28)
FN={n:f for n,f in list(globals().items()) if len(n)==3 and n[0] in'bg' and n[1:].isdigit()}

luz=sets.ventana(); lag=lagrima(LU); F=flores(3); Z=2.42-1.0
def lu(x=0,y=.95,rz=0): para(LU,x,y,rz,Z); quieto(LU); LU['skirt'].scale=(.8,.8,.5)
def trepa(t,z,x=0,rz=180):
    para(GA,x,-.02,rz,z); ph=t*7
    for s,k in((0,'leg+1'),(math.pi,'leg-1')): u=.5+.5*math.sin(ph+s); GA[k][0].rotation_euler=(R(-30-50*u),0,0); GA[k][1].rotation_euler=(R(40+55*u),0,0)
def f04(p,t,k,v):
    luz(True); lag(0,0); lu(0,1.3); cara(LU,'feliz',.3); brazos(LU,{1:((-4,-8,0),(-18,0,0),(0,0,0)),-1:((-4,8,0),(-18,0,0),(0,0,0))}); trepa(t,mix(.25,.85,k)+.05*math.sin(t*7)); a=math.sin(t*7); brazos(GA,{1:((-148-16*a,-10,0),(-22,0,0),(0,0,0)),-1:((-148+16*a,10,0),(-22,0,0),(0,0,0))}); cara(GA,'feliz',.4,head=(-14,0,20*math.sin(t*2))); F.location=(30,0,0); cam((1.25-.3*k,-5.2+.5*k,1.5),(.0,.2,1.95),38,6)
def f05(p,t,k,v):
    luz(True); lag(0,0); lu(0,.80,-6); respira(LU,t); g=ss(t/.2); LU['torso'].rotation_euler.x=R(13); brazos(LU,{1:((-44,-12,0),(-50-40*g,0,-20),(0,0,0)),-1:((-44,12,0),(-50,0,20),(0,0,0))}); para(GA,30,0,0); F.location=(30,0,0); cara(LU,'risa',v('LUCÍA'),look=(0,12),head=(10+3*math.sin(t*20)*g,-5,0),blink=bl(t,1.25)); cam((.25,-1.55+.1*k,2.72),(0,.75,2.90),50,3)
def f06(p,t,k,v):
    luz(True); lag(0,0); lu(.10,1.0,-6); cara(LU,'risa',.6,look=(-2,12),head=(12,0,6)); LU['torso'].rotation_euler.x=R(10); brazos(LU,{1:((-40,-10,0),(-60,0,-14),(0,0,0)),-1:((-40,10,0),(-60,0,14),(0,0,0))}); c=ss((t-2.0)/.10)*(1-ss((t-2.35)/.4)); trepa(0,.80-.16*c,-.42,150-60*0); GA['root'].rotation_euler.z=R(28); GA['hip'].rotation_euler.y=R(14*c)
    for s in('+1','-1'): GA['leg'+s][0].rotation_euler=(R(-8-24*c),0,0); GA['leg'+s][1].rotation_euler=(R(20+30*c),0,0)
    brazos(GA,{1:((-62,-10,0),(-60,0,-10),(0,0,0)),-1:((-160+30*c*math.sin(t*30),16,0),(-20,0,0),(0,0,0))}); cara(GA,'sorp' if c>.3 else 'feliz',v('GABRIEL'),look=(2,-4),head=(-9,0,4),blink=bl(t,.5,1.5)); bpy.context.view_layer.update(); F.location=GA['arm+1'][2].matrix_world@Vector((0,-.03,-.085)); F.rotation_euler=(R(15),0,0); cam((.35,-2.7+.2*k,2.25),(-.12,.2,2.55),44,4)
def f16(p,t,k,v):
    luz(False); lag(0,1); para(GA,30,0,0); F.location=(30,0,0); lu(0,.86,-10); respira(LU,t); LU['torso'].rotation_euler.x=R(9); brazos(LU,{1:((-40,-14,0),(-64,0,-34),(0,0,0)),-1:((-40,14,0),(-64,0,34),(0,0,0))}); cara(LU,'pena',.15,look=(-7+14*k,3),head=(2,0,-16+30*k),blink=bl(t,1.2)); cam((-.5+.3*k,-2.9+.3*k,2.75),(0,.6,2.90),46,4)
def f18(p,t,k,v):
    luz(True); para(GA,30,0,0); F.location=(30,0,0); lu(0,.80,0); respira(LU,t); LU['torso'].rotation_euler.x=R(11); brazos(LU,{1:((-46,-14,0),(-96,0,-30),(0,0,0)),-1:((-40,14,0),(-64,0,34),(0,0,0))}); lag(ss((t-.5)/1.7)); cara(LU,'dolor',0,look=(0,10*k),head=(4+9*k,-5,0),blink=bl(t,.9,2.2)); cam((.12,-1.75+.35*k,2.92),(0,.75,2.92),54,2.8)
FN=dict(f04=f04,f05=f05,f06=f06,f16=f16,f18=f18)

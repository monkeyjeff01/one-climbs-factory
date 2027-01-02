exec(open(D+'comun.py').read())
sets.casas(); sets.mundo((.14,.19,.34),.75); sets.cielo([(0,(.10,.13,.26)),(.4,(.05,.07,.18)),(1,(.02,.03,.09))],y=34); sets.ruido(bpy.data.materials['asf'],1.6,.02,.03,.35)
A1=area((-1.8,-4.0,3.0),(0,-1,1.0),1.6,250,(.60,.74,1)); area((.9,-4.2,.7),(0,-1.5,1.1),1.4,70,(1,.74,.52)); area((1.3,-.2,3.2),(0,-1.4,.9),.6,130,(1,.62,.30)); RY=area((.4,-3.4,4.5),(0,-1.5,.8),2.0,0,(.80,.88,1)); area((-1.0,1.2,2.8),(0,-1,1.0),1.2,95,(.45,.62,1))
rn=sets.lluvia(820); [setattr(o,'visible_glossy',False) for o in bpy.data.objects if o.type=='LIGHT']; lag=lagrima(NE); mojado(NE)
def base(t,y=-.3): rn.location=(0,y,-((t*6.8)%6)); RY.data.energy=0; lag(.9,1)
def rayo(t,*at): RY.data.energy=900*max([0]+[math.exp(-(t-a)*9)*(.6+.4*math.sin((t-a)*70)) for a in at if t>=a])
def grito(t,w,g=1): rodillas(NE,0,-1.5,0,t); NE['torso'].rotation_euler.x=R(-9*g); brazos(NE,{1:((-38,-52*g-8,0),(-34,0,0),(0,0,0)),-1:((-38,52*g+8,0),(-34,0,0),(0,0,0))}); cara(NE,'dolor',w,look=(0,-9),head=(-20*g-4*w,2*math.sin(t*17),0))
def h01(p,t,k,v):
    base(t); rayo(t,0,.5); w=v('NELSON'); grito(t,max(w,.12),.55+.45*ss((t-.2)/.3)); q=ss((t-.25)/.5); cam((.10,-3.9+.95*q,.86+.10*q),(0,-1.5,.86+.08*q),44,5)
def h02(p,t,k,v): base(t); rayo(t,.05); grito(t,.75*(1-.5*k)); cu(NE,.03,.03,.92,58,k,dz=.10,fs=3)
def e01(p,t,k,v):
    base(t,-.9); x=mix(-.9,.35,k); para(NE,x*.5,mix(.3,-1.2,k),22); camina(NE,t,2.3,40,brz=False); s=math.sin(t*2*math.pi*2.3); brazos(NE,{1:((42*s,-10,0),(-88,0,0),(0,0,0)),-1:((-42*s,10,0),(-88,0,0),(0,0,0))}); NE['torso'].rotation_euler.x=R(12); cara(NE,'dolor',.5,look=(-4,-2),head=(-8,0,-8)); cam((.15,-4.5,1.15),(x*.5,mix(.1,-1.2,k),1.12),42,5)
def e02(p,t,k,v):
    base(t); rayo(t,.3); w=v('NELSON'); q=ss(t/.3)
    if t<.42: para(NE,0,-1.5,0,-.40*q*q); [(NE['leg%+d'%s][0].__setattr__('rotation_euler',(R(-34*(1-q)-6*q),0,0)),NE['leg%+d'%s][1].__setattr__('rotation_euler',(R(50+43*q),0,0))) for s in(1,-1)]; NE['torso'].rotation_euler.x=R(18); brazos(NE,{s:((-30,s*-24,0),(-50,0,0),(0,0,0)) for s in(1,-1)}); cara(NE,'dolor',.3,head=(8,0,0)); cam((.15,-4.0,.80),(0,-1.5,.78),42,5)
    elif t<1.55: grito(t,w,ss((t-.42)/.25)); brazos(NE,{s:((-50,s*-30,0),(-50-10*w,0,0),(0,0,0)) for s in(1,-1)}); cu(NE,-.04,.06,1.55,54,(t-.42),ac=.25,dz=.0)
    else: u=ss((t-2.3)/.5); grito(t,w,1-.9*u); NE['torso'].rotation_euler.x=R(-9+14*u); brazos(NE,{s:((-50+20*u,s*-30*(1-u),0),(-50,0,0),(0,0,0)) for s in(1,-1)}); cam((.0,-3.6-.5*(t-1.55),1.25),(0,-1.5,.78),42,6)
FN=dict(h01=h01,h02=h02,e01=e01,e02=e02)

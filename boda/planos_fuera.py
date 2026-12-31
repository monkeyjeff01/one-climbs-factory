import iglesia
sets.casas(); sets.mundo((.22,.28,.42),.8); sets.cielo([(0,(.34,.40,.52)),(.3,(.20,.25,.38)),(1,(.07,.09,.18))],y=34)
pis=[o for o in bpy.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name=='asf'][0]; sets.ruido(pis.data.materials[0],1.6,.02,.03,.35)
area((-1.6,-4.2,3.0),(0,-1,1.2),1.8,150,(.62,.74,1)); area((2.4,-3.2,2.0),(0,-1,1.2),1.2,80,(1,.66,.38)); area((0,1.4,3.0),(0,-1,1.3),1.2,110,(.55,.70,1))
rn=sets.lluvia(760); lag=lagrima(GA); B=sets.buzon(.55,-.75); gm=mat('gota',(.55,.72,.95),.03,coat=1); random.seed(2); G_=GA['skinhead'].parent; pr=chars.Proj(GA['skinhead'])
for i in range(14): x=random.choice((-1,1))*random.uniform(.055,.115); z=random.choice((random.uniform(.075,.115),random.uniform(-.12,-.05))); ell(pr(x,z,.001),(.0045,.003,.008),gm,G_,seg=8)
sp=[ell((0,0,0),(.012,.012,.012),gm,seg=8) for _ in range(16)]
def ll(t,y=0): rn.location=(0,y,-((t*6.5)%6)); [setattr(o,'hide_render',True) for o in sp]; B.location.x=30
def corre(C,t,ritmo=2.1):
    camina(C,t,ritmo,46,brz=False); ph=t*2*math.pi*ritmo
    for s,k in((0,'leg+1'),(math.pi,'leg-1')): C[k][1].rotation_euler=(R(18+66*max(0,math.cos(ph+s))),0,0)
    brazos(C,{1:((44*math.sin(ph),-7,0),(-84,0,0),(0,0,0)),-1:((-44*math.sin(ph),7,0),(-84,0,0),(0,0,0))}); C['torso'].rotation_euler.x=R(12); C['root'].location.z=.05*abs(math.cos(ph))-.04
def o01(p,t,k,v):
    ll(t,.8); lag(0,0); para(GA,mix(-.75,.75,k),-1.2,84); corre(GA,t+.05); cara(GA,'dolor',.6)
    for i,o in enumerate(sp):
        o.hide_render=False; u=(t*2.4+i*.13)%1; a=i*2.4; o.location=(mix(-.6,.6,k)+math.cos(a)*.42*u,-1.25+math.sin(a)*.25*u,.02+.75*u-1.0*u*u); o.scale=(1.0-.5*u,)*3
    cam((mix(-.25,.35,k),-2.75,.20),(mix(-.15,.45,k),-1.2,.30),40,4)
def o05(p,t,k,v):
    ll(t,.6); lag(0,0); para(GA,.02*math.sin(t*20),mix(.6,-2.0,k),0); corre(GA,t); cara(GA,'dolor',.75,look=(0,-2),head=(-6,3*math.sin(t*13),0)); cam((.10,-3.6,1.30+.02*math.sin(t*26)),(0,mix(.5,-2.0,k),1.46),42,3)
def f15(p,t,k,v):
    ll(t,.9); B.location.x=.42; para(GA,-.22,-.95,30); quieto(GA); respira(GA,t); q=ss((t-.5)/.5); r=ss((t-1.9)/.6); brazos(GA,{1:((-20-34*q+40*r,-14,0),(-40-34*q+50*r,0,10),(0,0,0)),-1:((-4,8,0),(-16,0,0),(0,0,0))}); cara(GA,'dolor' if t>1.8 else 'sorp',.1,look=(9-9*r,6),head=(7+8*r,0,22-24*r),blink=bl(t,1.3,2.6)); lag(ss((t-2.2)/1.4),0); cam((.02,-3.5+.35*k,1.45),(.05,-.9,1.34),46,4)
def f17(p,t,k,v):
    ll(t,.9); para(GA,0,-1,10); quieto(GA); respira(GA,t); brazos(GA,{1:((-4,-8,0),(-16,0,0),(0,0,0)),-1:((-4,8,0),(-16,0,0),(0,0,0))}); lag(ss((t+.3)/2)); cara(GA,'dolor',0,look=(0,-8+14*k),head=(-12+20*k,0,0),blink=bl(t,.9,1.7)); cam((.10,-2.45+.25*k,1.60),(0,-1,1.57),60,2.8)
FN=dict(o01=o01,o05=o05,f15=f15,f17=f17)

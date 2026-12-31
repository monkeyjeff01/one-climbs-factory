L,lin=sets.cuaderno('Lucía'); sk=mat('skinJ',(.36,.155,.07),.42,.12); M=mano_libre(sk,mat('cammj',(.80,.77,.70),.8),.043); pen=empty('pen'); tube([(0,0,0),(0,0,.022)],[.0008,.0052],mat('punta',(.75,.55,.30),.6),pen); tube([(0,0,.022),(0,0,.20)],.0056,mat('lapiz',(.85,.50,.03),.4),pen)
lamp=area((-.55,.35,.75),(0,0,0),.30,9,(1,.66,.34)); am=area((.6,-.6,.9),(0,0,0),.8,3.2,(.45,.55,1)); gotas=[]; random.seed(9)
gm=mat('gota',(.55,.72,.95),.03,coat=1)
for i,(x,y) in enumerate(((-.10,.03),(-.19,-.06),(.07,.05),(-.05,-.12),(-.22,.10),(.13,-.05))): o=ell((0,0,0),(.0075,.0070,.0032),gm,seg=16); o.location=(x,y,.021); m=ell((x,y,.0197),(.0135,.012,.0006),mat('moja',(.55,.52,.46),.4),seg=20); gotas.append((o,m))
def esc(k,hasta):
    tot=len(lin)*k
    for i,(o,p) in enumerate(lin):
        f=max(0,min(1,tot-i)); o.hide_render=f<=0; o.data.bevel_factor_end=max(.01,f)
        if 0<f<1 or (i==len(lin)-1 and f>=1): q=p[min(len(p)-1,int(f*(len(p)-1)))]
    i=min(len(lin)-1,int(tot)); f=min(1,tot-i); p=lin[i][1]; return Vector(p[min(len(p)-1,int(f*(len(p)-1)))])
def f13(p,t,k,v):
    for g in gotas: g[0].hide_render=g[1].hide_render=True
    q=esc(mix(.14,.42,k),1); q=q+Vector((0,0,.0)); pen.location=q; d=Vector((.22,-.42,.86)).normalized(); pen.rotation_mode='QUATERNION'; pen.rotation_quaternion=d.to_track_quat('Z','Y')
    apunta(M,q+Vector((.045,-.150,.058+.002*math.sin(t*30))),Vector((-.22,.86,-.30))); M.rotation_quaternion=M.rotation_quaternion@Euler((0,0,R(-35))).to_quaternion()
    cam((-.10+.03*k,-.50+.03*k,.74-.05*k),(-.13+.03*k,.0,.0),46,5)
def s19(p,t,k,v):
    esc(1,1); lamp.data.energy=3.2; lamp.data.color=(.55,.68,1); am.data.energy=5
    for o in list(M.children)+list(pen.children): o.hide_render=True
    for i,(o,m) in enumerate(gotas):
        a=.25+i*.38; f=(t-a)/.12; o.hide_render=m.hide_render=t<a-.25; o.location.z=.021+max(0,-f)*.12; m.hide_render=t<a; o.scale=(1,1,1) if f<0 else (1.25,1.25,.7)
    cam((-.10,-.42+.06*k,.50-.05*k),(-.12,.045,.0),56,4)
FN=dict(f13=f13)

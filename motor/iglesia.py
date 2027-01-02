from lib import *
from world import area
import sets
def vitral(x,y,z,w,h,rot,seed,parent=None):
    V=empty('vit',(x,y,z),parent); V.rotation_euler.z=R(rot); random.seed(seed); pl=mat('plomo',(.03,.03,.035),.5); cs=[mat('vt%d'%i,c,.3,emit=3.2) for i,c in enumerate(((.85,.10,.08),(.95,.55,.08),(.08,.25,.75),(.10,.50,.25),(.55,.12,.55),(.95,.80,.35)))]
    box((0,.03,h/2),(w+.22,.10,h+.1),mat('piedra2',(.62,.54,.44),.8),V,.02)
    n=4; m=int(h/(w/n))
    for i in range(n):
        for j in range(m): box((-w/2+w/n*(i+.5),-.04,h/m*(j+.5)),(w/n*.9,.02,h/m*.9),random.choice(cs),V)
    ell((0,-.02,h),(w/2,.05,w/2),cs[seed%6],V,keep=lambda v:v.z>-.02)
def invitado(x,y,seed,rz=180):
    random.seed(seed); I=empty('inv',(x,y,0)); I.rotation_euler.z=R(rz+random.uniform(-14,14)); sk=mat('piel%d'%(seed%3),((.36,.155,.07),(.50,.25,.14),(.22,.09,.04))[seed%3],.5); c=mat('ropa%d'%(seed%6),((.05,.09,.25),(.45,.06,.10),(.10,.25,.18),(.55,.40,.18),(.25,.12,.32),(.06,.06,.07))[seed%6],.8); hr=mat('pinv%d'%(seed%3),((.02,.014,.012),(.06,.025,.012),(.35,.34,.33))[seed%3],.6)
    blend([ell((0,0,.78),(.21,.14,.24)),ell((0,0,.95),(.24,.12,.10)),tube([(0,0,.95),(0,0,1.10)],[.09,.06])],.03,3,c,I); ell((0,0,1.24),(.135,.145,.17),sk,I); ell((0,.03,1.30),(.15,.155,.15),hr,I)
    if seed%2: ell((0,.10,1.18),(.15,.09,.20),hr,I)
    for s in(1,-1): ell((s*.05,-.135,1.25),(.022,.012,.024),mat('eyew',(.93,.92,.9),.12,coat=1),I,seg=12); ell((s*.05,-.146,1.25),(.011,.006,.012),mat('pup',(.005,.004,.004),.1,coat=1),I,seg=10)
    return I
def iglesia(invitados=True):
    """Nave a lo largo de Y. Altar en y=+3.2, puertas en y=-9. El pasillo es x=0."""
    st=mat('piedra',(.70,.60,.47),.85); pi=mat('pisoi',(.36,.25,.17),.25); wd=mat('banco',(.20,.085,.035),.45); gold=mat('oro',(.85,.55,.12),.25,metal=1); wh=mat('mantel',(.90,.87,.80),.8)
    box((0,-3,-.05),(11,16,.1),pi); box((0,-3.2,.006),(1.25,12.5,.012),mat('alfr',(.48,.025,.035),.95)); 
    for s in(1,-1): box((s*5.0,-3,3),(.2,16,6.2),st)
    box((0,4.9,3),(10.2,.2,6.2),st); box((0,-3,6.0),(10.2,16,.15),mat('techoi',(.30,.16,.08),.8))
    for i in range(6): box((0,-9+i*2.6,5.8),(10,.22,.28),wd)
    for s in(1,-1):
        for i,y in enumerate((-7.6,-4.4,-1.2,2.0)):
            vitral(s*4.88,y,1.5,1.05,2.5,-90*s,i+3*(s>0))
            tube([(s*3.7,y+1.6,0),(s*3.7,y+1.6,5.8)],.20,st); ell((s*3.7,y+1.6,.12),(.32,.32,.12),st); ell((s*3.7,y+1.6,4.9),(.32,.32,.14),gold)
    vitral(-1.9,4.78,1.9,1.1,2.7,0,1); vitral(1.9,4.78,1.9,1.1,2.7,0,4)
    # altar
    box((0,3.6,.10),(7,2.6,.20),st,bev=.02); box((0,3.9,.27),(5,1.9,.16),st,bev=.02); box((0,4.2,.85),(1.9,.65,1.0),wh,bev=.03); box((0,3.86,.95),(.5,.02,.5),gold)
    box((0,4.72,3.3),(.16,.10,2.1),wd,bev=.015); box((0,4.715,3.75),(1.15,.13,.16),wd,bev=.015)
    for x in(-.75,.75): tube([(x,4.2,1.35),(x,4.2,1.66)],.028,wh); ell((x,4.2,1.72),(.016,.016,.04),mat('llama',(1,.62,.18),emit=40))
    fl=[mat('fb%d'%i,c,.6) for i,c in enumerate(((.92,.88,.82),(.90,.55,.55),(.88,.80,.55)))]; ho=mat('hoja',(.03,.20,.08),.45)
    def ramo(x,y,z,r,n,seed):
        random.seed(seed)
        for i in range(n): a=i*2.4; q=r*math.sqrt(i/n); ell((x+q*math.cos(a),y+q*math.sin(a),z+.6*(r-q)*random.uniform(.7,1.2)),(.055,.055,.05),random.choice(fl),seg=10)
        for i in range(n//2): a=i*2.1; ell((x+r*1.05*math.cos(a),y+r*1.05*math.sin(a),z),(.08,.03,.05),ho,rot=(0,20,math.degrees(a)),seg=8)
    for s in(1,-1): tube([(s*1.55,3.3,.2),(s*1.55,3.3,1.05)],[.11,.05],gold); ramo(s*1.55,3.3,1.08,.28,24,3+s)
    # bancos e invitados
    k=0
    for f in range(6):
        y=1.2-f*1.35
        for s in(1,-1):
            box((s*2.05,y,.45),(2.5,.42,.06),wd,bev=.01); box((s*2.05,y-.22,.80),(2.5,.06,.70),wd,bev=.01)
            for x in(.82,3.28): box((s*x,y-.05,.40),(.07,.50,.80),wd,bev=.01)
            ramo(s*.80,y-.24,1.0,.11,9,f*2+s)
            if invitados and f<5:
                for j in range(4): k+=1; invitado(s*(1.10+j*.60),y-.02,k*7+j+f,180)
    # puertas (abren hacia adentro)
    box((0,-9.6,4.6),(10.2,.2,3.2),st); 
    for s in(1,-1): box((s*3.1,-9.6,1.5),(4.1,.2,3.2),st)
    H=[]
    for s in(1,-1):
        h=empty('hoja',(s*1.05,-9.5,0)); H.append((s,h)); box((-s*.52,0,1.5),(1.03,.09,3.0),wd,h,.015)
        for z in(.75,2.1): box((-s*.52,.06,z),(.72,.03,1.0),mat('banco2',(.13,.05,.02),.5),h,.02)
        ell((-s*.92,.09,1.45),.04,gold,h)
    luz=box((0,-10.6,1.7),(3.2,.05,3.9),mat('afuera',(.80,.88,1),emit=7))
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(.20,.15,.12,1); bg.inputs[1].default_value=.7
    area((0,1.5,5.4),(0,2.6,1.2),2.4,190,(1,.82,.60)); area((0,-3.5,5.4),(0,-3.5,1),3.2,180,(1,.80,.58)); area((-4.4,.5,3.6),(0,2.2,1.2),1.6,90,(1,.62,.34)); area((4.4,.5,3.6),(0,2.2,1.2),1.6,80,(.55,.62,1))
    def puertas(k): 
        for s,h in H: h.rotation_euler.z=R(s*92*k)
    puertas(0); return puertas

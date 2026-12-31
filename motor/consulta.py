from lib import *
from world import area
def gafas(C,k=1.12):
    G=C['eyes'][0].parent.parent; g=mat('marcod',(.09,.02,.015),.25)
    for s in(1,-1):
        tube([(s*.064+.054*k*math.cos(a),-.180-.004*math.cos(a)*s,.016+.045*k*math.sin(a)) for a in [i*math.pi/5 for i in range(10)]],.0042,g,G,True); tube([(s*.122,-.174,.022),(s*.152,-.10,.022),(s*.166,.01,.012)],.0034,g,G)
    tube([(-.006,-.184,.020),(0,-.188,.024),(.006,-.184,.020)],.0036,g,G)
def silla(x,y,rz,col,ancho,nombre):
    S=empty(nombre,(x,y,0)); S.rotation_euler.z=R(rz); m=mat('tap'+nombre,col,.85); w=mat('pata',(.10,.045,.02),.4)
    box((0,.0,.33),(ancho,.62,.17),m,S,.05); box((0,.34,.62),(ancho+.12,.18,.80),m,S,.07); box((0,.22,.62),(ancho-.10,.12,.50),m,S,.05)
    for s in(1,-1): 
        box((s*(ancho/2+.06),.02,.42),(.15,.66,.40),m,S,.06)
        for q in(-.24,.28): tube([(s*(ancho/2),q,.24),(s*(ancho/2+.02),q,.0)],[.022,.014],w,S)
    return S
def consulta():
    wall=mat('cw',(.13,.24,.20),.9); wood=mat('cwood',(.24,.11,.045),.5); cream=mat('crema',(.80,.70,.54),.7)
    box((0,1.9,1.6),(8,.12,3.4),wall); box((0,1.83,.10),(8,.04,.20),cream); box((0,0,-.05),(8,6,.1),mat('cpiso',(.20,.095,.045),.35))
    ell((0,-.1,.003),(1.75,1.15,.012),mat('alfombra',(.42,.10,.06),.95)); ell((0,-.1,.007),(1.5,.95,.012),mat('alf2',(.62,.40,.20),.95))
    # ventana con persianas
    box((-.15,1.82,1.85),(1.35,.06,1.45),cream,bev=.01); box((-.15,1.80,1.85),(1.20,.04,1.30),mat('tarde',(1,.42,.16),emit=2.0))
    for i in range(17): box((-.15,1.75,1.24+i*.077),(1.22,.055,.010),mat('pers',(.72,.60,.44),.6),rot=(28,0,0))
    # librero
    bx=1.75; box((bx,1.72,1.25),(1.15,.30,2.5),wood); random.seed(5); cs=[mat('l%d'%i,c,.7) for i,c in enumerate(((.45,.05,.03),(.03,.14,.28),(.62,.36,.06),(.05,.22,.13),(.55,.45,.32),(.22,.06,.16)))]
    for z in(.12,.60,1.08,1.56,2.04):
        box((bx,1.60,z+.22),(1.03,.22,.42),mat('hueco',(.07,.03,.015),.8)); x=bx-.48
        while x<bx+.44:
            w=random.uniform(.035,.07); h=random.uniform(.24,.36)
            if random.random()<.08: x+=.1; continue
            box((x+w/2,1.50,z+.02+h/2),(w*.94,.16,h),random.choice(cs),bev=.004); x+=w
    # diplomas
    for x,z in((-1.32,2.05),(-1.32,1.50)):
        box((x,1.82,z),(.52,.03,.40),wood,bev=.008); box((x,1.80,z),(.44,.02,.32),mat('dip',(.86,.80,.68),.6)); 
        for k in range(3): box((x,1.787,z+.07-k*.06),(.26-.05*k,.004,.012),mat('lin',(.35,.28,.2),.8))
        ell((x+.13,1.785,z-.10),(.028,.006,.028),mat('sello',(.7,.35,.05),.4))
    # lampara de pie
    lx=-1.75; tube([(lx,1.15,0),(lx,1.15,1.62)],.014,mat('brass',(.75,.45,.12),.25,metal=1)); ell((lx,1.15,.012),(.15,.15,.015),wood)
    bpy.context.view_layer.update()
    n=28; vs=[(lx+r*math.cos(2*math.pi*i/n),1.15+r*math.sin(2*math.pi*i/n),z) for r,z in((.26,1.55),(.16,1.90)) for i in range(n)]
    me=bpy.data.meshes.new('pl'); me.from_pydata(vs,[],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]); link(bpy.data.objects.new('pl',me),None,mat('pantalla',(1,.60,.27),emit=3.2))
    # planta
    px=.98; tube([(px,1.35,0),(px,1.35,.30)],[.13,.17],mat('maceta',(.55,.20,.08),.7)); random.seed(3)
    for i in range(15):
        a=i*2.4; l=random.uniform(.35,.65); d=Vector((math.cos(a),math.sin(a)*.6,0)); c=Vector((px,1.35,.30)); p=[c,c+d*l*.25+Vector((0,0,l*.8)),c+d*l*.62+Vector((0,0,l*1.05))]
        tube(p,[.008,.006,.004],mat('hoja',(.03,.20,.08),.45)); ell(p[2],(.10,.045,.012),mat('hoja',(.03,.20,.08),.45),rot=(0,25,math.degrees(a)))
    # mesita con panuelos
    ell((.02,-.42,.40),(.24,.24,.018),wood); tube([(.02,-.42,0),(.02,-.42,.39)],.022,wood); ell((.02,-.42,.012),(.15,.15,.012),wood)
    box((.04,-.40,.455),(.19,.11,.075),mat('caja',(.10,.38,.42),.6),bev=.008); [tube([(.04,-.40,.49),(.04+dx,-.40+dy,.53),(.04+dx*2.1,-.40+dy*1.6,.565)],[.022,.018,.001],mat('panu',(.95,.94,.92),.9)) for dx,dy in((-.018,.004),(.016,-.006),(.002,.012))]
    silla(-.62,.12,48,(.50,.23,.045),.62,'sofa'); silla(.66,.10,-48,(.045,.19,.24),.56,'sillon')
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(.07,.05,.06,1)

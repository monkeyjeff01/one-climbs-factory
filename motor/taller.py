from lib import *
from world import area
def taller(fotopath):
    wood=mat('wood',(.26,.12,.05),.55); wood2=mat('wood2',(.16,.07,.035),.6); wall=mat('tw',(.10,.20,.20),.85); peg=mat('peg',(.34,.20,.10),.8); met=mat('met',(.45,.46,.48),.3,metal=1); red=mat('red',(.55,.03,.02),.4); yel=mat('yel',(.85,.50,.03),.4); blk=mat('blk',(.015,.015,.018),.45)
    box((0,1.75,1.6),(7,.12,3.4),wall); box((0,0,-.05),(7,5,.1),mat('tp',(.12,.08,.07),.5)); box((0,1.67,.55),(7,.05,1.1),mat('tw2',(.05,.10,.11),.8))
    # tablero con herramientas
    box((-.75,1.64,1.95),(1.9,.05,1.15),peg,bev=.01)
    for i in range(6):
        x=-1.5+i*.17; ell((x,1.57,2.28),(.026,.026,.07),(red,yel)[i%2]); tube([(x,1.57,2.21),(x,1.57,1.98-.02*i)],.008,met)
    for i,x in enumerate((-.35,-.12,.08)):
        tube([(x,1.57,2.32),(x,1.57,1.86)],.017,wood); box((x,1.56,2.34),(.17,.05,.06),met,bev=.012)
    for i,x in enumerate((-1.45,-1.12,-.8)):
        for s in(1,-1): tube([(x,1.57,1.80),(x+s*.035,1.57,1.70),(x+s*.045,1.57,1.52)],[.014,.013,.011],(red,yel,red)[i])
        tube([(x,1.57,1.80),(x,1.57,1.88)],[.018,.007],met)
    for x,c in((-.35,yel),(.0,blk)):
        for k in range(4): tube([(x+(.11-k*.012)*math.cos(a),1.56-.012*k,1.60+(.11-k*.012)*math.sin(a)) for a in [i*math.pi/6 for i in range(12)]],.012,c,None,True)
    # estante
    for z in(1.55,2.15): box((1.35,1.52,z),(1.5,.34,.045),wood,bev=.008)
    random.seed(8); cols=[red,yel,mat('az',(.03,.16,.35),.5),mat('ve',(.05,.25,.12),.5),mat('ca',(.42,.27,.14),.8)]
    for z in(1.575,2.175):
        x=.68
        while x<2.0:
            w=random.uniform(.13,.26); h=random.uniform(.12,.34); c=random.choice(cols)
            if random.random()<.35: tube([(x+w/2,1.5,z),(x+w/2,1.5,z+h*.8)],w*.40,c); tube([(x+w/2,1.5,z+h*.8),(x+w/2,1.5,z+h*.86)],w*.43,met)
            else: box((x+w/2,1.5,z+h/2),(w*.93,.22,h),c,bev=.01)
            x+=w+.02
    # ventana de noche
    box((-2.35,1.66,1.9),(.95,.06,1.25),wood2); box((-2.35,1.62,1.9),(.82,.03,1.12),mat('noche',(.05,.13,.36),emit=1.6))
    for d in(-.2,.2): box((-2.35+d,1.60,1.9),(.025,.03,1.12),wood2)
    # bombillo colgante
    tube([(.55,.9,3.4),(.55,.9,2.62)],.006,blk); ell((.55,.9,2.54),.055,mat('bom',(1,.62,.25),emit=30)); tube([(.55,.9,2.57),(.55,.9,2.64)],.028,blk)
    # banco de trabajo
    box((0,-.40,.93),(2.7,.62,.075),wood,bev=.012)
    for x in(-1.2,1.2): box((x,-.4,.45),(.1,.5,.9),wood2)
    # radio
    box((-.72,-.33,1.08),(.36,.15,.22),mat('rad',(.35,.06,.03),.35,coat=.5),bev=.025); ell((-.80,-.415,1.08),(.075,.012,.075),mat('boc',(.55,.42,.25),.7))
    for z in(1.04,1.12): ell((-.61,-.415,z),.018,mat('brass',(.75,.45,.12),.25,metal=1))
    tube([(-.58,-.31,1.19),(-.48,-.29,1.42)],.004,met)
    # lampara de mesa
    lx=.62; ell((lx,-.45,.978),(.085,.085,.016),blk); tube([(lx,-.45,.98),(lx+.10,-.42,1.16),(lx-.04,-.42,1.30)],.010,blk)
    s=ell((0,0,0),(.085,.085,.075),mat('pant_',(.80,.42,.03),.35),keep=lambda v:v.z>-.05); s.location=(lx-.09,-.42,1.28); s.rotation_euler=(0,R(28),0); s.modifiers.new('s','SOLIDIFY').thickness=.004
    ell((lx-.10,-.42,1.255),.036,mat('bom2',(1,.68,.34),emit=26))
    # cosas sueltas
    for k in range(4): tube([(.98+(.09-k*.011)*math.cos(a),-.40+(.09-k*.011)*math.sin(a),.985+.012*k) for a in [i*math.pi/6 for i in range(12)]],.010,mat('cab',(.02,.10,.30),.4),None,True)
    ell((-.36,-.52,.985),(.075,.017,.017),yel,rot=(0,0,24)); tube([(-.30,-.495,.985),(-.18,-.44,.985)],.006,met)
    # foto
    F=empty('foto'); box((0,0,0),(.215,.165,.0025),mat('papel',(.86,.80,.68),.6),F)
    m=bpy.data.materials.new('fot'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(fotopath); nt.links.new(t.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.35
    me=bpy.data.meshes.new('fp'); me.from_pydata([(-.094,-.070,.0022),(.094,-.070,.0022),(.094,.070,.0022),(-.094,.070,.0022)],[],[(0,1,2,3)]); u=me.uv_layers.new()
    for l,uv in zip(u.data,((0,0),(1,0),(1,1),(0,1))): l.uv=uv
    link(bpy.data.objects.new('fp',me),F,m)
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(.03,.045,.09,1)
    return F

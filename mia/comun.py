import cosas as U_
BAJ={1:((-4,-8,0),(-16,0,0),(0,0,0)),-1:((-4,8,0),(-16,0,0),(0,0,0))}
def cu(C,z=0,dx=-.12,d=1.15,lens=60,k=0,rz=None,ac=.10,fs=2.6,dz=.03):
    bpy.context.view_layer.update(); a=C['root'].rotation_euler.z if rz is None else R(rz); f=Vector((math.sin(a),-math.cos(a),0)); s=Vector((math.cos(a),math.sin(a),0)); o=C['head'].matrix_world@Vector((0,-.05,.055))+Vector((0,0,z)); cam(o+f*(d-ac*k)+s*dx+Vector((0,0,dz)),o,lens,fs)
def fuera(*L):
    for i,o in enumerate(L):
        o=o['root'] if not isinstance(o,bpy.types.Object) else o; o.location=(60+i*2,0,0)
def muneca(C,s): bpy.context.view_layer.update(); return C['arm%+d'%s][2].matrix_world
def en_mano(o,C,s=-1,f=(0,-.045,-.085),rot=(0,0,0)):
    w=muneca(C,s); o.location=w.translation+(w.to_quaternion()@Vector(f)); o.rotation_euler=(R(rot[0]),R(rot[1]),C['root'].rotation_euler.z+R(rot[2]))
def pie(C,x,y,rz,t=0,f=0,z=0): para(C,x,y,rz,z); quieto(C); respira(C,t,f); brazos(C,BAJ)
def rodillas(C,x,y,rz,t=0):
    para(C,x,y,rz,-.40); respira(C,t)
    for s in(1,-1): l,k=C['leg%+d'%s]; l.rotation_euler=(R(-6),R(s*-5),0); k.rotation_euler=(R(93),0,0)
def piso(C,x,y,rz,t=0):
    sienta(C,x,y,rz,.15); respira(C,t)
    for s in(1,-1): l,k=C['leg%+d'%s]; l.rotation_euler=(R(-128),R(s*-5),0); k.rotation_euler=(R(104),0,0)
def vena(C,s=-1,esc=1):
    """lineas oscuras que suben por el brazo. pon(k,fuerza): k=largo 0-1, fuerza=que tan oscura"""
    m=mat('vena'+C['n'],(.03,.004,.05),.35); T=[]; sh,el,wr=C['arm%+d'%s]; random.seed(8)
    for E,z0,z1 in((el,-.215,-.01),(sh,-.235,-.19)):
        o=max([q for q in E.children if q.type=='MESH'],key=lambda q:len(q.data.vertices) if q.data.materials[0]==C['piel'] else 0); t=BVHTree.FromPolygons([v.co for v in o.data.vertices],[p.vertices for p in o.data.polygons])
        for a0 in(0,60,120,180,240,300):
            p=[]; f=random.uniform(0,6)
            for i in range(10):
                z=z0+(z1-z0)*i/9; a=R(a0+11*math.sin(i*1.1+f)); d=Vector((math.cos(a),math.sin(a),0)); h=t.ray_cast(Vector((0,0,z))+d*.2,-d)
                if h[0]: p.append(h[0]+d*.0004)
            if len(p)>3: T.append((tube(p,[(.0030+.0012*math.sin(i*2+f))*esc for i in range(len(p))],m,E),E is sh,random.uniform(0,.18)))
    b=m.node_tree.nodes['Principled BSDF'].inputs['Base Color']; pk=C['sk']
    def pon(k,fuerza=1):
        b.default_value=(*[mix(q*.75,d,fuerza) for q,d in zip(pk,(.03,.004,.05))],1)
        for o,up,r in T:
            e=max(0,min(1,(k-.75-r*.2)/.2 if up else (k-r)/(.75-r*.3))); o.hide_render=e<=.01; o.data.bevel_factor_end=max(.02,e)
    pon(0); return pon
def taza(n,c):
    V=empty('tz'); m=mat('tz'+n,c,.25,coat=.6); tube([(0,0,0),(0,0,.012),(0,0,.075),(0,0,.095)],[.036,.041,.044,.045],m,V); ell((0,0,.0955),(.039,.039,.003),mat('cafe',(.06,.02,.01),.2),V); tube([(.040,0,.078),(.072,0,.070),(.072,0,.032),(.041,0,.022)],.0075,m,V); return V
def mojado(C,n=18):
    gm=mat('gota',(.55,.72,.95),.03,coat=1); random.seed(2); pr=chars.Proj(C['skinhead'])
    for i in range(n): ell(pr(random.choice((-1,1))*random.uniform(.05,.11),random.choice((random.uniform(.075,.11),random.uniform(-.03,.0))),.001),(.0045,.003,.008),gm,C['skinhead'].parent,seg=8)

_cara=cara
def cara(C,emo,talk=0,**k):
    """como la del motor, pero al llorar la boca se abre hacia abajo (no parece sonrisa)"""
    _cara(C,emo,talk,**k)
    if emo in('dolor','triste'): C['mouth'].scale=(1-.10*talk,1,-mix(.35,1.35,talk))

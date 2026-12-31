import perro as DG, cosas as U_
BAJ={1:((-4,-8,0),(-16,0,0),(0,0,0)),-1:((-4,8,0),(-16,0,0),(0,0,0))}
BRI={1:((-4,-8,0),(-40,0,-10),(0,0,0)),-1:((-88,8,0),(-52,0,0),(0,0,0))}
def cu(C,z=1.58,dx=-.12,d=1.15,lens=60,k=0,rz=None,ac=.10,fs=2.6,dz=.03):
    bpy.context.view_layer.update(); a=C['root'].rotation_euler.z if rz is None else R(rz); f=Vector((math.sin(a),-math.cos(a),0)); s=Vector((math.cos(a),math.sin(a),0)); o=C['head'].matrix_world@Vector((0,-.05,.20))+Vector((0,0,z-1.58)); cam(o+f*(d-ac*k)+s*dx+Vector((0,0,dz)),o,lens,fs)
def cup(C,d=.95,dx=0,lens=60,k=0,ac=.08,dz=.06,fs=2.8,baja=0):
    o=DG.cabeza(C); a=C['root'].rotation_euler.z+C['head'].rotation_euler.z; f=Vector((math.sin(a),-math.cos(a),0)); s=Vector((math.cos(a),math.sin(a),0)); o=o-Vector((0,0,baja)); cam(o+f*(d-ac*k)+s*dx+Vector((0,0,dz)),o,lens,fs)
def fuera(*L):
    for i,o in enumerate(L):
        o=o['root'] if not isinstance(o,bpy.types.Object) else o; o.location=(40+i*2,0,0)
def en_mano(o,C,s=-1,f=(0,-.045,-.085),rot=(0,0,0)):
    bpy.context.view_layer.update(); w=C['arm%+d'%s][2].matrix_world; o.location=w.translation+(w.to_quaternion()@Vector(f)); o.rotation_euler=(R(rot[0]),R(rot[1]),C['root'].rotation_euler.z+R(rot[2]))
def pie(C,x,y,rz,t=0,f=0): para(C,x,y,rz); quieto(C); respira(C,t,f); brazos(C,BAJ)
def bol_(t): return 5*math.sin(t*1.55)
EOF_=0

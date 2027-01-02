# python3 catalogo.py salida.png ANCHO_POR_PERSONAJE MUESTRAS cara|cuerpo 'kiko' 'ramon:look=playa,arriba=rojo' ...
from base import *
from world import area
import elenco as EL
def lee(s):
    k,_,r=s.partition(':'); d=dict(x.split('=') for x in r.split(',') if x); return EL.crear(k,**d)
sal,an,sp,modo=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; L=sys.argv[5:]; paso=.92 if modo=='cuerpo' else .62; alto=2.05 if modo=='cuerpo' else .80
ajusta(sp,an*len(L),round(an*alto/paso)); w=bpy.data.worlds.new('w'); S.world=w; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.62,.72,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
fo=mat('fondo',(.36,.45,.50),.9); box((0,2.2,2),(30,.1,8),fo); box((0,0,-.03),(30,8,.06),fo)
for i,s in enumerate(L):
    C=lee(s); x=(i-(len(L)-1)/2)*paso; C['root'].location.x=x; C['root'].rotation_euler.z=R(14 if modo=='cuerpo' else 0)
    chars.pose(C,{1:((-6,-13,0),(-24,0,0),(0,0,0)),-1:((-6,13,0),(-24,0,0),(0,0,0))},mouth=.5)
    if modo=='cara': bpy.context.view_layer.update(); z=C['skinhead'].matrix_world.translation.z; C['root'].location.z=1.60-z
    print(s,'fosas',len(C.get('fosas',[])),flush=True)
D=len(L)*paso
area((-2,-3.5,3.4),(0,0,1),2,200,(1,.92,.84)); area((3,-3,2.4),(0,0,1.1),2,80,(.75,.85,1)); area((0,1.6,3),(0,0,1.4),2,60,(1,.8,.6))
cz=1.0 if modo=='cuerpo' else 1.56; camo.location=(0,-6,cz+(.25 if modo=='cuerpo' else 0)); shot(camo.location,(0,0,cz),50); cd.type='ORTHO'; cd.sensor_fit='HORIZONTAL'; cd.ortho_scale=D; render(sal)

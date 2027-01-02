# Se llamaba Mia (inspirada en "Llora alma mia", la bachata de Yoskar Sarante)
SALIDA='se-llamaba-mia-reel.mp4'; FPS=24
import elenco as EL
def personajes(ch): return dict(
  NE=lambda:EL.crear('nelson',arriba='vino'),
  AL=lambda:EL.crear('nelson',arriba='vino'),
  PA=lambda:EL.crear('papo'),
  MI=lambda:EL.crear('mia',look='clasico',arriba='amarillo'),
  JU=lambda:EL.crear('junior',look='fiesta',arriba='celeste'),
  YE=lambda:EL.crear('yesenia',look='fiesta',arriba='fucsia'))
ELENCO={'bar':['NE','PA'],'lluvia':['NE'],'fiesta':['NE','MI','JU','YE'],'casa':['NE','AL','MI'],'portada':['NE','AL']}
B,L,F,C='bar','lluvia','fiesta','casa'
N,P,M='NELSON','PAPO','MÍA'
PLANOS=[('h01',L,[('k01',N)],.45,.15,0),('h02',L,[],0,0,.5),
('b01',B,[],0,0,.5),('b02',B,[],0,0,.5),('b03',B,[],0,0,.5),('b04',B,[],0,0,.5),
('b05',B,[('m02_hurt',N)],.05,.15,0),('b06',B,[('m03_sympathetic',P)],.1,.2,0),('b07',B,[('m04_nostalgic',N)],.15,.45,0),
('f01',F,[],0,0,1.0),('f02',F,[('m05_flirtatious',M)],.08,.25,0),('f03',F,[('n06_affectionate','')],.15,.35,0),
('c01',C,[],0,0,1.9),('c02',C,[('m07_affectionate',N)],.15,.2,0),('c03',C,[('m08_affectionate',M)],.25,.35,0),('c04',C,[('m09_affectionate',N)],.15,.55,0),
('d01',C,[('m10_excited',N)],.25,.3,0),('d02',C,[],0,0,1.5),('d03',C,[('m11_surprised',N)],.3,.45,0),('d04',C,[],0,0,1.1),('d05',C,[('m12_hurt','')],.2,.4,0),
('e01',L,[],0,0,1.2),('e02',L,[('n13a_hurt',N)],.45,.5,0),
('a01',C,[('m14_hurt','')],.3,.3,0),('a02',C,[],0,0,6.3),
('g01',B,[('m15_sympathetic',P)],.35,.25,0),('g02',C,[('k16a','')],.15,.2,0),('g03',C,[('k16b','')],.15,.4,0),('g04',B,[('m17_sympathetic',P)],.1,.25,0),('g05',B,[('m18_calm',N)],.35,.55,0),
('z01',C,[],0,0,4.8)]
COLORES={N:(255,214,110),P:(150,235,170),M:(255,165,195),'':(255,214,110)}
DESTELLOS={'h01':((215,230,255),.18),'b01':((215,230,255),.16),'f01':((255,240,215),.35),'c01':((255,240,215),.25),'d01':((225,232,240),.3),'a01':((0,0,0),.35),'g01':((255,240,215),.3),'z01':((255,240,215),.45)}
FUNDE=['b07']; CIERRE=('z01',[('¿A quién te costó',(255,255,255)),('más soltar?',(255,214,110))])
AMBIENTE={'bar':'lluvia','lluvia':'lluvia','fiesta':'colmado','casa':'calle','d01':'noche','d02':'noche','d03':'noche','d04':'noche','d05':'noche','a01':'lluvia','a02':'lluvia','g01':'colmado','g04':'colmado','g05':'colmado'}
EVENTOS=[('h01',0,'portazo',dict(vol=.45)),('b01',.12,'llaves',{}),('b01',.12,'impacto',dict(vol=.35)),('b03',.2,'vaso',{}),('b05',2.2,'llaves',{}),('f01',0,'barrido',{}),('f01',0,'murmullo',dict(dur=8,vol=.05)),('c01',.2,'golpe',{}),('c02',1.0,'llaves',{}),
('d01',0,'pasos',dict(n=4,cada=.42)),('d02',.75,'llaves',{}),('d04',0,'impacto',dict(vol=.22)),('e01',0,'pasos',dict(n=6,cada=.2)),('e02',.25,'impacto',dict(vol=.3)),('e02',.3,'portazo',dict(vol=.25)),('a02',.2,'barrido',{}),('g02',.6,'golpe',{}),('g03',.7,'vaso',dict(vol=.08)),('z01',0,'barrido',{}),('z01',.45,'golpe',{})]
PORTADA=dict(lugar='portada',titulo='SE LLAMABA\nMÍA',artista='Yoskar Sarante',sombra=.75,drama=True)

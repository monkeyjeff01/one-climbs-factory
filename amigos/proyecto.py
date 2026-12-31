# Donde estan esos amigos (inspirada en la bachata de El Chaval)
SALIDA='esos-amigos-reel.mp4'; FPS=24
import perro as DG
def personajes(ch): return dict(
  RV=lambda:ch.hombre('rv',(.30,.33,.30),(.055,.050,.055),(.46,.45,.43),old=True,must=True,seed=6),
  RA=lambda:ch.hombre('ra',(.86,.80,.66),(.045,.045,.060),(.018,.012,.010),must=True,seed=6),
  RP=lambda:ch.hombre('rp',(.30,.28,.24),(.030,.030,.040),(.010,.008,.007),must=True,seed=6),
  CO=lambda:ch.hombre('co',(.50,.025,.03),(.05,.05,.06),(.012,.010,.010),hair='peinado',sk=(.44,.21,.11)),
  AM=lambda:ch.hombre('am',(.04,.30,.16),(.10,.09,.08),(.02,.012,.01),seed=9,sk=(.30,.125,.055)),
  MU=lambda:ch.mujer('mu',(.62,.03,.22),(.88,.62,.18),(.030,.012,.009),sk=(.48,.235,.13)),
  JU=lambda:ch.hombre('ju',(.025,.025,.035),(.12,.16,.26),(.014,.010,.009),hair='peinado',sk=(.40,.185,.09)),
  BU=lambda:ch.hombre('bu',(.80,.34,.03),(.05,.05,.06),(.02,.012,.01),seed=12,sk=(.33,.14,.065)),
  X1=lambda:ch.hombre('x1',(.05,.22,.48),(.06,.05,.05),(.02,.012,.01),seed=3,must=True,sk=(.46,.23,.125)),
  X2=lambda:ch.mujer('x2',(.86,.56,.05),(.90,.86,.78),(.040,.016,.010),pelo='mono',sk=(.42,.20,.105)),
  CV=lambda:DG.perro(viejo=True,n='cv'), CA=lambda:DG.perro(n='ca'), CW=lambda:DG.perro(mojado=True,n='cw'),
  CB=lambda:DG.perro(cachorro=True,n='cb',base=(.20,.105,.055)))
ELENCO={'bar':['RV','JU','BU','X1','X2','CV','CB'],'fiesta':['RA','RP','CO','AM','MU','X1','CA'],'calle':['RA','CO','AM','MU','CA'],'cuarto':['RA','MU'],'libreta':[],'banco':['RP','CW'],'portada':['RP','CW']}
B,F,K,Q,Z='bar','fiesta','calle','cuarto','banco'
R,J,U,C,A,M='RAMÓN','JUNIOR','EL BURLÓN','EL COMPADRE','EL AMIGO','ELLA'
PLANOS=[('a01',B,[],0,0,.62),('a02',B,[('e01_angry',R)],.05,.12,0),('a03',B,[],0,0,.55),('a04',B,[],0,0,.55),('a05',B,[('e02_sarcastic',U)],.05,.15,0),('a06',B,[('e03_determined',R)],.08,.20,0),('a07',B,[('e04_curious',J)],.10,.30,0),('a08',B,[('e05_nostalgic',R)],.25,.45,0),
('q01',F,[],0,0,.50),('q02',F,[],0,0,.46),('q03',F,[],0,0,.50),('q04',F,[],0,0,.46),
('b01',F,[('e06_excited',R)],.12,.45,0),('b02',F,[('e07_affectionate',C)],.10,.35,0),('b03',F,[('e08_nostalgic','')],.20,.35,0),('b04',F,[('e09_happy',A)],.12,.40,0),('b05',B,[('e10_disappointed',R)],.15,.45,0),('b06',F,[('e11_excited',M)],.10,.30,0),
('c01',K,[('e12_nostalgic','')],.25,.45,0),('c02',K,[('e13_sad','')],.35,.65,0),('b07',F,[('e14_angry',C)],.10,.30,0),('b08',F,[('e15b_sad','')],.25,.80,0),
('c03',K,[('e16_sad','')],.30,.50,0),('c04',K,[('e17_sympathetic',C)],.15,.40,0),('d01',Q,[('e18_nostalgic','')],.35,.45,0),('b10',F,[],0,0,.95),('b11',F,[('e19_frustrated',C)],.30,.45,0),('d04','libreta',[('e20_hurt','')],.25,.45,0),('d05',Q,[('e21_flirtatious',M)],.15,.40,0),
('c05',K,[('e22_surprised',R)],.35,.35,0),('c06',K,[('e23_frustrated',C)],.15,.35,0),('c07',K,[('e24_hurt','')],.35,.60,0),('b09',F,[('e25_hurt','')],.40,.70,0),
('e01',Z,[],0,0,2.6),('e02',F,[],0,0,2.8),('e03',Z,[],0,0,2.2),
('f01',Z,[('e26_hurt','')],.30,.35,0),('f02',Z,[('e27_nostalgic','')],.20,.50,0),('f03',Z,[('e28_sad',R)],.25,.40,0),('f04',Z,[('e29_affectionate','')],.30,.50,0),('f05',Z,[('e30_sad',R)],.45,1.3,0),
('g01',K,[('e31_affectionate','')],.35,.40,0),('g02',K,[('e32_sarcastic','')],.20,.35,0),('g03',K,[('e33_happy',C)],.10,.35,0),('g04',K,[('e34_determined',R)],.35,.50,0),('g05',K,[],0,0,1.1),
('h01',B,[('e35_calm',J)],.30,.35,0),('h02',B,[('e36b_calm',R)],.25,.45,0),('h03',B,[('e37_sad',J)],.30,.30,0),('h04',B,[],0,0,1.5),('h05',B,[('e38_calm',U)],.15,.35,0),('h06',B,[],0,0,2.6),('h07',B,[('e39b_affectionate',R)],.45,.70,0),('h08',B,[],0,0,2.5),('h09',B,[],0,0,2.2),('h10',B,[],0,0,4.6)]
COLORES={R:(255,214,110),J:(150,215,255),U:(255,170,110),C:(255,130,120),A:(150,235,170),M:(255,150,190),'':(255,214,110)}
DESTELLOS={'q01':((255,240,215),.25),'b05':((255,240,215),.2),'b06':((255,240,215),.2),'c03':((0,0,0),.3),'e01':((0,0,0),.4),'g01':((255,240,215),.45),'h01':((255,250,240),.3)}
FUNDE=['a08','g05']; CIERRE=('h10',[('Si mañana lo pierdes todo,',(255,255,255)),('¿quién se queda contigo?',(255,214,110))])
AMBIENTE={'bar':'colmado','fiesta':'colmado','calle':'calle','cuarto':'noche','libreta':'cuaderno','banco':'lluvia','b09':'lluvia','e02':'lluvia'}
EVENTOS=[('a01',.20,'vaso',{}),('a01',.20,'impacto',dict(vol=.25)),('a03',0,'impacto',dict(vol=.15)),('a05',0,'murmullo',dict(dur=5,vol=.05)),('q01',0,'barrido',{}),('q01',.18,'vaso',dict(vol=.10)),('q01',0,'murmullo',dict(dur=7,vol=.06)),('b01',.1,'vaso',dict(vol=.08)),
 ('c01',2.4,'motor',dict(dur=4.0,f0=42,f1=115,g0=.8,g1=.1,vol=.05)),('c02',1.2,'quejido',{}),('b08',1.6,'quejido',{}),('c03',2.2,'llaves',{}),('d01',.3,'timbre',dict(n=1)),('b10',.05,'timbre',dict(n=1)),('b11',.95,'golpe',{}),('c06',.2,'pasos',dict(n=5,cada=.38)),
 ('e02',.5,'golpe',{}),('e02',1.05,'golpe',{}),('e02',1.6,'golpe',{}),('e02',2.15,'golpe',{}),('f02',1.7,'quejido',dict(vol=.03)),('g01',0,'barrido',{}),('g05',.35,'ladrido',{}),('h01',0,'barrido',{}),('h06',.2,'pasos',dict(n=9,cada=.24)),('h08',.1,'pasos',dict(n=6,cada=.4)),('h10',2.3,'quejido',dict(vol=.03))]
PORTADA=dict(lugar='portada',titulo='¿DÓNDE ESTÁN\nESOS AMIGOS?',artista='El Chaval de la Bachata',sombra=.75,drama=True)

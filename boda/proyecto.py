# La Boda (inspirada en la cancion de Aventura)
SALIDA='la-boda-reel.mp4'; FPS=24
import vestuario as V
def personajes(ch): return dict(
  GA=lambda:ch.hombre('ga',(.80,.77,.70),(.045,.040,.050),(.018,.012,.010),must=True,seed=6),
  NO=lambda:V.traje(ch.hombre('no',(.014,.015,.022),(.014,.015,.022),(.030,.014,.008),hair='peinado',sk=(.52,.27,.155)),(.014,.015,.022)),
  LN=lambda:V.novia(ch.mujer('ln',(.90,.87,.82),(.95,.92,.86),(.045,.016,.009),pelo='mono',sk=(.48,.235,.13))),
  LU=lambda:ch.mujer('lu',(.03,.36,.42),(.90,.86,.78),(.045,.016,.009),sk=(.48,.235,.13),flor=True),
  PA=lambda:V.sacerdote(ch.hombre('pa',(.88,.85,.78),(.05,.05,.05),(.50,.49,.47),old=True,sk=(.50,.26,.15))),
  CA=lambda:ch.mujer('ca',(.22,.05,.20),(.75,.60,.30),(.42,.41,.40),pelo='mono',sk=(.46,.225,.125),old=True),
  NI=lambda:V.nino(ch.hombre('ni',(.78,.30,.05),(.05,.10,.22),(.018,.012,.010),seed=8)),
  NA=lambda:V.nino(ch.mujer('na',(.75,.16,.30),(.95,.90,.84),(.045,.016,.009),pelo='mono',sk=(.48,.235,.13))))
ELENCO={'iglesia':['GA','NO','LN','PA','CA'],'fuera':['GA'],'calle':['NI','NA','GA','LU','CA'],'ventana':['GA','LU'],'playa':['GA','LU'],'cuaderno':[]}
I,G,L,N,P,C='iglesia','GABRIEL','LUCÍA','EL NOVIO','EL PADRE','DOÑA CARMEN'
PLANOS=[('o01','fuera',[],0,0,.75),('o02',I,[],0,0,.62),('o03',I,[],0,0,.80),('o04',I,[('b01_serious',P)],.08,.08,0),('o05','fuera',[],0,0,.75),('o06',I,[],0,0,.66),('o07',I,[('b02_calm',P)],.08,.05,0),('o08',I,[],0,0,.42),('o09',I,[],0,0,1.0),
('o10',I,[('b03_angry',G)],.10,.10,0),('o11',I,[],0,0,.50),('o12',I,[],0,0,.46),('o13',I,[],0,0,.50),('o14',I,[('b04_confused',N)],.08,.10,0),('o15',I,[('b05_determined',G)],.10,.15,0),('o16',I,[('b30_determined',G)],.10,.15,0),('o17',I,[],0,0,.85),('o18',I,[('b06_angry',C)],.08,.10,0),('o19',I,[('b07_determined',G)],.10,.45,0),
('f01','calle',[('b08_affectionate','')],.35,.35,0),('f02','calle',[('b09_happy','')],.10,.40,0),('f03','calle',[('b10_affectionate','')],.20,.50,0),('f04','ventana',[('b11_happy','')],.25,.45,0),('f05','ventana',[('b12_happy',L)],.12,.45,0),('f06','ventana',[('b13_happy',G)],.12,.45,0),
('f07','playa',[('b14_affectionate','')],.30,.35,0),('f08','playa',[('b15_sad',G)],.20,.35,0),('f09','playa',[('b16_happy',L)],.20,1.1,0),('f10','calle',[('b17_sad','')],.30,.40,0),('f11','calle',[('b18_angry',C)],.10,.30,0),('f12','calle',[('b19_hurt','')],.35,.60,0),
('f13','cuaderno',[('b20_nostalgic','')],.40,.60,0),('f14','calle',[],0,0,2.0),('f15','fuera',[('b21_hurt','')],.45,.50,0),('f16','ventana',[],0,0,3.0),('f17','fuera',[],0,0,2.8),('f18','ventana',[],0,0,3.4),
('i01',I,[('b22_hurt',G)],.35,.40,0),('i02',I,[('b23_surprised',L)],.45,.80,0),('i03',I,[('b24_sad',L)],.10,.50,0),('i04',I,[('b25_hurt',G)],.15,.35,0),('i05',I,[],0,0,1.35),('i06',I,[],0,0,1.3),('i07',I,[],0,0,1.3),('i08',I,[('b26_serious',N)],.10,.30,0),('i09',I,[('b27_sad',C)],.45,.45,0),('i10',I,[('b28_angry',L)],.12,.45,0),('i11',I,[],0,0,2.9),('i12',I,[('b29_sympathetic',P)],.25,.45,0),
('i13',I,[],0,0,2.0),('i14',I,[],0,0,1.4),('i15',I,[],0,0,2.0),('i16',I,[],0,0,2.2),('i17',I,[],0,0,2.4),('i18',I,[],0,0,1.5),('i19',I,[],0,0,4.0)]
COLORES={G:(255,214,110),L:(255,150,190),N:(150,215,255),P:(235,225,205),C:(215,160,240),'':(255,214,110)}
DESTELLOS={'f01':((255,240,215),.35),'i01':((255,250,240),.25),'o09':((255,255,255),.12),'f15':((0,0,0),.3)}
FUNDE=['o19']; CIERRE=('i19',[('¿Con quién se queda?',(255,214,110)),('Dímelo en los comentarios',(255,255,255))])
AMBIENTE={'iglesia':'iglesia','fuera':'lluvia','calle':'calle','ventana':'noche','playa':'playa','cuaderno':'cuaderno'}
EVENTOS=[('o01',.05,'pasos',dict(n=3,cada=.24)),('o05',.05,'pasos',dict(n=3,cada=.24)),('o08',.17,'golpe',{}),('o09',.02,'portazo',{}),('o10',0,'impacto',{}),('o11',0,'impacto',dict(vol=.2)),('o12',0,'impacto',dict(vol=.2)),('o13',0,'impacto',dict(vol=.2)),('o14',.5,'murmullo',dict(dur=9,vol=.05)),
 ('f01',0,'barrido',{}),('i01',0,'barrido',{}),('i05',0,'murmullo',dict(dur=4,vol=.06)),('i10',.1,'impacto',dict(vol=.2)),('i18',1.0,'golpe',{}),('i19',0,'impacto',{})]

"""Elenco fijo de Canciones 3D. La CARA de cada personaje no cambia; la ropa y los colores, si.
    import elenco as EL
    EL.crear('kiko')                                              # con su ropa de siempre
    EL.crear('kiko', look='playa')                                # otro estilo de vestimenta
    EL.crear('kiko', look='playa', arriba='turquesa', abajo='crema', estampado='flores', c2='blanco')
    EL.crear('ramon', edad='viejo', look='campo')
Colores: nombre de ropa.COLOR, '#RRGGBB' o terna. Todo parametro de chars.hombre/mujer se puede cambiar suelto."""
import chars, ropa, copy
from vestuario import traje, nino
_n=[0]
# ---------- estilos de vestimenta: arriba, abajo, czap son colores
LOOKS_H=dict(
 clasico=dict(ropa='camisa',arriba='crema',abajo='marino',zapatos='zapato',czap='marron'),
 casual=dict(ropa='camiseta',arriba='mostaza',abajo='jean',ebajo='jean',zapatos='tenis',czap='blanco'),
 polo=dict(ropa='polo',arriba='verde',abajo='caqui',zapatos='tenis',czap='marino',acc=['reloj']),
 playa=dict(ropa='camisa',arriba='turquesa',estampado='flores',c2='blanco',abajo='crema',bajo='corto',zapatos='chancleta',czap='negro',acc=['lentes_sol']),
 fiesta=dict(ropa='camisa',manga='larga',arriba='vino',abajo='negro',zapatos='zapato',czap='negro',acc=['cadena','reloj']),
 urbano=dict(ropa='hoodie',arriba='plomo',abajo='jean',ebajo='jean',zapatos='tenis',czap='rojo',acc=[('gorra','rojo'),'cadena']),
 cuero=dict(ropa='camiseta',arriba='blanco',abajo='jean',ebajo='jean',chaqueta=dict(c='negro',estilo='cuero'),zapatos='bota',czap='negro'),
 elegante=dict(ropa='camisa',manga='larga',arriba='blanco',abajo='marino',chaqueta=dict(c='marino',estilo='blazer'),zapatos='zapato',czap='marron',acc=[('corbata','vino')]),
 boda=dict(traje='negro',arriba='negro',abajo='negro',zapatos='zapato',czap='negro'),
 guayabera=dict(ropa='guayabera',arriba='blanco',abajo='caqui',zapatos='zapato',czap='cafe'),
 campo=dict(ropa='camisa',manga='larga',arriba='rojo',estampado='cuadros',c2='crema',abajo='jean',ebajo='jean',zapatos='bota',czap='cafe',acc=['sombrero']),
 trabajo=dict(ropa='camiseta',arriba='blanco',abajo='jean',ebajo='jean',zapatos='tenis',czap='negro',acc=['delantal']),
 casa=dict(ropa='camisilla',arriba='blanco',abajo='azul',bajo='corto',zapatos='chancleta',czap='azul'),
 deporte=dict(ropa='camisilla',arriba='rojo',abajo='negro',bajo='corto',zapatos='tenis',czap='blanco',acc=[('gorra',{'c':'rojo','atras':True})]),
 militar=dict(ropa='camisa',manga='larga',arriba='oliva',estampado='camuflaje',c2='beige',abajo='oliva',ebajo='camuflaje',zapatos='bota',czap='negro',acc=[('gorra','oliva')]))
LOOKS_M=dict(
 clasico=dict(ropa='vestido',arriba='fucsia',adorno='dorado',zapatos='tacon',czap='dorado'),
 casual=dict(ropa='camiseta',arriba='blanco',bajo='pantalon',cbajo='jean',zapatos='tenis',czap='blanco'),
 blusa=dict(ropa='blusa',arriba='amarillo',bajo='pantalon',cbajo='blanco',adorno='dorado',zapatos='tacon',czap='dorado',acc=['aretes']),
 playa=dict(ropa='tirantes',arriba='turquesa',bajo='mini',cbajo='amarillo',ebajo='flores',c2='blanco',zapatos='chancleta',czap='fucsia',acc=['lentes_sol']),
 fiesta=dict(ropa='vestido',manga='sin',arriba='rojo',adorno='dorado',bajo='mini',zapatos='tacon',czap='dorado',acc=['aretes',('cadena','dorado')]),
 gala=dict(ropa='tirantes',arriba='morado',adorno='plata',bajo='larga',zapatos='tacon',czap='plata',acc=[('aretes','plata'),'perlas']),
 urbano=dict(ropa='hoodie',arriba='lila',bajo='pantalon',cbajo='negro',zapatos='tenis',czap='blanco',acc=[('gorra','negro')]),
 vaquero=dict(ropa='tirantes',arriba='blanco',bajo='short',cbajo='jeanclaro',chaqueta=dict(c='jean',estilo='jean'),zapatos='tenis',czap='rojo',acc=['aretes']),
 oficina=dict(ropa='camisa',arriba='blanco',bajo='lapiz',cbajo='marino',adorno='negro',chaqueta=dict(c='marino',estilo='blazer'),zapatos='tacon',czap='negro',acc=['perlas']),
 campo=dict(ropa='blusa',arriba='crema',adorno='cafe',bajo='larga',cbajo='rojo',ebajo='flores',c2='crema',zapatos='chancleta',czap='cafe',acc=['sombrero']),
 trabajo=dict(ropa='camiseta',arriba='rosado',bajo='pantalon',cbajo='jean',zapatos='tenis',czap='blanco',acc=[('delantal','verde')]),
 casa=dict(ropa='bata',arriba='celeste',estampado='flores',c2='rosado',adorno='blanco',zapatos='chancleta',czap='rosado'),
 iglesia=dict(ropa='vestido',manga='larga',arriba='marino',estampado='lunares',c2='blanco',adorno='blanco',bajo='bata',zapatos='tacon',czap='negro',acc=['perlas',('cartera','negro')]),
 deporte=dict(ropa='tirantes',arriba='fucsia',bajo='short',cbajo='negro',zapatos='tenis',czap='blanco'))
# ---------- fichas: s=sexo, voz sugerida, cara (fijo) y look propio
F={}
def _f(k,nombre,s,quien,voz,look,cara,**ropa_): F[k]=dict(nombre=nombre,s=s,quien=quien,voz=voz,look=look,cara=cara,ropa=ropa_)
N1,N2,N3=(.018,.012,.010),(.030,.012,.009),(.045,.016,.009); CANA=(.46,.45,.43)
# --- los que ya existian en los reels
_f('ramon','Ramón','h','Protagonista de "Esos amigos". Con edad="viejo" es el que cuenta la historia','Dariel','clasico',dict(ojos='marron',ch=N1,must=True,seed=6))
_f('compadre','El Compadre','h','Amigo interesado','Danilo','clasico',dict(ojos='miel',ch=(.012,.010,.010),hair='peinado',sk=(.44,.21,.11)),arriba=(.50,.025,.03),abajo='negro',czap='marron')
_f('junior','Junior','h','Joven del colmado','Elian','clasico',dict(ojos='verde',ch=(.014,.010,.009),hair='peinado',sk=(.40,.185,.09)),arriba='negro',abajo=(.12,.16,.26))
_f('burlon','El Burlón','h','Amigo que se burla','Danilo','clasico',dict(ojos='negro',ch=N1,seed=12,sk=(.33,.14,.065)),arriba=(.80,.34,.03),abajo='negro')
_f('amigo','El Amigo','h','Amigo, vecino','Elian','clasico',dict(ojos='oscuro',ch=N1,seed=9,sk=(.30,.125,.055)),arriba=(.04,.30,.16),abajo='plomo')
_f('ella','Ella','m','La muchacha de "Esos amigos"','Lisbeth','clasico',dict(ch=N2,sk=(.48,.235,.13)),arriba=(.62,.03,.22),adorno=(.88,.62,.18),czap=(.88,.62,.18))
_f('gabriel','Gabriel','h','Protagonista de "La Boda"','Dariel','clasico',dict(ojos='miel',ch=N1,must=True,seed=6),arriba=(.80,.77,.70),abajo='plomo')
_f('lucia','Lucía','m','La novia de "La Boda"','Lisbeth','clasico',dict(ch=N3,sk=(.48,.235,.13),flor=True),arriba=(.03,.36,.42),adorno=(.90,.86,.78),czap=(.90,.86,.78))
_f('novio','El Novio','h','Rival elegante','Elian','boda',dict(ojos='azul',ch=(.030,.014,.008),hair='peinado',sk=(.52,.27,.155)))
_f('carmen','Doña Carmen','m','Mamá de Lucía','Mariana','iglesia',dict(ch=(.42,.41,.40),pelo='mono',sk=(.46,.225,.125),old=True),arriba=(.22,.05,.20),estampado=None,adorno=(.75,.60,.30))
_f('doctora','La Doctora','m','Psicóloga de "Amnesia"','Claribel','oficina',dict(ch=(.040,.016,.010),pelo='mono',sk=(.45,.215,.115)))
# --- nuevos
_f('kiko','Kiko','h','Joven urbano, tíguere del barrio','Elian','urbano',dict(ojos='miel',ch=(.012,.009,.008),hair='trenzas',sk=(.27,.11,.05),quijada=.92,barba='perilla'),acc=['cadena'])
_f('papo','Papo','h','Colmadero gordito y buena gente','Danilo','trabajo',dict(ojos='verde',ch=(.016,.011,.009),hair='calvo',sk=(.46,.23,.125),gordo=1,nariz=1.12,barba='completa'))
_f('lico','Don Lico','h','Abuelo de campo, consejero','Teodoro','guayabera',dict(ojos='azul',ch=(.62,.61,.58),hair='corona',sk=(.34,.145,.068),old=True,must=True,nariz=1.15,alto=.96),acc=['sombrero'])
_f('wilson','Wilson','h','El del afro, bailador y enamorado','Danilo','fiesta',dict(ojos='negro',ch=(.014,.009,.007),hair='afro',sk=(.22,.088,.040),barba='candado'),arriba='naranja',estampado='flores',c2='crema')
_f('nelson','Nelson','h','Trabajador fuerte, ex celoso','Dariel','casual',dict(ojos='azul',ch=(.020,.012,.009),hair='rapado',sk=(.50,.26,.145),quijada=1.25,gordo=.25,barba='completa',alto=1.05),arriba='oliva')
_f('yesenia','Yesenia','m','Amiga sincera, la que dice las verdades','Claribel','blusa',dict(ch=(.020,.010,.007),pelo='afro',sk=(.26,.105,.048),labios='vino',iris=(.07,.028,.010),nariz=1.15))
_f('karla','Karla','m','La otra: elegante y fría','Lisbeth','oficina',dict(ch=(.010,.008,.009),pelo='corto',sk=(.58,.32,.20),labios='rojo',iris=(.05,.12,.07),nariz=.95),arriba='rosado',chaqueta=dict(c='vino',estilo='blazer'),cbajo='vino')
_f('mia','Mía','m','Joven moderna de trenzas','Lisbeth','vaquero',dict(ch=(.016,.009,.007),pelo='trenzas',sk=(.36,.155,.075),labios=(.42,.07,.09),nariz=1.08))
_f('yuleisy','Yuleisy','m','Rubia de cola alta, la que vuelve del extranjero','Claribel','fiesta',dict(ch=(.42,.20,.06),pelo='cola',sk=(.60,.33,.20),labios='fucsia',brow=None,iris=(.16,.09,.03)),arriba='azul')
_f('altagracia','Doña Altagracia','m','Vecina chismosa con rolos','Mariana','casa',dict(ch=(.030,.014,.010),pelo='rolos',sk=(.42,.195,.10),gordo=1,nariz=1.15,labios='rojo'))
_f('tatica','Abuela Tatica','m','Abuelita dulce','Mariana','iglesia',dict(ch=(.66,.65,.62),pelo='mono_bajo',sk=(.40,.185,.095),old=True,gordo=.35,alto=.93),arriba='lila',estampado='flores',c2='blanco')
_f('luisito','Luisito','n','Niño','','casual',dict(ojos='oscuro',ch=N1,seed=8,hair='rapado',sk=(.40,.18,.088)),arriba='rojo',estampado='rayas',c2='blanco',bajo='corto')
_f('sofi','Sofi','na','Niña','','clasico',dict(ch=(.030,.013,.009),pelo='colitas',sk=(.36,.155,.075),labios=(.46,.12,.11)),arriba='amarillo',estampado='lunares',c2='blanco',adorno='blanco',zapatos='tenis',czap='blanco',bajo='mini')
def lista(): return list(F)
def crear(k,look=None,edad=None,**cambios):
    if k not in F: raise ValueError(f'No existe {k}. Hay: '+', '.join(F))
    f=F[k]; fem=f['s'] in('m','na'); LK=LOOKS_M if fem else LOOKS_H; l=look or f['look']
    if l not in LK: raise ValueError(f'Look desconocido: {l}. Hay: '+', '.join(LK))
    d=copy.deepcopy(LK[l]); 
    if not look: d.update(copy.deepcopy(f['ropa']))
    c=dict(f['cara']); c.pop('brow',None)
    if edad=='viejo': c.update(ch=CANA,old=True)
    d.update({**c,**cambios}); _n[0]+=1; n=f'{k}{_n[0]}'
    d['acc']=list(d.get('acc') or []); tr=d.pop('traje',None)
    if fem:
        if d.get('bajo') in('pantalon','short'): d['cbajo']=d.pop('abajo',d.get('cbajo'))
        elif 'abajo' in d: d['cbajo']=d.pop('abajo')
        C=chars.mujer(n,d.pop('arriba'),d.pop('adorno','blanco'),d.pop('ch'),**d)
    else:
        if tr: d['arriba']=d['abajo']=tr; d['manga']='codo'
        C=chars.hombre(n,d.pop('arriba'),d.pop('abajo'),d.pop('ch'),**d)
        if tr: traje(C,ropa.col(tr))
    if f['s'] in('n','na'): nino(C,.64 if f['s']=='n' else .62); C['nino']=True
    C['ficha']=f; return C

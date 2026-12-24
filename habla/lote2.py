"""Lote 2 de imágenes de Habla Dios (24-dic): 60 piezas. Prompt para Flow + texto del post.
Sin 'engagement bait' (nada de 'escribe AMÉN', 'comenta 1 o 2', 'etiqueta'): preguntas reales."""
import json, os

BASE = {
 "pregunta": ("Full-bleed vertical 4:5 image filling the entire frame edge to edge, no white borders, no margins. Social media image for a Christian Facebook page. Cinematic, moody photograph background: {bg}. "
              "Huge bold condensed sans-serif white text centered, with the word '{key}' in golden yellow, exactly: \"{text}\". "
              "Small subtle text 'Habla Dios' at the bottom center. No other text, no logos, no watermark, all text in Spanish with correct accents."),
 "elige": ("Full-bleed vertical 4:5 image filling the entire frame edge to edge, no white borders, no margins.  Christian social media image split in two halves left and right, each a cinematic photo. "
           "Top centered bold white title: \"¿CUÁL ELIGES?\". Left half photo: {a_img}, labeled with large number 1 and caption \"{a}\". "
           "Right half photo: {b_img}, labeled with large number 2 and caption \"{b}\". Small subtle 'Habla Dios' bottom center. "
           "No other text, no logos, no watermark, Spanish text with correct accents."),
 "foto": ("Full-bleed vertical 4:5 image filling the entire frame edge to edge, no white borders, no margins.  inspirational Christian image. Breathtaking cinematic photograph: {bg}. Elegant serif white text in the upper third, centered, "
          "exactly: \"«{text}»\" and below it in small italic: \"{ref}\". Small subtle 'Habla Dios' at the bottom. "
          "No other text, no logos, no watermark, Spanish with correct accents."),
 "dura": ("Full-bleed vertical 4:5 image filling the entire frame edge to edge, no white borders, no margins.  bold typographic Christian image. Dark textured background with soft warm light: {bg}. "
          "Massive bold white condensed sans-serif text centered, key word '{key}' in golden yellow, exactly: \"{text}\". "
          "Small subtle 'Habla Dios' at the bottom. No other text, no logos, no watermark, Spanish with correct accents."),
 "pintura": ("Full-bleed vertical 4:5 image filling the entire frame edge to edge, no white borders, no margins.  classical oil painting in the style of baroque religious art, dramatic chiaroscuro lighting: {bg}. "
             "Elegant serif white text near the top, centered, exactly: \"{text}\". Small subtle 'Habla Dios' at the bottom. "
             "No other text, no logos, no signature, no watermark, Spanish with correct accents."),
}
TAGS = "#HablaDios #Fe #Dios #Jesús #Esperanza"

I = [
 # --- preguntas ---
 ("pregunta", dict(bg="a person sitting alone on a hospital bench at night", key="SANAR", text="¿Has orado por alguien que Dios todavía no ha querido SANAR?"),
  "No siempre entendemos sus tiempos. ¿Cómo has sostenido tu fe mientras esperas? Cuéntanos tu historia 🤍"),
 ("pregunta", dict(bg="an empty church pew with morning light", key="IGLESIA", text="¿Se puede amar a Dios sin ir a la IGLESIA?"),
  "Es una pregunta que mucha gente se hace en silencio. ¿Tú qué piensas y por qué? 👇"),
 ("pregunta", dict(bg="hands holding an old phone with an unanswered call on a dark table", key="PERDONAR", text="¿Hay alguien a quien todavía no has podido PERDONAR?"),
  "No tienes que decir quién. Solo pregúntate: ¿qué te está costando guardar ese peso? 🤍"),
 ("pregunta", dict(bg="a young man looking at a city skyline at dusk", key="PROPÓSITO", text="¿Sabes cuál es el PROPÓSITO de Dios para tu vida?"),
  "Muchos viven años sin hacerse esta pregunta. ¿Ya encontraste tu propósito o todavía lo buscas? 👇"),
 ("pregunta", dict(bg="a mother holding a sleeping child by a window with rain", key="HIJOS", text="¿Qué le estás enseñando a tus HIJOS sobre Dios?"),
  "No con palabras, con el ejemplo. ¿Qué te enseñaron a ti en casa sobre la fe? 👇"),
 ("pregunta", dict(bg="an open Bible with dust and a candle almost burned out", key="BIBLIA", text="¿Cuándo fue la última vez que abriste tu BIBLIA?"),
  "Sin culpa: hoy puede ser un buen día para volver. ¿Qué libro te gustaría empezar a leer? 📖"),
 ("pregunta", dict(bg="a man kneeling in an empty field under a storm sky", key="ENOJADO", text="¿Alguna vez te has sentido ENOJADO con Dios?"),
  "David, Job y Jeremías le hablaron a Dios con dolor y con honestidad. ¿Qué te ayudó a volver a confiar? 🤍"),
 ("pregunta", dict(bg="a crowded subway with one person looking up", key="VERGÜENZA", text="¿Te da VERGÜENZA hablar de Jesús en público?"),
  "Es más común de lo que crees. ¿Qué te frena y qué te ha ayudado a perder el miedo? 👇"),
 ("pregunta", dict(bg="an elderly couple holding hands on a porch at sunset", key="MATRIMONIO", text="¿Dios está en el centro de tu MATRIMONIO?"),
  "Los matrimonios que oran juntos se sostienen distinto. ¿Qué consejo le darías a una pareja joven? 💍"),
 ("pregunta", dict(bg="a lonely desk with bills and a coffee cup at night", key="DINERO", text="¿Confías en Dios incluso cuando no alcanza el DINERO?"),
  "Las temporadas de escasez enseñan cosas que la abundancia no. ¿Cómo has visto la provisión de Dios? 👇"),
 ("pregunta", dict(bg="a teenager with headphones sitting on stairs, looking down", key="SOLO", text="¿Te sientes SOLO aunque estés rodeado de gente?"),
  "No eres el único. Si hoy te sientes así, escribe aquí: alguien de esta comunidad va a orar por ti 🤍"),
 ("pregunta", dict(bg="a doorway with light coming from outside into a dark room", key="PROMESA", text="¿Qué PROMESA de Dios estás esperando todavía?"),
  "Abraham esperó 25 años por la suya. ¿Cuál es la tuya? Oremos unos por otros 🙏"),
 ("pregunta", dict(bg="a man looking at himself in a cracked mirror", key="CAMBIAR", text="¿Crees que una persona puede CAMBIAR de verdad?"),
  "Pablo persiguió cristianos y terminó escribiendo media Biblia. ¿Conoces un cambio así? 👇"),
 ("pregunta", dict(bg="a grave in a peaceful cemetery with flowers at dawn", key="ETERNIDAD", text="¿Has pensado en tu ETERNIDAD?"),
  "Es la pregunta más importante de la vida, y muchos la evitan. ¿Qué te da a ti esa seguridad? 🤍"),
 # --- elige ---
 ("elige", dict(a_img="a person scrolling a phone in bed at night", a="Redes sociales", b_img="a person praying by a window at dawn", b="Oración"),
  "Las dos llenan el tiempo antes de dormir. Solo una llena el alma. ¿Qué te ayuda a desconectarte para orar? 👇"),
 ("elige", dict(a_img="a fist clenched in anger", a="Tener la razón", b_img="two hands reaching to each other", b="Tener paz"),
  "No siempre se pueden las dos. ¿Qué te ha costado más soltar? 👇"),
 ("elige", dict(a_img="a crowd cheering at a concert", a="El aplauso de la gente", b_img="a single light shining in a quiet room", b="La aprobación de Dios"),
  "Vivir para la gente cansa. Vivir para Dios libera. ¿Con cuál luchas más? 👇"),
 ("elige", dict(a_img="a man rushing with a briefcase", a="Correr sin parar", b_img="a man resting on a bench under a tree", b="Descansar en Dios"),
  "Jesús también se apartaba a descansar. ¿Cómo descansas tú? 👇"),
 ("elige", dict(a_img="a pile of gold coins", a="Más dinero", b_img="a family laughing at a simple dinner table", b="Más tiempo en familia"),
  "Lo que no se recupera es el tiempo. ¿Qué cambiarías esta semana? 👇"),
 ("elige", dict(a_img="a man shouting during an argument", a="Responder con rabia", b_img="a man taking a deep breath with eyes closed", b="Responder con calma"),
  "\"La blanda respuesta quita la ira\" (Proverbios 15:1). ¿Qué te ayuda a no reaccionar? 👇"),
 ("elige", dict(a_img="a person hiding a face behind a mask", a="Aparentar", b_img="a person with an honest open face in sunlight", b="Ser auténtico"),
  "Dios no busca gente perfecta, busca gente sincera. ¿Qué te cuesta mostrar? 🤍"),
 ("elige", dict(a_img="a heavy backpack full of rocks", a="Cargar el pasado", b_img="an open road at sunrise", b="Caminar hacia adelante"),
  "\"Olvidando lo que queda atrás\" (Filipenses 3:13). ¿Qué estás listo para soltar? 👇"),
 ("elige", dict(a_img="a person complaining with arms crossed", a="Quejarme", b_img="a person with hands raised in gratitude", b="Agradecer"),
  "Las dos son un hábito. ¿Por qué cosa le das gracias a Dios hoy? 🙏"),
 ("elige", dict(a_img="a man walking alone in the rain", a="Pelear solo", b_img="friends praying together in a circle", b="Pedir ayuda"),
  "Pedir oración no es debilidad. ¿Tienes a alguien que ore por ti? 🤍"),
 ("elige", dict(a_img="a tv remote and snacks on a couch", a="Una serie más", b_img="an open Bible with a coffee", b="Un capítulo de la Biblia"),
  "Cinco minutos al día cambian un año. ¿Qué estás leyendo ahora? 📖"),
 ("elige", dict(a_img="a person looking at an old photo with regret", a="Vivir en el 'hubiera'", b_img="a person planting a small tree", b="Sembrar para mañana"),
  "El pasado no se cambia, el mañana sí se siembra. ¿Qué vas a sembrar esta semana? 🌱"),
 # --- foto (versículos) ---
 ("foto", dict(bg="a lighthouse on rocks during a storm with a beam of light", text="Clama a mí, y yo te responderé", ref="Jeremías 33:3"),
  "Él no se cansa de escucharte. ¿Qué le quieres decir hoy? Escríbelo y oramos contigo 🙏"),
 ("foto", dict(bg="sunrise over misty mountains", text="Por la mañana me darás tu misericordia", ref="Salmo 143:8"),
  "Cada mañana es una nueva oportunidad. ¿Cómo empiezas tu día con Dios? ☀️"),
 ("foto", dict(bg="a small boat on calm water at golden hour", text="Mi paz os doy", ref="Juan 14:27"),
  "No como el mundo la da. ¿Qué te quita la paz últimamente? Hablemos 🤍"),
 ("foto", dict(bg="an eagle soaring above clouds", text="Levantarán alas como las águilas", ref="Isaías 40:31"),
  "Los que esperan en Él renuevan sus fuerzas. ¿En qué estás esperando a Dios? 🦅"),
 ("foto", dict(bg="a narrow path through a sunlit forest", text="Lámpara es a mis pies tu palabra", ref="Salmo 119:105"),
  "Él no siempre muestra todo el camino, solo el próximo paso. ¿Qué paso te toca hoy? 🕯️"),
 ("foto", dict(bg="a field of wheat at sunset with a lone tree", text="Todo tiene su tiempo", ref="Eclesiastés 3:1"),
  "Lo que hoy parece tarde puede ser justo a tiempo. ¿Qué temporada estás viviendo? 🌾"),
 ("foto", dict(bg="a calm lake reflecting a starry night sky", text="Estad quietos, y conoced que yo soy Dios", ref="Salmo 46:10"),
  "A veces la fe es simplemente dejar de correr. ¿Qué necesitas soltar esta noche? ✨"),
 ("foto", dict(bg="a child's hand holding an adult's hand on a beach", text="No temas, porque yo estoy contigo", ref="Isaías 41:10"),
  "La frase que más se repite en la Biblia es 'no temas'. ¿Qué miedo le entregas hoy? 🤍"),
 ("foto", dict(bg="rays of light through dark clouds over the ocean", text="Su misericordia es nueva cada mañana", ref="Lamentaciones 3:22-23"),
  "Ayer no te descalifica. ¿Qué empiezas de nuevo hoy? 🌅"),
 ("foto", dict(bg="a shepherd carrying a lamb on his shoulders in green hills", text="El buen pastor su vida da por las ovejas", ref="Juan 10:11"),
  "Él no te busca para castigarte, te busca para cargarte. ¿Lo has sentido así? 🐑"),
 ("foto", dict(bg="a desert with a small green plant sprouting", text="Abriré camino en el desierto", ref="Isaías 43:19"),
  "Tu desierto no es el final. ¿Qué cosa nueva ves que Dios está haciendo? 🌱"),
 ("foto", dict(bg="an open window with curtains and morning light into a simple room", text="Venid a mí todos los que estáis trabajados", ref="Mateo 11:28"),
  "Y yo os haré descansar. ¿Qué carga traes hoy? Déjala aquí y oramos 🙏"),
 ("foto", dict(bg="a rainbow over a green valley after rain", text="Fiel es el que prometió", ref="Hebreos 10:23"),
  "Él no ha olvidado lo que te dijo. ¿Qué promesa te sostiene hoy? 🌈"),
 ("foto", dict(bg="a strong old tree by a river", text="Será como árbol plantado junto a corrientes de aguas", ref="Salmo 1:3"),
  "Las raíces no se ven, pero sostienen todo. ¿Cómo cuidas tus raíces en la fe? 🌳"),
 # --- frases duras ---
 ("dura", dict(bg="old wooden wall with a cross shadow", key="DOMINGO", text="Ser cristiano no es solo el DOMINGO"),
  "La fe se nota el lunes en el trabajo, en el tráfico y en casa. ¿Dónde te cuesta más vivirla? 👇"),
 ("dura", dict(bg="cracked dry earth", key="ORAR", text="Te preocupa todo, pero no te da tiempo de ORAR"),
  "Si hay tiempo para preocuparse, hay tiempo para orar. ¿A qué hora oras tú? 🙏"),
 ("dura", dict(bg="a dark stage with a single spotlight", key="SERMÓN", text="Tu vida es el único SERMÓN que algunos van a escuchar"),
  "La gente lee más tu vida que la Biblia. ¿Qué crees que están leyendo en la tuya? 👇"),
 ("dura", dict(bg="broken chains on a stone floor", key="CULPA", text="Jesús no murió para que vivas encadenado a la CULPA"),
  "El perdón ya fue pagado. ¿Qué culpa sigues cargando? Él ya la llevó 🤍"),
 ("dura", dict(bg="a closed door with light under it", key="NO", text="El NO de Dios también es una respuesta de amor"),
  "Con el tiempo entendemos por qué algunas puertas se cerraron. ¿Te ha pasado? 👇"),
 ("dura", dict(bg="a wilted flower next to a growing sprout", key="PROCESO", text="Nadie florece sin pasar por el PROCESO"),
  "Lo que hoy duele está formando algo en ti. ¿Qué proceso estás atravesando? 🌱"),
 ("dura", dict(bg="footprints in the sand by the sea", key="SOLO", text="Nunca caminaste SOLO, aunque así lo sentiste"),
  "Mirando atrás se ve su mano. ¿En qué momento te diste cuenta de que Él estaba ahí? 🤍"),
 ("dura", dict(bg="an hourglass with sand running out", key="MAÑANA", text="La obediencia que dejas para MAÑANA es desobediencia hoy"),
  "Fuerte, pero real. ¿Qué te está pidiendo Dios que llevas tiempo posponiendo? 👇"),
 ("dura", dict(bg="a mirror in a dim room", key="JUZGAR", text="Es más fácil JUZGAR que orar por alguien"),
  "La próxima vez que critiques a alguien, ora por esa persona. ¿Te atreves a intentarlo esta semana? 🙏"),
 ("dura", dict(bg="a stormy sea with a small boat", key="TORMENTA", text="Jesús no siempre calma la TORMENTA, a veces te calma a ti"),
  "Y eso también es un milagro. ¿Qué tormenta estás atravesando? Oremos juntos 🌊"),
 # --- pinturas ---
 ("pintura", dict(bg="Jesus washing the feet of his disciples by candlelight", text="El mayor es el que sirve"),
  "Jesús, siendo Dios, se arrodilló a lavar pies. ¿A quién puedes servir esta semana? 🤍 (Juan 13:14)"),
 ("pintura", dict(bg="Moses parting the Red Sea with the Israelites crossing", text="Dios abre caminos donde no hay"),
  "Delante tenían el mar y detrás un ejército. ¿Qué mar necesitas que Dios abra? 🌊 (Éxodo 14)"),
 ("pintura", dict(bg="Jesus in the garden of Gethsemane praying at night", text="No sea como yo quiero, sino como tú"),
  "La oración más difícil y más poderosa. ¿Qué le estás entregando a Dios hoy? 🙏 (Mateo 26:39)"),
 ("pintura", dict(bg="Jesus calling Lazarus out of the tomb, crowd amazed", text="Él llega a tiempo, aunque parezca tarde"),
  "Cuatro días después, todavía no era tarde para Jesús. ¿Qué crees que ya está perdido? 🤍 (Juan 11)"),
 ("pintura", dict(bg="Joseph forgiving his brothers in an Egyptian palace", text="Lo que fue para mal, Dios lo usó para bien"),
  "José pudo vengarse y escogió perdonar. ¿Qué historia de tu vida Dios convirtió en bien? (Génesis 50:20)"),
 ("pintura", dict(bg="the woman touching the hem of Jesus's robe in a crowd", text="Un toque de fe lo cambia todo"),
  "Doce años enferma, y no se rindió. ¿Qué te mantiene buscando a Jesús? 🤍 (Marcos 5:34)"),
 ("pintura", dict(bg="Jonah praying inside the belly of a great fish", text="Desde lo más profundo, Él escucha"),
  "Jonás oró desde el peor lugar posible, y Dios lo oyó. ¿Desde dónde oras tú hoy? 🙏 (Jonás 2)"),
 ("pintura", dict(bg="the empty tomb at sunrise with the stone rolled away", text="No está aquí, ha resucitado"),
  "La tumba vacía cambia todo. ¿Qué significa para ti que Jesús vive? ✝️ (Mateo 28:6)"),
 ("pintura", dict(bg="Ruth gleaning wheat in a golden field", text="Tu pueblo será mi pueblo, y tu Dios mi Dios"),
  "Rut eligió la lealtad cuando todo era incierto. ¿Quién ha sido fiel contigo en tus días difíciles? (Rut 1:16)"),
 ("pintura", dict(bg="Jesus welcoming little children around him", text="Dejad a los niños venir a mí"),
  "La fe de un niño es sencilla y sincera. ¿Qué te enseñó un niño sobre Dios? 🤍 (Marcos 10:14)"),
]

I += [
 ("pregunta", dict(bg="a woman looking out a rainy bus window", key="ANSIEDAD", text="¿Cómo le entregas a Dios tu ANSIEDAD?"),
  "Filipenses 4:6 dice: por nada estéis afanosos. ¿Qué te ayuda a soltar la preocupación? 🤍"),
 ("pregunta", dict(bg="a father teaching his son to ride a bike in a park", key="PADRE", text="¿Qué aprendiste de Dios gracias a tu PADRE?"),
  "Para bien o para mal, los padres marcan cómo vemos a Dios. ¿Qué te dejó el tuyo? 👇"),
 ("pregunta", dict(bg="a person writing in a journal by candlelight", key="AÑO", text="¿Qué le pides a Dios para este nuevo AÑO?"),
  "Escríbelo aquí y oremos unos por otros en este comienzo de año 🙏"),
 ("pregunta", dict(bg="two friends talking on a bench at sunset", key="AMIGO", text="¿Tienes un AMIGO que te acerque a Dios?"),
  "Las amistades nos acercan o nos alejan. ¿Quién ha sido ese amigo para ti? 🤝"),
 ("pregunta", dict(bg="a nurse resting in a hospital hallway at night", key="CANSADO", text="¿Estás CANSADO de ser fuerte?"),
  "Jesús dijo: venid a mí los cansados. ¿Qué te está agotando? Aquí oramos por ti 🤍"),
 ("pregunta", dict(bg="an old wooden church door half open with light", key="VOLVER", text="¿Alguna vez pensaste que era tarde para VOLVER a Dios?"),
  "El hijo pródigo pensó lo mismo, y el padre salió corriendo a buscarlo. ¿Te ha pasado? 👇"),
 ("elige", dict(a_img="a person lying awake worried at night", a="Preocuparme", b_img="a person kneeling in prayer by the bed", b="Orar"),
  "Las dos ocupan la mente antes de dormir. Solo una trae paz. ¿Qué haces tú? 👇"),
 ("elige", dict(a_img="a person pointing a finger in judgment", a="Criticar", b_img="a person putting a hand on someone's shoulder", b="Ayudar"),
  "Es fácil señalar y difícil acompañar. ¿A quién podrías ayudar esta semana? 🤍"),
 ("elige", dict(a_img="a shopping bag full of luxury items", a="Tener más", b_img="a person giving food to a neighbor", b="Dar más"),
  "\"Más bienaventurado es dar que recibir\" (Hechos 20:35). ¿Cuándo sentiste eso? 👇"),
 ("elige", dict(a_img="a person hiding under a blanket", a="Esconderme", b_img="a person walking toward a bright open door", b="Dar el paso"),
  "El miedo paraliza; la fe camina. ¿Qué paso te está pidiendo Dios? 👇"),
 ("elige", dict(a_img="a person rushing past a homeless man", a="Pasar de largo", b_img="a person kneeling to help a stranger", b="Detenerme"),
  "Como el buen samaritano. ¿Alguna vez alguien se detuvo por ti? 🤍"),
 ("elige", dict(a_img="a person shouting on the phone in traffic", a="Explotar", b_img="a person praying quietly in a parked car", b="Respirar y orar"),
  "Un minuto de oración cambia una reacción. ¿Qué te saca de quicio? 👇"),
 ("foto", dict(bg="a city at dawn with the first sun rays", text="Este es el día que hizo Jehová", ref="Salmo 118:24"),
  "Nos gozaremos y alegraremos en él. ¿Por qué estás agradecido hoy? ☀️"),
 ("foto", dict(bg="a mother bird feeding chicks in a nest", text="Echad toda vuestra ansiedad sobre él", ref="1 Pedro 5:7"),
  "Porque él tiene cuidado de vosotros. ¿Qué preocupación le entregas hoy? 🤍"),
 ("foto", dict(bg="a mountain peak above the clouds at sunrise", text="Alzaré mis ojos a los montes", ref="Salmo 121:1"),
  "Mi socorro viene de Jehová. ¿De dónde has visto venir la ayuda de Dios? 🏔️"),
 ("foto", dict(bg="a candle glowing in a dark room", text="Jehová es mi luz y mi salvación", ref="Salmo 27:1"),
  "¿De quién temeré? ¿Qué oscuridad necesitas que Él ilumine hoy? 🕯️"),
 ("foto", dict(bg="waves crashing on rocks under a bright sky", text="Esforzaos y cobrad ánimo", ref="Deuteronomio 31:6"),
  "Él no te dejará ni te desamparará. ¿Qué batalla estás peleando? 💪"),
 ("foto", dict(bg="a garden with blooming flowers after rain", text="Los que sembraron con lágrimas, con regocijo segarán", ref="Salmo 126:5"),
  "Tus lágrimas no son en vano. ¿Qué estás sembrando hoy con fe? 🌱"),
 ("foto", dict(bg="a warm home window glowing at night in the snow", text="Yo y mi casa serviremos a Jehová", ref="Josué 24:15"),
  "Una decisión que cambia generaciones. ¿Cómo viven la fe en tu casa? 🏡"),
 ("foto", dict(bg="a hand reaching up toward sunlight through clouds", text="Acercaos a Dios, y él se acercará a vosotros", ref="Santiago 4:8"),
  "Él siempre da el siguiente paso. ¿Cómo te estás acercando a Él esta semana? 🙏"),
 ("dura", dict(bg="a dusty unopened Bible on a shelf", key="LEES", text="No puedes conocer a alguien cuyas palabras nunca LEES"),
  "La Biblia es Dios hablándote. ¿Cuánto tiempo le dedicas a escucharlo? 📖"),
 ("dura", dict(bg="a phone screen glowing in a dark room", key="ATENCIÓN", text="Lo que tiene tu ATENCIÓN tiene tu corazón"),
  "Fuerte, pero real. ¿Qué se está llevando tu atención estos días? 👇"),
 ("dura", dict(bg="an empty chair at a dinner table", key="HOY", text="No esperes a perderlos para decirles que los amas. Díselo HOY"),
  "¿A quién necesitas llamar hoy? No lo dejes para mañana 🤍"),
 ("dura", dict(bg="a seed sprouting in dark soil", key="ESPERA", text="Dios trabaja también en la ESPERA"),
  "Lo que no ves todavía se está formando. ¿Qué estás esperando con fe? 🌱"),
 ("dura", dict(bg="a narrow gate with light behind it", key="FÁCIL", text="Seguir a Jesús no es FÁCIL, pero vale la pena"),
  "Nadie dijo que sería fácil; Él prometió que no estarías solo. ¿Qué te ha costado seguirlo? 👇"),
 ("pintura", dict(bg="David facing Goliath in the valley with a sling", text="El tamaño de tu gigante no es el tamaño de tu Dios"),
  "David no tenía armadura, tenía fe. ¿Cuál es tu gigante hoy? Oremos juntos 🙏 (1 Samuel 17)"),
 ("pintura", dict(bg="the prodigal son embraced by his father on a road", text="El Padre todavía corre hacia ti"),
  "No importa lo lejos que te fuiste. ¿Qué te dice esta historia hoy? ❤️ (Lucas 15:20)"),
 ("pintura", dict(bg="Jesus calming the storm on the sea of Galilee with disciples in a boat", text="Calla, enmudece"),
  "Una palabra suya basta. ¿Qué tormenta necesitas que Él calme? 🌊 (Marcos 4:39)"),
 ("pintura", dict(bg="Noah's ark under a rainbow after the flood", text="Dios cumple lo que promete"),
  "Noé construyó cuando nadie creía. ¿Qué promesa estás esperando ver cumplida? 🌈 (Génesis 9:13)"),
 ("pintura", dict(bg="the good Samaritan helping the wounded man on the road", text="¿Quién es mi prójimo?"),
  "El que se detiene a ayudar. ¿Quién necesita que te detengas por él esta semana? 🤍 (Lucas 10:36)"),
]


# Estilos visuales que rotan (para medir cuál conecta más): se guarda en "look".
LOOKS = {
 "foto": "cinematic photograph",
 "cartoon": "warm 3D animated cartoon illustration with soft lighting and expressive characters (original characters, not from any film)",
 "acuarela": "soft hand-painted watercolor illustration with gentle colors",
 "minimal": "clean minimalist flat illustration with simple shapes and a calm limited palette",
}
ROT = {"pregunta": ["foto", "cartoon", "minimal", "acuarela"], "elige": ["foto", "cartoon", "acuarela"],
       "dura": ["foto", "minimal", "cartoon"], "foto": ["foto", "foto", "acuarela"], "pintura": [None]}


def items(start=71):
    out, seen = [], {}
    for n, (style, kw, cap) in enumerate(I, start):
        k = seen.get(style, 0); seen[style] = k + 1
        look = ROT[style][k % len(ROT[style])]
        prompt = BASE[style].format(**kw)
        if look and look != "foto":
            prompt = (prompt.replace("Cinematic, moody photograph background", LOOKS[look] + ", background")
                      .replace("Breathtaking cinematic photograph", "Beautiful " + LOOKS[look])
                      .replace("each a cinematic photo", "each a " + LOOKS[look])
                      .replace("Dark textured background with soft warm light", LOOKS[look] + " background with soft warm light"))
        if n <= 74:                       # ya generadas como foto
            look = "foto"; prompt = BASE[style].format(**kw)
        out.append({"n": n, "file": f"{n:03d}-{style}.jpg", "style": style, "look": look or "pintura",
                    "prompt": prompt, "caption": f"{cap}\n\n{TAGS}"})
    return out


if __name__ == "__main__":
    it = items()
    print(len(it))
    json.dump(it, open(os.environ.get("OUT", "/home/claude/habla_lote2.json"), "w"), ensure_ascii=False, indent=1)

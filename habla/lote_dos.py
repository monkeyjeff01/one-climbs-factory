"""Habla Dios, lote "dos paneles" (25-dic): formato viral de 2 paneles (arriba oscuro / abajo luz),
dibujo animado 3D. 161-170 sin pedir comentario; 171-175 prueba del formato viral con "pon ¡Amén!"."""
import json, os

P = ("Full-bleed vertical 4:5 image filling the entire frame edge to edge, no white borders, no margins. "
     "Split horizontally into two panels stacked top and bottom, separated by a thin light line. "
     "TOP panel: dark stormy desaturated mood, {top_scene}, warm 3D animated cartoon illustration style with expressive "
     "original characters (not from any film); huge bold condensed off-white text on the right side, exactly: \"{top}\". "
     "BOTTOM panel: bright golden heavenly light, soft clouds and sparkles, {bottom_scene}, same 3D cartoon style and same "
     "character; huge bold condensed golden text on the right side, exactly: \"{bottom}\". "
     "Small subtle 'Habla Dios' at the very bottom. No other text, no logos, no watermark, Spanish with correct accents.")
TAGS = "#HablaDios #Fe #Dios #Jesús #Esperanza"

I = [
 ("an old man with white hair carrying a heavy sack on a rocky dark path", "Cuando sientes que cargas todo solo…",
  "the same old man smiling, standing on a giant gentle open hand with a little lamb beside him", "…Dios ya te tiene en sus manos.",
  "¿Qué peso le entregas hoy? Escríbelo aquí y oramos por ti 🙏", "dos-paneles"),
 ("a young woman crying alone in the rain at night", "Las lágrimas de hoy…",
  "the same young woman smiling in warm sunlight after the rain", "…serán tu testimonio mañana.",
  "Dios no desperdicia ningún dolor. ¿Qué proceso te convirtió en quien eres hoy? 🤍", "dos-paneles"),
 ("a tired mother washing dishes late at night while her child sleeps", "Mamá, cuando nadie ve tu esfuerzo…",
  "the same mother hugging her child in golden morning light", "…Dios lo ve todo.",
  "¿Qué mamá luchadora te inspira? Cuéntanos su historia 🤍", "dos-paneles"),
 ("a worried man sitting on a hospital bed", "Cuando el diagnóstico asusta…",
  "the same man walking out of the hospital into bright sunlight", "…Dios sigue teniendo la última palabra.",
  "¿Por quién quieres que oremos por su salud? Escribe su nombre y oramos juntos 🙏", "dos-paneles"),
 ("an elderly woman alone looking out a rainy window", "Nadie me visita…",
  "the same elderly woman praying peacefully with warm light around her", "…pero Dios nunca me ha dejado sola.",
  "¿Cuándo fue la última vez que llamaste a tus abuelos o a alguien mayor? Hoy es buen día 🤍", "dos-paneles"),
 ("a young man lost at a foggy crossroads", "No sé qué camino tomar…",
  "the same young man walking a clear sunny path toward a bright horizon", "…Él endereza mis veredas.",
  "Proverbios 3:6. ¿Qué decisión le estás entregando a Dios? 👇", "dos-paneles"),
 ("a small child hiding under a blanket during a thunderstorm", "Cuando el miedo no te deja dormir…",
  "the same child sleeping peacefully surrounded by soft golden light", "…Dios vela tu sueño.",
  "\"En paz me acostaré, y asimismo dormiré\" (Salmo 4:8). ¿Qué te quita el sueño? 🙏", "dos-paneles"),
 ("a farmer standing on a dry cracked field", "Cuando todo parece seco…",
  "the same farmer smiling in a green field under gentle rain", "…Dios manda la lluvia a su tiempo.",
  "¿Qué área de tu vida necesita lluvia de Dios? Oremos juntos 🌧️", "dos-paneles"),
 ("a worried man looking at an empty wallet at a bare table", "Cuando no alcanza…",
  "the same man sharing bread with his smiling family at a simple table", "…Dios provee.",
  "¿Cómo has visto la provisión de Dios en tu vida? Tu testimonio puede animar a alguien 🤍", "dos-paneles"),
 ("a small lost lamb alone on a dark mountain at night", "Te sientes perdido…",
  "a kind shepherd carrying the same lamb on his shoulders in golden light", "…pero el Pastor salió a buscarte.",
  "Lucas 15:4. Él deja las noventa y nueve por ti. ¿Lo has sentido así? 🐑", "dos-paneles"),
 ("a sad old man with white hair carrying a heavy sack on a dark path", "Si no quieres la ayuda de Dios, salta esto.",
  "the same old man smiling, standing on a giant gentle open hand with a little lamb", "Si quieres la ayuda de Dios, pon ¡Amén!",
  "Dios escucha cada oración 🙏", "viral-amen"),
 ("a sick woman lying weak in bed", "Si no crees en los milagros, sigue de largo.",
  "the same woman healthy and smiling, arms open in golden light", "Si crees que Dios sana, escribe ¡Amén!",
  "Él sigue haciendo milagros 🙏", "viral-amen"),
 ("a family arguing in a dark living room", "Si no quieres bendición para tu familia, ignora esto.",
  "the same family holding hands praying together in warm light", "Si quieres a Dios en tu casa, pon ¡Amén!",
  "Una familia que ora unida permanece unida 🙏", "viral-amen"),
 ("a worried man with unpaid bills on an empty table", "Si no necesitas provisión, pasa de largo.",
  "the same man smiling at a table full of food with his family", "Si confías en que Dios provee, di ¡Amén!",
  "Dios conoce tus necesidades 🙏", "viral-amen"),
 ("a lonely man sitting alone on a bench in the rain", "Si crees que Dios te olvidó, salta esto.",
  "the same man embraced by warm golden light, smiling with tears of joy", "Si sabes que Dios te ama, pon ¡Amén!",
  "Nunca has estado solo 🙏", "viral-amen"),
]


def items(start=161):
    out = []
    for n, (ts, t, bs, b, cap, look) in enumerate(I, start):
        out.append({"n": n, "file": f"{n:03d}-paneles.jpg", "style": "paneles", "look": look,
                    "prompt": P.format(top_scene=ts, top=t, bottom_scene=bs, bottom=b), "caption": f"{cap}\n\n{TAGS}"})
    return out


if __name__ == "__main__":
    it = items()
    json.dump(it, open(os.environ.get("OUT", "/home/claude/habla_paneles.json"), "w"), ensure_ascii=False, indent=1)
    print(len(it))

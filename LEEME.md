# One Climbs: fábrica automática

Cada día, a las 6:43 a. m., 11:43 a. m. y 6:43 p. m. (hora del Este de EE. UU.), GitHub:

1. inventa un episodio nuevo (valores contra antivalores, de 2 a 4 personajes, de 20 a 62 segundos);
2. lo anima y le pone música original;
3. lo sube a Buffer, que lo publica en YouTube Shorts, TikTok y Facebook Reels.

## Puesta en marcha (una sola vez)

1. **Buffer:** conecta YouTube, TikTok y la página de Facebook de One Climbs. Después ve a publish.buffer.com/settings/api y crea una clave de API (API key).
2. **GitHub:** en este repositorio ve a Settings, luego Secrets and variables, luego Actions, y pulsa "New repository secret".
   - Name: `BUFFER_API_KEY`
   - Secret: pega la clave de Buffer.
3. **Comprobar la conexión:** pestaña Actions, luego "Comprobar conexión con Buffer", luego "Run workflow". Si todo está bien, el resultado muestra tus 3 canales.
4. **Primer episodio de prueba:** pestaña Actions, luego "One Climbs - publicar episodio", luego "Run workflow", eligiendo "borrador". El video queda como borrador en Buffer para que lo revises. También se puede descargar desde la misma ejecución, en "Artifacts".
5. **Encender la publicación automática:** desde ese momento corre solo 3 veces al día y publica directamente.

## Opciones al ejecutar a mano

- `borrador`: genera el video y lo deja como borrador en Buffer.
- `publicar`: genera el video y lo publica en el acto.
- `solo-video`: solo genera el video, para descargarlo desde "Artifacts".

## Ajustes fáciles

- **Horarios:** `.github/workflows/daily.yml`, en las líneas `cron` (las horas están en UTC).
- **Plataformas y hashtags:** `config.json`.
- **Personajes y destinos:** `engine/generate.py`.
- **Pausar:** pestaña Actions, luego "One Climbs - publicar episodio", luego "...", luego "Disable workflow".

## Archivos

- `engine/`: el motor de animación (escalera, personajes, música).
- `factory/run.py`: el proceso diario.
- `factory/buffer.py`: la conexión con Buffer.
- `state/`: el historial de episodios, para no repetir combinaciones.

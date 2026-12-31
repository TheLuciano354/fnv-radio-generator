# Generador de radio de Fallout

[Read in English](README.md)

Genera emisiones infinitas y reproducibles de las radios de **Fallout 3**, **Fallout: New Vegas**, **Fallout 4** y **Fallout 76** a partir de tu propia copia de los juegos. No mezcla canciones al azar: ejecuta la misma lógica de diálogo que usa el motor del juego (saludos, noticias, segmentos, presentaciones, reglas anti-repetición), así que cada emisión suena como la radio del juego.

Emisoras de Fallout: New Vegas:

- **Radio New Vegas**: Mr. New Vegas, noticias que dependen de la partida, presentaciones de canciones, 19 canciones.
- **Black Mountain Radio**: los segmentos de Tabitha, Rhonda y Raúl y 15 canciones country.
- **Mojave Music Radio**: 15 canciones country.
- **Mysterious Broadcast** (la «Emisión misteriosa»; necesita el DLC Old World Blues): 10 piezas de jazz y blues.

Emisoras de Fallout 3:

- **Galaxy News Radio**: Three Dog, noticias, avisos de interés público, los episodios de Herbert Dashwood y 20 canciones.
- **Enclave Radio**: los discursos y citas del presidente Eden y 8 marchas.
- **Agatha's Station**: Agatha y su violín.

Emisoras de Fallout 4 (con las voces en el idioma de tu juego):

- **Diamond City Radio**: Travis, noticias, anuncios y 41 canciones (6 se desbloquean jugando y no suenan), con el Travis nervioso del principio o, como opción, el seguro de sí mismo.
- **Classical Radio**: 28 piezas clásicas.
- **Radio Freedom**: los Minutemen y sus 11 temas.
- **Raider Radio** (necesita el DLC Nuka-World): Red Eye, sus noticias y sus 7 canciones.

Emisoras de Fallout 76 (voces en inglés):

- **Appalachia Radio**: Julie y 49 canciones.
- **Classical Radio**: 59 piezas clásicas.
- **Pirate Radio**: 41 canciones, 28 anuncios y 30 episodios de seriales.
- **The Debunker**: Remington Goodwin, sus noticias y 16 temas.

> En Fallout 76 el orden lo deciden los servidores de Bethesda y no está en los archivos: esa parte es una reconstrucción ([detalles](docs/es/fallout-4-y-76.md)).

> **No incluye archivos del juego.** El programa los lee de tu instalación de cada juego. Sin relación con Bethesda Softworks ni con Obsidian Entertainment.

## Características

- Interfaz gráfica para Windows: eliges la carpeta de cada juego, extraes una vez y generas todas las emisiones que quieras.
- **Semillas**: la misma semilla con las mismas opciones produce siempre la misma emisión.
- Salida en **WAV**, **MP3 256 kbps VBR** u **Opus 128 kbps VBR**, con escaleta con tiempos (`.txt`).
- Conserva los **niveles originales del juego** (en New Vegas las canciones suenan mucho más bajas que el locutor) o lo normaliza todo a −16 LUFS.
- Opciones: no repetir locuciones dentro de un bloque y, en Radio New Vegas, las frases del perk *Yermo salvaje* y la corrección del bug original de *Big Iron* / *Stars of the Midnight Range*. En Fallout 4 también se corrigen algunos fallos del juego.
- **No repetir canciones hasta que suenen todas** (desactivada de serie): en vez de las reglas del juego, se barajan todas las canciones de la emisora, suena cada una una vez y se vuelven a barajar. El locutor nunca anuncia una canción y suena otra: si ninguna de las que quedan tiene presentación, suena sin ella.
- **Locutor** (activado de serie): al quitarlo queda solo la música, sin locutores, noticias, discursos, anuncios ni seriales. Con la misma semilla, las canciones y su orden no cambian.

## Requisitos

- Windows
- Alguno de los cuatro juegos en su versión de PC (Steam, GOG…), basta con uno; los DLC son opcionales
- [ffmpeg](https://ffmpeg.org/download.html) con `ffprobe`, en el `PATH` o junto al `.exe`

## Uso

1. Descarga `FNV Radio Generator.exe` desde [Releases](../../releases) y ponlo en una carpeta propia (guarda sus datos a su lado).
2. Ábrelo, comprueba la carpeta de cada juego que tengas (en Steam se detecta sola) y pulsa **Extraer archivos**. Copia a `library/` unos 275 MB de New Vegas, 200 MB de Fallout 3, 175 MB de Fallout 4 y 400 MB de Fallout 76, una sola vez.
3. Elige emisora, semilla (o **Nueva semilla**), duración, opciones y formato.
4. **Vista previa** muestra la escaleta; **Generar radio** guarda el audio en la carpeta de salida.

Notas:

- La duración es mínima: la emisión termina al acabar un bloque o tras la primera canción que la alcanza.
- Los textos de la escaleta salen en el idioma de tu juego.
- Las noticias usan el estado inicial de la partida (noticias del principio del juego).

## Ejecutar desde el código

Necesita Python 3.10+ (solo biblioteca estándar, tkinter incluido).

```bash
python -m fnv_radio
```

Para compilar el `.exe` ejecuta `build.bat`: crea un entorno virtual con PyInstaller y deja `FNV Radio Generator.exe` en la carpeta del proyecto. Al subir una etiqueta `v*`, GitHub Actions lo compila y lo adjunta a una release.

`tests/check_rules.py` simula 5000 bloques de cada emisora y comprueba las reglas de los juegos (necesita `library/` extraída). `tests/check_rounds.py` comprueba las opciones de no repetir canciones y de quitar al locutor.

## Cómo funciona

- [Cómo funciona Radio New Vegas por dentro](docs/es/como-funciona-radio-new-vegas.md): el grafo de diálogo obtenido por ingeniería inversa, las variables de control, los formatos de archivo y la lista de canciones.
- [Emisoras de New Vegas](docs/es/emisoras.md): todas las emisoras del juego base y los DLC, y cuáles se podrían añadir.
- [Las radios de Fallout 3](docs/es/fallout-3.md): cómo funcionan Galaxy News Radio, Enclave Radio y la emisora de Agatha.
- [Las radios de Fallout 4 y 76](docs/es/fallout-4-y-76.md): escenas, scripts Papyrus y qué se sabe del orden de Fallout 76.

| Carpeta | Contenido |
|---|---|
| `fnv_radio/` | La app: lectores ESM/BSA/BA2, extracción, motor de radio, render, interfaz |
| `docs/` | Documentación en inglés y español |
| `tests/` | Comprobación de reglas |
| `tools/` | Análisis de sonoridad y silencios del audio generado |

## Licencia

Código bajo [licencia MIT](LICENSE). Fallout 3, Fallout: New Vegas, Fallout 4, Fallout 76 y todos sus audios y textos pertenecen a Bethesda Softworks / ZeniMax Media; este proyecto no los incluye ni los redistribuye.

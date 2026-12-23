# Generador de radio de Fallout 3 y New Vegas

[Read in English](README.md)

Genera emisiones infinitas y reproducibles de las radios de **Fallout 3** y **Fallout: New Vegas** a partir de tu propia copia de los juegos. No mezcla canciones al azar: ejecuta la misma lógica de diálogo que usa el motor del juego (saludos, noticias, segmentos, presentaciones, reglas anti-repetición), así que cada emisión suena como la radio del juego.

Emisoras de Fallout: New Vegas:

- **Radio New Vegas**: Mr. New Vegas, noticias que dependen de la partida, presentaciones de canciones, 19 canciones.
- **Black Mountain Radio**: los segmentos de Tabitha, Rhonda y Raúl y 15 canciones country.
- **Mojave Music Radio**: 15 canciones country.

Emisoras de Fallout 3:

- **Galaxy News Radio**: Three Dog, noticias, avisos de interés público, los episodios de Herbert Dashwood y 20 canciones.
- **Enclave Radio**: los discursos y citas del presidente Eden y 8 marchas.
- **Agatha's Station**: Agatha y su violín.

> **No incluye archivos del juego.** El programa los lee de tu instalación de cada juego. Sin relación con Bethesda Softworks ni con Obsidian Entertainment.

## Características

- Interfaz gráfica para Windows: eliges la carpeta de cada juego, extraes una vez y generas todas las emisiones que quieras.
- **Semillas**: la misma semilla con las mismas opciones produce siempre la misma emisión.
- Salida en **WAV**, **MP3 256 kbps VBR** u **Opus 128 kbps VBR**, con escaleta con tiempos (`.txt`).
- Conserva los **niveles originales del juego** (en New Vegas las canciones suenan mucho más bajas que el locutor) o lo normaliza todo a −16 LUFS.
- Opciones: no repetir locuciones dentro de un bloque y, en Radio New Vegas, las frases del perk *Yermo salvaje* y la corrección del bug original de *Big Iron* / *Stars of the Midnight Range*.

## Requisitos

- Windows
- Fallout 3 o Fallout: New Vegas (Steam, GOG…), basta con uno; los DLC son opcionales
- [ffmpeg](https://ffmpeg.org/download.html) con `ffprobe`, en el `PATH` o junto al `.exe`

## Uso

1. Descarga `FNV Radio Generator.exe` desde [Releases](../../releases) y ponlo en una carpeta propia (guarda sus datos a su lado).
2. Ábrelo, comprueba la carpeta de cada juego que tengas (en Steam se detecta sola) y pulsa **Extraer archivos**. Copia a `library/` unos 275 MB de New Vegas y unos 200 MB de Fallout 3, una sola vez.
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

`tests/check_rules.py` simula 5000 bloques de cada emisora y comprueba las reglas de los juegos (necesita `library/` extraída).

## Cómo funciona

- [Cómo funciona Radio New Vegas por dentro](docs/es/como-funciona-radio-new-vegas.md): el grafo de diálogo obtenido por ingeniería inversa, las variables de control, los formatos de archivo y la lista de canciones.
- [Emisoras de New Vegas](docs/es/emisoras.md): todas las emisoras del juego base y los DLC, y cuáles se podrían añadir.
- [Las radios de Fallout 3](docs/es/fallout-3.md): cómo funcionan Galaxy News Radio, Enclave Radio y la emisora de Agatha.

| Carpeta | Contenido |
|---|---|
| `fnv_radio/` | La app: lectores ESM/BSA, extracción, motor de radio, render, interfaz |
| `docs/` | Documentación en inglés y español |
| `tests/` | Comprobación de reglas |
| `tools/` | Análisis de sonoridad y silencios del audio generado |

## Licencia

Código bajo [licencia MIT](LICENSE). Fallout 3, Fallout: New Vegas y todos sus audios y textos pertenecen a Bethesda Softworks / ZeniMax Media; este proyecto no los incluye ni los redistribuye.

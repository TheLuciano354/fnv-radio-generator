# Las radios de Fallout 4 y Fallout 76

[English version](../en/fallout-4-and-76.md)

Estos juegos ya no usan el grafo de diálogo de Fallout 3 y New Vegas. Cada emisora es una quest con **escenas** (`SCEN`): listas de fases que se recorren en orden, saltando las que no cumplen sus condiciones. Una fase puede decir una línea de un topic, poner una canción o arrancar otra escena. Los scripts Papyrus compilados (`.pex`) recuerdan las últimas canciones y noticias. El programa lee y ejecuta todo eso directamente.

## Fallout 4

| Emisora | Quest | Funcionamiento |
|---|---|---|
| **Diamond City Radio** | `RadioDiamondCity` | 3 canciones por bloque (una presentada, otra seguida y otra que Travis despide) y después noticias, un anuncio o el indicativo. No repite las 10 últimas canciones |
| **Classical Radio** | `RadioInstituteQuest` | Una pieza al azar, sin repetir las 15-18 últimas |
| **Radio Freedom** | `MinutemenCentralQuest` | Una frase del locutor y un tema. Los 11 suenan una vez, barajados, antes de volver a empezar |
| **Raider Radio** (Nuka-World) | `DLC04RadioQuest` | Indicativo, aviso, canción presentada y despedida, y noticia si la hay. Las 7 canciones siempre en el mismo orden |

Estado de la partida que usa el programa: recién llegado a la Commonwealth; con la opción **Travis seguro de sí mismo**, tras la misión que le da confianza; en Raider Radio, recién nombrado gran líder. *Rocket 69* y las 5 canciones de Magnolia se desbloquean durante la partida, así que no suenan. Radio Freedom omite los avisos que dicen la hora.

Fallos del juego que corrige la opción **Corregir fallos del juego**:

- Dos presentaciones atribuyen *Mighty Mighty Man* a Tex Beneke.
- Classical Radio: una pieza no tiene script, así que vuelve a sonar la anterior; y la *Lacrimosa* de Mozart apunta a un archivo que no está en el juego (silencio).
- Radio Freedom: el tema 8 apunta a un archivo de prueba inexistente, aunque el tema sí está; y al barajar evita la canción equivocada, de modo que una puede sonar dos veces seguidas.

## Fallout 76

| Emisora | Quest | Funcionamiento |
|---|---|---|
| **Appalachia Radio** | `SQ_RadioAppalachia` | Julie presenta la canción el 50 % de las veces; si no la presenta, la comenta después el 75 % |
| **Classical Radio** | `SQ_RadioClassical` | Solo música |
| **Pirate Radio** | `SQ_RadioPirate` | Turnos de canción, anuncio y serial |
| **The Debunker** | `SDOW_SQ_DebunkerRadio` | 3 canciones y un boletín |

**Qué es seguro y qué no.** Las escenas, las frases, las canciones y las probabilidades de Julie están en los archivos. El orden, no: los scripts del cliente están vacíos porque la elección se hace en los servidores de Bethesda. Solo quedan a la vista las variables que usan: listas de lo que falta por sonar, última pieza emitida y, en Pirate Radio, un orden de tipos cuyo contenido no aparece. Con eso el programa supone:

- que cada pieza suena una vez, barajada, antes de repetirse, y nunca dos veces seguidas;
- que Pirate Radio va en el orden canción → anuncio → serial;
- que The Debunker evita las 2 últimas canciones. Las 3 canciones por turno sí son un dato del juego.

## Audio

| | Formato |
|---|---|
| Canciones | xWMA (`.xwm`) en `sound\fx\mus\…` |
| Voces | `.fuz`: sincronización labial y xWMA juntos |
| Textos | tablas `.strings` / `.ilstrings` / `.dlstrings` de cada idioma |

Todo está en archivos BA2. Las canciones se guardan a más volumen del que suenan: el registro de cada sonido (`SNDR`, campo `BNAM`) dice cuántos dB bajarlas, por ejemplo 12,78 en Diamond City. El programa aplica ese valor. Fallout 76 no tiene voces en español: se oyen en inglés y el texto sale en el idioma del sistema.

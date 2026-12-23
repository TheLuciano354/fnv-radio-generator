# Las radios de Fallout 3

[English version](../en/fallout-3.md)

Fallout 3 usa el mismo sistema de radio que New Vegas (ver [cómo funciona Radio New Vegas](como-funciona-radio-new-vegas.md)): una quest por emisora, topics de tipo Radio que arrancan en `RadioHello`, condiciones, *choices* y result scripts. Los datos salen de `Fallout3.esm` y, si está instalado, de `BrokenSteel.esm`, que añade líneas a Galaxy News Radio. Los otros cuatro DLC no amplían ninguna de estas emisoras.

Los scripts de `RadioGalaxyNewsQuest` y `RadioEnclaveQuest` incluyen comentarios de los desarrolladores que describen el formato, y confirman que **entre varias continuaciones válidas el juego elige al azar**.

| Emisora | Quest | Contenido |
|---|---|---|
| **Galaxy News Radio** | `RadioGalaxyNewsQuest` | Three Dog: unas 550 locuciones, más unas 100 de Broken Steel, y 20 canciones |
| **Enclave Radio** | `RadioEnclaveQuest` | Presidente Eden: 136 locuciones y 8 marchas |
| **Agatha's Station** | `MS17Radio` | Agatha: 15 dedicatorias y 12 piezas de violín |

## Galaxy News Radio

```
Saludo ─┬─ Noticias → una noticia (varias frases) → Cierre ─┬────────────────────────────┐
        │                                                   └─ Aviso de interés público ─┤
        └─ Episodio de Herbert "Temerario" Dashwood ─────────────────────────────────────┴→ 3 canciones → Saludo
```

- **Siempre 3 canciones por bloque.** Three Dog puede presentar cualquiera de las dos primeras de forma específica («Es Roy Brown cantando sobre…»).
- No se repite ninguna de las 4 últimas canciones. **Bug original:** una de las entradas de *Anything Goes* (`RadioGNRMusic2`) comprueba el número de otra canción, así que esa puede repetirse antes y suena algo menos que las demás.
- Las noticias son de tres clases: genéricas, sobre el padre del protagonista y sobre lo que hace el jugador (misiones completadas, karma y nivel). El programa usa el estado inicial, recién salido del Refugio 101: suenan 193 locuciones distintas, y no las que comentan misiones ya completadas.
- Los cuatro episodios de Dashwood suenan en orden.

## Enclave Radio

Encadena música, citas, identificaciones y discursos en cualquier orden. Cada bloque termina siempre con **un discurso completo** del presidente Eden y su despedida. No se repite ninguna de las 3 últimas marchas. De los 9 discursos, 6 están disponibles al principio de la partida.

## Agatha's Station

Una dedicatoria y una pieza de violín, sin repetir la última de cada una.

## Audio

| | Formato |
|---|---|
| Canciones | MP3, `Fallout - Sound.bsa` → `sound\songs\radio\{licensed,enclave,violin}` |
| Voces | Ogg Vorbis, `Fallout - Voices.bsa` y `BrokenSteel - Main.bsa` |

A diferencia de New Vegas, aquí **canciones y voces tienen un volumen parecido** (unos −17 LUFS de media).

## Otras señales

No incluidas: megafonía del Refugio 101, radiobalizas, frecuencias de emergencia, la gramola de la casa del jugador y los mensajes de Operation: Anchorage, The Pitt y Mothership Zeta. Son bucles cortos o emisiones ligadas a una misión.

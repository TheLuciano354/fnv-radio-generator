# The Fallout 3 radio stations

[Versión en español](../es/fallout-3.md)

Fallout 3 uses the same radio system as New Vegas (see [how Radio New Vegas works](how-radio-new-vegas-works.md)): one quest per station, Radio topics that start at `RadioHello`, conditions, *choices* and result scripts. The data comes from `Fallout3.esm` and, when installed, `BrokenSteel.esm`, which adds lines to Galaxy News Radio. The other four DLCs don't extend any of these stations.

The `RadioGalaxyNewsQuest` and `RadioEnclaveQuest` scripts contain developer comments describing the format, and they confirm that **the game picks at random among several valid continuations**.

| Station | Quest | Content |
|---|---|---|
| **Galaxy News Radio** | `RadioGalaxyNewsQuest` | Three Dog: about 550 spoken lines, plus about 100 from Broken Steel, and 20 songs |
| **Enclave Radio** | `RadioEnclaveQuest` | President Eden: 136 spoken lines and 8 marches |
| **Agatha's Station** | `MS17Radio` | Agatha: 15 dedications and 12 violin pieces |

## Galaxy News Radio

```
Greeting ─┬─ News → one story (several lines) → Outro ─┬───────────────────────────────┐
          │                                            └─ Public service announcement ─┤
          └─ Herbert "Daring" Dashwood episode ────────────────────────────────────────┴→ 3 songs → Greeting
```

- **Always 3 songs per block.** Three Dog may introduce either of the first two by name.
- None of the last 4 songs repeats. **Vanilla bug:** one of the *Anything Goes* entries (`RadioGNRMusic2`) checks another song's number, so that song can repeat sooner and plays slightly less than the rest.
- There are three kinds of news: generic, about the player's father, and about what the player does (completed quests, karma and level). The program uses the starting state, just out of Vault 101: 193 different lines play, but not the ones about quests already completed.
- The four Dashwood episodes play in order.

## Enclave Radio

It chains music, quotes, station IDs and speeches in any order. Every block ends with **one full speech** by President Eden and his sign-off. None of the last 3 marches repeats. 6 of the 9 speeches are available at the start of the game.

## Agatha's Station

One dedication and one violin piece, never the same as the last one.

## Audio

| | Format |
|---|---|
| Songs | MP3, `Fallout - Sound.bsa` → `sound\songs\radio\{licensed,enclave,violin}` |
| Voices | Ogg Vorbis, `Fallout - Voices.bsa` and `BrokenSteel - Main.bsa` |

Unlike New Vegas, **songs and voices have a similar level** here (about −17 LUFS on average).

## Other signals

Not included: the Vault 101 PA system, beacons, emergency frequencies, the jukebox in the player's house and the messages from Operation: Anchorage, The Pitt and Mothership Zeta. They are short loops or broadcasts tied to a quest.

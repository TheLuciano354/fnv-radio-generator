# The Fallout 4 and Fallout 76 radio stations

[Versión en español](../es/fallout-4-y-76.md)

These games no longer use the dialogue graph of Fallout 3 and New Vegas. Each station is a quest with **scenes** (`SCEN`): lists of phases that run in order, skipping the ones whose conditions aren't met. A phase can say a line of a topic, play a song or start another scene. Compiled Papyrus scripts (`.pex`) remember the last songs and news. The program reads and runs all of that directly.

## Fallout 4

| Station | Quest | How it works |
|---|---|---|
| **Diamond City Radio** | `RadioDiamondCity` | 3 songs per block (one introduced, one straight after it and one back-announced by Travis), then news, an ad or the station ID. The last 10 songs can't repeat |
| **Classical Radio** | `RadioInstituteQuest` | One random piece, never one of the last 15-18 |
| **Radio Freedom** | `MinutemenCentralQuest` | One announcer line and one tune. All 11 play once, shuffled, before starting over |
| **Raider Radio** (Nuka-World) | `DLC04RadioQuest` | Station ID, announcement, song with intro and outro, and a news story if there is one. The 7 songs always play in the same order |

Game state used by the program: just arrived in the Commonwealth; with the **Travis seguro de sí mismo** (confident Travis) option, after the quest that gives him confidence; for Raider Radio, just made Overboss. *Rocket 69* and Magnolia's 5 songs are unlocked during the game, so they don't play. Radio Freedom leaves out the lines that tell the time.

Game bugs fixed by the **Corregir fallos del juego** (fix game bugs) option:

- Two intros credit *Mighty Mighty Man* to Tex Beneke.
- Classical Radio: one piece has no script, so the previous one plays again; and Mozart's *Lacrimosa* points to a file that isn't in the game (silence).
- Radio Freedom: tune 8 points to a test file that doesn't exist, although the tune is there; and the shuffle avoids the wrong song, so one may play twice in a row.

## Fallout 76

| Station | Quest | How it works |
|---|---|---|
| **Appalachia Radio** | `SQ_RadioAppalachia` | Julie introduces the song 50% of the time; if she doesn't, she talks about it afterwards 75% of the time |
| **Classical Radio** | `SQ_RadioClassical` | Music only |
| **Pirate Radio** | `SQ_RadioPirate` | Turns of song, ad and serial |
| **The Debunker** | `SDOW_SQ_DebunkerRadio` | 3 songs and a report |

**What is certain and what isn't.** The scenes, lines, songs and Julie's chances are in the files. The order isn't: the client's scripts are empty because the choice is made on Bethesda's servers. Only the variables they use are visible: lists of what is left to play, the last piece played and, for Pirate Radio, an order of types whose contents don't appear. From that, the program assumes:

- that every piece plays once, shuffled, before any repeats, and never twice in a row;
- that Pirate Radio goes song → ad → serial;
- that The Debunker avoids the last 2 songs. The 3 songs per turn are in the game's data.

## Audio

| | Format |
|---|---|
| Songs | xWMA (`.xwm`) in `sound\fx\mus\…` |
| Voices | `.fuz`: lip sync data and xWMA together |
| Texts | `.strings` / `.ilstrings` / `.dlstrings` tables for each language |

Everything is in BA2 archives. Songs are stored louder than they sound: each sound record (`SNDR`, field `BNAM`) says how many dB to lower them, for example 12.78 in Diamond City. The program applies that value.

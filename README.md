# Fallout Radio Generator

[Leer en español](README.es.md)

Generates endless, reproducible broadcasts of the **Fallout 3**, **Fallout: New Vegas**, **Fallout 4** and **Fallout 76** radio stations from your own copy of the games. It doesn't shuffle songs: it runs the same dialogue logic the game engine uses (greetings, news, segments, song intros, no-repeat rules), so every broadcast sounds like the in-game radio.

Fallout: New Vegas stations:

- **Radio New Vegas**: Mr. New Vegas, news that depends on the game state, song intros, 19 songs.
- **Black Mountain Radio**: Tabitha, Rhonda and Raul's segments and 15 country songs.
- **Mojave Music Radio**: 15 country songs.
- **Mysterious Broadcast** (needs the Old World Blues DLC): 10 jazz and blues pieces.

Fallout 3 stations:

- **Galaxy News Radio**: Three Dog, news, public service announcements, the Herbert Dashwood episodes and 20 songs.
- **Enclave Radio**: President Eden's speeches and quotes and 8 marches.
- **Agatha's Station**: Agatha and her violin.

Fallout 4 stations (voices in your game's language):

- **Diamond City Radio**: Travis, news, ads and 41 songs (6 are unlocked by playing and are left out), with the nervous Travis of the beginning or, as an option, the confident one.
- **Classical Radio**: 28 classical pieces.
- **Radio Freedom**: the Minutemen and their 11 tunes.
- **Raider Radio** (needs the Nuka-World DLC): Red Eye, his news and his 7 songs.

Fallout 76 stations:

- **Appalachia Radio**: Julie and 49 songs.
- **Classical Radio**: 59 classical pieces.
- **Pirate Radio**: 41 songs, 28 ads and 30 serial episodes.
- **The Debunker**: Remington Goodwin, his news and 16 tunes.

> In Fallout 76 the order is decided by Bethesda's servers and isn't in the game's files: that part is a reconstruction ([details](docs/en/fallout-4-and-76.md)).

> **No game files are included.** The program reads them from your installation of each game. Not affiliated with Bethesda Softworks or Obsidian Entertainment.

## Features

- Windows GUI: pick each game's folder, extract once, generate as many broadcasts as you want.
- **Seeds**: the same seed with the same options always produces the same broadcast.
- Output to **WAV**, **MP3 256 kbps VBR** or **Opus 128 kbps VBR**, plus a timestamped tracklist (`.txt`).
- Keeps the **original game levels** (in New Vegas songs are much quieter than the host) or normalizes everything to −16 LUFS.
- Options: no repeated lines within a block and, for Radio New Vegas, *Wild Wasteland* perk lines and a fix for the vanilla *Big Iron* / *Stars of the Midnight Range* bug. A few bugs of Fallout 4 are fixed too.
- **Don't repeat songs** (**No repetir canciones hasta que suenen todas**, off by default): instead of the game's own rules, all the station's songs are shuffled, each plays once, and then they are shuffled again. The host never introduces a song and plays another: when none of the songs left has an introduction, it plays without one.
- **Host** (**Locutor**, on by default): turn it off to leave only the music, with no hosts, news, speeches, ads or serials. With the same seed the songs and their order don't change.

## Requirements

- Windows
- Any of the four games in its PC version (Steam, GOG…), one is enough; DLCs are optional
- [ffmpeg](https://ffmpeg.org/download.html) with `ffprobe`, either on the `PATH` or next to the `.exe`

## Usage

1. Download `FNV Radio Generator.exe` from [Releases](../../releases) and put it in its own folder (it stores its data next to itself).
2. Open it, check the folder of each game you own (detected automatically for Steam) and click **Extraer archivos** (extract files). It copies about 275 MB from New Vegas, 200 MB from Fallout 3, 175 MB from Fallout 4 and 400 MB from Fallout 76 to `library/`, only once.
3. Choose a station, a seed (or **New seed**), the length, the options and the format.
4. **Preview** shows the tracklist; **Generate radio** writes the audio to the output folder.

Notes:

- The length is a minimum: the broadcast ends when a block finishes or after the first song that reaches it.
- Subtitles in the tracklist come from your game's language.
- The news uses the game's starting state (early-game stories).

## Running from source

Needs Python 3.10+ (standard library only, tkinter included).

```bash
python -m fnv_radio
```

To build the `.exe` yourself run `build.bat`, which creates a virtual environment with PyInstaller and leaves `FNV Radio Generator.exe` in the project folder. Pushing a `v*` tag builds it on GitHub Actions and attaches it to a release.

`tests/check_rules.py` simulates 5000 blocks of each station and checks the games' rules (needs an extracted `library/`). `tests/check_rounds.py` checks the options for not repeating songs and removing the host.

## How it works

- [How Radio New Vegas works under the hood](docs/en/how-radio-new-vegas-works.md): the reverse-engineered dialogue graph, control variables, file formats and song list.
- [New Vegas radio stations](docs/en/stations.md): every station in the base game and DLCs, and which ones could be added.
- [The Fallout 3 radio stations](docs/en/fallout-3.md): how Galaxy News Radio, Enclave Radio and Agatha's Station work.
- [The Fallout 4 and 76 radio stations](docs/en/fallout-4-and-76.md): scenes, Papyrus scripts and what is known about the order in Fallout 76.

| Folder | Contents |
|---|---|
| `fnv_radio/` | The app: ESM/BSA/BA2 readers, extraction, radio engine, renderer, GUI |
| `docs/` | Documentation in English and Spanish |
| `tests/` | Rule checks |
| `tools/` | Loudness and silence analysis of generated audio |

## License

Code under the [MIT License](LICENSE). Fallout 3, Fallout: New Vegas, Fallout 4, Fallout 76 and all their audio and text belong to Bethesda Softworks / ZeniMax Media; this project neither includes nor redistributes them.

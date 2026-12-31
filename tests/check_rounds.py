"""Check the two options that are not in the games: rounds without repeated songs, and no host.

Run from the project folder after extracting the library:
    python tests/check_rounds.py
"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from fnv_radio.engine import GameProfile, station_for  # noqa: E402
from fnv_radio.extract import load_library, load_station  # noqa: E402
from fnv_radio.render import build_timeline  # noqa: E402
from fnv_radio.stations import STATIONS  # noqa: E402

ROUNDS = 60
MINUTES = 1440


def songs_of(station, count):
    """(song, was it introduced by name) of the next songs, and the introductions that were wrong."""
    out, wrong = [], 0
    while len(out) < count:
        promised = None
        for line in station.conversation():
            if "song" in line:
                song = station.song_file(line)
                wrong += promised is not None and promised != song
                out.append((song, promised is not None))
                promised = None
            elif line["voice"] and station.no_repeat:
                value = station._announced(line)
                promised = station._song_of[value] if value else promised
        wrong += promised is not None  # introduced and never played
    return out, wrong


def check(data, seed, fix_bugs, travis):
    state = {**data.get("profile", {}), **(data.get("travis", {}) if travis else {})}
    new = lambda **k: station_for(data, GameProfile(state), seed=seed, fix_bugs=fix_bugs, **k)
    usual = {s for s, _ in songs_of(new(), 3000)[0]}
    size = len(usual)
    songs, wrong = songs_of(new(no_repeat=True), size * ROUNDS)
    if wrong:
        yield f"{wrong} songs were not the one introduced"
    rounds = [[s for s, _ in songs[i * size:(i + 1) * size]] for i in range(ROUNDS)]
    bad = sum(set(r) != usual for r in rounds)
    if bad:
        yield f"{bad} of {ROUNDS} rounds don't have each of the {size} songs once"
    if any(a[-1] == b[0] for a, b in zip(rounds, rounds[1:])):
        yield "a round starts with the last song of the previous one"
    if len(set(map(tuple, rounds))) < ROUNDS * 0.9:
        yield "the rounds are not random"
    if len({r[0] for r in rounds}) < min(size, 10) / 2:
        yield "the rounds always start with the same songs"
    print(f"   seed {seed}: {size} songs per round, "
          f"{100 * sum(i for _, i in songs) / len(songs):.0f}% introduced by name")


def check_host(data, library, no_repeat):
    make = lambda minutes, host: build_timeline(data, library, None, 7, minutes, host=host, no_repeat=no_repeat)
    everything, music = make(MINUTES * 3, True), make(MINUTES, False)
    if any(i["kind"] != "song" for i in music):
        yield "someone speaks without the host"
    songs = [i["file"] for i in everything if i["kind"] == "song"]
    n = min(len(songs), len(music))
    if [i["file"] for i in music[:n]] != songs[:n]:
        yield "without the host the songs are different"
    blocks = [i["block"] for i in music]
    if blocks[0] != 1 or any(b - a > 1 for a, b in zip(blocks, blocks[1:])):
        yield "blocks are not numbered in order"


def main():
    path = os.path.join(ROOT, "library")
    library = load_library(path)
    failed = False
    for sid in library["stations"]:
        data = load_station(path, sid)
        print(data["name"])
        errors = [e for seed in (1, 1534, 3080072351) for fix in (True, False) for travis in {False, "travis" in data}
                  for e in check(data, seed, fix, travis)]
        errors += [e for r in (False, True) for e in check_host(data, library, r)]
        if STATIONS[sid].host != any(l.get("voice") for lines in data["topics"].values() for l in lines):
            errors.append("the host option is wrong for this station")
        for e in errors:
            print("  !", e)
        failed |= bool(errors)
    print("FAILED" if failed else "ok")
    return failed


if __name__ == "__main__":
    sys.exit(main())

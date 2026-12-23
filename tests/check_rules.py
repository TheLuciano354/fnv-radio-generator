"""Simulate many blocks of each station and check they follow the rules found in the ESMs.

Run from the project folder after extracting the library:
    python tests/check_rules.py
"""
import collections
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from fnv_radio.engine import GameProfile, RadioStation  # noqa: E402
from fnv_radio.extract import load_library, load_station  # noqa: E402

BLOCKS = 5000


def check_rnv(topics, songs, history):
    if topics[0] != "RadioHello":
        yield f"starts with {topics[0]}"
    if topics.count("RNVNewsStory") != 2:
        yield f"{topics.count('RNVNewsStory')} news stories"
    intro = next((t for t in topics if t.startswith("RNVMusicIntro")), None)
    if len(songs) != {"RNVMusicIntroGeneric": 3, "RNVMusicIntroSpecific": 1}.get(intro):
        yield f"{intro} but {len(songs)} songs"


def check_gnr(topics, songs, history):
    if topics[0] != "RadioHello":
        yield f"starts with {topics[0]}"
    if len(songs) != 3:
        yield f"{len(songs)} songs"
    if "RadioGNRMusicIntroGeneric" not in topics:
        yield "no music intro"
    if topics.count("RadioGNRDashwoodLeadIn") > 1:
        yield "two Dashwood episodes"


def check_enc(topics, songs, history):
    if topics[-2:] != ["RadioEnclaveSpeechGoodbye", "RadioGoodbye"]:
        yield f"ends with {topics[-2:]}"
    if len({t for t in topics if t.startswith("RadioEnclaveSpeech") and t[18:19].isdigit()}) != 1:
        yield "not exactly one speech"


def check_aga(topics, songs, history):
    if topics != ["RadioHello", "MS17RadioViolinMusic"]:
        yield f"unexpected block {topics}"


# station -> (rules of a block, how many of the last songs can't play again)
RULES = {
    "rnv": (check_rnv, 3),
    "bm": (lambda *a: (), 3),
    "mmr": (lambda *a: (), 3),
    # The game remembers 4 songs, but one "Anything Goes" entry checks another song's number.
    "gnr": (check_gnr, 2),
    "enc": (check_enc, 3),
    "aga": (check_aga, 1),
}


def main():
    library = os.path.join(ROOT, "library")
    failed = False
    for sid in load_library(library)["stations"]:
        data = load_station(library, sid)
        rules, memory = RULES[sid]
        topic = {l["formid"]: t for t, lines in data["topics"].items() for l in lines}
        station = RadioStation(data, GameProfile(data.get("profile")), seed=1)
        history, errors, per_block = [], [], collections.Counter()
        for b in range(BLOCKS):
            lines = list(station.conversation())
            songs = [l for l in lines if "song" in l]
            errors += [f"block {b}: {e}" for e in rules([topic[l["formid"]] for l in lines], songs, history)]
            for s in songs:
                if s["song"] in history[-memory:] and sid != "rnv" or s["formid"] in history[-memory:]:
                    errors.append(f"block {b}: {s['song']} repeated within {memory} songs")
                history.append(s["formid"] if sid == "rnv" else s["song"])
            per_block[len(songs)] += 1
        print(f"{data['name']}: {BLOCKS} blocks, {len(errors)} rule violations, "
              f"songs per block: {dict(sorted(per_block.items())[:6])}")
        for e in errors[:5]:
            print("  !", e)
        failed |= bool(errors)
    return failed


if __name__ == "__main__":
    sys.exit(main())

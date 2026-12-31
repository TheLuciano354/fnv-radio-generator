"""Radio engine: walks a station's dialogue graph the way the game does.

Conditions decide which lines are valid, result scripts update the quest
variables, and when no choice is left the conversation ends and the station
starts again at RadioHello.

The stations of Fallout 4 and 76 have scenes instead of choices: see SceneStation.
"""
import operator
import random
import re

OPS = {"==": operator.eq, "!=": operator.ne, ">": operator.gt,
       ">=": operator.ge, "<": operator.lt, "<=": operator.le}
START_TOPIC = "RadioHello"
SET_RE = re.compile(r"set\s+(?:\w+\.)?(\w+)\s+to\s+(.+?);?\s*$", re.I)
SAFE_EXPR = re.compile(r"^[\d.\s+\-*/()]+$")
# Quest variables that hold the number of the song the host has just introduced, or the next one.
SONG_VARS = {"nLastIntro", "SongIntro", "CurrentSong", "NextSong"}
NUMBER_RE = re.compile(r"^\d+$")


class GameProfile:
    """State of the player's game. Anything not listed counts as 0 / not done / alive."""

    def __init__(self, values=None, perks=()):
        self.values = dict(values or {})
        self.perks = set(perks)

    def get(self, function, args):
        if function == "HasPerk":
            return 1.0 if args in self.perks else 0.0
        return float(self.values.get(f"{function}({args})", self.values.get(args, 0.0)))


class RadioStation:
    def __init__(self, data, profile=None, seed=None, fix_bugs=True, avoid_repeated_lines=True,
                 no_repeat=False):
        self.quest = data["quest"]
        self.topics = data["topics"]
        self.vars = {name: 0.0 for name in data["quest_variables"].values()}
        self.profile = profile or GameProfile()
        self.rng = random.Random(seed)
        self.fix_bugs = fix_bugs
        # Not in the game: don't repeat a spoken line inside one conversation.
        self.avoid_repeated_lines = avoid_repeated_lines
        self._said = set()
        # Not in the game either: every song plays once, in random order, before any plays again.
        self.no_repeat = no_repeat
        if no_repeat:
            self._used = set()     # songs of the current round
            self._recent = []      # the last few, so that a round doesn't start with them
            self._promised = None  # the one the host has just introduced
            self._find_songs()

    # -- conditions -------------------------------------------------------
    def _value(self, cond):
        args = cond["args"]
        if cond["function"] == "GetQuestVariable" and args.startswith(self.quest + "."):
            return self.vars.get(args.split(".", 1)[1], 0.0)
        return self.profile.get(cond["function"], args)

    def _check(self, cond):
        value = cond["value"]
        if isinstance(value, str):  # compared with a global variable
            value = self.profile.get("GetGlobalValue", value)
        return OPS[cond["op"]](self._value(cond), value)

    def valid(self, line):
        # A condition flagged OR is grouped with the next one; groups are ANDed.
        group = []
        for cond in line["conditions"]:
            group.append(self._check(cond))
            if not cond["or"]:
                if not any(group):
                    return False
                group = []
        return not group or any(group)

    # -- selection --------------------------------------------------------
    def candidates(self, topic):
        lines = [l for l in self.topics.get(topic, []) if self.valid(l)]
        if self.no_repeat:
            lines = [l for l in lines if self._fits(l)] or lines
        if self.avoid_repeated_lines:
            fresh = [l for l in lines if "song" in l or l["formid"] not in self._said]
            lines = fresh or lines
        return lines

    def pick(self, topic):
        lines = self.candidates(topic)
        if not lines:
            return None
        return self.rng.choice(lines) if "Random" in lines[0]["flags"] else lines[0]

    def run_script(self, script):
        for stmt in script.splitlines():
            stmt = stmt.split(";", 1)[0].strip()
            m = SET_RE.match(stmt)
            if not m or m.group(1) not in self.vars:
                continue
            expr = re.sub(r"[A-Za-z_][\w.]*",
                          lambda t: str(self.vars.get(t.group(0).rsplit(".", 1)[-1], 0.0)), m.group(2))
            if SAFE_EXPR.match(expr):
                self.vars[m.group(1)] = float(eval(expr, {"__builtins__": {}}))

    # -- rounds of songs --------------------------------------------------
    def _find_songs(self):
        self._line_of = {}  # song -> a line that plays it
        self._song_of = {}  # value of a SONG_VARS variable -> song
        for lines in self.topics.values():
            for line in lines:
                if "song" not in line or not self._possible(line):
                    continue
                self._line_of.setdefault(self.song_file(line), line)
                value = self._song_value(line["conditions"])
                if value:
                    self._song_of[value] = self.song_file(line)
        self._set_songs(self._line_of)

    def _set_songs(self, songs):
        self._songs = dict.fromkeys(songs)  # ordered: the random choice depends on it
        self._memory = min(4, len(self._songs) // 2)

    def _possible(self, line):
        """Could the line play at some point, with this state of the game?"""
        group = []
        for cond in line["conditions"]:
            changes = cond["function"] in ("GetRandomPercent", "PhasePlayed") or \
                cond["function"] == "GetQuestVariable" and cond["args"].startswith(self.quest + ".")
            group.append(changes or self._check(cond))
            if not cond["or"]:
                if not any(group):
                    return False
                group = []
        return not group or any(group)

    @staticmethod
    def _song_value(conditions):
        """Number of the song these conditions ask for, or None."""
        for c in conditions:
            if c["function"] == "GetQuestVariable" and c["args"].split(".", 1)[-1] in SONG_VARS \
                    and c["op"] == "==" and c["value"]:
                return int(c["value"])
        return None

    def _announced(self, line):
        """Number of the song a line commits the station to, or None."""
        value = None
        for stmt in self.script_of(line).splitlines():
            m = SET_RE.match(stmt.split(";", 1)[0].strip())
            if m and m.group(1) in SONG_VARS and NUMBER_RE.match(m.group(2)):
                value = int(m.group(2)) or None
        return value

    def _free(self, song):
        return song in self._songs and song not in self._used and song not in self._recent

    def _free_songs(self):
        return [s for s in self._songs if self._free(s)]

    def _mark(self, song):
        self._used.add(song)
        self._recent = (self._recent + [song])[-self._memory:] if self._memory else []
        if len(self._used) >= len(self._songs):
            self._used.clear()

    def _fits(self, line):
        """Does the line play, or introduce, a song still to come in this round?"""
        if "song" in line:
            return self._free(self.song_file(line))
        value = self._announced(line)
        return value is None or self._free(self._song_of.get(value))

    def _air(self, line):
        """What is heard of a line: when the game leads to a song that has already played, another
        one takes its place and the host doesn't introduce it (None)."""
        if not self.no_repeat:
            return line
        if "song" not in line:
            value = self._announced(line)
            if value is None:
                return line
            song = self._song_of.get(value)
            self._promised = song if self._free(song) else None
            return line if self._promised else None
        song = self._promised or self.song_file(line)
        self._promised = None
        if not self._free(song):
            song = self.rng.choice(self._free_songs())
        self._mark(song)
        return line if song == self.song_file(line) else {**self._line_of[song], "formid": line["formid"]}

    # -- playback ---------------------------------------------------------
    def conversation(self):
        """Yield the lines of one conversation (one radio block)."""
        self._said.clear()
        self._promised = None
        line = self.pick(START_TOPIC)
        while line:
            self._said.add(line["formid"])
            heard = self._air(line)
            if heard:
                yield heard
            self.run_script(line["script"])
            options = [t for t in line["choices"] if self.candidates(t)]
            if self.no_repeat:
                options = [t for t in options if any(map(self._fits, self.candidates(t)))] or options
            line = self.pick(self.rng.choice(options)) if options else None

    def script_of(self, line):
        return line["script_fixed"] if self.fix_bugs and "script_fixed" in line else line["script"]

    def song_file(self, line):
        return line.get("song_fixed") if self.fix_bugs and "song_fixed" in line else line["song"]


class SceneStation(RadioStation):
    """Fallout 4 and 76: a scene is a list of phases, and each one whose conditions are met may
    say a line, play a song, start another scene or draw the next piece from a bag.

    A block goes from the station's first scene until something starts it again.
    """

    def __init__(self, data, *args, **kwargs):
        super().__init__(data, *args, **kwargs)
        self.vars.update({k: float(v) for k, v in data["initial"].items()})
        self.scenes = data["scenes"]
        self.start = data["start"]
        self.bags = {name: {**bag, "left": [], "last": []} for name, bag in data["bags"].items()}
        # lines with something wrong, and what replaces them
        skip = "wrong" if self.fix_bugs else "fixed_only"
        self.topics = {t: [l for l in lines if not l.get(skip)] for t, lines in self.topics.items()}
        self._at = 0
        self._played = set()  # phases of the current scene that were heard
        if self.no_repeat:
            self._find_scene_songs()

    def _value(self, cond):
        if cond["function"] == "GetRandomPercent":
            return float(self.rng.choice(range(100)))
        if cond["function"] == "PhasePlayed":
            return float(int(cond["args"]) in self._played)
        return super()._value(cond)

    # -- rounds of songs --------------------------------------------------
    def _find_songs(self):
        pass  # the scenes are not there yet: see _find_scene_songs

    def _find_scene_songs(self):
        super()._find_songs()
        self._gates = {}     # scene -> numbers of the songs it can play
        self._choosers = {}  # scene that starts the scene of each song -> their numbers
        for name, scene in self.scenes.items():
            for phase in scene["phases"]:
                value = self._song_value(phase["conditions"])
                for step in phase["steps"] if value else ():
                    song = self._scene_song(step["scene"]) if "scene" in step else self._topic_song(step.get("topic"))
                    if song:
                        self._song_of[value] = song
                        (self._choosers if "scene" in step else self._gates).setdefault(name, []).append(value)
        for lines in self.topics.values():
            for line in lines:
                value = self._song_value(line["conditions"])
                if value and line.get("scene"):
                    self._song_of[value] = self._scene_song(line["scene"])
        # topics that decide the next song, and the songs that this state of the game lets them choose
        self._deciders, chosen = set(), []
        for topic, lines in self.topics.items():
            values = [v for v in (self._announced(l) for l in lines if self._possible(l)) if v]
            chosen += [self._song_of[v] for v in values if v in self._song_of]
            if values:
                self._deciders.add(topic)
        # what each item of a bag of songs plays; the ones without a song count as one more
        self._bag_songs = {}
        for name, bag in self.bags.items():
            songs = [self._scene_song(i) if isinstance(i, str) else self._song_of.get(i) for i in bag["items"]]
            if any(songs):
                self._bag_songs[name] = [s or i for s, i in zip(songs, bag["items"])]
        self._set_songs([s for songs in self._bag_songs.values() for s in songs]
                        or chosen or self._song_of.values())

    def _topic_song(self, topic):
        return next((self.song_file(l) for l in self.topics.get(topic, [])
                     if "song" in l and self._possible(l)), None)

    def _scene_song(self, name):
        steps = (s for p in self.scenes[name]["phases"] for s in p["steps"] if "topic" in s)
        return next(filter(None, (self._topic_song(s["topic"]) for s in steps)), None)

    def _choose(self, values):
        """Set the song variable to one of the songs still to come, if there is any among them."""
        var = next(v for v in SONG_VARS if v in self.vars)
        options = [v for v in values if self._free(self._song_of[v])] or \
            ([] if int(self.vars[var]) in values else values)
        if options:
            self.vars[var] = float(self.rng.choice(options))

    def draw(self, name):
        """Next item of a bag: one of each in random order, or any but the last few."""
        bag = self.bags[name]
        items = bag["items"]
        if self.no_repeat and name in self._bag_songs:
            songs = self._bag_songs[name]
            i = self.rng.choice([i for i, s in enumerate(songs) if self._free(s) and songs.index(s) == i])
            if songs[i] not in self._line_of:  # no song: nothing else will count it
                self._mark(songs[i])
            return items[i]
        if "recent" in bag:
            choices = [i for i in range(len(items)) if i not in bag["last"]]
            i = self.rng.choice(choices)
            bag["last"] = ([i] + bag["last"])[:bag["recent"]]
        else:
            choices = bag["left"]
            if not choices:  # refilled: the first one can't be the last one that played
                bag["left"] = choices = list(range(len(items)))
                offset = bag.get("guard_fixed", bag["guard"]) if self.fix_bugs else bag["guard"]
                guard = bag["last"][0] + offset if bag["last"] else -1
                i = self.rng.choice([i for i in choices if i != guard])
            else:
                i = self.rng.choice(choices)
            choices.remove(i)
            bag["last"] = [i]
        return items[i]

    def _scene(self, name, at=0):
        """Yield the lines of a scene; returns the (scene, phase) it starts, or None."""
        scene = self.scenes[name]
        target = None
        self._played = set()
        self.run_script(scene["begin"])
        if self.no_repeat and name in self._choosers:
            self._choose(self._choosers[name])
        for i, phase in enumerate(scene["phases"][at:], at):
            if not self.valid(phase):
                continue
            self.run_script(phase["begin"])
            for step in phase["steps"]:
                if "draw" in step:
                    item = self.draw(step["draw"])
                    if isinstance(item, str):
                        yield from self._scene(item)
                    else:
                        self.vars[step["draw"]] = float(item)
                elif "play" in step:
                    yield from self._scene(step["play"])
                elif "scene" in step:
                    if self.valid(step):
                        target = step["scene"], step["phase"]
                else:
                    line = self.pick(step["topic"])
                    if line:
                        self._said.add(line["formid"])
                        self._played.add(i)
                        heard = self._air(line)
                        if heard:
                            yield heard
                        self.run_script(self.script_of(line))
                        if line.get("scene"):
                            target = line["scene"], 0
                    if self.no_repeat and step["topic"] in self._deciders and name in self._gates \
                            and not (line and self._fits(line)):
                        self._choose(self._gates[name])
                if target:
                    break
            self.run_script(phase["end"])
            if target:
                break
        self.run_script(scene["end"])
        return target

    def conversation(self):
        self._said.clear()
        self._promised = None
        target = self.start, self._at
        while target:
            target = yield from self._scene(*target)
            if target and target[0] == self.start:
                break
        self._at = target[1] if target else 0


def station_for(data, *args, **kwargs):
    return (SceneStation if "scenes" in data else RadioStation)(data, *args, **kwargs)

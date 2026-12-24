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
    def __init__(self, data, profile=None, seed=None, fix_bugs=True, avoid_repeated_lines=True):
        self.quest = data["quest"]
        self.topics = data["topics"]
        self.vars = {name: 0.0 for name in data["quest_variables"].values()}
        self.profile = profile or GameProfile()
        self.rng = random.Random(seed)
        self.fix_bugs = fix_bugs
        # Not in the game: don't repeat a spoken line inside one conversation.
        self.avoid_repeated_lines = avoid_repeated_lines
        self._said = set()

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

    # -- playback ---------------------------------------------------------
    def conversation(self):
        """Yield the lines of one conversation (one radio block)."""
        self._said.clear()
        line = self.pick(START_TOPIC)
        while line:
            self._said.add(line["formid"])
            yield line
            self.run_script(line["script"])
            options = [t for t in line["choices"] if self.candidates(t)]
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

    def _value(self, cond):
        if cond["function"] == "GetRandomPercent":
            return float(self.rng.choice(range(100)))
        if cond["function"] == "PhasePlayed":
            return float(int(cond["args"]) in self._played)
        return super()._value(cond)

    def draw(self, name):
        """Next item of a bag: one of each in random order, or any but the last few."""
        bag = self.bags[name]
        items = bag["items"]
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
                        yield line
                        self.run_script(self.script_of(line))
                        if line.get("scene"):
                            target = line["scene"], 0
                if target:
                    break
            self.run_script(phase["end"])
            if target:
                break
        self.run_script(scene["end"])
        return target

    def conversation(self):
        self._said.clear()
        target = self.start, self._at
        while target:
            target = yield from self._scene(*target)
            if target and target[0] == self.start:
                break
        self._at = target[1] if target else 0


def station_for(data, *args, **kwargs):
    return (SceneStation if "scenes" in data else RadioStation)(data, *args, **kwargs)

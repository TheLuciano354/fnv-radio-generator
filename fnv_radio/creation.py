"""Reader for the games of the Creation Engine: Fallout 4 and Fallout 76.

Their stations are not a dialogue graph like the older ones: a quest has scenes, a scene has
phases, and each phase may play a random line of a topic, a song, or start another scene.
Compiled scripts (.pex) attached to lines and phases remember which songs played last.
Everything is turned into the same JSON the engine already uses, plus "scenes" and "bags".
"""
import collections
import glob
import locale
import mmap
import os
import re
import struct
import zlib

from .esm import COMPRESSED, parse_subs, read_masters

OPS = ["==", "!=", ">", ">=", "<", "<="]
INFO_FLAGS = {0x02: "Random", 0x04: "SayOnce", 0x20: "RandomEnd"}
FUNCS = {
    46: "GetDead", 77: "GetRandomPercent", 58: "GetStage", 59: "GetStageDone", 70: "GetIsSex", 74: "GetGlobalValue",
    84: "GetDeadCount", 359: "GetInCurrentLocation", 543: "GetQuestRunning", 546: "GetQuestCompleted", 629: "GetVMQuestVariable",
}
SCENE_ACTION_COMPLETE = 550
ACT_START_SCENE, ACT_RADIO, ACT_DIALOGUE = 4, 6, 0
GROUP_TOPIC, GROUP_QUEST = 7, 10
SPOKEN = ("Anuncio:", "Serial:")  # pieces stored as music that are not songs
PROGRAM = "Programa"


def u32(b, o=0):
    return struct.unpack_from("<I", b, o)[0]


def zstr(v):
    return v.split(b"\0", 1)[0].decode("cp1252", "replace") if v else ""


# ---------------------------------------------------------------- archives and texts
class BA2:
    """General (non texture) BA2 archive."""

    def __init__(self, path):
        self.path = path
        self.files = {}  # lowercase path -> (offset, packed size, size)
        with open(path, "rb") as f:
            magic, version, kind, count, names = struct.unpack("<4sI4sIQ", f.read(24))
            assert magic == b"BTDX", path
            if kind != b"GNRL":
                return
            entries = [struct.unpack("<I4sIIQIII", f.read(36)) for _ in range(count)]
            f.seek(names)
            for e in entries:
                name = f.read(struct.unpack("<H", f.read(2))[0]).decode("cp1252")
                self.files[name.lower().replace("/", "\\")] = e[4:7]

    def read(self, name):
        offset, packed, size = self.files[name]
        with open(self.path, "rb") as f:
            f.seek(offset)
            data = f.read(packed or size)
        return zlib.decompress(data) if packed else data


class GameFiles:
    def __init__(self, data_dir):
        self.data_dir = data_dir
        self.where = {}
        for path in sorted(glob.glob(os.path.join(data_dir, "*.ba2"))):
            base = os.path.basename(path).lower()
            if base.startswith("cc") or "textures" in base or "mesh" in base:
                continue
            archive = BA2(path)
            for name in archive.files:
                if name.startswith(("sound\\", "scripts\\", "strings\\")):
                    self.where[name] = archive

    def read(self, name):
        loose = os.path.join(self.data_dir, name)
        if os.path.isfile(loose):
            with open(loose, "rb") as f:
                return f.read()
        return self.where[name].read(name)

    def language(self):
        """The language of the voices, or the system's when the game has a single set of them."""
        for name in os.listdir(self.data_dir):
            m = re.search(r" - Voices_(\w+)\.ba2$", name, re.I)
            if m:
                return m.group(1).lower()
        return "es" if (locale.getlocale()[0] or "").lower().startswith(("es", "spanish")) else "en"

    def strings(self, plugin, language):
        base = f"strings\\{os.path.splitext(plugin)[0].lower()}_{language}."
        out = {}
        for ext in ("strings", "dlstrings", "ilstrings"):
            if base + ext not in self.where:
                continue
            data = self.read(base + ext)
            count = u32(data)
            start, prefix = 8 + 8 * count, 0 if ext == "strings" else 4
            for i in range(count):
                sid, offset = struct.unpack_from("<II", data, 8 + 8 * i)
                at = start + offset + prefix
                out[sid] = data[at:data.index(b"\0", at)].decode("utf8", "replace")
        return out


def voice_payload(data):
    """The xWMA audio of a .fuz file (lip sync data and audio together)."""
    if data[:4] != b"FUZE":
        return data
    return data[12 + u32(data, 8):]


# ---------------------------------------------------------------- plugins
class Record:
    __slots__ = ("type", "formid", "subs", "topic", "plugin")

    def __init__(self, *args):
        self.type, self.formid, self.subs, self.topic, self.plugin = args

    def get(self, name, default=b""):
        return next((v for k, v in self.subs if k == name), default)

    def all(self, name):
        return [v for k, v in self.subs if k == name]

    @property
    def edid(self):
        return zstr(self.get("EDID"))


class Plugins:
    """Quests, globals and sounds of a plugin and its masters; the scenes and lines only of `quest`."""

    def __init__(self, data_dir, plugin, quest):
        self.plugin = plugin
        self.order = read_masters(os.path.join(data_dir, plugin)) + [plugin]
        self.records = {}
        self.lines = collections.defaultdict(list)  # topic key -> records, in the file's order
        self.quest = None
        for name in self.order:
            self.masters = [plugin] if name == plugin and len(self.order) == 1 else (
                self.order if name == plugin else [name])
            self._load(os.path.join(data_dir, name), name, quest)

    def key(self, plugin, formid):
        names = self.order if plugin == self.plugin else [plugin]
        return names[min(formid >> 24, len(names) - 1)].lower(), formid & 0xFFFFFF

    def get(self, plugin, formid):
        return self.records.get(self.key(plugin, formid))

    def name(self, plugin, formid):
        r = self.get(plugin, formid)
        return (r and r.edid) or f"{formid:08X}"

    def _load(self, path, plugin, wanted):
        with open(path, "rb") as f:
            buf = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        inside = set()  # FormIDs of the station's quest

        def read(i):
            size, flags, formid = struct.unpack_from("<III", buf, i + 4)
            data = buf[i + 24:i + 24 + size]
            if flags & COMPRESSED:
                data = zlib.decompressobj().decompress(data[4:])
            return formid, parse_subs(data), i + 24 + size

        def walk(i, end, topic, depth):
            while i < end:
                tag = buf[i:i + 4]
                if tag == b"GRUP":
                    size, label, kind = struct.unpack_from("<III", buf, i + 4)
                    skip = (depth == 0 and buf[i + 8:i + 12] not in (b"QUST", b"SNDR", b"GLOB")
                            or kind == GROUP_QUEST and label not in inside)
                    if not skip:
                        walk(i + 24, i + size, label if kind == GROUP_TOPIC else topic, depth + 1)
                    i += size
                    continue
                kind = tag.decode("latin1")
                formid, subs, i = read(i)
                if kind not in ("QUST", "SNDR", "GLOB", "SCEN", "DIAL", "INFO"):
                    continue
                r = Record(kind, formid, subs, topic, plugin)
                self.records[self.key(plugin, formid)] = r
                if kind == "QUST" and r.edid == wanted:
                    self.quest = r
                    inside.add(formid)
                elif kind == "INFO":
                    self.lines[self.key(plugin, topic)].append(r)

        walk(24 + u32(buf, 4), len(buf), None, 0)


# ---------------------------------------------------------------- scripts
class _Reader:
    def __init__(self, data):
        self.data, self.at = data, 0

    def u(self, fmt):
        v = struct.unpack_from("<" + fmt, self.data, self.at)
        self.at += struct.calcsize("<" + fmt)
        return v[0] if len(v) == 1 else v

    def str(self):
        n = self.u("H")
        self.at += n
        return self.data[self.at - n:self.at].decode("utf8", "replace")


def script_properties(vmad):
    """[(script name, {property: value})] attached to a record. Objects come as FormIDs, in hexadecimal."""
    r = _Reader(vmad)

    def value(kind):
        if kind == 0:
            return None
        if kind == 1:
            return f"{r.u('HhI')[2]:08X}"
        if kind == 7:
            return dict(member() for _ in range(r.u("I")))
        if 11 <= kind <= 17:
            return [value(kind - 10) for _ in range(r.u("I"))]
        return {2: r.str, 3: lambda: r.u("i"), 4: lambda: r.u("f"), 5: lambda: bool(r.u("B"))}[kind]()

    def member():
        name, kind, _ = r.str(), r.u("B"), r.u("B")
        return name, value(kind)

    def script():
        name, _ = r.str(), r.u("B")
        return name, dict(member() for _ in range(r.u("H")))

    r.u("hh")
    return [script() for _ in range(r.u("H"))]


PEX_ARGS = [0, 3, 3, 3, 3, 3, 3, 3, 3, 3, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 1, 2, 2, 3, 2, 3, 1, 3, 3, 3, 2, 2, 3,
            3, 4, 4, 3, 1, 3, 3, 5, 5, 3, 3, 1, 3, 1, 6]
OP_IADD, OP_ASSIGN, OP_CAST, OP_JMPF, OP_CALL, OP_PROPGET, OP_PROPSET = 1, 13, 14, 22, 23, 28, 29


def read_pex(data):
    """Functions of a compiled Papyrus script: {name: (parameters, [(opcode, args)])}."""
    r = _Reader(data)
    r.u("IBBHQ")
    r.str(), r.str(), r.str()
    table = [r.str() for _ in range(r.u("H"))]
    word = lambda: table[r.u("H")]

    def value():
        kind = r.u("B")
        return {0: lambda: None, 1: word, 2: word, 3: lambda: r.u("i"), 4: lambda: r.u("f"),
                5: lambda: r.u("B")}[kind]()

    functions = {}

    def function(name):
        word(), word(), r.u("IB")
        params = [(word(), word())[0] for _ in range(r.u("H"))]
        for _ in range(r.u("H")):
            word(), word()
        code = []
        for _ in range(r.u("H")):
            op = r.u("B")
            args = [value() for _ in range(PEX_ARGS[op])]
            if op in (23, 24, 25):
                args.append([value() for _ in range(value())])
            code.append((op, args))
        functions[name] = (params, code)

    if r.u("B"):  # debug information
        r.u("Q")
        for _ in range(r.u("H")):
            r.u("HHHB")
            for _ in range(r.u("H")):
                r.u("H")
        for _ in range(r.u("H")):
            r.u("HHHI")
            for _ in range(r.u("H")):
                r.u("H")
        for _ in range(r.u("H")):
            r.u("HH")
            for _ in range(r.u("H")):
                r.u("H")
    for _ in range(r.u("H")):
        r.u("HB")
    for _ in range(r.u("H")):
        r.u("HIHHBIH")
        for _ in range(r.u("H")):  # structs
            word()
            for _ in range(r.u("H")):
                r.u("HHI"), value(), r.u("BH")
        for _ in range(r.u("H")):  # variables
            r.u("HHI"), value(), r.u("B")
        for _ in range(r.u("H")):  # properties
            r.u("HHHI")
            flags = r.u("B")
            if flags & 4:
                r.u("H")
            else:
                for bit in (1, 2):
                    if flags & bit:
                        function("")
        for _ in range(r.u("H")):  # states
            word()
            for _ in range(r.u("H")):
                function(word())
    return functions


class ScriptTranslator:
    """Turns the assignments of a script fragment into "set X to Y" lines, like the older games'."""

    def __init__(self, variables, quest_functions):
        self.names = {v.lower(): v for v in variables}
        self.quest_functions = {k.lower(): v for k, v in quest_functions.items()}

    def variable(self, name):
        m = re.fullmatch(r"::(\w+)_var", name) if isinstance(name, str) else None
        return self.names.get(m.group(1).lower()) if m else None

    def lines(self, function, args=()):
        params, code = function
        known = dict(zip(params, args))
        out = []

        def text(v):
            if v in known:
                return known[v]
            return self.variable(v) or (v if not isinstance(v, str) else None)

        for op, a in code:
            if op in (OP_ASSIGN, OP_CAST):
                own = self.variable(a[0])
                if own:
                    out.append(f"set {own} to {text(a[1])}")
                else:
                    known[a[0]] = text(a[1])
            elif op == OP_IADD:
                result = f"{text(a[1])} + {text(a[2])}"
                own = self.variable(a[0])
                if own:
                    out.append(f"set {own} to {result}")
                else:
                    known[a[0]] = result
            elif op == OP_PROPGET:
                known[a[2]] = self.names.get(a[0].lower())
            elif op == OP_PROPSET:
                name = self.names.get(a[0].lower())
                if name and text(a[2]) is not None:
                    out.append(f"set {name} to {text(a[2])}")
            elif op == OP_CALL and a[0].lower() in self.quest_functions:
                out += self.lines(self.quest_functions[a[0].lower()], [text(v) for v in a[3]])
            elif op == OP_JMPF:
                break  # nothing the stations need comes after a condition
        return out


# ---------------------------------------------------------------- stations
class StationExporter:
    def __init__(self, station, data_dir, files, language):
        self.station, self.files = station, files
        self.load = Plugins(data_dir, station.plugin, station.quest)
        self.plugin = station.plugin
        self.quest = self.load.quest
        self.prefix = station.game + "\\"
        self.audio = {}   # library path -> game path
        self.gains = {}   # library path -> dB the game adds to it
        self.topics = {}
        self.names = {}   # topic key -> name used in the library
        self.scenes = {}
        self.bags = {}
        self.texts = {name: files.strings(name, language) for name in self.load.order}

        self.properties, functions = {}, {}
        for name, props in script_properties(self.quest.get("VMAD")):
            self.properties.update(props)
            code = self.pex("scripts\\" + name.replace(":", "\\"))
            functions.update(code)
            self.numbers = getattr(self, "numbers", []) + self.pex_variables(name)
        self.numbers = list(dict.fromkeys(self.numbers))
        self.translator = ScriptTranslator(self.numbers, functions)
        self.fragments = {}
        for name in files.where:
            m = re.match(r"scripts\\(?:\w+\\)?fragments\\(?:scenes|topicinfos)\\.*_([0-9a-f]{8})\.pex$", name)
            if m:
                self.fragments[int(m.group(1), 16), "\\scenes\\" in name] = name

    def pex(self, base):
        name = base.lower() + ".pex"
        name = name if name in self.files.where else name.replace("scripts\\", "scripts\\client\\")
        return read_pex(self.files.read(name)) if name in self.files.where else {}

    def pex_variables(self, script):
        """Names of the variables with a property: "::Name_var" in the string table."""
        name = "scripts\\" + script.lower().replace(":", "\\") + ".pex"
        if name not in self.files.where:
            return []
        return [m.decode() for m in re.findall(rb"::(\w+)_var", self.files.read(name))]

    def fragment(self, record, function, scene=False):
        name = self.fragments.get((record.formid, scene))
        if not name or not record.get("VMAD"):
            return ""
        code = read_pex(self.files.read(name))
        return "\n".join(self.translator.lines(code[function])) if function in code else ""

    def condition(self, subs, i, src):
        v = subs[i][1]
        fn, p1, p2 = struct.unpack_from("<H", v, 8)[0], u32(v, 12), u32(v, 16)
        fname = FUNCS.get(fn, f"Function{fn}")
        load = self.load
        if fn == 629:
            var = next((w for k, w in subs[i + 1:i + 3] if k == "CIS2"), b"")
            var = re.sub(r"^::|_var$", "", zstr(var))
            if load.key(src, p1) == load.key(self.quest.plugin, self.quest.formid):
                fname, var = "GetQuestVariable", self.translator.names.get(var.lower(), var)
            arg = f"{load.name(src, p1)}.{var}"
        elif fn == 59:
            arg = f"{load.name(src, p1)}, {p2}"
        elif fn == 70:
            arg = str(p1)
        elif fn == SCENE_ACTION_COMPLETE:  # always about its own scene; see scene()
            fname, arg = "PhasePlayed", p2
        elif fn == 77:
            arg = ""
        elif p1 == 0:
            arg = "<ref>"
        else:
            arg = load.name(src, p1)
        value = load.name(src, u32(v, 4)) if v[0] & 0x04 else round(struct.unpack_from("<f", v, 4)[0], 3)
        return {"function": fname, "args": arg, "op": OPS[v[0] >> 5], "value": value, "or": bool(v[0] & 1)}

    def conditions(self, subs, src):
        return [self.condition(subs, i, src) for i, (k, _) in enumerate(subs) if k == "CTDA"]

    # -- audio
    def add_audio(self, game_path, gain=0.0):
        stem, ext = os.path.splitext(game_path)
        name = self.prefix + stem + (".xwm" if ext == ".fuz" else ext)
        self.audio[name] = game_path
        if gain:
            self.gains[name] = gain
        return name

    def sound_topic(self, src, formid):
        """A sound record as a topic with a single line: a song, or an effect."""
        record = self.load.get(src, formid)
        topic = record.edid
        if topic in self.topics:
            return topic
        # the plugin names the original .wav; most of them are stored as .xwm
        paths = [re.sub(r"^data\\", "", zstr(v).lower().replace("/", "\\")) for v in record.all("ANAM")]
        paths = [p for path in paths for p in (os.path.splitext(path)[0] + ".xwm", path)]
        path = next((p for p in paths if p in self.files.where), None)
        lost = not path  # a few records name a file that isn't in the game: it is silent there
        if lost:
            path = self.station.sound_fixes.get(topic)
            if not path:
                return None
        bnam = record.get("BNAM")
        gain = -struct.unpack_from("<H", bnam, 4)[0] / 100 if len(bnam) >= 6 else 0.0
        name = self.add_audio(path, gain)
        stem = os.path.splitext(path.rsplit("\\", 1)[1])[0]
        line = {"formid": f"{formid:08X}", "text": "", "flags": [], "conditions": [], "choices": [], "script": ""}
        title = self.station.titles.get(stem) or song_name(topic, stem)
        if "\\mus\\" in path and not title.startswith(SPOKEN):
            line.update(song=name, title=title)
        else:
            line.update(voice=[name], text=title if "\\mus\\" in path else "(efecto de sonido)")
        if lost:
            line["fixed_only"] = True
        self.topics[topic] = [line]
        return topic

    def topic(self, src, formid, scene):
        key = self.load.key(src, formid)
        record = self.load.records.get(key)
        if key in self.names:
            return self.names[key]
        # most topics have no name: the scene's says more than a FormID
        name = self.names[key] = (record and record.edid) or f"{scene} {formid:08X}"
        self.topics[name] = lines = []
        for r in self.load.lines.get(key, []):
            fid = f"{r.formid:08X}"
            flags = struct.unpack_from("<H", r.get("ENAM", b"\0\0"))[0]
            said = r  # a line may borrow the words of another one
            if u32(r.get("DNAM") or b"\0" * 4):
                said = self.load.get(r.plugin, u32(r.get("DNAM"))) or r
            text = " ".join(self.texts[said.plugin].get(u32(v), "") for v in said.all("NAM1") if len(v) == 4)
            voices = self.voices.get(self.load.key(said.plugin, said.formid), {})
            line = {
                "formid": fid, "text": text.strip(),
                "flags": [n for b, n in INFO_FLAGS.items() if flags & b],
                "conditions": self.conditions(r.subs, r.plugin), "choices": [],
                "script": self.fragment(r, "Fragment_Begin"),
                "voice": [self.add_audio(p) for _, p in sorted(voices.items())] if text.strip() else [],
            }
            end = self.fragment(r, "Fragment_End")
            line["script"] = "\n".join(s for s in (line["script"], end) if s)
            if r.get("TSCE") and u32(r.get("TSCE")):
                line["scene"] = self.scene(r.plugin, u32(r.get("TSCE")))
            line.update(self.station.line_fixes.get(fid, {}))
            lines.append(line)
        return name

    @property
    def voices(self):
        if not hasattr(self, "_voices"):
            self._voices = collections.defaultdict(dict)
            for name in self.files.where:
                m = re.match(r"sound\\voice\\([^\\]+)\\[^\\]+\\([0-9a-f]{8})_(\d+)\.(?:fuz|xwm)$", name)
                if m:
                    self._voices[m.group(1), int(m.group(2), 16) & 0xFFFFFF][int(m.group(3))] = name
        return self._voices

    # -- scenes
    def scene(self, src, formid):
        """Compile a scene, and the ones it leads to; returns its name."""
        record = self.load.get(src, formid)
        if record is None:
            return None
        name = record.edid
        if name in self.scenes:
            return name
        self.scenes[name] = out = {"begin": self.fragment(record, "Fragment_Begin", True),
                                   "end": self.fragment(record, "Fragment_End", True), "phases": []}
        phases, actions = [], []
        phase = action = None
        section = 0
        subs = record.subs
        for i, (k, v) in enumerate(subs):
            if k == "HNAM" and action is None:
                if phase is None:
                    phase, section = {"start": [], "steps": []}, 0
                    phases.append(phase)
                else:
                    phase = None
            elif phase is not None:
                if k == "NEXT":
                    section += 1
                elif k == "CTDA" and section == 0:  # the second list says when it ends
                    phase["start"].append(self.condition(subs, i, src))
            elif k == "ANAM" and len(v) == 2:
                action = {"type": v[0], "targets": []}
                actions.append(action)
            elif k == "ANAM":
                action = None
            elif action is not None:
                if k == "INAM":
                    action["id"] = u32(v)
                elif k == "SNAM" and len(v) == 4 and "at" not in action:
                    action["at"] = u32(v)
                elif k in ("DATA", "HTID") and len(v) == 4 and u32(v):
                    action[k] = u32(v)
                elif k == "LCEP":
                    action["targets"].append({"scene": u32(v), "phase": 0, "conditions": []})
                elif k == "INTT":
                    action["targets"][-1]["phase"] = struct.unpack_from("<H", v)[0]
                elif k == "CTDA" and action["targets"]:
                    action["targets"][-1]["conditions"].append(self.condition(subs, i, src))
        phase_of = {a["id"]: a["at"] for a in actions}
        for p in phases:
            for c in p["start"]:
                if c["function"] == "PhasePlayed":
                    c["args"] = str(phase_of.get(c["args"], -1))
        for n, p in enumerate(phases, 1):
            out["phases"].append({"conditions": p["start"], "steps": p["steps"],
                                  "begin": self.fragment(record, f"Fragment_Phase_{n:02d}_Begin", True),
                                  "end": self.fragment(record, f"Fragment_Phase_{n:02d}_End", True)})
        for a in actions:
            steps = phases[a["at"]]["steps"]
            if a["type"] in (ACT_RADIO, ACT_DIALOGUE):
                topic = self.topic(src, a["DATA"], name) if "DATA" in a else (
                    self.sound_topic(src, a["HTID"]) if "HTID" in a else None)
                if topic:
                    steps.append({"topic": topic})
            elif a["type"] == ACT_START_SCENE:
                for t in a["targets"]:
                    target = self.scene(src, t["scene"])
                    if target:
                        steps.append({"scene": target, "phase": t["phase"], "conditions": t["conditions"]})
        return name

    def export(self):
        s = self.station
        if s.program:
            start = s.program(self)
        else:
            start = self.scene(self.plugin, next(r.formid for r in self.load.records.values()
                                                 if r.type == "SCEN" and r.edid == s.scene))
            for name, bag, scene, phase in s.draws:
                self.bags[name] = bag
                self.scenes[scene]["phases"][phase]["steps"].append({"draw": name})
        initial = {k: v for k, v in self.properties.items()
                   if k in self.numbers and isinstance(v, (int, float)) and v}
        # the values the game starts with, for the globals its conditions look at
        used = [c for lines in self.topics.values() for line in lines for c in line["conditions"]]
        for scene in self.scenes.values():
            for p in scene["phases"]:
                used += p["conditions"] + [c for step in p["steps"] for c in step.get("conditions", [])]
        names = {c["args"] for c in used if c["function"] == "GetGlobalValue"}
        names |= {c["value"] for c in used if isinstance(c["value"], str)}
        world = {r.edid: struct.unpack("<f", r.get("FLTV"))[0] for r in self.load.records.values()
                 if r.type == "GLOB" and r.get("FLTV")}
        profile = {n: round(world[n], 3) for n in sorted(names) if world.get(n)}
        return {"id": s.id, "name": s.name, "game": s.game, "quest": s.quest,
                "profile": {**profile, **s.profile}, **({"travis": s.travis} if s.travis else {}),
                "quest_variables": {str(i): n for i, n in enumerate(self.numbers)}, "initial": initial,
                "start": start, "scenes": self.scenes, "bags": self.bags, "topics": self.topics}


def song_name(edid, stem):
    """Title out of the names the game has: "mus_radio_tiki_bar" or "MUSRadioDiamondXyz"."""
    if stem.startswith("mus_radio_") and "_76_" not in stem:
        return stem[10:].replace("_", " ").title()
    name = re.sub(r"^(DLC04)?MUS(Radio)?(Diamond|Institute|Minutemen|Magnolia|RedEye\d*)?|RADIO$", "", edid)
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", name.replace("_", " ")).strip() or edid


def rotation(*turns):
    """Program of a Fallout 76 station: its scenes are in the game, but the server picks them.

    Each turn is (property of the quest's script, how many pieces, how many recent ones can't
    repeat). Without the last one, every piece plays once before any of them plays again.
    """
    def program(exporter):
        phases = []
        for name, count, recent in turns:
            value = exporter.properties[name]
            if isinstance(value, list):
                formids = [v.get("Track") or v.get("trackScene") for v in value]
                scenes = [exporter.scene(exporter.plugin, int(f, 16)) for f in formids]
                exporter.bags[name] = {"items": scenes, **({"recent": recent} if recent else {"guard": 0})}
                step = {"draw": name}
            else:
                step = {"play": exporter.scene(exporter.plugin, int(value, 16))}
            phases += [{"conditions": [], "steps": [step], "begin": "", "end": ""}] * count
        exporter.scenes[PROGRAM] = {"begin": "", "end": "", "phases": phases}
        return PROGRAM
    return program


def export_game(game_id, stations, data_dir, progress=lambda msg, frac: None):
    """Data of the game's stations and where their audio is.

    Returns ([station data], {library path: game path}, {library path: dB}, function that reads
    a game path)."""
    files = GameFiles(data_dir)
    language = files.language()
    exported, audio, gains = [], {}, {}
    for i, station in enumerate(stations):
        progress(f"Leyendo {station.plugin} ({station.name})…", 0.05 + 0.25 * i / len(stations))
        exporter = StationExporter(station, data_dir, files, language)
        exported.append(exporter.export())
        audio.update(exporter.audio)
        gains.update(exporter.gains)
    return exported, audio, gains, lambda path: voice_payload(files.read(path))

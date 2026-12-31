"""Tkinter window: pick the game folder, extract, choose a seed and render a broadcast."""
import json
import os
import queue
import secrets
import string
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from .extract import build_library, is_game_dir, load_library, load_station
from .render import FORMATS, build_timeline, ffmpeg_available, render, stamp, tracklist_text
from .stations import GAMES, STATIONS

# Packaged as an .exe the data lives next to the executable, not in the temporary bundle folder.
if getattr(sys, "frozen", False):
    APP_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    APP_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LIBRARY = os.path.join(APP_DIR, "library")
SETTINGS = os.path.join(APP_DIR, "settings.json")
GAP = 0.35


def guess_game_dir(game_id):
    roots = [r"C:\Program Files (x86)\Steam"]
    for drive in string.ascii_uppercase:
        roots += [f"{drive}:\\SteamLibrary", f"{drive}:\\Steam"]
    candidates = (os.path.join(r, "steamapps", "common", f) for r in roots for f in GAMES[game_id].folders)
    return next((c for c in candidates if is_game_dir(game_id, c)), "")


def station_label(station):
    return f"{GAMES[station.game].name} · {station.name}"


def load_settings():
    try:
        with open(SETTINGS, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


class App(ttk.Frame):
    def __init__(self, root):
        super().__init__(root, padding=12)
        self.root = root
        self.events = queue.Queue()
        self.busy = False
        self.cancel = threading.Event()
        self.library = load_library(LIBRARY)

        s = load_settings()
        dirs = s.get("game_dirs") or {"fnv": s.get("game_dir")}  # v1.0 only had New Vegas
        self.game_dirs = {g: tk.StringVar(value=dirs.get(g) or guess_game_dir(g)) for g in GAMES}
        self.out_dir = tk.StringVar(value=s.get("out_dir") or os.path.join(APP_DIR, "output"))
        self.station = tk.StringVar()
        self.seed = tk.StringVar(value=str(s.get("seed", secrets.randbelow(2 ** 32))))
        self.minutes = tk.StringVar(value=str(s.get("minutes", 60)))
        self.wild_wasteland = tk.BooleanVar(value=s.get("wild_wasteland", False))
        self.travis = tk.BooleanVar(value=s.get("confident_travis", False))
        self.fix_bugs = tk.BooleanVar(value=s.get("fix_bugs", True))
        self.avoid_repeats = tk.BooleanVar(value=s.get("avoid_repeats", True))
        self.no_repeat = tk.BooleanVar(value=s.get("no_repeat", False))
        self.host = tk.BooleanVar(value=s.get("host", True))
        self.loudness = tk.StringVar(value=s.get("loudness", "original"))
        self.fmt = tk.StringVar(value=s.get("fmt", "mp3"))
        self.status = tk.StringVar(value="Listo.")

        self._build()
        self._refresh_library()
        self._refresh_options()
        self.grid(sticky="nsew")
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        root.protocol("WM_DELETE_WINDOW", self._close)
        self.after(100, self._poll)

    # -- layout -----------------------------------------------------------
    def _build(self):
        self.columnconfigure(0, weight=1)

        game = ttk.LabelFrame(self, text="1. Juegos (basta con uno)", padding=8)
        game.grid(row=0, column=0, sticky="ew")
        game.columnconfigure(1, weight=1)
        self.extract_btns, self.lib_labels = {}, {}
        for i, (g, info) in enumerate(GAMES.items()):
            ttk.Label(game, text=f"Carpeta de {info.name}").grid(row=2 * i, column=0, sticky="w")
            ttk.Entry(game, textvariable=self.game_dirs[g]).grid(row=2 * i, column=1, sticky="ew", padx=6)
            ttk.Button(game, text="Examinar…", command=lambda g=g: self._pick_game(g)).grid(row=2 * i, column=2)
            btn = ttk.Button(game, text="Extraer archivos", command=lambda g=g: self._extract(g))
            btn.grid(row=2 * i, column=3, padx=(6, 0))
            label = ttk.Label(game, foreground="#555")
            label.grid(row=2 * i + 1, column=1, columnspan=3, sticky="w", padx=6, pady=(0, 6))
            self.extract_btns[g], self.lib_labels[g] = btn, label

        radio = ttk.LabelFrame(self, text="2. Emisión", padding=8)
        radio.grid(row=1, column=0, sticky="ew", pady=10)
        radio.columnconfigure(1, weight=1)

        ttk.Label(radio, text="Emisora").grid(row=0, column=0, sticky="w")
        self.station_box = ttk.Combobox(radio, textvariable=self.station, state="readonly", width=42)
        self.station_box.grid(row=0, column=1, sticky="w", padx=6)

        ttk.Label(radio, text="Semilla").grid(row=1, column=0, sticky="w", pady=4)
        seed_row = ttk.Frame(radio)
        seed_row.grid(row=1, column=1, sticky="w", padx=6)
        ttk.Entry(seed_row, textvariable=self.seed, width=14).pack(side="left")
        ttk.Button(seed_row, text="Nueva semilla", command=self._new_seed).pack(side="left", padx=6)

        ttk.Label(radio, text="Duración (minutos)").grid(row=2, column=0, sticky="w")
        ttk.Spinbox(radio, from_=1, to=1440, textvariable=self.minutes, width=8).grid(
            row=2, column=1, sticky="w", padx=6)

        opts = ttk.Frame(radio)
        opts.grid(row=3, column=0, columnspan=2, sticky="w", pady=6)
        ttk.Checkbutton(opts, text="Perk Yermo salvaje", variable=self.wild_wasteland).pack(side="left")
        ttk.Checkbutton(opts, text="Corregir fallos del juego", variable=self.fix_bugs).pack(side="left", padx=12)
        ttk.Checkbutton(opts, text="No repetir locuciones dentro de un bloque",
                        variable=self.avoid_repeats).pack(side="left")
        self.travis_btn = ttk.Checkbutton(opts, text="Travis seguro de sí mismo", variable=self.travis)
        self.travis_btn.pack(side="left", padx=12)
        more = ttk.Frame(radio)
        more.grid(row=4, column=0, columnspan=2, sticky="w", pady=(0, 6))
        ttk.Checkbutton(more, text="No repetir canciones hasta que suenen todas",
                        variable=self.no_repeat).pack(side="left")
        self.host_btn = ttk.Checkbutton(more, text="Locutor (sin él, solo música)", variable=self.host)
        self.host_btn.pack(side="left", padx=12)
        self.station.trace_add("write", lambda *_: self._refresh_options())

        ttk.Label(radio, text="Volumen").grid(row=5, column=0, sticky="w")
        vol = ttk.Frame(radio)
        vol.grid(row=5, column=1, sticky="w", padx=6)
        ttk.Radiobutton(vol, text="Original del juego", value="original",
                        variable=self.loudness).pack(side="left")
        ttk.Radiobutton(vol, text="Normalizado (-16 LUFS)", value="normalized",
                        variable=self.loudness).pack(side="left", padx=12)

        ttk.Label(radio, text="Formato").grid(row=6, column=0, sticky="w", pady=4)
        fmt = ttk.Frame(radio)
        fmt.grid(row=6, column=1, sticky="w", padx=6)
        for key, spec in FORMATS.items():
            ttk.Radiobutton(fmt, text=spec["label"], value=key, variable=self.fmt).pack(side="left", padx=(0, 12))

        ttk.Label(radio, text="Carpeta de salida").grid(row=7, column=0, sticky="w")
        out = ttk.Frame(radio)
        out.grid(row=7, column=1, sticky="ew", padx=6)
        out.columnconfigure(0, weight=1)
        ttk.Entry(out, textvariable=self.out_dir).grid(row=0, column=0, sticky="ew")
        ttk.Button(out, text="Examinar…", command=self._pick_out).grid(row=0, column=1, padx=(6, 0))

        buttons = ttk.Frame(radio)
        buttons.grid(row=8, column=0, columnspan=2, sticky="w", pady=(10, 0))
        self.preview_btn = ttk.Button(buttons, text="Vista previa", command=self._preview)
        self.preview_btn.pack(side="left")
        self.render_btn = ttk.Button(buttons, text="Generar radio", command=self._render)
        self.render_btn.pack(side="left", padx=6)
        self.cancel_btn = ttk.Button(buttons, text="Cancelar", command=self.cancel.set, state="disabled")
        self.cancel_btn.pack(side="left")

        lst = ttk.LabelFrame(self, text="Escaleta", padding=4)
        lst.grid(row=2, column=0, sticky="nsew")
        self.rowconfigure(2, weight=1)
        lst.columnconfigure(0, weight=1)
        lst.rowconfigure(0, weight=1)
        self.text = tk.Text(lst, height=16, wrap="none", font=("Consolas", 9), state="disabled")
        self.text.grid(row=0, column=0, sticky="nsew")
        sy = ttk.Scrollbar(lst, orient="vertical", command=self.text.yview)
        sy.grid(row=0, column=1, sticky="ns")
        sx = ttk.Scrollbar(lst, orient="horizontal", command=self.text.xview)
        sx.grid(row=1, column=0, sticky="ew")
        self.text.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)

        bottom = ttk.Frame(self)
        bottom.grid(row=3, column=0, sticky="ew", pady=(8, 0))
        bottom.columnconfigure(1, weight=1)
        self.progress = ttk.Progressbar(bottom, maximum=1.0, length=220)
        self.progress.grid(row=0, column=0)
        ttk.Label(bottom, textvariable=self.status).grid(row=0, column=1, sticky="w", padx=8)

    # -- helpers ----------------------------------------------------------
    def _refresh_library(self):
        lib = self.library
        names = [station_label(STATIONS[s]) for s in (lib or {}).get("stations", []) if s in STATIONS]
        self.station_box["values"] = names
        if names and self.station.get() not in names:
            self.station.set(names[0])
        for g, label in self.lib_labels.items():
            info = (lib or {}).get("games", {}).get(g)
            label["text"] = (f"Listo: {len(info['stations'])} emisoras, {info['songs']} canciones, "
                             f"{info['voices']} locuciones (extraído {info['created']})." if info else
                             "Aún no se han extraído los archivos de este juego.")
        state = "normal" if lib and not self.busy else "disabled"
        self.preview_btn["state"] = self.render_btn["state"] = state

    def _station_id(self):
        return next((s.id for s in STATIONS.values() if station_label(s) == self.station.get()), None)

    def _refresh_options(self):
        station = STATIONS.get(self._station_id())
        self.travis_btn["state"] = "normal" if station and station.travis else "disabled"
        self.host_btn["state"] = "normal" if station and station.host else "disabled"

    def _set_busy(self, busy):
        self.busy = busy
        for btn in self.extract_btns.values():
            btn["state"] = "disabled" if busy else "normal"
        self.cancel_btn["state"] = "normal" if busy else "disabled"
        self._refresh_library()

    def _pick_game(self, game_id):
        var = self.game_dirs[game_id]
        path = filedialog.askdirectory(title=f"Carpeta de {GAMES[game_id].name}", initialdir=var.get() or None)
        if path:
            var.set(os.path.normpath(path))

    def _pick_out(self):
        path = filedialog.askdirectory(title="Carpeta de salida", initialdir=self.out_dir.get() or None)
        if path:
            self.out_dir.set(os.path.normpath(path))

    def _new_seed(self):
        self.seed.set(str(secrets.randbelow(2 ** 32)))

    def _show(self, text):
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", text)
        self.text.configure(state="disabled")

    def _read_options(self):
        try:
            seed = int(self.seed.get())
            minutes = float(self.minutes.get().replace(",", "."))
        except ValueError:
            messagebox.showerror("Datos no válidos", "La semilla debe ser un número entero y la duración un número.")
            return None
        if not 0 < minutes <= 1440:
            messagebox.showerror("Datos no válidos", "La duración debe estar entre 1 y 1440 minutos.")
            return None
        station_id = self._station_id()
        return {"station": station_id, "seed": seed, "minutes": minutes,
                "travis": self.travis.get() and bool(STATIONS[station_id].travis),
                "no_repeat": self.no_repeat.get(), "host": self.host.get() or not STATIONS[station_id].host}

    def _timeline(self, opts):
        data = load_station(LIBRARY, opts["station"])
        return build_timeline(data, self.library, LIBRARY, opts["seed"], opts["minutes"],
                              wild_wasteland=self.wild_wasteland.get(), fix_bugs=self.fix_bugs.get(),
                              avoid_repeated_lines=self.avoid_repeats.get(), gap=GAP,
                              confident_travis=opts["travis"], no_repeat=opts["no_repeat"], host=opts["host"])

    def _variants(self, opts):
        """What the options change, for the header and the file name."""
        return [name for name, on in (("Travis seguro", opts["travis"]), ("sin repetir", opts["no_repeat"]),
                                      ("sin locutor", not opts["host"])) if on]

    def _header(self, opts, items):
        end = items[-1]["start"] + items[-1]["duration"]
        variants = self._variants(opts)
        variants = f" ({', '.join(variants)})" if variants else ""
        return (f"{STATIONS[opts['station']].name}{variants} · semilla {opts['seed']} · {stamp(end)} · "
                f"{items[-1]['block']} bloques · {len(items)} piezas")

    def _save_settings(self):
        data = {"game_dirs": {g: v.get() for g, v in self.game_dirs.items()}, "out_dir": self.out_dir.get(), "seed": self.seed.get(),
                "minutes": self.minutes.get(), "confident_travis": self.travis.get(), "wild_wasteland": self.wild_wasteland.get(),
                "fix_bugs": self.fix_bugs.get(), "avoid_repeats": self.avoid_repeats.get(),
                "no_repeat": self.no_repeat.get(), "host": self.host.get(),
                "loudness": self.loudness.get(), "fmt": self.fmt.get()}
        try:
            with open(SETTINGS, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=1)
        except OSError:
            pass

    # -- actions ----------------------------------------------------------
    def _extract(self, game_id):
        game_dir = self.game_dirs[game_id].get().strip()
        if not is_game_dir(game_id, game_dir):
            messagebox.showerror("Carpeta no válida", f"En esa carpeta no está Data\\{GAMES[game_id].esm}.")
            return
        self._save_settings()
        self._run(lambda progress, cancelled: ("library", build_library(game_dir, LIBRARY, progress, game_id)))

    def _preview(self):
        opts = self._read_options()
        if opts:
            items = self._timeline(opts)
            self._show(tracklist_text(items, self._header(opts, items)))
            self.status.set(f"Vista previa: {len(items)} piezas, {stamp(items[-1]['start'])}.")

    def _render(self):
        opts = self._read_options()
        if not opts:
            return
        self._save_settings()
        items = self._timeline(opts)
        header = self._header(opts, items)
        self._show(tracklist_text(items, header))
        fmt = self.fmt.get()
        variant = "".join("_" + v.lower().replace(" ", "-") for v in self._variants(opts))
        name = f"{opts['station']}{variant}_semilla{opts['seed']}_{opts['minutes']:g}min{FORMATS[fmt]['ext']}"
        out_path = os.path.join(self.out_dir.get(), name)
        loudness = self.loudness.get()

        def job(progress, cancelled):
            render(items, LIBRARY, out_path, fmt=fmt, loudness=loudness, gap=GAP, header=header,
                   gains=self.library.get("gains"),
                   progress=progress, cancelled=cancelled)
            return "rendered", out_path
        self._run(job)

    def _run(self, job):
        """Run job(progress, cancelled) in a thread; results arrive through self.events."""
        self.cancel.clear()
        self._set_busy(True)

        def worker():
            progress = lambda msg, frac: self.events.put(("progress", (msg, frac)))
            try:
                self.events.put(("done", job(progress, self.cancel.is_set)))
            except InterruptedError:
                self.events.put(("cancelled", None))
            except Exception as e:  # shown to the user, the worker must not die silently
                self.events.put(("error", e))
        threading.Thread(target=worker, daemon=True).start()

    def _poll(self):
        try:
            while True:
                kind, payload = self.events.get_nowait()
                if kind == "progress":
                    self.status.set(payload[0])
                    self.progress["value"] = payload[1]
                    continue
                self._set_busy(False)
                self.progress["value"] = 0
                if kind == "done" and payload[0] == "library":
                    self.library = payload[1]
                    self._refresh_library()
                    self.status.set("Archivos extraídos.")
                elif kind == "done":
                    self.status.set(f"Guardado: {payload[1]}")
                    if messagebox.askyesno("Radio generada", f"Se ha guardado:\n{payload[1]}\n\n¿Abrir la carpeta?"):
                        os.startfile(os.path.dirname(payload[1]))
                elif kind == "cancelled":
                    self.status.set("Cancelado.")
                else:
                    self.status.set("Error.")
                    messagebox.showerror("Error", str(payload))
        except queue.Empty:
            pass
        self.after(100, self._poll)

    def _close(self):
        self._save_settings()
        self.root.destroy()


def main():
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass
    # An ffmpeg.exe placed next to the app is used even if it is not on the PATH.
    os.environ["PATH"] = APP_DIR + os.pathsep + os.environ.get("PATH", "")
    root = tk.Tk()
    root.title("Fallout · Generador de radio")
    root.geometry("960x870")
    root.minsize(760, 560)
    if not ffmpeg_available():
        messagebox.showerror("Falta ffmpeg", "No se encuentra ffmpeg/ffprobe en el PATH. Instálalo para poder "
                                             "extraer y generar audio.")
    App(root)
    root.mainloop()

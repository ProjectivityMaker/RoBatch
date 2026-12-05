import sys
import os
import json
import locale
import queue
import subprocess
import urllib.request
import urllib.parse
import webbrowser
import uuid
import random
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk, ImageDraw

# ─── Constants ───
BG_MAIN      = "#0F0F11"
BG_CARD      = "#18181B"
BG_FOOTER    = "#141416"
BORDER       = "#27272A"
BORDER_HOVER = "#3F3F46"
FG_PRIMARY   = "#FAFAFA"
FG_SECONDARY = "#A1A1AA"
FG_MUTED     = "#71717A"
FG_TEXT      = "#09090B"
ACCENT_WHITE = "#FAFAFA"
ACCENT_DARK  = "#09090B"

SEARCH_API   = "https://apis.roblox.com/search-api/omni-search"
EXPLORE_API  = "https://apis.roblox.com/explore-api/v1/get-sorts"
THUMB_API    = "https://thumbnails.roblox.com/v1/games/icons"

APPDATA_PATH = Path(os.getenv("APPDATA", Path.home())) / "RoBatch"
CONFIG_PATH  = APPDATA_PATH / "config.json"

# ─── Translations ───
STRINGS = {
    "ru": {
        "search_hint":      "Поиск игры по названию или ID...",
        "search_btn":       "Найти ⏎",
        "path_prefix":      "Папка сохранения:",
        "change":           "Изменить",
        "open_folder":      "Открыть папку",
        "no_game":          "Игра не выбрана",
        "selected":         "Выбрано: {name}",
        "launch":           "Запустить",
        "create_bat":       "Создать .bat",
        "hint":             "Введите запрос и нажмите «Найти»",
        "searching":        "Поиск…",
        "loading":          "Загрузка игр…",
        "trending":         "Популярное сейчас",
        "nothing_found":    "Ничего не найдено",
        "search_error":     "Ошибка поиска",
        "players":          "Игроков:",
        "votes":            "Оценок:",
        "generating":       "Генерация файлов…",
        "done":             "Готово",
        "done_status":      "Готово: {name}",
        "error":            "Ошибка",
        "shortcut_created": "Ярлык «{name}» создан в:\n{folder}",
        "shortcut_error":   "Не удалось создать ярлык:\n{error}",
        "launch_error":     "Не удалось запустить игру:\n{error}",
        "choose_folder":    "Выберите папку для ярлыков",
    },
    "en": {
        "search_hint":      "Search game by name or ID...",
        "search_btn":       "Search ⏎",
        "path_prefix":      "Save folder:",
        "change":           "Change",
        "open_folder":      "Open folder",
        "no_game":          "No game selected",
        "selected":         "Selected: {name}",
        "launch":           "Launch",
        "create_bat":       "Create .bat",
        "hint":             "Type a query and press «Search»",
        "searching":        "Searching…",
        "loading":          "Loading games…",
        "trending":         "Trending now",
        "nothing_found":    "Nothing found",
        "search_error":     "Search error",
        "players":          "Players:",
        "votes":            "Votes:",
        "generating":       "Generating files…",
        "done":             "Done",
        "done_status":      "Done: {name}",
        "error":            "Error",
        "shortcut_created": "Shortcut «{name}» created in:\n{folder}",
        "shortcut_error":   "Failed to create shortcut:\n{error}",
        "launch_error":     "Failed to launch game:\n{error}",
        "choose_folder":    "Choose folder for shortcuts",
    },
}


def detect_lang() -> str:
    try:
        code = locale.getdefaultlocale()[0] or ""
    except Exception:
        code = ""
    return "ru" if code.lower().startswith("ru") else "en"


def resource_path(relative: str) -> Path:
    """Get absolute path to resource, works for dev and PyInstaller."""
    base = Path(sys._MEIPASS) if getattr(sys, "frozen", False) else Path(__file__).parent
    return base / relative


# ─── UI Components ───
class ModernEntry(tk.Entry):
    def __init__(self, master, **kw):
        kw.setdefault("bd", 0)
        kw.setdefault("highlightthickness", 1)
        kw.setdefault("font", ("Segoe UI", 13))
        kw.setdefault("fg", FG_PRIMARY)
        kw.setdefault("bg", BG_CARD)
        kw.setdefault("insertbackground", FG_PRIMARY)
        kw.setdefault("selectbackground", BORDER_HOVER)
        kw.setdefault("selectforeground", FG_PRIMARY)
        kw.setdefault("relief", "flat")
        super().__init__(master, **kw)
        self.configure(highlightbackground=BORDER, highlightcolor=BORDER_HOVER)
        self._placeholder_text = ""
        self._in_placeholder = False
        self.bind("<FocusIn>", self._on_focus_in)
        self.bind("<FocusOut>", self._on_focus_out)

    # Placeholder support
    def set_placeholder(self, text: str):
        self._placeholder_text = text
        if self._in_placeholder:
            self._in_placeholder = False
            self.delete(0, "end")
            self._activate_placeholder()
        elif not self.get() and self.focus_get() is not self:
            self._activate_placeholder()

    def _activate_placeholder(self):
        if self.get() or self._in_placeholder or not self._placeholder_text:
            return
        self._in_placeholder = True
        self.insert(0, self._placeholder_text)
        self.config(fg=FG_MUTED)

    def _on_focus_in(self, _e):
        if self._in_placeholder:
            self._in_placeholder = False
            self.delete(0, "end")
            self.config(fg=FG_PRIMARY)
        self.config(highlightbackground=BORDER_HOVER)

    def _on_focus_out(self, _e):
        if not self.get():
            self._activate_placeholder()
        self.config(highlightbackground=BORDER)

    def get_query(self) -> str:
        if self._in_placeholder:
            return ""
        return self.get().strip()


class ModernButton(tk.Button):
    def __init__(self, master, variant="primary", **kw):
        self.variant = variant
        base = {
            "bd": 0,
            "font": ("Segoe UI", 12, "bold"),
            "cursor": "hand2",
            "activebackground": "",
            "activeforeground": "",
            "padx": 20,
            "pady": 10,
        }
        if variant == "primary":
            base.update({
                "bg": ACCENT_WHITE,
                "fg": ACCENT_DARK,
                "activebackground": "#E4E4E7",
                "activeforeground": ACCENT_DARK,
                "disabledforeground": "#3A3A3E",
            })
        elif variant == "secondary":
            base.update({
                "bg": BG_CARD,
                "fg": FG_PRIMARY,
                "activebackground": BG_CARD,
                "activeforeground": FG_PRIMARY,
                "disabledforeground": "#52525B",
                "highlightthickness": 1,
                "highlightbackground": BORDER,
                "highlightcolor": BORDER_HOVER,
            })
        elif variant == "ghost":
            base.update({
                "bg": BG_MAIN,
                "fg": FG_SECONDARY,
                "activebackground": BG_CARD,
                "activeforeground": FG_PRIMARY,
                "disabledforeground": "#3F3F46",
                "padx": 12,
                "pady": 6,
                "font": ("Segoe UI", 11),
            })
        base.update(kw)
        super().__init__(master, **base)
        if variant == "secondary":
            self.bind("<Enter>", lambda e: self.config(highlightbackground=BORDER_HOVER))
            self.bind("<Leave>", lambda e: self.config(highlightbackground=BORDER))

    def set_state(self, enabled: bool):
        if self.variant == "primary":
            if enabled:
                self.config(state="normal", bg=ACCENT_WHITE, fg=ACCENT_DARK,
                            disabledforeground="#3A3A3E")
            else:
                # White at ~40% opacity over #0F0F11 background
                self.config(state="disabled", bg="#6D6D6E", fg=ACCENT_DARK,
                            disabledforeground="#3A3A3E")
        else:
            self.config(state="normal" if enabled else "disabled")


class Card(tk.Frame):
    def __init__(self, master, **kw):
        kw.setdefault("bg", BG_CARD)
        kw.setdefault("highlightthickness", 1)
        kw.setdefault("highlightbackground", BORDER)
        kw.setdefault("bd", 0)
        super().__init__(master, **kw)


# ─── Main App ───
class RoBatchApp:
    def __init__(self, root):
        self.root = root
        self.root.title("RoBatch")
        self.root.geometry("680x600")
        self.root.minsize(680, 600)
        self.root.configure(bg=BG_MAIN)

        # Center window
        self.root.update_idletasks()
        w, h = 680, 600
        x = (self.root.winfo_screenwidth() - w) // 2
        y = (self.root.winfo_screenheight() - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

        # Config
        config = {}
        try:
            if CONFIG_PATH.exists():
                config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        except Exception:
            config = {}
        self.lang = config.get("language") or detect_lang()

        # State
        self.selected_game = None
        self.game_cards = []
        self.image_refs = {}
        self.thumb_cache = {}
        self.placeholder = None
        self.placeholder_key = None
        self.last_results = None
        self.last_results_header = None
        self.dest_folder = Path.home() / "Desktop"
        self.executor = ThreadPoolExecutor(max_workers=4)
        self.ui_queue = queue.Queue()
        self._status = {"key": "no_game", "name": None}

        # Build UI
        self._build_ui()
        self._load_icon()
        self._apply_language()
        self._load_home_feed()
        self.root.after(50, self._process_ui_queue)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _on_close(self):
        """Stop pending work and exit without lingering worker threads."""
        try:
            self.root.unbind_all("<MouseWheel>")
        except Exception:
            pass
        try:
            self.executor.shutdown(wait=False, cancel_futures=True)
        except Exception:
            pass
        try:
            self.root.destroy()
        except Exception:
            pass
        # ThreadPoolExecutor threads are non-daemon and would keep the process
        # alive (up to the network timeout) after the window is gone.
        os._exit(0)

    # ─── i18n ───
    def _t(self, key, **kwargs):
        table = STRINGS.get(self.lang, STRINGS["en"])
        s = table.get(key, key)
        return s.format(**kwargs) if kwargs else s

    def _set_language(self, code):
        if code == self.lang:
            return
        self.lang = code
        self._save_config()
        self._apply_language()

    def _save_config(self):
        try:
            APPDATA_PATH.mkdir(parents=True, exist_ok=True)
            CONFIG_PATH.write_text(json.dumps({"language": self.lang}), encoding="utf-8")
        except Exception:
            pass

    def _apply_language(self):
        self.search_entry.set_placeholder(self._t("search_hint"))
        self.find_btn.config(text=self._t("search_btn"))
        self.path_label.config(text=f"{self._t('path_prefix')} {self.dest_folder}")
        self.change_btn.config(text=self._t("change"))
        self.open_btn.config(text=self._t("open_folder"))
        self.launch_btn.config(text=self._t("launch"))
        self.create_btn.config(text=self._t("create_bat"))
        self._refresh_lang_buttons()
        self._refresh_status()
        if self.placeholder_key:
            self._rebuild_placeholder()
        if self.last_results is not None:
            selected_uid = self.selected_game["universeId"] if self.selected_game else None
            self._render_results(self.last_results, header_key=self.last_results_header)
            if selected_uid is not None:
                for card, g, ind in self.game_cards:
                    if g["universeId"] == selected_uid:
                        self._select_game(g)
                        break

    def _refresh_lang_buttons(self):
        for code, btn in self.lang_buttons.items():
            if code == self.lang:
                btn.config(bg=FG_PRIMARY, fg=BG_MAIN)
            else:
                btn.config(bg=BG_CARD, fg=FG_MUTED)

    def _refresh_status(self):
        st = self._status
        key = st["key"]
        if key == "selected":
            text = self._t("selected", name=st["name"])
        elif key == "done":
            text = self._t("done_status", name=st["name"])
        else:
            text = self._t(key)
        self.status_label.config(text=text)

    def _set_status(self, key, name=None):
        self._status = {"key": key, "name": name}
        self._refresh_status()

    # ─── UI Queue ───
    def _process_ui_queue(self):
        """Drain UI callbacks queued by worker threads (Tk is not thread-safe)."""
        try:
            while True:
                fn = self.ui_queue.get_nowait()
                fn()
        except queue.Empty:
            pass
        except Exception as e:
            print(f"UI queue error: {e}")
        self.root.after(50, self._process_ui_queue)

    # ─── Build UI ───
    def _build_ui(self):
        main = tk.Frame(self.root, bg=BG_MAIN)
        main.pack(fill="both", expand=True, padx=20, pady=20)

        # ── Header ──
        header = tk.Frame(main, bg=BG_MAIN)
        header.pack(fill="x", pady=(0, 16))

        left_header = tk.Frame(header, bg=BG_MAIN)
        left_header.pack(side="left")
        tk.Label(left_header, text="RoBatch", font=("Segoe UI", 20, "bold"),
                 fg=FG_PRIMARY, bg=BG_MAIN).pack(side="left")
        version_badge = tk.Frame(left_header, bg=BG_MAIN, highlightthickness=1,
                                  highlightbackground=BORDER)
        version_badge.pack(side="left", padx=(12, 0), pady=2)
        tk.Label(version_badge, text="v2.1.1", font=("Segoe UI", 10),
                 fg=FG_MUTED, bg=BG_MAIN, padx=8, pady=1).pack()

        # Language switcher
        lang_frame = tk.Frame(header, bg=BG_MAIN)
        lang_frame.pack(side="right")
        self.lang_buttons = {}
        for code in ("ru", "en"):
            btn = tk.Label(lang_frame, text=code.upper(), font=("Segoe UI", 10, "bold"),
                           padx=10, pady=3, cursor="hand2", bg=BG_CARD, fg=FG_MUTED)
            btn.pack(side="left", padx=2)
            btn.bind("<Button-1>", lambda e, c=code: self._set_language(c))
            self.lang_buttons[code] = btn

        # ── Search Bar ──
        search_row = tk.Frame(main, bg=BG_MAIN)
        search_row.pack(fill="x", pady=(0, 16))

        self.search_entry = ModernEntry(search_row)
        self.search_entry.pack(side="left", fill="x", expand=True, ipady=8)
        self.search_entry.bind("<Return>", lambda e: self._do_search())

        self.find_btn = ModernButton(search_row, variant="secondary",
                                     text="", command=self._do_search)
        self.find_btn.pack(side="left", padx=(8, 0))

        # ── Path Row ──
        path_row = tk.Frame(main, bg=BG_MAIN)
        path_row.pack(fill="x", pady=(0, 16))

        self.path_label = tk.Label(path_row, text="", font=("Segoe UI", 11),
                                   fg=FG_MUTED, bg=BG_MAIN, anchor="w")
        self.path_label.pack(side="left")

        self.change_btn = ModernButton(path_row, variant="ghost", text="",
                                       command=self._change_folder)
        self.change_btn.pack(side="right", padx=(8, 0))

        self.open_btn = ModernButton(path_row, variant="ghost", text="",
                                     command=self._open_folder)
        self.open_btn.pack(side="right")

        # ── Results Area (scrollable) ──
        results_container = tk.Frame(main, bg=BG_MAIN)
        results_container.pack(fill="both", expand=True)

        canvas = tk.Canvas(results_container, bg=BG_MAIN, highlightthickness=0)
        scrollbar = ttk.Scrollbar(results_container, orient="vertical", command=canvas.yview)
        self.results_frame = tk.Frame(canvas, bg=BG_MAIN)

        self.results_frame.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        results_window = canvas.create_window((0, 0), window=self.results_frame,
                                              anchor="nw", width=620)
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(results_window, width=e.width))

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        def _on_mousewheel(e):
            # Only scroll when the pointer is actually over the results area,
            # instead of hijacking the wheel for the whole app.
            try:
                w = self.root.winfo_containing(e.x_root, e.y_root)
            except Exception:
                w = None
            while w is not None:
                if w is results_container:
                    canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")
                    return
                w = getattr(w, "master", None)
        canvas.bind_all("<MouseWheel>", _on_mousewheel)

        self._show_placeholder("loading")

        # ── Footer (docked) ──
        footer = tk.Frame(self.root, bg=BG_FOOTER, height=72)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)

        tk.Frame(footer, bg=BORDER, height=1).pack(fill="x")

        footer_inner = tk.Frame(footer, bg=BG_FOOTER)
        footer_inner.pack(fill="both", expand=True, padx=20, pady=12)

        self.status_label = tk.Label(footer_inner, text="", font=("Segoe UI", 11),
                                     fg=FG_SECONDARY, bg=BG_FOOTER)
        self.status_label.pack(side="left", anchor="w")

        btn_row = tk.Frame(footer_inner, bg=BG_FOOTER)
        btn_row.pack(side="right")

        self.launch_btn = ModernButton(btn_row, variant="secondary", text="",
                                       command=self._launch_now, state="disabled")
        self.launch_btn.pack(side="right", padx=(8, 0))

        self.create_btn = ModernButton(btn_row, variant="primary", text="",
                                       command=self._save_shortcut)
        self.create_btn.pack(side="right")
        self.create_btn.set_state(False)

    def _load_icon(self):
        icon_path = resource_path("robatch_icon.png")
        if icon_path.exists():
            try:
                img = Image.open(icon_path)
                img = img.resize((32, 32), Image.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.root.iconphoto(True, photo)
                self.image_refs["icon"] = photo
            except Exception:
                pass

    # ─── Placeholder ───
    def _show_placeholder(self, key):
        self.placeholder_key = key
        self._rebuild_placeholder()

    def _rebuild_placeholder(self):
        if self.placeholder is not None and self.placeholder.winfo_exists():
            self.placeholder.destroy()
        self.placeholder = tk.Label(self.results_frame,
            text=self._t(self.placeholder_key or "hint"),
            font=("Segoe UI", 13), fg=FG_MUTED, bg=BG_MAIN)
        self.placeholder.pack(expand=True, pady=60)

    # ─── Home feed ───
    def _load_home_feed(self):
        """Load a random selection of trending/popular games for the start screen."""
        def run():
            try:
                session_id = str(uuid.uuid4())
                url = f"{EXPLORE_API}?sessionId={session_id}"
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=10) as r:
                    data = json.loads(r.read().decode())
                pool = {}
                for sort in data.get("sorts", []):
                    for g in sort.get("games", []):
                        uid = g.get("universeId")
                        if uid and g.get("rootPlaceId"):
                            pool[uid] = {
                                "name": g.get("name", "Unknown"),
                                "universeId": uid,
                                "rootPlaceId": g["rootPlaceId"],
                                "playing": g.get("playerCount", 0),
                                "votes": g.get("totalUpVotes", 0) + g.get("totalDownVotes", 0),
                            }
                games = list(pool.values())
                if not games:
                    raise ValueError("empty feed")
                random.shuffle(games)
                games = games[:24]
                self.ui_queue.put(lambda: self._render_results(games, header_key="trending"))
            except Exception as e:
                print(f"Home feed error: {e}")
                self.ui_queue.put(lambda: self._show_placeholder("hint"))
        self.executor.submit(run)

    # ─── Actions ───
    def _do_search(self):
        query = self.search_entry.get_query()
        if not query:
            return
        self._clear_results()
        self.last_results = None
        self.last_results_header = None
        self._show_placeholder("searching")
        self.executor.submit(self._search_thread, query)

    def _search_thread(self, query):
        try:
            session_id = str(uuid.uuid4())
            url = (f"{SEARCH_API}?searchQuery={urllib.parse.quote(query)}"
                   f"&pageType=all&limit=20&sessionId={session_id}")
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=10) as r:
                data = json.loads(r.read().decode())

            results = []
            for group in data.get("searchResults", []):
                for g in group.get("contents", []):
                    if g.get("universeId") and g.get("rootPlaceId"):
                        results.append({
                            "name": g.get("name", "Unknown"),
                            "universeId": g["universeId"],
                            "rootPlaceId": g["rootPlaceId"],
                            "playing": g.get("playerCount", 0),
                            "votes": g.get("totalUpVotes", 0) + g.get("totalDownVotes", 0),
                        })
            self.ui_queue.put(lambda: self._render_results(results))
        except Exception as e:
            print(f"Search error: {e}")
            self.ui_queue.put(lambda: self._show_error())

    def _render_results(self, games, header_key=None):
        self._clear_results()
        self.last_results = games
        self.last_results_header = header_key
        if not games:
            self._show_placeholder("nothing_found")
            return
        if header_key:
            tk.Label(self.results_frame, text=self._t(header_key).upper(),
                     font=("Segoe UI", 9, "bold"), fg=FG_MUTED, bg=BG_MAIN,
                     anchor="w").pack(fill="x", pady=(2, 6), padx=4)
        for g in games:
            self._create_game_card(g)

    def _create_game_card(self, game):
        card = Card(self.results_frame)
        card.pack(fill="x", pady=6, padx=2)
        card.bind("<Button-1>", lambda e, g=game: self._select_game(g))

        # Thumbnail
        thumb_lbl = tk.Label(card, bg=BG_CARD, width=52, height=52)
        thumb_lbl.pack(side="left", padx=12, pady=10)
        thumb_lbl.bind("<Button-1>", lambda e, g=game: self._select_game(g))
        self._load_thumbnail(game["universeId"], thumb_lbl)

        # Info
        info = tk.Frame(card, bg=BG_CARD)
        info.pack(side="left", fill="x", expand=True, padx=(0, 12), pady=10)
        info.bind("<Button-1>", lambda e, g=game: self._select_game(g))

        name_lbl = tk.Label(info, text=game["name"], font=("Segoe UI", 13, "bold"),
                            fg=FG_PRIMARY, bg=BG_CARD, anchor="w")
        name_lbl.pack(fill="x")
        name_lbl.bind("<Button-1>", lambda e, g=game: self._select_game(g))

        meta = (f"{self._t('players')} {game['playing']:,}"
                f"  •  {self._t('votes')} {game['votes']:,}")
        meta_lbl = tk.Label(info, text=meta, font=("Segoe UI", 10),
                            fg=FG_MUTED, bg=BG_CARD, anchor="w")
        meta_lbl.pack(fill="x", pady=(2, 0))
        meta_lbl.bind("<Button-1>", lambda e, g=game: self._select_game(g))

        # Selection indicator
        sel_indicator = tk.Frame(card, bg=FG_PRIMARY, width=3)
        sel_indicator.pack_forget()
        card.sel_indicator = sel_indicator

        self.game_cards.append((card, game, sel_indicator))

    def _load_thumbnail(self, uid, label):
        if uid in self.thumb_cache:
            img = self.thumb_cache[uid]
            self.ui_queue.put(lambda: self._set_thumb(label, img))
            return

        def run():
            try:
                url = f"{THUMB_API}?universeIds={uid}&size=150x150&format=Png"
                with urllib.request.urlopen(url, timeout=8) as r:
                    data = json.loads(r.read().decode())
                if not data.get("data") or data["data"][0]["state"] != "Completed":
                    return
                img_url = data["data"][0]["imageUrl"]
                with urllib.request.urlopen(img_url, timeout=8) as r:
                    img = Image.open(r)
                    img.load()
                    img = img.convert("RGBA").resize((52, 52), Image.LANCZOS)
                mask = Image.new("L", (52, 52), 0)
                ImageDraw.Draw(mask).rounded_rectangle((0, 0, 52, 52), 8, 255)
                img.putalpha(mask)
                self.thumb_cache[uid] = img
                self.ui_queue.put(lambda: self._set_thumb(label, img))
            except Exception as e:
                print(f"Thumb error: {e}")
        self.executor.submit(run)

    def _set_thumb(self, label, img):
        try:
            if not label.winfo_exists():
                return
            photo = ImageTk.PhotoImage(img)
            label.config(image=photo)
            label.image = photo
        except Exception as e:
            print(f"Thumb apply error: {e}")

    def _select_game(self, game):
        self.selected_game = game
        self._set_status("selected", game["name"])
        self.create_btn.set_state(True)
        self.launch_btn.config(state="normal")

        for card, g, indicator in self.game_cards:
            if g == game:
                card.config(highlightbackground=BORDER_HOVER)
                indicator.pack(side="right", fill="y")
            else:
                card.config(highlightbackground=BORDER)
                indicator.pack_forget()

    def _clear_results(self):
        for widget in self.results_frame.winfo_children():
            widget.destroy()
        self.game_cards.clear()
        self.placeholder = None
        self.placeholder_key = None
        self.selected_game = None
        self.create_btn.set_state(False)
        self.launch_btn.config(state="disabled")
        self._set_status("no_game")

    def _show_error(self):
        self._clear_results()
        self.last_results = None
        self.last_results_header = None
        self._show_placeholder("search_error")

    def _change_folder(self):
        folder = filedialog.askdirectory(initialdir=str(self.dest_folder),
                                         title=self._t("choose_folder"))
        if folder:
            self.dest_folder = Path(folder)
            self.path_label.config(text=f"{self._t('path_prefix')} {self.dest_folder}")

    def _open_folder(self):
        try:
            if sys.platform == "win32":
                os.startfile(self.dest_folder)
            else:
                webbrowser.open(str(self.dest_folder))
        except Exception as e:
            print(f"Open folder error: {e}")

    def _launch_now(self):
        if not self.selected_game:
            return
        gid = self.selected_game["rootPlaceId"]
        url = f"roblox://placeId={gid}"
        try:
            if sys.platform == "win32":
                os.startfile(url)
            else:
                subprocess.run(["xdg-open", url])
        except Exception as e:
            messagebox.showerror(self._t("error"),
                                 self._t("launch_error", error=e))

    def _save_shortcut(self):
        if not self.selected_game:
            return
        g = self.selected_game
        assets_path = APPDATA_PATH / str(g["universeId"])
        assets_path.mkdir(parents=True, exist_ok=True)

        safe_name = "".join(c for c in g["name"] if c.isalnum() or c in " -_").strip()
        safe_name = safe_name.rstrip(" .")[:80]
        if not safe_name:
            safe_name = f"Roblox {g['universeId']}"
        reserved = {"CON", "PRN", "AUX", "NUL",
                    *(f"COM{i}" for i in range(1, 10)),
                    *(f"LPT{i}" for i in range(1, 10))}
        if safe_name.upper() in reserved:
            safe_name = f"_{safe_name}"
        self._set_status("generating")

        def run():
            try:
                # 1. Icon
                ico = assets_path / "game.ico"
                self._make_ico(g["universeId"], ico)

                # 2. Bat
                bat = assets_path / "launch.bat"
                with open(bat, "w", encoding="utf-8") as f:
                    f.write(f'@echo off\nstart "" "roblox://placeId={g["rootPlaceId"]}"\nexit')

                # 3. Shortcut
                lnk = self.dest_folder / f"{safe_name}.lnk"
                ps = f"""$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut('{lnk}')
$Shortcut.TargetPath = '{bat}'
$Shortcut.IconLocation = '{ico}'
$Shortcut.WorkingDirectory = '{self.dest_folder}'
$Shortcut.Save()"""
                subprocess.run(["powershell", "-NoProfile", "-Command", ps],
                               capture_output=True, check=True)

                name = g["name"]
                folder = str(self.dest_folder)
                self.ui_queue.put(lambda: messagebox.showinfo(
                    self._t("done"), self._t("shortcut_created", name=name, folder=folder)))
                self.ui_queue.put(lambda: self._set_status("done", name))
            except Exception as e:
                print(f"Shortcut error: {e}")
                err = str(e)
                self.ui_queue.put(lambda: messagebox.showerror(
                    self._t("error"), self._t("shortcut_error", error=err)))
                self.ui_queue.put(lambda: self._set_status("error"))

        self.executor.submit(run)

    def _make_ico(self, uid, path):
        try:
            url = f"{THUMB_API}?universeIds={uid}&size=256x256&format=Png"
            with urllib.request.urlopen(url, timeout=8) as r:
                data = json.loads(r.read().decode())
            if not data.get("data") or data["data"][0]["state"] != "Completed":
                return
            img_url = data["data"][0]["imageUrl"]
            with urllib.request.urlopen(img_url, timeout=8) as r:
                png = r.read()
            # Let Pillow build a proper multi-size ICO header; hand-rolling it
            # with struct produced fragile files on some Windows builds.
            from PIL import Image
            import io
            img = Image.open(io.BytesIO(png)).convert("RGBA")
            img.save(path, format="ICO",
                     sizes=[(256, 256), (128, 128), (64, 64),
                            (48, 48), (32, 32), (16, 16)])
        except Exception as e:
            print(f"ICO error: {e}")


# ─── Entry Point ───
def main():
    try:
        from PIL import Image, ImageTk, ImageDraw  # noqa: F401
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "pillow", "-q"], check=False)

    root = tk.Tk()
    app = RoBatchApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

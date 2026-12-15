
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import vlc
import requests
import threading
import os
import re
from pathlib import Path
from urllib.parse import urlparse, unquote

# ---------------- CONFIGURATION ----------------

BG = "#080D14"
PANEL = "#111B27"
CYAN = "#36E9E5"
TEXT = "#E8F1F5"
MUTED = "#8997A5"
GREEN = "#12C76A"
RED = "#FF6666"

DOWNLOAD_FOLDER = Path(__file__).parent / "MusicDownloads"
MAX_DOWNLOAD_SIZE = 100 * 1024 * 1024

AUDIO_EXTENSIONS = (".mp3", ".wav", ".flac", ".ogg", ".m4a")

RADIO_STATIONS = {
    "BBC Radio 1": (
        "https://as-hls-ww-live.akamaized.net/"
        "pool_01505109/live/ww/bbc_radio_one/"
        "bbc_radio_one.isml/bbc_radio_one-audio=320000.norewind.m3u8"
    ),
    "BBC 6 Music": (
        "https://as-hls-ww-live.akamaized.net/"
        "pool_81827798/live/ww/bbc_6music/"
        "bbc_6music.isml/bbc_6music-audio=320000.norewind.m3u8"
    ),
}


class MusicDashboard:

    def __init__(self, root):
        self.root = root
        self.root.title("Fuel Dashboard - Music")
        self.root.geometry("850x760")
        self.root.minsize(500, 650)
        self.root.configure(bg=BG)

        try:
            self.instance = vlc.Instance(
                "--no-video",
                "--quiet"
            )
            self.player = self.instance.media_player_new()
        except Exception as error:
            messagebox.showerror(
                "VLC Error",
                "Could not start VLC.\n\n"
                "Install the VLC desktop application and restart.\n\n"
                + str(error)
            )
            raise

        self.current_playlist = []
        self.current_index = -1
        self.current_radio = None
        self.is_paused = False
        self.closing = False
        self.download_thread = None

        DOWNLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

        self.create_interface()
        self.load_downloaded_songs()

        self.root.protocol("WM_DELETE_WINDOW", self.close)

    # ---------------- INTERFACE ----------------

    def create_interface(self):

        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=25, pady=(15, 8))

        tk.Label(
            header,
            text="FUEL DASHBOARD",
            bg=BG,
            fg=TEXT,
            font=("Arial", 15, "bold")
        ).pack(side="left")

        tk.Label(
            header,
            text="MUSIC",
            bg="#103B2A",
            fg=GREEN,
            font=("Arial", 10, "bold"),
            padx=10,
            pady=4
        ).pack(side="right")

        # Now playing

        player_card = tk.Frame(self.root, bg=PANEL)
        player_card.pack(fill="x", padx=15, pady=10)

        tk.Label(
            player_card,
            text="NOW PLAYING",
            bg=PANEL,
            fg=MUTED,
            font=("Arial", 10)
        ).pack(anchor="w", padx=15, pady=(14, 4))

        self.track_label = tk.Label(
            player_card,
            text="No music playing",
            bg=PANEL,
            fg=CYAN,
            font=("Arial", 20, "bold"),
            wraplength=700
        )
        self.track_label.pack(padx=15, pady=4)

        self.status_label = tk.Label(
            player_card,
            text="Ready when you are",
            bg=PANEL,
            fg=MUTED,
            font=("Arial", 10)
        )
        self.status_label.pack(pady=(2, 5))

        controls = tk.Frame(player_card, bg=PANEL)
        controls.pack(pady=(5, 15))

        self.make_button(
            controls, "◀", self.previous_track, small=True
        ).pack(side="left", padx=8)

        self.make_button(
            controls, "▶", self.play, primary=True
        ).pack(side="left", padx=8)

        self.make_button(
            controls, "Ⅱ", self.pause
        ).pack(side="left", padx=8)

        self.make_button(
            controls, "■", self.stop
        ).pack(side="left", padx=8)

        self.make_button(
            controls, "▶|", self.next_track, small=True
        ).pack(side="left", padx=8)

        # Internet radio

        radio = tk.Frame(self.root, bg=BG)
        radio.pack(fill="x", padx=15, pady=8)

        tk.Label(
            radio,
            text="Internet Radio",
            bg=BG,
            fg=TEXT,
            font=("Arial", 13, "bold")
        ).pack(anchor="w", pady=(0, 10))

        radio_row = tk.Frame(radio, bg=PANEL)
        radio_row.pack(fill="x")

        radio_content = tk.Frame(radio_row, bg=PANEL)
        radio_content.pack(
            side="left",
            fill="both",
            expand=True,
            padx=12,
            pady=12
        )

        self.station_var = tk.StringVar()

        tk.Label(
            radio_content,
            text="Select station",
            bg=PANEL,
            fg=CYAN,
            font=("Arial", 11, "bold")
        ).pack(anchor="w")

        self.station_menu = ttk.Combobox(
            radio_content,
            textvariable=self.station_var,
            values=list(RADIO_STATIONS.keys()),
            state="readonly",
            font=("Arial", 10)
        )
        self.station_menu.pack(fill="x", pady=(7, 5))
        self.station_menu.bind(
            "<<ComboboxSelected>>",
            self.select_radio
        )

        tk.Label(
            radio_content,
            text="Choose your radio",
            bg=PANEL,
            fg=MUTED,
            font=("Arial", 10)
        ).pack(anchor="w")

        tk.Label(
            radio_row,
            text="ONLINE",
            bg="#103B2A",
            fg=GREEN,
            font=("Arial", 9, "bold"),
            padx=8,
            pady=5
        ).pack(side="right", padx=10)

        radio_buttons = tk.Frame(radio, bg=BG)
        radio_buttons.pack(pady=7)

        self.make_button(
            radio_buttons, "PREVIOUS", self.previous_radio
        ).pack(side="left", padx=4)

        self.make_button(
            radio_buttons, "PLAY RADIO", self.play_radio, primary=True
        ).pack(side="left", padx=4)

        self.make_button(
            radio_buttons, "NEXT", self.next_radio
        ).pack(side="left", padx=4)

        self.make_button(
            radio,
            "+ Add radio station",
            self.toggle_station_form,
            simple=True
        ).pack(anchor="w", pady=4)

        self.station_form = tk.Frame(radio, bg=BG)

        self.radio_name_entry = self.make_entry(
            self.station_form, "Station name"
        )
        self.radio_name_entry.pack(fill="x", pady=4)

        self.radio_url_entry = self.make_entry(
            self.station_form, "Direct stream URL"
        )
        self.radio_url_entry.pack(fill="x", pady=4)

        self.make_button(
            self.station_form, "SAVE STATION", self.add_radio
        ).pack(anchor="w", pady=5)

        # My music

        library = tk.Frame(self.root, bg=BG)
        library.pack(fill="both", expand=True, padx=15, pady=8)

        tk.Label(
            library,
            text="My Music",
            bg=BG,
            fg=TEXT,
            font=("Arial", 13, "bold")
        ).pack(anchor="w", pady=(0, 10))

        self.library_toggle = self.make_button(
            library,
            "♫   My music library                         +",
            self.toggle_library,
            card=True
        )
        self.library_toggle.pack(fill="x")

        self.library_content = tk.Frame(library, bg=BG)

        library_buttons = tk.Frame(
            self.library_content, bg=BG
        )
        library_buttons.pack(fill="x", pady=7)

        self.make_button(
            library_buttons, "ADD MUSIC", self.add_music
        ).pack(side="left", padx=(0, 5))

        self.make_button(
            library_buttons, "REMOVE", self.remove_song
        ).pack(side="left", padx=5)

        self.song_list = tk.Listbox(
            self.library_content,
            bg=PANEL,
            fg=TEXT,
            selectbackground="#20505A",
            selectforeground="white",
            font=("Arial", 10),
            relief="flat",
            bd=0,
            height=5,
            activestyle="none"
        )
        self.song_list.pack(fill="both", expand=True, pady=5)
        self.song_list.bind(
            "<Double-Button-1>",
            self.play_selected_song
        )

        # Downloads

        download = tk.Frame(self.root, bg=BG)
        download.pack(fill="x", padx=15, pady=8)

        tk.Label(
            download,
            text="Downloads",
            bg=BG,
            fg=TEXT,
            font=("Arial", 13, "bold")
        ).pack(anchor="w", pady=(0, 10))

        self.download_toggle = self.make_button(
            download,
            "⇩   Download permitted music",
            self.toggle_download,
            card=True
        )
        self.download_toggle.pack(fill="x")

        self.download_content = tk.Frame(download, bg=BG)

        self.download_url = self.make_entry(
            self.download_content,
            "Permitted direct audio URL"
        )
        self.download_url.pack(fill="x", pady=(10, 4))

        self.download_name = self.make_entry(
            self.download_content,
            "File name (optional)"
        )
        self.download_name.pack(fill="x", pady=4)

        self.download_button = self.make_button(
            self.download_content, "DOWNLOAD", self.download_song
        )
        self.download_button.pack(anchor="w", pady=7)

        # Volume

        volume_frame = tk.Frame(self.root, bg=BG)
        volume_frame.pack(fill="x", padx=15, pady=(8, 15))

        tk.Label(
            volume_frame,
            text="VOLUME",
            bg=BG,
            fg=MUTED,
            font=("Arial", 10)
        ).pack(anchor="w")

        self.volume = tk.Scale(
            volume_frame,
            from_=0,
            to=100,
            orient="horizontal",
            bg=BG,
            fg=TEXT,
            troughcolor="#263744",
            activebackground=CYAN,
            highlightthickness=0,
            bd=0,
            showvalue=False,
            command=self.change_volume
        )
        self.volume.set(70)
        self.volume.pack(fill="x")

    # ---------------- DESIGN HELPERS ----------------

    def make_button(
        self, parent, text, command,
        primary=False, small=False, card=False, simple=False
    ):

        if card:
            return tk.Button(
                parent,
                text=text,
                command=command,
                bg=PANEL,
                fg=TEXT,
                activebackground="#1A2938",
                activeforeground=CYAN,
                relief="flat",
                bd=0,
                font=("Arial", 11, "bold"),
                anchor="w",
                padx=15,
                pady=15,
                cursor="hand2"
            )

        if simple:
            return tk.Button(
                parent,
                text=text,
                command=command,
                bg=BG,
                fg=CYAN,
                activebackground=BG,
                activeforeground=TEXT,
                relief="flat",
                bd=0,
                font=("Arial", 10),
                cursor="hand2"
            )

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=CYAN if primary else "#172B3A",
            fg=BG if primary else CYAN,
            activebackground="#254454",
            activeforeground="white",
            relief="flat",
            bd=0,
            font=("Arial", 11 if primary else 9, "bold"),
            cursor="hand2",
            padx=13 if not small else 9,
            pady=9 if not small else 6
        )

    def make_entry(self, parent, placeholder):

        entry = tk.Entry(
            parent,
            bg=PANEL,
            fg=TEXT,
            insertbackground="white",
            relief="flat",
            bd=0,
            font=("Arial", 10)
        )
        entry.insert(0, placeholder)

        def clear_placeholder(event):
            if entry.get() == placeholder:
                entry.delete(0, tk.END)

        entry.bind("<FocusIn>", clear_placeholder)
        return entry

    def set_status(self, message, color=MUTED):
        if not self.closing:
            self.status_label.config(text=message, fg=color)

    # ---------------- COLLAPSIBLE SECTIONS ----------------

    def toggle_library(self):
        if self.library_content.winfo_manager():
            self.library_content.pack_forget()
            self.library_toggle.config(
                text="♫   My music library                         +"
            )
        else:
            self.library_content.pack(fill="both", expand=True)
            self.library_toggle.config(
                text="♫   My music library                         −"
            )

    def toggle_download(self):
        if self.download_content.winfo_manager():
            self.download_content.pack_forget()
            self.download_toggle.config(
                text="⇩   Download permitted music"
            )
        else:
            self.download_content.pack(fill="x")
            self.download_toggle.config(
                text="⇩   Download permitted music     −"
            )

    def toggle_station_form(self):
        if self.station_form.winfo_manager():
            self.station_form.pack_forget()
        else:
            self.station_form.pack(fill="x", pady=5)

    # ---------------- RADIO ----------------

    def select_radio(self, event=None):
        name = self.station_var.get()
        if name:
            self.track_label.config(text=name)

    def play_radio(self):

        name = self.station_var.get()
        url = RADIO_STATIONS.get(name)

        if not url:
            messagebox.showwarning(
                "Radio", "Select a radio station first."
            )
            return

        try:
            self.player.stop()

            media = self.instance.media_new(url)
            media.add_option(":http-reconnect")
            media.add_option(":network-caching=3000")

            self.player.set_media(media)
            self.player.audio_set_volume(self.volume.get())

            result = self.player.play()

            if result == -1:
                raise RuntimeError(
                    "VLC could not start this stream. "
                    "The station may be unavailable or blocked."
                )

            self.current_radio = name
            self.current_index = -1
            self.is_paused = False

            self.track_label.config(text=name)
            self.set_status("CONNECTING TO RADIO...", CYAN)

            self.root.after(7000, self.check_radio)

        except Exception as error:
            self.set_status("RADIO ERROR", RED)
            messagebox.showerror("Radio Error", str(error))

    def check_radio(self):
        if self.closing or not self.current_radio or self.is_paused:
            return

        state = self.player.get_state()

        if state == vlc.State.Error:
            self.set_status("RADIO CONNECTION FAILED", RED)
            messagebox.showerror(
                "Radio Error",
                "VLC could not play this station. "
                "Check your internet connection or try another stream."
            )
        elif state == vlc.State.Playing:
            self.set_status("RADIO PLAYING", GREEN)
        elif state == vlc.State.Opening or state == vlc.State.Buffering:
            self.set_status("BUFFERING RADIO...", CYAN)

    def add_radio(self):

        name = self.radio_name_entry.get().strip()
        url = self.radio_url_entry.get().strip()

        if not name or name == "Station name" or not url or url == "Direct stream URL":
            messagebox.showwarning(
                "Radio", "Enter a station name and stream URL."
            )
            return

        if not url.startswith(("http://", "https://")):
            messagebox.showwarning(
                "Radio", "Enter a valid HTTP or HTTPS URL."
            )
            return

        if name in RADIO_STATIONS:
            messagebox.showwarning(
                "Radio", "That station already exists."
            )
            return

        RADIO_STATIONS[name] = url
        self.station_menu["values"] = list(RADIO_STATIONS.keys())
        self.station_var.set(name)

        self.radio_name_entry.delete(0, tk.END)
        self.radio_url_entry.delete(0, tk.END)

        self.toggle_station_form()
        self.set_status("STATION ADDED", CYAN)

    def change_radio(self, step):
        names = list(RADIO_STATIONS.keys())
        if not names:
            return

        current = self.station_var.get()
        index = names.index(current) if current in names else 0
        index = (index + step) % len(names)

        self.station_var.set(names[index])
        self.play_radio()

    def previous_radio(self):
        self.change_radio(-1)

    def next_radio(self):
        self.change_radio(1)

    # ---------------- MUSIC LIBRARY ----------------

    def add_music(self):

        files = filedialog.askopenfilenames(
            title="Select music",
            filetypes=[
                ("Audio files", "*.mp3 *.wav *.flac *.ogg *.m4a"),
                ("All files", "*.*")
            ]
        )

        for file in files:
            path = str(Path(file).resolve())

            if path not in self.current_playlist:
                self.current_playlist.append(path)
                self.song_list.insert(tk.END, Path(path).name)

        if files:
            self.set_status("MUSIC ADDED", CYAN)

    def load_downloaded_songs(self):
        for file in DOWNLOAD_FOLDER.iterdir():
            if file.is_file() and file.suffix.lower() in AUDIO_EXTENSIONS:
                path = str(file.resolve())

                if path not in self.current_playlist:
                    self.current_playlist.append(path)
                    self.song_list.insert(tk.END, file.name)

    def remove_song(self):

        selection = self.song_list.curselection()
        if not selection:
            messagebox.showinfo("Music", "Select a song to remove.")
            return

        index = selection[0]

        if index == self.current_index:
            self.stop()
            self.current_index = -1
        elif self.current_index > index:
            self.current_index -= 1

        self.song_list.delete(index)
        del self.current_playlist[index]

        self.set_status("SONG REMOVED", MUTED)

    def play_selected_song(self, event=None):

        selection = self.song_list.curselection()
        if not selection:
            return

        self.current_radio = None
        self.current_index = selection[0]
        self.play_current_song()

    def play_current_song(self):

        if not 0 <= self.current_index < len(self.current_playlist):
            return

        path = self.current_playlist[self.current_index]

        if not Path(path).is_file():
            messagebox.showerror(
                "Playback Error",
                "This music file could not be found."
            )
            return

        try:
            self.player.stop()

            media = self.instance.media_new_path(path)
            self.player.set_media(media)
            self.player.audio_set_volume(self.volume.get())
            self.player.play()

            self.current_radio = None
            self.is_paused = False

            self.track_label.config(text=Path(path).name)
            self.set_status("PLAYING MUSIC", GREEN)

            self.song_list.selection_clear(0, tk.END)
            self.song_list.selection_set(self.current_index)
            self.song_list.see(self.current_index)

        except Exception as error:
            messagebox.showerror("Playback Error", str(error))

    # ---------------- PLAYBACK ----------------

    def play(self):

        if self.current_radio:
            if self.is_paused:
                self.player.pause()
                self.is_paused = False
                self.set_status("PLAYING RADIO", GREEN)
            else:
                self.play_radio()
            return

        if self.current_index < 0 and self.current_playlist:
            self.current_index = 0

        if self.current_index >= 0:
            self.play_current_song()
        else:
            messagebox.showinfo(
                "Music", "Add or select a song first."
            )

    def pause(self):

        if self.player.get_media() is None:
            return

        self.player.pause()
        self.is_paused = not self.is_paused

        if self.is_paused:
            self.set_status("PAUSED", MUTED)
        else:
            self.set_status("PLAYING", GREEN)

    def stop(self):
        self.player.stop()
        self.is_paused = False
        self.current_radio = None
        self.set_status("STOPPED", MUTED)

    def next_song(self):

        if not self.current_playlist:
            return

        self.current_radio = None
        self.current_index = (
            self.current_index + 1
        ) % len(self.current_playlist)

        self.play_current_song()

    def previous_song(self):

        if not self.current_playlist:
            return

        self.current_radio = None
        self.current_index = (
            self.current_index - 1
        ) % len(self.current_playlist)

        self.play_current_song()

    def next_track(self):
        if self.current_radio:
            self.next_radio()
        else:
            self.next_song()

    def previous_track(self):
        if self.current_radio:
            self.previous_radio()
        else:
            self.previous_song()

    def change_volume(self, value):
        self.player.audio_set_volume(int(float(value)))

    # ---------------- DOWNLOADS ----------------

    def download_song(self):

        if self.download_thread and self.download_thread.is_alive():
            messagebox.showinfo(
                "Download", "A download is already in progress."
            )
            return

        url = self.download_url.get().strip()
        filename = self.download_name.get().strip()

        if not url or url == "Permitted direct audio URL":
            messagebox.showwarning(
                "Download", "Enter a download URL."
            )
            return

        if not url.startswith(("https://", "http://")):
            messagebox.showwarning(
                "Download", "Enter a valid HTTP or HTTPS URL."
            )
            return

        if not filename or filename == "File name (optional)":
            filename = unquote(os.path.basename(urlparse(url).path))

        filename = Path(filename).name

        if not filename or filename in (".", ".."):
            messagebox.showwarning(
                "Download", "Enter a valid file name."
            )
            return

        if not re.fullmatch(
            r"[\w .()-]+\.(mp3|wav|flac|ogg|m4a)",
            filename,
            re.I
        ):
            messagebox.showwarning(
                "Download",
                "Use a filename ending in mp3, wav, flac, ogg or m4a."
            )
            return

        destination = DOWNLOAD_FOLDER / filename

        if destination.exists():
            messagebox.showwarning(
                "Download", "A file with that name already exists."
            )
            return

        self.download_button.config(state="disabled")
        self.set_status("DOWNLOADING...", CYAN)

        self.download_thread = threading.Thread(
            target=self.download_worker,
            args=(url, destination),
            daemon=True
        )
        self.download_thread.start()

    def download_worker(self, url, destination):

        try:
            total = 0

            with requests.get(
                url,
                stream=True,
                timeout=(10, 30),
                headers={"User-Agent": "Mozilla/5.0"}
            ) as response:

                response.raise_for_status()

                content_type = response.headers.get(
                    "Content-Type", ""
                ).lower()

                if "text/html" in content_type:
                    raise ValueError(
                        "This URL points to a webpage, not an audio file."
                    )

                with open(destination, "wb") as file:
                    for chunk in response.iter_content(8192):
                        if not chunk:
                            continue

                        total += len(chunk)

                        if total > MAX_DOWNLOAD_SIZE:
                            raise ValueError(
                                "The file exceeds the 100 MB limit."
                            )

                        file.write(chunk)

            self.safe_after(
                lambda: self.download_complete(destination)
            )

        except Exception as error:

            try:
                if destination.exists():
                    destination.unlink()
            except OSError:
                pass

            self.safe_after(
                lambda message=str(error): self.download_failed(message)
            )

    def safe_after(self, callback):
        if self.closing:
            return
        try:
            self.root.after(0, callback)
        except tk.TclError:
            pass

    def download_complete(self, destination):

        if self.closing:
            return

        path = str(destination.resolve())

        if path not in self.current_playlist:
            self.current_playlist.append(path)
            self.song_list.insert(tk.END, destination.name)

        self.download_url.delete(0, tk.END)
        self.download_name.delete(0, tk.END)

        self.download_button.config(state="normal")
        self.set_status("DOWNLOAD COMPLETE", GREEN)

        messagebox.showinfo(
            "Download",
            destination.name + " was saved to MusicDownloads."
        )

    def download_failed(self, error):

        if self.closing:
            return

        self.download_button.config(state="normal")
        self.set_status("DOWNLOAD FAILED", RED)

        messagebox.showerror("Download Error", error)

    # ---------------- CLOSE ----------------

    def close(self):

        self.closing = True

        try:
            self.player.stop()
            self.player.release()
            self.instance.release()
        except Exception:
            pass

        self.root.destroy()


# ---------------- START APPLICATION ----------------

if __name__ == "__main__":

    root = tk.Tk()

    try:
        app = MusicDashboard(root)
        root.mainloop()

    except Exception as error:
        messagebox.showerror(
            "Application Error",
            str(error)
        )
        try:
            root.destroy()
        except tk.TclError:
            pass

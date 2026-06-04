import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path


class FileCategory:
    def __init__(self, name, extensions):
        self.name = name
        self.extensions = [e.lower() for e in extensions]

    def matches(self, suffix):
        return suffix.lower() in self.extensions


class FileOrganizer:
    DEFAULT_CATEGORIES = [
        FileCategory("Images",      [".jpg", ".jpeg", ".png", ".gif", ".webp"]),
        FileCategory("Documents",   [".pdf", ".docx", ".txt", ".xlsx", ".csv"]),
        FileCategory("Compressed",  [".zip", ".rar", ".7z", ".tar", ".gz"]),
        FileCategory("Audio",       [".mp3", ".wav", ".aac", ".flac", ".ogg"]),
        FileCategory("Video",       [".mp4", ".mkv", ".avi", ".mov", ".webm"]),
        FileCategory("Executables", [".exe", ".msi", ".bat", ".sh"]),
        FileCategory("Code",        [".py", ".js", ".c", ".cpp", ".h", ".html", ".css"]),
    ]

    def __init__(self):
        self.categories = list(self.DEFAULT_CATEGORIES)

    def _resolve_dest(self, src, dest_folder):
        dest = dest_folder / src.name
        if not dest.exists():
            return dest
        base, ext = src.stem, src.suffix
        i = 1
        while (dest_folder / f"{base}_{i}{ext}").exists():
            i += 1
        return dest_folder / f"{base}_{i}{ext}"

    def _get_category(self, suffix):
        for cat in self.categories:
            if cat.matches(suffix):
                return cat.name
        return None

    def organize(self, folder):
        script_path = Path(sys.argv[0]).resolve()
        files = [f for f in folder.iterdir() if f.is_file() and f.resolve() != script_path]

        cat_paths = {}
        for cat in self.categories:
            p = folder / cat.name
            p.mkdir(exist_ok=True)
            cat_paths[cat.name] = p
        others = folder / "Others"
        others.mkdir(exist_ok=True)
        cat_paths["Others"] = others

        results = []
        for item in files:
            category = self._get_category(item.suffix) or "Others"
            try:
                dest = self._resolve_dest(item, cat_paths[category])
                item.rename(dest)
                results.append((item.name, category, None))
            except Exception as e:
                results.append((item.name, category, str(e)))

        return results


class App(tk.Tk):
    PALETTE = {
        "bg":      "#0d0f13",
        "surface": "#13161d",
        "border":  "#1e2330",
        "accent":  "#00e5a0",
        "accent2": "#00bfff",
        "fg":      "#c8d0e0",
        "fg_dim":  "#5a6278",
        "moved":   "#00e5a0",
        "error":   "#ff4f6d",
        "others":  "#a78bfa",
    }

    def __init__(self):
        super().__init__()
        self.title("File Organizer")
        self.configure(bg=self.PALETTE["bg"])
        self.geometry("680x500")
        self.resizable(True, True)
        self.organizer = FileOrganizer()
        self._build()

    def _btn(self, parent, text, color, cmd, width=14):
        return tk.Button(
            parent, text=text, font=("Courier", 10, "bold"),
            bg=self.PALETTE["surface"], fg=color,
            activebackground=self.PALETTE["border"],
            activeforeground=color,
            relief="flat", bd=0, padx=12, pady=8,
            width=width, cursor="hand2", command=cmd,
        )

    def _build(self):
        P = self.PALETTE

        tk.Label(self, text="FILE ORGANIZER", font=("Courier", 15, "bold"),
                 bg=P["bg"], fg=P["accent"]).pack(anchor="w", padx=20, pady=(16, 0))

        tk.Frame(self, bg=P["border"], height=1).pack(fill="x", padx=20, pady=10)

        tk.Label(self, text="Target Folder", font=("Courier", 9),
                 bg=P["bg"], fg=P["fg_dim"]).pack(anchor="w", padx=20)

        row = tk.Frame(self, bg=P["bg"])
        row.pack(fill="x", padx=20, pady=(4, 10))

        self.folder_var = tk.StringVar()
        tk.Entry(row, textvariable=self.folder_var, font=("Courier", 10),
                 bg=P["surface"], fg=P["fg"], insertbackground=P["accent"],
                 relief="flat", bd=6).pack(side="left", fill="x", expand=True)

        self._btn(row, "Browse", P["accent"], self._browse, width=8).pack(side="left", padx=(8, 0))

        btn_bar = tk.Frame(self, bg=P["bg"])
        btn_bar.pack(fill="x", padx=20, pady=(0, 10))

        self.run_btn = self._btn(btn_bar, "▶  Organize Files", P["accent"], self._start)
        self.run_btn.pack(side="left")

        self._btn(btn_bar, "Clear Log", P["fg_dim"], self._clear, width=10).pack(side="right")

        log_frame = tk.Frame(self, bg=P["surface"], highlightthickness=1,
                             highlightbackground=P["border"])
        log_frame.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        self.log = tk.Text(
            log_frame, font=("Courier", 9),
            bg=P["surface"], fg=P["fg"],
            relief="flat", bd=0, state="disabled", wrap="none",
        )
        self.log.tag_configure("moved",  foreground=P["moved"])
        self.log.tag_configure("error",  foreground=P["error"])
        self.log.tag_configure("others", foreground=P["others"])
        self.log.tag_configure("info",   foreground=P["accent2"])

        sb = tk.Scrollbar(log_frame, command=self.log.yview,
                          bg=P["surface"], troughcolor=P["surface"], bd=0, width=8)
        sb.pack(side="right", fill="y")
        self.log.configure(yscrollcommand=sb.set)
        self.log.pack(fill="both", expand=True, padx=6, pady=6)

    def _browse(self):
        path = filedialog.askdirectory(title="Select folder to organize")
        if path:
            self.folder_var.set(path)

    def _clear(self):
        self.log.config(state="normal")
        self.log.delete("1.0", "end")
        self.log.config(state="disabled")

    def _start(self):
        path_str = self.folder_var.get().strip()
        if not path_str:
            messagebox.showwarning("No folder", "Please select a folder first.")
            return
        folder = Path(path_str)
        if not folder.is_dir():
            messagebox.showerror("Invalid", f"Not a valid directory:\n{path_str}")
            return
        self.run_btn.config(state="disabled")
        threading.Thread(target=self._run, args=(folder,), daemon=True).start()

    def _run(self, folder):
        results = self.organizer.organize(folder)
        self.after(0, self._show_results, results)

    def _show_results(self, results):
        self.run_btn.config(state="normal")
        moved = errors = 0
        for name, cat, err in results:
            if err:
                self._log(f"  x  {name}: {err}\n", "error")
                errors += 1
            elif cat == "Others":
                self._log(f"  ->  {name:<34} Others\n", "others")
                moved += 1
            else:
                self._log(f"  ok  {name:<34} {cat}\n", "moved")
                moved += 1
        self._log(f"\n  Done — {moved} moved, {errors} errors\n", "info")

    def _log(self, text, tag=""):
        self.log.config(state="normal")
        self.log.insert("end", text, tag) if tag else self.log.insert("end", text)
        self.log.see("end")
        self.log.config(state="disabled")


if __name__ == "__main__":
    App().mainloop()

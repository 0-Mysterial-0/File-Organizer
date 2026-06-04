# File Organizer

A lightweight desktop app that automatically sorts files in any folder into named subfolders by category — built with Python and tkinter.

---

## Features

- Organizes files into categories: **Images, Documents, Compressed, Audio, Video, Executables, Code**
- Files that don't match any category go into an **Others** folder
- Handles **duplicate filenames** automatically (renames as `file_1.ext`, `file_2.ext`, etc.)
- Clean dark-themed GUI — no terminal needed
- Runs **without Python installed** (standalone `.exe`)

---

## Categories

| Folder | Extensions |
|---|---|
| Images | `.jpg` `.jpeg` `.png` `.gif` `.webp` |
| Documents | `.pdf` `.docx` `.txt` `.xlsx` `.csv` |
| Compressed | `.zip` `.rar` `.7z` `.tar` `.gz` |
| Audio | `.mp3` `.wav` `.aac` `.flac` `.ogg` |
| Video | `.mp4` `.mkv` `.avi` `.mov` `.webm` |
| Executables | `.exe` `.msi` `.bat` `.sh` |
| Code | `.py` `.js` `.c` `.cpp` `.h` `.html` `.css` |
| Others | everything else |

---

## Usage

1. Download and run `FileOrganizer.exe`
2. Click **Browse** and select the folder you want to organize
3. Click **▶ Organize Files**
4. Watch the log for results — green = moved, purple = Others, red = error

---

## Building from Source

**Requirements:** Python 3.8+, PyInstaller

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name="FileOrganizer" project.py
```

The executable will be in the `dist/` folder.

---

## Notes

- The script file itself is never moved when organizing the folder it lives in
- Subfolders inside the target folder are left untouched — only top-level files are organized
- The log can be cleared anytime with the **Clear Log** button

---

## License

MIT — free to use and modify.

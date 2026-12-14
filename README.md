# PDF Fusion — Cross-platform desktop application

PDF Fusion is a Python desktop PDF utility. The same Tkinter application source runs on **Linux Mint Cinnamon 22.3, Windows 10/11, and macOS**, provided a supported Python version and the dependencies are installed.

## Features

- Add multiple PDFs
- Reorder the merge queue
- Remove files from the queue
- Merge PDFs in queue order
- Keep outlines/bookmarks where supported
- Preview the first page (PyMuPDF + Pillow)
- Split a PDF into one file per page
- Rotate all pages in a PDF
- Delete or rotate selected pages and save an edited copy
- Dark/light theme switch
- Optional drag-and-drop (tkinterdnd2)

## Windows 10/11

1. Install Python 3.10 or newer from https://www.python.org/downloads/windows/
2. During Python installation, enable **Add Python to PATH**.
3. Extract this ZIP.
4. Double-click `setup_windows.bat` and let it install the dependencies.
5. Double-click `run_windows.bat` to launch the app.

### Build a Windows application folder

After setup, double-click `build_windows.bat`.

The result is:

```text
dist\PDF-Fusion\PDF-Fusion.exe
```

Keep the entire `PDF-Fusion` folder together; this is a PyInstaller one-folder build. Build on Windows for Windows. A Linux PyInstaller build does not produce a Windows executable, and vice versa.

## Linux Mint Cinnamon 22.3

Open a terminal in the extracted folder and run:

```bash
chmod +x *.sh
./install_mint.sh
```

Launch with `./run.sh` or search for PDF Fusion in the Cinnamon menu.

To build a Linux package folder:

```bash
./build_linux.sh
```

To install that build into the Cinnamon menu:

```bash
./install_bundle.sh
```

## macOS

Install Python 3.10 or newer, then from Terminal in this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python pdf_fusion.py
```

For a macOS app bundle, install PyInstaller in the venv and run:

```bash
pyinstaller --noconfirm --clean --windowed --onedir --name PDF-Fusion pdf_fusion.py
```

Build on macOS for macOS. Packaging should be tested on the target macOS version.

## Dependencies

- `pypdf`: PDF manipulation
- `Pillow`: preview image support
- `PyMuPDF`: first-page preview rendering
- `tkinterdnd2`: optional drag-and-drop
- Tkinter: GUI toolkit, usually bundled with python.org Python on Windows/macOS; on Linux Mint install it with `sudo apt install python3-tk`.

## Important platform notes

- The Python application source is cross-platform; installation and packaging commands differ by operating system.
- PyInstaller is not a cross-compiler. Build a Windows executable on Windows, a Linux build on Linux, and a macOS app on macOS.
- Linux Mint 22.3 is the primary tested-target configuration for the supplied Linux scripts. Windows and macOS packaging must be built and tested on those operating systems.
- PDFs requiring a non-empty password are not currently supported.
- The app writes output files to locations chosen in save dialogs. Keep backups of important documents.

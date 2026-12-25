# CreatorKit — Image Studio

A lightweight, open-source desktop toolkit for resizing and exporting images for YouTube and social media. Image processing is local and requires no API key. CreatorKit is an early-stage project, not a video editor yet.

## Features (v0.2)

- YouTube thumbnail (1280×720), Shorts/Reels (1080×1920), square (1080×1080) and custom dimensions
- Fit with padding, crop to fill, or stretch
- Original and encoded output previews
- JPEG, PNG and WebP export, adjustable JPEG/WebP quality and actual encoded-size comparison
- EXIF orientation correction, transparency for PNG/WebP and original-file overwrite protection
- Optional file drag-and-drop

## Start on Windows

Install Python 3 from [python.org](https://www.python.org/downloads/windows/) with the Python launcher and Tk support. Download the repository ZIP, extract it, and double-click `run_windows.bat`. The script creates a virtual environment and installs Pillow on first use. An internet connection is needed for the initial installation. Image processing works offline after installation.

Alternatively, from a command prompt in the project folder:

```bat
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py
```

For optional drag-and-drop, install `requirements-dnd.txt` in that environment before launching. If unavailable, use Open Image. The default launcher and EXE build do not install this optional dependency.

On Linux/macOS, use `python3 -m venv .venv`, `.venv/bin/python -m pip install -r requirements.txt`, and `.venv/bin/python app.py`. Tk must be available in your Python installation (on some Linux distributions install the appropriate Python Tk package).

## Usage

1. Open an image and choose a size preset or custom dimensions.
2. Select fit (transparent padding), crop, or stretch. JPEG exports render transparency as white.
3. Select an output format and quality. PNG is lossless, so the quality slider is disabled for it.
4. Apply to see the encoded preview and actual output byte count. Exports may be larger than the input; the tool reports either direction.
5. Export to a different file. Original files are not overwritten. Existing unrelated output files can be replaced if you confirm the save dialog.

The app intentionally exports new images without original metadata. Animated inputs are treated as still images (first frame); large images above 40 megapixels are rejected. Processing is synchronous and may briefly block the UI on large inputs.

## Tests

The test suite uses Python's built-in `unittest` and covers resizing, formats, quality, transparency, EXIF orientation and source-file protection. Run it from the repository root after installing the dependencies.

```bat
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Build a Windows executable

Run `build_windows.bat` from the extracted source folder. It creates or reuses `.venv`, installs the dependencies in `requirements-build.txt`, runs unit tests and creates `dist\CreatorKit.exe`. Building requires Windows and an internet connection for dependency installation. Optional drag-and-drop is not included in the default build.

For a manual build after creating the virtual environment, run

```bat
.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onefile --windowed --name CreatorKit app.py
```

Open the resulting executable and check image loading, resizing, preview and export. The v0.2 build was tested on 64-bit Windows 11 with Python 3.14.11. Build artifacts are excluded from Git.

## Contributing

Report reproducible problems through GitHub Issues. Include your operating system, Python version, steps to reproduce, and expected versus actual behavior. Do not attach private images. See [CONTRIBUTING.md](CONTRIBUTING.md) for development and pull request guidance.

## Roadmap

Improve accessibility and performance on large images, test packaging across platforms, and evaluate batch processing and video tools based on real user feedback.

## License

CreatorKit is distributed under the [MIT License](LICENSE).

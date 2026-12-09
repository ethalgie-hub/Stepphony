# Stepphony

The name **Stepphony** combines **step**, from *stepper motor*, and **symphony**.

Stepphony converts sheet music into MIDI, processes the notes, and assigns them to stepper motors. It also includes piano playback and a motor simulator.

## Installation
Install the required libraries

```bash
python -m pip install -r requirements.txt
```

Install the third-party Python libraries:

```bash
python -m pip install colorama pymupdf mido pygame-ce pyfluidsynth numpy
```

## Libraries used

| Library | Purpose |
|---|---|
| `colorama` | Colors terminal output, including errors and progress messages. |
| `pymupdf` | Converts PDF pages into images. |
| `mido` | Reads MIDI notes, tracks, timing, and tempo changes. |
| `pygame-ce` | Displays animations and plays synthesized motor sounds. Imported as `pygame`. |
| `pyfluidsynth` | Provides access to FluidSynth for MIDI instrument playback. Imported as `fluidsynth`. |
| `numpy` | Supports numerical and audio-data processing. |

The project also uses these **built-in Python libraries**, which do not need installation:

```text
argparse, array, bisect, collections, colorsys, dataclasses,
importlib, itertools, math, os, pathlib, shutil, subprocess,
sys, tempfile, time
```

These handle file operations, command-line arguments, timing, calculations, data structures, and launching external programs.

## Additional software

These components are installed separately from the Python libraries:

- **Audiveris:** recognizes music notation in sheet-music images.
- **FluidSynth and a SoundFont:** required for MIDI instrument playback.
- **MuseScore Studio 4:** required for opening sheet music in mode 0.

## Videos that helped me

- [Converting PDFs to images](https://www.youtube.com/watch?v=vv_4rcfzTio)
- [Understanding MIDI files](https://www.youtube.com/watch?v=P27ml4M3V7A&t=6s)
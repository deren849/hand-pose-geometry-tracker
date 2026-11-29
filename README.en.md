# Hand Tracker

🇮🇩 [Bahasa Indonesia](README.md) | 🇬🇧 English

A webcam hand tracker written in Python. It recognizes finger poses, draws geometric shapes, and estimates distances.

> Note: the text inside the app window and terminal is partly in Indonesian. See [On-screen words](#on-screen-words).

## Features
- Tracks up to 2 hands (21 points per hand)
- Recognizes poses: heart, circle, triangle, and rectangle
- Estimated distance between the thumb tip and index fingertip
- Estimated hand-to-camera distance (after calibration)
- 4 display styles

## Requirements
- A laptop or PC with a webcam
- **Python 3.9 – 3.14** (64-bit) and pip 20.3 or newer
- **Windows:** 64-bit (x86_64 or ARM64)
- **Mac:** Apple Silicon (M1 or newer). Intel Macs are not listed as a supported MediaPipe platform
- Internet access to install the libraries and download the model the first time

## Files
| File | Description |
|---|---|
| `hand_tracker.py` | main program |
| `requirements.txt` | library list |
| `README.md` / `README.en.md` | guides |

The model file, `hand_landmarker.task`, is downloaded automatically on the first run.

Extract the ZIP file before following the steps below.

---

## Installation on Windows

**1. Install Python** from [python.org/downloads](https://www.python.org/downloads/). If the installer shows **Add python.exe to PATH**, tick it.

**2. Open a terminal in the project folder.** Open the `hand-tracker` folder (the one containing `hand_tracker.py`), click the File Explorer address bar, type `cmd`, and press Enter.

**3. Check your Python version.**
```bat
python --version
```
If `python` is not recognized, try `py` instead.

**4. Create and activate a virtual environment.**
```bat
python -m venv .venv
.venv\Scripts\activate.bat
```
In **PowerShell**, activate with `.venv\Scripts\Activate.ps1`. If it is blocked, use Command Prompt (cmd).

**5. Install the libraries.**
```bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

**6. Run the program.**
```bat
python hand_tracker.py
```

**Running it again later:**
```bat
.venv\Scripts\activate.bat
python hand_tracker.py
```

---

## Installation on Mac

**1. Install Python** from [python.org/downloads](https://www.python.org/downloads/).

**2. Open Terminal in the project folder.** Open **Terminal**, type `cd ` (with a space), drag the `hand-tracker` folder into the window, and press Enter.

**3. Check your Python version.**
```bash
python3 --version
```

**4. Create and activate a virtual environment.**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**5. Install the libraries.**
```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

**6. Run the program.**
```bash
python hand_tracker.py
```
If macOS asks for camera access, choose **Allow**. If the camera still does not open, go to **System Settings → Privacy & Security → Camera**, enable Terminal (or VS Code), then restart that app.

**Running it again later:**
```bash
source .venv/bin/activate
python hand_tracker.py
```

---

## How to use

Click the camera window first so the keys work.

| Key | Action |
|---|---|
| `b` | change style: `penuh` (full) → `hanya garis` (lines only) → `neon` → `geometri saja` (shapes only) |
| `n` | show/hide point numbers (not visible in the lines-only and shapes-only styles) |
| `k` | calibrate camera distance |
| `q` | quit |

### Two-hand poses
| Shape | How to make the pose |
|---|---|
| ❤️ Heart | index fingertips meet at the top and curve downward; thumbs meet at the bottom |
| ⭕ Circle | both index fingers arch like a dome; index fingertips meet and thumb tips meet |
| 🔺 Triangle | index fingertips meet at the top; thumbs stay apart |
| ⬛ Rectangle | both hands make an L shape, like a photo frame, without crossing |

### One-hand poses
| Shape | How to make the pose |
|---|---|
| ⭕ Circle | "OK" sign: thumb and index tips touch to form a hole; middle finger open |
| 🔺 Triangle (option 1) | thumb, index, and middle fingers open; ring and little fingers folded |
| 🔺 Triangle (option 2) | thumb and index form a sharp angle; the other three fingers folded |

When a two-hand pose is detected, one-hand poses are not checked. The heart is available as a two-hand pose only.

### Distance calibration
1. Show **one** hand with your palm facing the camera.
2. Place it **50 cm** from the camera.
3. Press `k`.

Distances in cm are **estimates**, not precise measurements. Calibration is lost when you close the program.

## On-screen words
| Indonesian | English |
|---|---|
| Geometri | Shape |
| tidak ada | none |
| Love / Lingkaran / Segitiga / Kotak | Heart / Circle / Triangle / Rectangle |
| 2 Tangan | 2 hands |
| Jarak / Jarak kamera | Distance / Camera distance |
| Tekan k pada jarak 50 cm | Press k at 50 cm |
| nomor / keluar / kalibrasi | numbers / quit / calibrate |
| mengunduh model, tunggu ya | downloading the model, please wait |
| model tersimpan di | model saved to |
| kalibrasi tersimpan | calibration saved |
| kamera tidak bisa di buka | cannot open the camera |
| kamera gagal | camera failed |

## Tips for better detection
- Use good lighting, ideally from the front.
- Keep your whole hand inside the frame.
- Hold each pose briefly and avoid fast movements.
- Detection can fail when fingers cover each other. Try changing your hand angle slightly.

## Troubleshooting
| Problem | Solution |
|---|---|
| `No module named 'cv2'` or `'mediapipe'` | activate `.venv`, then repeat step 5. In VS Code, select the `.venv` interpreter |
| `No matching distribution found for mediapipe` | check your Python version (3.9–3.14, 64-bit) and device type under Requirements |
| `kamera tidak bisa di buka` | close other apps using the camera, check camera permissions, or change `NOMOR_KAMERA = 0` to `1` |
| Model download fails | download [hand_landmarker.task](https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task) in your browser and put it next to `hand_tracker.py` |
| Mac: `CERTIFICATE_VERIFY_FAILED` | open the Python folder in **Applications** and run **Install Certificates.command** |
| Errors after moving the folder or copying it from another computer | delete `.venv` and create it again. Do not share `.venv` |

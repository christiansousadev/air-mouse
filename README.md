# AirMouse · Hand-controlled virtual mouse

[![Ler em português (PT-BR)](docs/readme-pt-br.svg)](README.pt-BR.md)

A short pinch clicks a card. Holding the same pinch turns it into a drag. AirMouse uses the duration and movement of the gesture to decide which event to send. The demonstration runs inside a virtual desktop so you can inspect the result without moving your system pointer.

![Replay of a click, a card drag and a three-step scroll in the virtual desktop](docs/demo.gif)

## Run the replay without a camera

Open PowerShell in the repository root with Python 3.12 available as `python`. The first installation downloads the dependencies. The replay uses synthetic timestamps and coordinates and runs locally.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m air_mouse demo --sem-janela
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m air_mouse demo
```

The first demo command runs without a window. The last opens a PySide6 replay. Use **Reiniciar** to repeat it. The [input sequence](dados/exemplo/mesa.jsonl) starts paused and moves the card from (500, 300) to **(800, 450)** on a 1,000 × 600 logical desktop.

- `saida/mesa.json` · Compare one click, one drag, three scroll steps and the final paused state with the [reference output](dados/esperados/mesa.json). The button should be released.
- `saida/eventos.json` · Inspect timestamps for click, press, release and scroll events. Continuous pointer movement is omitted from the log.

![Position of the card during a synthetic drag in the AirMouse simulator](docs/tela.png)

## Gesture rules

| Gesture | Action |
|---|---|
| Closed fist for 700 ms | Toggle pause once. Release the pose to allow another toggle. |
| Index finger | Move the pointer inside the calibrated area. |
| Pinch under 350 ms | Click if the pointer moved at most 12 logical pixels. |
| Pinch held for at least 350 ms | Press at the starting point, drag and release when the fingers separate. |
| Two fingers | Scroll one step per 24 vertical pixels. |

The [gesture engine](air_mouse/gestos.py) uses separate pinch thresholds for closing and opening to avoid extra clicks from jitter. After 250 ms without the hand it pauses and releases any held button. The [desktop adapter](air_mouse/mesa.py) handles those events in the simulator or, when explicitly enabled, through PyAutoGUI.

## Optional camera control

Install the camera dependencies and download the MediaPipe Hand Landmarker model once. The application reads the local file `modelos/mao.task`. Change `--camera 0` if the desired device has another index.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-camera.txt
New-Item -ItemType Directory -Path modelos -Force | Out-Null
Invoke-WebRequest -Uri 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task' -OutFile 'modelos/mao.task'
.\.venv\Scripts\python.exe -m air_mouse calibrar --camera 0 --mao direita
.\.venv\Scripts\python.exe -m air_mouse camera --camera 0 --ganho 1 --suavizacao 0.4
```

Point at the four corners in order. At each corner, wait for **10/10** readings, then press Space. Calibration saves the hand and movement bounds in `local/calibracao.json`. Press Esc with the window focused to exit.

Use `--mao esquerda` during calibration for the left hand. Increase `--ganho` for more reach. A `--suavizacao` value closer to 1 follows fast motion more closely. Start with the simulator. To control the primary display, append `--controlar-sistema` to the camera command and confirm the dialog. Hold a fist to start. Repeat to pause or click **Pausar**.

## Validation and limits

The [tests](tests/test_mesa.py) cover the replay, tracking loss during a drag, noisy pinch readings and invalid calibration. Add `--midia --sem-janela` to `demo` to render both README images again. Physical tracking and operating-system actions need a separate check on the target machine. Lighting, framing and camera resolution affect the result.

---

[**Developer Christian Sousa**](https://christiansousa.dev)

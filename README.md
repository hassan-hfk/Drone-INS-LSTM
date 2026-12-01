# Drone IMU / INS Analysis — LSTM Flight Log Analysis

> Sequence models on real Pixhawk sensor data for state estimation and sensor health.

Research project for **LSTM-based inertial navigation and sensor health analysis** on real ArduPilot and PX4 drone flight data. Uses raw IMU, barometer, magnetometer, and GPS data from Pixhawk flight controllers to train sequence models for anomaly detection and state estimation.

<p align="center">
  <img src="docs/figures/lstm_actual_vs_predicted.png" width="850" alt="LSTM prediction vs real sensor signal"/>
</p>

**Contents:** [At a glance](#at-a-glance) · [Technical overview](#technical-overview) · [In depth](#in-depth) · [Getting started](#getting-started)

---

## At a glance

**What it is.** A research pipeline that collects raw IMU, barometer, magnetometer and GPS data from a real Pixhawk on an F450 quadcopter, cleans and analyses the signals, and trains LSTM models to predict the drone's state and spot anomalies.

**Why it matters.** When GPS drops out, a drone has to rely on inertial sensors that drift. Learning the sensor dynamics from real flights is a step toward better dead-reckoning and earlier fault detection.

**Highlights**

- Live MAVLink data capture from a Pixhawk 2.4.8 plus ArduPilot and PX4 log parsing
- Signal analysis: filtering, frequency spectrum, stationarity (ADF) tests, MATLAB checks
- Two-layer LSTM (128 then 64 units) trained on about 500k time steps of real flight data
- Loss curves and actual-vs-predicted plots from the notebooks

**Stack:** Python, TensorFlow/Keras, PyTorch, pymavlink, pandas, MATLAB

---

## Technical overview

### Sensors Used

| Sensor | Data | Message Type |
|--------|------|-------------|
| IMU (dual) | AccX/Y/Z, GyrX/Y/Z | `IMU`, `IMU2` |
| Barometer | Altitude, Pressure, Temperature | `BARO` |
| Magnetometer | MagX/Y/Z | `MAG` |
| GPS | Lat, Lng, Alt, Speed, Satellites | `GPS` |
| EKF3 | State estimates, innovations | `XKF1`–`XKF4` |

### Project Structure

```
drone-imu-lstm/
├── notebooks/
│   ├── 01_read_data.ipynb              ← Load + inspect raw Pixhawk CSV
│   ├── 02_analyze_data.ipynb           ← Stationarity tests, signal stats
│   ├── 03_signal_processing.ipynb      ← Filtering, FFT, noise analysis
│   ├── 04_train_lstm.ipynb             ← LSTM model training pipeline
│   ├── 05_lstm_test.ipynb              ← Model evaluation on test logs
│   └── 06_torch_code.ipynb             ← PyTorch alternative implementation
├── scripts/
│   ├── Pixhawk_Read_Data.py            ← Live MAVLink data capture from Pixhawk
│   ├── analyze_data.py                 ← ADF stationarity analysis script
│   └── read_data.py                    ← CSV parsing utilities
├── data/
│   └── sample/                         ← Sample preprocessed CSVs (small subset)
│       ├── Preprocessed_X.csv
│       └── Preprocessed_y.csv
├── requirements.txt
└── README.md
```

### Pipeline

```mermaid
flowchart LR
    PX[Pixhawk 2.4.8<br/>F450 quadcopter] -->|MAVLink live| RAW[Raw IMU, baro,<br/>mag, GPS, EKF3]
    LOGS[ArduPilot .bin /<br/>PX4 .ulg logs] --> RAW
    RAW --> PRE[Align + resample<br/>filter + scale]
    PRE --> SIG[Signal analysis<br/>ADF, FFT, MATLAB]
    PRE --> WIN[Sliding windows]
    WIN --> LSTM[LSTM 128 → LSTM 64<br/>→ Dense]
    LSTM --> OUT[State prediction /<br/>anomaly score]
```

---

## In depth

### What This Is

During drone flight, the Pixhawk flight controller logs all sensor data at high frequency. This repo contains the full pipeline for:

1. **Data collection** — reading raw MAVLink sensor streams from a live Pixhawk in real time
2. **Preprocessing** — parsing, aligning, filtering, and windowing multi-sensor time series
3. **Signal analysis** — stationarity tests (ADF), frequency domain analysis (MATLAB), sampling analysis
4. **LSTM training** — sequence model for IMU-based state prediction / anomaly detection
5. **Evaluation** — loss curves, prediction plots, model benchmarking

Data was collected from real Pixhawk 2.4.8 hardware on an F450 quadcopter and from PX4 `.ulg` log files.

### Data Format

The pipeline expects CSV files exported from ArduPilot DataFlash logs. Use **ArduPilot Mission Planner** or **pymavlink** to export `.bin` logs to CSV, or use the live capture script.

Key columns used for training:

```
TimeUS, AccX, AccY, AccZ, GyrX, GyrY, GyrZ, MagX, MagY, MagZ, Press, Alt
```

### Model

The LSTM model takes a sliding window of IMU readings as input and predicts the next state vector. Architecture:

```
Input  →  LSTM(128)  →  Dropout(0.2)  →  LSTM(64)  →  Dense(output_dim)
```

Trained on ~500k timesteps of real flight data across multiple flights.

### Results

Training was performed on real Pixhawk flight logs from an F450 quadcopter. All figures below are taken from the notebooks in this repo.

<p align="center">
  <img src="docs/figures/lstm_loss.png" width="48%" alt="Training vs validation loss"/>
  <img src="docs/figures/lstm_actual_vs_predicted.png" width="48%" alt="Actual vs predicted sensor values"/>
  <br/><i>Left: training vs validation loss. Right: LSTM prediction (orange) against the real sensor signal (blue).</i>
</p>

#### Signal processing

<p align="center">
  <img src="docs/figures/signal_filtering.png" width="32%" alt="Noisy vs filtered IMU signal"/>
  <img src="docs/figures/frequency_spectrum.png" width="32%" alt="Frequency spectrum of the IMU signal"/>
  <img src="docs/figures/feature_transforms.png" width="32%" alt="Feature distribution before and after transforms"/>
  <br/><i>Low-pass filtering of raw IMU data, its frequency spectrum, and feature distributions before and after scaling.</i>
</p>

---

## Getting started

### Quick Start

#### 1. Install dependencies
```bash
pip install -r requirements.txt
```

#### 2. Capture live Pixhawk data
Connect your Pixhawk via USB or telemetry radio, then:
```bash
# Edit COM port and baud rate in the script first
python scripts/Pixhawk_Read_Data.py
# Press Ctrl+C to stop — saves to Real_Time_Pixhawk_RAW.csv
```

#### 3. Run the notebooks in order
```bash
jupyter notebook notebooks/
```

Start with `01_read_data.ipynb` and work through sequentially.

### Requirements

- Python 3.9+
- TensorFlow 2.x / Keras
- pymavlink (for live data capture)
- See `requirements.txt` for full list

---

## Related

This work feeds into the **ArduPilot Log Analyzer LLM** project, which uses rule-based anomaly detection on the same log format:
→ [ardupilot-log-analyzer-llm](https://github.com/hassan-hfk/Ardupilot-Log-Analyzer-LLM)

---

## License

MIT — free to use, modify, and distribute.

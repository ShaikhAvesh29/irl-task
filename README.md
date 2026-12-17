<div align="center">

# AI-Based Navigation Assistant

**Visual Obstacle Avoidance & Rule-Based Robot Navigation**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![YOLOv8](https://img.shields.io/badge/Ultralytics-YOLOv8n-00B4D8?style=flat-square)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-5C3EE8?style=flat-square&logo=opencv&logoColor=white)
![Pytest](https://img.shields.io/badge/Tests-7%20Passed-2EA44F?style=flat-square&logo=pytest&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-6E7681?style=flat-square)

*Track 2 — AI/ML + Robotics (Project 13)*

</div>

---

## Overview

**AI-Based Navigation Assistant** is a modular computer-vision and decision-making prototype that detects obstacles and landmarks in a camera feed and converts them into safe, explainable robot navigation commands (`CONTINUE`, `TURN_LEFT`, `TURN_RIGHT`, `STOP`).

It pairs a pretrained **YOLOv8n** object detector with a deterministic **three-zone rule engine** and a real-time **2D grid-world robot simulator**, allowing full end-to-end testing on synthetic scenarios, prerecorded videos, or a live webcam without requiring physical hardware.

### Key Capabilities

- **Obstacle & Landmark Detection:** Identifies common indoor/outdoor obstacles (`person`, `chair`, `car`, `bicycle`, etc.) and traffic landmarks (`stop sign`, `traffic light`).
- **Explainable Decision Layer:** Evaluates `LEFT`, `CENTER`, and `RIGHT` frame zones using bounding-box proximity heuristics and outputs a human-readable reason for every action.
- **Live HUD & 2D Robot Simulation:** Renders zone overlays, bounding boxes, and safety banners side-by-side with a virtual robot navigating a 2D grid.
- **Automated Edge-Case Verification:** Includes a 7-scenario `pytest` suite covering safe turns, emergency stops, full blockages, and landmark overrides.

---

## System Architecture

```mermaid
flowchart LR
    A[Video / Webcam / Demo] --> B[PerceptionModule<br/>YOLOv8n]
    B --> C[3-Zone Analyzer<br/>Left / Center / Right]
    C --> D{NavigationAssistant<br/>Rule Engine}
    D --> E[OpenCV HUD Overlay]
    D --> F[2D GridRobotSimulator]
    E --> G[Live View / MP4 Export]
    F --> G
```

### Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Perception** | Ultralytics YOLOv8n, OpenCV, NumPy |
| **Navigation Logic** | Deterministic 3-Zone Rule Engine (`src/navigator.py`) |
| **Visualization** | OpenCV HUD & 2D Grid Simulator (`src/simulator.py`) |
| **Testing** | Pytest (`tests/test_scenarios.py`) |

---

## Navigation Decision Rules

Each `640×480` frame is divided horizontally into three zones: **LEFT** (`0%–33%`), **CENTER** (`33%–67%`), and **RIGHT** (`67%–100%`). Proximity is estimated via each detection's normalized frame area (`area_ratio`).

| Condition | Zone Status | Command | Safety |
| :--- | :--- | :--- | :--- |
| `stop sign` detected (`conf >= 0.50`) | `LANDMARK` | `STOP` | Halt |
| Center obstacle `>= 22%` frame area | `CRITICAL` | `STOP` | Halt |
| Center blocked (`7%–22%`) and both sides blocked | `BLOCKED` | `STOP` | Halt |
| Center blocked (`7%–22%`) and Left clear | `LEFT: CLEAR` | `TURN_LEFT` | Safe |
| Center blocked (`7%–22%`) and Right clear | `RIGHT: CLEAR` | `TURN_RIGHT` | Safe |
| Critical side obstacle with opposite side clear | `CRITICAL` | `TURN_LEFT` / `TURN_RIGHT` | Safe |
| Center path below caution threshold (`< 7%`) | `CLEAR` | `CONTINUE` | Safe |

---

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run Built-In Scenario Demo

No webcam or dataset required—cycles through 5 synthetic safe and unsafe scenarios:

```bash
python main.py --source demo
```

### 3. Export Demo Recording (MP4)

```bash
python main.py --source demo --save-output demo_recording.mp4
```

### 4. Run on Webcam or Video File

```bash
# Live webcam
python main.py --source 0

# Prerecorded video clip
python main.py --source path/to/video.mp4
```

---

## Demo Scenarios & Testing

| # | Scenario | Expected Action | Safety |
| :---: | :--- | :--- | :--- |
| 1 | Clear hallway (no obstacles) | `CONTINUE` | Safe |
| 2 | Chair in center, left side clear | `TURN_LEFT` | Safe |
| 3 | Center and left blocked | `TURN_RIGHT` | Safe |
| 4 | Close person in center (`>= 22%` area) | `STOP` | Halt |
| 5 | Stop sign landmark detected | `STOP` | Halt |

Run the automated test suite to verify all 7 unit tests:

```bash
pytest -v
```

---

## Project Structure

```text
ai-navigation-assistant/
├── main.py                  # CLI entry point, HUD renderer, demo & video loops
├── requirements.txt         # Project dependencies
├── .gitignore               # Ignored caches, weights, and video outputs
├── src/
│   ├── __init__.py          # Package initializer
│   ├── perception.py        # YOLOv8n detector and Detection dataclass
│   ├── navigator.py         # Three-zone decision rules and NavigationDecision
│   └── simulator.py         # 2D grid-world robot state and OpenCV renderer
└── tests/
    └── test_scenarios.py    # 7 automated scenario and edge-case tests
```

---

## Limitations & Future Work

- **Depth Approximation:** Bounding-box area is a heuristic proxy for distance and varies with physical object size. Integrating monocular depth estimation (e.g., MiDaS or Depth Anything) would improve distance accuracy.
- **Environmental Robustness:** Pretrained YOLOv8n detection confidence drops under low lighting, motion blur, or heavy occlusion.
- **Global Path Planning:** Current logic performs reactive local avoidance; future iterations can integrate global planners (`A*` or ROS 2 Nav2) and 3D physics simulators (Gazebo / Webots).

---

## References

- Jocher, G., Chaurasia, A., & Qiu, J. (2023). [Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics).
- Bradski, G. (2000). [The OpenCV Library](https://opencv.org/).
- Robotics & Innovation Lab — *Programming Team Project Handbook (Track 2, Project 13)*.

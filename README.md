# AI-Based Navigation Assistant

**Visual Obstacle Avoidance & Rule-Based Robot Navigation**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)
![YOLOv8](https://img.shields.io/badge/Ultralytics-YOLOv8n-00FFFF)
![OpenCV](https://img.shields.io/badge/OpenCV-Vision-5C3EE8)
![Pytest](https://img.shields.io/badge/Pytest-7%20Scenarios-0A9EDC)
![License](https://img.shields.io/badge/License-MIT-2ea44f)

AI-Based Navigation Assistant (Track 2 — Project 13) is a local robotics perception and decision-making prototype that identifies obstacles and landmarks in a camera feed and translates them into safe, explainable navigation commands (`CONTINUE`, `TURN_LEFT`, `TURN_RIGHT`, `STOP`). It connects a pretrained YOLOv8n object detector to a deterministic three-zone rule engine and a real-time 2D grid-world robot simulator.

## Problem and objectives

Autonomous mobile robots need reliable, interpretable obstacle avoidance before deploying complex end-to-end policies. This project demonstrates a modular perception-to-action pipeline that works on synthetic scenarios, prerecorded video, or a live webcam without requiring physical hardware.

- Detect common indoor and outdoor obstacles (`person`, `chair`, `car`, `bicycle`, etc.) and landmarks (`stop sign`, `traffic light`) using YOLOv8n.
- Estimate relative obstacle proximity using normalized bounding-box area and horizontal frame zones (`LEFT`, `CENTER`, `RIGHT`).
- Convert visual detections into deterministic navigation commands with explicit human-readable reasons.
- Visualize live camera overlays alongside a 2D grid-world robot simulator responding to each command.
- Verify safe and unsafe edge cases through automated unit tests.

## Quick start

Install Python 3.10+ and clone the repository. From the repository root, install dependencies:

```bash
pip install -r requirements.txt

1. Run built-in scenario demo (no webcam required)
python main.py --source demo

2. Record demo video for submission
python main.py --source demo --save-output demo_recording.mp4

3. Run on webcam or prerecorded video
# Live webcam
python main.py --source 0

# Prerecorded hallway or street clip
python main.py --source path/to/video.mp4

Decision rules and zones
Each frame is divided horizontally into three vertical zones: LEFT (0%–33%), CENTER (33%–67%), and RIGHT (67%–100%). Obstacle proximity is approximated by the bounding box's share of the total frame area (area_ratio).
| Condition | Zone status | Command | Safety state |
|---|---|---|---|
| stop sign landmark detected (conf >= 0.50) | LANDMARK | STOP | Unsafe / Halt |
| Center obstacle >= 22% frame area | CRITICAL | STOP | Unsafe / Halt |
| Center blocked (7%–22%) and both sides blocked | BLOCKED | STOP | Unsafe / Halt |
| Center blocked (7%–22%) and Left clear | LEFT: CLEAR | TURN_LEFT | Safe |
| Center blocked (7%–22%) and Right clear | RIGHT: CLEAR | TURN_RIGHT | Safe |
| Critical side obstacle with opposite side clear | CRITICAL | TURN_LEFT / TURN_RIGHT | Safe |
| Center path below caution threshold (< 7%) | CLEAR | CONTINUE | Safe |
Architecture and workflow
flowchart LR
  I[Camera / Video / Synthetic Input] --> P[PerceptionModule YOLOv8n]
  P --> Z[3-Zone Proximity Analyzer]
  Z --> N{NavigationAssistant Rules}
  N --> C[Command + Reason]
  C --> H[OpenCV HUD Overlay]
  C --> S[2D GridRobotSimulator]
  H --> O[Combined Display / MP4 Export]
  S --> O

flowchart LR
  F[Frame 640x480] --> D[Filter target classes]
  D --> B[Compute center_x and area_ratio]
  B --> L{Stop sign?}
  L -->|Yes| STOP[STOP]
  L -->|No| E[Evaluate LEFT / CENTER / RIGHT]
  E --> ACT[CONTINUE / TURN_LEFT / TURN_RIGHT / STOP]

| Layer | Technologies |
|---|---|
| Computer vision | Ultralytics YOLOv8n, OpenCV, NumPy |
| Decision logic | Deterministic rule engine (src/navigator.py) |
| Simulation & HUD | OpenCV 2D grid-world renderer (src/simulator.py) |
| Testing | Pytest (tests/test_scenarios.py) |
Built-in demo scenarios
Running python main.py --source demo cycles through five synthetic scenarios to demonstrate both safe maneuvering and emergency stops:
 * Clear Hallway (Safe) — No obstacles detected; robot continues forward.
 * Chair in Center, Left Clear — Moderate center obstacle; robot steers left.
 * Center & Left Blocked — Dual blockage forces a right turn.
 * Critical Close Obstacle (Unsafe) — Large center obstacle (>= 22% frame); robot halts.
 * Stop Sign Landmark — High-confidence stop sign overrides an otherwise clear path.
Repository
ai-navigation-assistant/
├── main.py                  CLI entry point, OpenCV HUD, demo & video runners
├── requirements.txt         Python dependencies
├── .gitignore               Ignored cache, virtualenvs, weights, and videos
├── src/
│   ├── __init__.py          Package initializer
│   ├── perception.py        YOLOv8n detector and Detection dataclass
│   ├── navigator.py         Three-zone rule engine and NavigationDecision
│   └── simulator.py         2D grid-world robot state and OpenCV renderer
└── tests/
    └── test_scenarios.py    7 automated unit tests for safe/unsafe edge cases

Verification
Run the automated scenario test suite from the repository root:
pytest -v

All 7 test cases validate:
 * Clear path continuation
 * Center obstacle avoidance (left vs. right clearance)
 * Critical proximity emergency stop
 * Full corridor blockage stop
 * Stop sign landmark priority override
 * Low-confidence landmark filtering
Limitations and future work
 * Depth approximation: Bounding-box area ratio is a heuristic proxy for distance and varies with object size (e.g., a small bottle vs. a person). Integrating monocular depth estimation (such as Depth Anything or MiDaS) would improve distance accuracy.
 * Lighting and occlusion: Pretrained YOLOv8n accuracy degrades in low-light, motion-blurred, or heavily occluded environments.
 * Reactive local control: The assistant performs frame-by-frame reactive avoidance rather than global map-based path planning (such as A* or ROS 2 Nav2).
 * 2D simulation: The robot is rendered in a discrete 2D grid rather than a physics-based 3D simulator (Gazebo or Webots).
Publishing
This project is released under the MIT License. To push your local copy to GitHub:
git init
git add .
git commit -m "Initial commit: AI-Based Navigation Assistant"
git branch -M main
git remote add origin [https://github.com/YOUR-USERNAME/ai-navigation-assistant.git](https://github.com/YOUR-USERNAME/ai-navigation-assistant.git)
git push -u origin main

Description · Visual obstacle avoidance and rule-based robot navigation assistant using YOLOv8n, OpenCV, and a 2D grid-world simulator.
Topics · computer-vision, robotics, obstacle-avoidance, yolov8, opencv, python, navigation-assistant, robotics-simulation
References
 * Jocher, G., Chaurasia, A., & Qiu, J. (2023). Ultralytics YOLOv8.
 * Bradski, G. (2000). The OpenCV Library.
 * Robotics & Innovation Lab. Programming Team Project Handbook — Track 2: AI/ML + Robotics (Project 13).


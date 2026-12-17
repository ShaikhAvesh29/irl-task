# irl-task
# AI-Based Navigation Assistant (Track 2 — Project 13)

## Problem Statement
Autonomous mobile robots require reliable, explainable obstacle avoidance before deploying complex end-to-end policies. This project combines a pretrained computer-vision perception pipeline (YOLOv8n) with a deterministic, rule-based navigation layer and a 2D grid-world robot simulator to convert visual obstacle/landmark detections into safe high-level actions (`CONTINUE`, `TURN_LEFT`, `TURN_RIGHT`, `STOP`).

## Architecture
1. **Perception (`src/perception.py`)**: Detects obstacles and landmarks (`person`, `chair`, `stop sign`, etc.) using YOLOv8n and computes each box's normalized horizontal center and screen-area ratio as a proximity proxy.
2. **Decision Layer (`src/navigator.py`)**: Divides the frame into **LEFT** (0–33%), **CENTER** (33–67%), and **RIGHT** (67–100%) zones, evaluates clearance thresholds, and outputs a command with an explicit human-readable reason.
3. **2D Grid Simulator (`src/simulator.py`)**: Visualizes a virtual robot responding to the navigation commands in real time.

## Decision Rules
| Condition | Command | Safety State |
| :--- | :--- | :--- |
| `stop sign` landmark detected (conf >= 0.50) | `STOP` | Unsafe / Halt |
| Center obstacle >= 22% frame area | `STOP` | Unsafe / Halt |
| Center blocked (7%–22%) & all sides blocked | `STOP` | Unsafe / Halt |
| Center blocked & Left clear | `TURN_LEFT` | Safe |
| Center blocked & Right clear | `TURN_RIGHT` | Safe |
| Center path clear | `CONTINUE` | Safe |

## Setup & Usage
```bash
pip install -r requirements.txt

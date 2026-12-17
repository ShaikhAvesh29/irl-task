import argparse
from typing import List, Tuple
import cv2
import numpy as np
from src.navigator import NavigationAssistant, NavigationDecision
from src.perception import Detection, PerceptionModule
from src.simulator import GridRobotSimulator


def draw_hud(
    frame: np.ndarray,
    detections: List[Detection],
    decision: NavigationDecision,
    scenario_title: str = "",
) -> np.ndarray:
    out = frame.copy()
    h, w = out.shape[:2]

    # Draw Left / Center / Right zone dividers
    cv2.line(out, (int(w * 0.33), 0), (int(w * 0.33), h), (180, 180, 180), 1)
    cv2.line(out, (int(w * 0.67), 0), (int(w * 0.67), h), (180, 180, 180), 1)

    for det in detections:
        x1, y1, x2, y2 = det.bbox
        box_color = (0, 165, 255) if det.area_ratio < 0.22 else (0, 0, 255)
        cv2.rectangle(out, (x1, y1), (x2, y2), box_color, 2)
        tag = f"{det.label} {det.confidence:.2f} ({det.area_ratio * 100:.0f}%)"
        cv2.putText(
            out,
            tag,
            (x1, max(y1 - 8, 20)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            box_color,
            2,
        )

    banner_color = (30, 130, 40) if decision.is_safe else (30, 30, 200)
    cv2.rectangle(out, (0, h - 75), (w, h), banner_color, -1)
    cv2.putText(
        out,
        f"ACTION: {decision.command}",
        (12, h - 45),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.75,
        (255, 255, 255),
        2,
    )
    cv2.putText(
        out,
        decision.reason,
        (12, h - 18),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (240, 240, 240),
        1,
    )

    if scenario_title:
        cv2.rectangle(out, (0, 0), (w, 32), (20, 20, 20), -1)
        cv2.putText(
            out,
            scenario_title,
            (12, 22),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2,
        )

    return out


def build_synthetic_scenarios(
    w: int = 640, h: int = 480
) -> List[Tuple[str, List[Detection]]]:
    def make_det(label: str, conf: float, x1: int, y1: int, x2: int, y2: int) -> Detection:
        area = ((x2 - x1) * (y2 - y1)) / float(w * h)
        cx = ((x1 + x2) / 2.0) / float(w)
        return Detection(label, conf, (x1, y1, x2, y2), area, cx)

    return [
        ("Scenario 1: Clear Hallway (Safe)", []),
        (
            "Scenario 2: Chair in Center, Left Clear",
            [make_det("chair", 0.88, 240, 180, 420, 360)],
        ),
        (
            "Scenario 3: Center & Left Blocked -> Turn Right",
            [
                make_det("person", 0.91, 40, 150, 200, 390),
                make_det("chair", 0.85, 230, 190, 410, 360),
            ],
        ),
        (
            "Scenario 4: Critical Close Obstacle (Unsafe -> Stop)",
            [make_det("person", 0.94, 180, 80, 470, 400)],
        ),
        (
            "Scenario 5: Stop Sign Landmark Detected (Stop)",
            [make_det("stop sign", 0.92, 460, 110, 580, 230)],
        ),
    ]


def run_demo(save_output: str = "") -> None:
    navigator = NavigationAssistant()
    sim = GridRobotSimulator()
    scenarios = build_synthetic_scenarios()

    writer = None
    if save_output:
        writer = cv2.VideoWriter(
            save_output, cv2.VideoWriter_fourcc(*"mp4v"), 10.0, (1120, 480)
        )

    for title, detections in scenarios:
        decision = navigator.decide(detections)
        for frame_idx in range(25):
            if frame_idx % 8 == 0:
                sim.step(decision.command)

            cam_frame = np.full((480, 640, 3), 38, dtype=np.uint8)
            hud_frame = draw_hud(cam_frame, detections, decision, title)
            sim_frame = sim.render(decision)
            combined = np.hstack([hud_frame, sim_frame])

            if writer is not None:
                writer.write(combined)

            cv2.imshow("AI Navigation Assistant (Press 'q' to quit)", combined)
            if cv2.waitKey(80) & 0xFF == ord("q"):
                if writer:
                    writer.release()
                cv2.destroyAllWindows()
                return

    if writer:
        writer.release()
    cv2.destroyAllWindows()


def run_video(source: str, save_output: str = "") -> None:
    cap_src = int(source) if source.isdigit() else source
    cap = cv2.VideoCapture(cap_src)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video source: {source}")

    perception = PerceptionModule()
    navigator = NavigationAssistant()
    sim = GridRobotSimulator()
    frame_count = 0

    writer = None
    if save_output:
        writer = cv2.VideoWriter(
            save_output, cv2.VideoWriter_fourcc(*"mp4v"), 15.0, (1120, 480)
        )

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        frame = cv2.resize(frame, (640, 480))
        detections = perception.detect(frame)
        decision = navigator.decide(detections)

        if frame_count % 10 == 0:
            sim.step(decision.command)
        frame_count += 1

        hud_frame = draw_hud(frame, detections, decision, f"Live Source: {source}")
        sim_frame = sim.render(decision)
        combined = np.hstack([hud_frame, sim_frame])

        if writer is not None:
            writer.write(combined)

        cv2.imshow("AI Navigation Assistant (Press 'q' to quit)", combined)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    if writer:
        writer.release()
    cv2.destroyAllWindows()


def main() -> None:
    parser = argparse.ArgumentParser(description="AI-Based Navigation Assistant")
    parser.add_argument(
        "--source",
        default="demo",
        help="'demo' for synthetic scenarios, '0' for webcam, or path to a video file.",
    )
    parser.add_argument(
        "--save-output",
        default="",
        help="Optional output .mp4 path to record the demo.",
    )
    args = parser.parse_args()

    if args.source == "demo":
        run_demo(args.save_output)
    else:
        run_video(args.source, args.save_output)


if __name__ == "__main__":
    main()

from typing import List, Tuple
import cv2
import numpy as np
from src.navigator import NavigationAssistant, NavigationDecision


class GridRobotSimulator:
    # Heading indices: 0=North, 1=East, 2=South, 3=West
    DELTAS = [(0, -1), (1, 0), (0, 1), (-1, 0)]

    def __init__(self, grid_size: int = 12, cell_px: int = 40):
        self.grid_size = grid_size
        self.cell_px = cell_px
        self.x = grid_size // 2
        self.y = grid_size - 2
        self.heading = 0
        self.trail: List[Tuple[int, int]] = [(self.x, self.y)]
        self.obstacles = {(5, 5), (6, 5), (3, 3), (8, 4), (4, 8), (9, 7)}

    def step(self, command: str) -> None:
        if command == NavigationAssistant.STOP:
            return
        if command == NavigationAssistant.TURN_LEFT:
            self.heading = (self.heading - 1) % 4
            return
        if command == NavigationAssistant.TURN_RIGHT:
            self.heading = (self.heading + 1) % 4
            return

        if command == NavigationAssistant.CONTINUE:
            dx, dy = self.DELTAS[self.heading]
            nx, ny = self.x + dx, self.y + dy
            if (
                0 <= nx < self.grid_size
                and 0 <= ny < self.grid_size
                and (nx, ny) not in self.obstacles
            ):
                self.x, self.y = nx, ny
                self.trail.append((self.x, self.y))
                if len(self.trail) > 40:
                    self.trail.pop(0)

    def render(self, decision: NavigationDecision) -> np.ndarray:
        size = self.grid_size * self.cell_px
        canvas = np.full((size, size, 3), 24, dtype=np.uint8)

        for i in range(self.grid_size + 1):
            pos = i * self.cell_px
            cv2.line(canvas, (pos, 0), (pos, size), (50, 50, 50), 1)
            cv2.line(canvas, (0, pos), (size, pos), (50, 50, 50), 1)

        for ox, oy in self.obstacles:
            cv2.rectangle(
                canvas,
                (ox * self.cell_px + 3, oy * self.cell_px + 3),
                ((ox + 1) * self.cell_px - 3, (oy + 1) * self.cell_px - 3),
                (60, 70, 210),
                -1,
            )

        for tx, ty in self.trail:
            cx = tx * self.cell_px + self.cell_px // 2
            cy = ty * self.cell_px + self.cell_px // 2
            cv2.circle(canvas, (cx, cy), 4, (80, 170, 80), -1)

        rcx = self.x * self.cell_px + self.cell_px // 2
        rcy = self.y * self.cell_px + self.cell_px // 2
        dx, dy = self.DELTAS[self.heading]
        tip = (rcx + dx * 14, rcy + dy * 14)
        color = (0, 220, 120) if decision.is_safe else (0, 60, 255)
        cv2.circle(canvas, (rcx, rcy), 13, color, -1)
        cv2.arrowedLine(canvas, (rcx, rcy), tip, (255, 255, 255), 2, tipLength=0.5)

        cv2.putText(
            canvas,
            f"SIM ROBOT | CMD: {decision.command}",
            (10, 24),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (240, 240, 240),
            2,
        )
        return canvas

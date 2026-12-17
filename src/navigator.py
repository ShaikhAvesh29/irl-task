from dataclasses import dataclass
from typing import Dict, List
from src.perception import Detection


@dataclass
class NavigationDecision:
    command: str
    reason: str
    zone_status: Dict[str, str]
    is_safe: bool


class NavigationAssistant:
    CONTINUE = "CONTINUE"
    TURN_LEFT = "TURN_LEFT"
    TURN_RIGHT = "TURN_RIGHT"
    STOP = "STOP"

    def __init__(
        self,
        stop_area_threshold: float = 0.22,
        caution_area_threshold: float = 0.07,
        stop_sign_conf: float = 0.50,
    ):
        self.stop_area_threshold = stop_area_threshold
        self.caution_area_threshold = caution_area_threshold
        self.stop_sign_conf = stop_sign_conf

    def _get_zone(self, center_x_norm: float) -> str:
        if center_x_norm < 0.33:
            return "LEFT"
        if center_x_norm > 0.67:
            return "RIGHT"
        return "CENTER"

    def decide(self, detections: List[Detection]) -> NavigationDecision:
        zone_max_area = {"LEFT": 0.0, "CENTER": 0.0, "RIGHT": 0.0}
        zone_top_label = {"LEFT": "", "CENTER": "", "RIGHT": ""}

        for det in detections:
            if det.label == "stop sign" and det.confidence >= self.stop_sign_conf:
                return NavigationDecision(
                    command=self.STOP,
                    reason=f"Stop sign landmark detected (conf {det.confidence:.2f})",
                    zone_status={"LEFT": "CLEAR", "CENTER": "LANDMARK", "RIGHT": "CLEAR"},
                    is_safe=False,
                )

            zone = self._get_zone(det.center_x_norm)
            if det.area_ratio > zone_max_area[zone]:
                zone_max_area[zone] = det.area_ratio
                zone_top_label[zone] = det.label

        zone_status: Dict[str, str] = {}
        for zone, area in zone_max_area.items():
            if area >= self.stop_area_threshold:
                zone_status[zone] = "CRITICAL"
            elif area >= self.caution_area_threshold:
                zone_status[zone] = "BLOCKED"
            else:
                zone_status[zone] = "CLEAR"

        left, center, right = (
            zone_status["LEFT"],
            zone_status["CENTER"],
            zone_status["RIGHT"],
        )

        if center == "CRITICAL":
            return NavigationDecision(
                command=self.STOP,
                reason=(
                    f"Critical obstacle '{zone_top_label['CENTER']}' "
                    f"in CENTER ({zone_max_area['CENTER'] * 100:.1f}% frame)"
                ),
                zone_status=zone_status,
                is_safe=False,
            )

        if center == "BLOCKED":
            if left == "CLEAR" and right != "CLEAR":
                return NavigationDecision(
                    command=self.TURN_LEFT,
                    reason=(
                        f"'{zone_top_label['CENTER']}' ahead; "
                        "RIGHT blocked, steering LEFT"
                    ),
                    zone_status=zone_status,
                    is_safe=True,
                )
            if right == "CLEAR" and left != "CLEAR":
                return NavigationDecision(
                    command=self.TURN_RIGHT,
                    reason=(
                        f"'{zone_top_label['CENTER']}' ahead; "
                        "LEFT blocked, steering RIGHT"
                    ),
                    zone_status=zone_status,
                    is_safe=True,
                )
            if left == "CLEAR" and right == "CLEAR":
                if zone_max_area["LEFT"] <= zone_max_area["RIGHT"]:
                    return NavigationDecision(
                        command=self.TURN_LEFT,
                        reason=(
                            f"'{zone_top_label['CENTER']}' in CENTER "
                            f"({zone_max_area['CENTER'] * 100:.1f}%); LEFT clearer"
                        ),
                        zone_status=zone_status,
                        is_safe=True,
                    )
                return NavigationDecision(
                    command=self.TURN_RIGHT,
                    reason=(
                        f"'{zone_top_label['CENTER']}' in CENTER "
                        f"({zone_max_area['CENTER'] * 100:.1f}%); RIGHT clearer"
                    ),
                    zone_status=zone_status,
                    is_safe=True,
                )

            return NavigationDecision(
                command=self.STOP,
                reason="Full corridor blockage across LEFT, CENTER, and RIGHT",
                zone_status=zone_status,
                is_safe=False,
            )

        if left == "CRITICAL" and right == "CLEAR":
            return NavigationDecision(
                command=self.TURN_RIGHT,
                reason=f"Close obstacle '{zone_top_label['LEFT']}' on LEFT; adjusting RIGHT",
                zone_status=zone_status,
                is_safe=True,
            )

        if right == "CRITICAL" and left == "CLEAR":
            return NavigationDecision(
                command=self.TURN_LEFT,
                reason=f"Close obstacle '{zone_top_label['RIGHT']}' on RIGHT; adjusting LEFT",
                zone_status=zone_status,
                is_safe=True,
            )

        return NavigationDecision(
            command=self.CONTINUE,
            reason="Center path clear",
            zone_status=zone_status,
            is_safe=True,
        )

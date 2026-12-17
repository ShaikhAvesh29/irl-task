from src.navigator import NavigationAssistant
from src.perception import Detection


def _det(label: str, conf: float, area_ratio: float, cx: float) -> Detection:
    return Detection(
        label=label,
        confidence=conf,
        bbox=(0, 0, 100, 100),
        area_ratio=area_ratio,
        center_x_norm=cx,
    )


def test_clear_path_continues():
    nav = NavigationAssistant()
    decision = nav.decide([])
    assert decision.command == NavigationAssistant.CONTINUE
    assert decision.is_safe is True


def test_center_obstacle_turns_left_when_left_clearer():
    nav = NavigationAssistant()
    decision = nav.decide([_det("chair", 0.85, 0.12, 0.50)])
    assert decision.command == NavigationAssistant.TURN_LEFT
    assert decision.is_safe is True


def test_center_and_left_blocked_turns_right():
    nav = NavigationAssistant()
    decision = nav.decide(
        [
            _det("person", 0.90, 0.14, 0.20),
            _det("chair", 0.85, 0.12, 0.50),
        ]
    )
    assert decision.command == NavigationAssistant.TURN_RIGHT


def test_critical_center_obstacle_stops():
    nav = NavigationAssistant()
    decision = nav.decide([_det("person", 0.92, 0.30, 0.50)])
    assert decision.command == NavigationAssistant.STOP
    assert decision.is_safe is False


def test_full_corridor_blockage_stops():
    nav = NavigationAssistant()
    decision = nav.decide(
        [
            _det("chair", 0.80, 0.12, 0.15),
            _det("person", 0.90, 0.12, 0.50),
            _det("chair", 0.80, 0.12, 0.85),
        ]
    )
    assert decision.command == NavigationAssistant.STOP
    assert decision.is_safe is False


def test_stop_sign_landmark_overrides_clear_path():
    nav = NavigationAssistant()
    decision = nav.decide([_det("stop sign", 0.85, 0.04, 0.85)])
    assert decision.command == NavigationAssistant.STOP
    assert decision.is_safe is False


def test_low_confidence_stop_sign_ignored():
    nav = NavigationAssistant()
    decision = nav.decide([_det("stop sign", 0.30, 0.04, 0.85)])
    assert decision.command == NavigationAssistant.CONTINUE

"""Optional webcam eye, hand, and finger gesture controls."""

from __future__ import annotations

import math
import threading
import time
from dataclasses import dataclass

from .input_state import SensorSnapshot
from .models import Vec2


@dataclass(slots=True)
class SensorConfig:
    width: int
    height: int
    camera_index: int = 0
    enabled: bool = False


class SensorController:
    """Tracks gaze, hand position, and finger gestures in a background thread."""

    def __init__(self, config: SensorConfig) -> None:
        self.config = config
        self._snapshot = SensorSnapshot(enabled=config.enabled)
        self._lock = threading.Lock()
        self._running = False
        self._thread: threading.Thread | None = None
        self._capture = None
        self._hands = None
        self._face_mesh = None

    def start(self) -> None:
        if not self.config.enabled or self._running:
            return
        try:
            import cv2  # type: ignore
            import mediapipe as mp  # type: ignore
        except ImportError:
            self._set(SensorSnapshot(True, False, "missing", message="Install opencv-python and mediapipe for sensors"))
            return

        self._cv2 = cv2
        self._mp = mp
        self._capture = cv2.VideoCapture(self.config.camera_index)
        if not self._capture.isOpened():
            self._set(SensorSnapshot(True, False, "camera", message="Camera not available"))
            return

        self._hands = mp.solutions.hands.Hands(max_num_hands=1, min_detection_confidence=0.58)
        self._face_mesh = mp.solutions.face_mesh.FaceMesh(refine_landmarks=True, max_num_faces=1)
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._running = False
        if self._thread:
            self._thread.join(timeout=0.7)
        if self._capture:
            self._capture.release()
        if self._hands:
            self._hands.close()
        if self._face_mesh:
            self._face_mesh.close()

    def snapshot(self) -> SensorSnapshot:
        with self._lock:
            return SensorSnapshot(
                enabled=self._snapshot.enabled,
                active=self._snapshot.active,
                source=self._snapshot.source,
                gaze=self._snapshot.gaze.copy() if self._snapshot.gaze else None,
                hand=self._snapshot.hand.copy() if self._snapshot.hand else None,
                pinch=self._snapshot.pinch,
                open_palm=self._snapshot.open_palm,
                message=self._snapshot.message,
            )

    def _set(self, snapshot: SensorSnapshot) -> None:
        with self._lock:
            self._snapshot = snapshot

    def _loop(self) -> None:
        assert self._capture is not None
        while self._running:
            ok, frame = self._capture.read()
            if not ok:
                self._set(SensorSnapshot(True, False, "camera", message="Camera frame dropped"))
                time.sleep(0.05)
                continue

            cv2 = self._cv2
            rgb = cv2.cvtColor(cv2.flip(frame, 1), cv2.COLOR_BGR2RGB)
            hand_point, pinch, open_palm = self._read_hand(rgb)
            gaze_point = self._read_gaze(rgb)
            source = "hand" if hand_point else "eye" if gaze_point else "searching"
            active = bool(hand_point or gaze_point)
            self._set(
                SensorSnapshot(
                    enabled=True,
                    active=active,
                    source=source,
                    gaze=gaze_point,
                    hand=hand_point,
                    pinch=pinch,
                    open_palm=open_palm,
                    message="Hand/finger control" if hand_point else "Eye gaze control" if gaze_point else "Show eye or hand",
                )
            )
            time.sleep(1 / 30)

    def _read_gaze(self, rgb_frame) -> Vec2 | None:
        result = self._face_mesh.process(rgb_frame)
        if not result.multi_face_landmarks:
            return None
        landmarks = result.multi_face_landmarks[0].landmark
        iris = landmarks[474:478]
        if not iris:
            return None
        x = sum(point.x for point in iris) / len(iris)
        y = sum(point.y for point in iris) / len(iris)
        return Vec2(x * self.config.width, y * self.config.height)

    def _read_hand(self, rgb_frame) -> tuple[Vec2 | None, bool, bool]:
        result = self._hands.process(rgb_frame)
        if not result.multi_hand_landmarks:
            return None, False, False
        landmarks = result.multi_hand_landmarks[0].landmark
        index_tip = landmarks[8]
        thumb_tip = landmarks[4]
        middle_tip = landmarks[12]
        wrist = landmarks[0]
        pinch_distance = math.hypot(index_tip.x - thumb_tip.x, index_tip.y - thumb_tip.y)
        spread_distance = math.hypot(index_tip.x - middle_tip.x, index_tip.y - middle_tip.y)
        lifted = index_tip.y < wrist.y and middle_tip.y < wrist.y
        point = Vec2(index_tip.x * self.config.width, index_tip.y * self.config.height)
        return point, pinch_distance < 0.055, lifted and spread_distance > 0.045

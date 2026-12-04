import sys
from threading import Event
from types import SimpleNamespace

from egsi.realtime import RealtimeScope


class _Frame:
    shape = (24, 32, 3)


class _Capture:
    def __init__(self, path):
        self.path = path
        self.position_ms = 0
        self.released = False

    def isOpened(self):
        return True

    def set(self, _property, value):
        self.position_ms = value
        return True

    def read(self):
        return True, _Frame()

    def release(self):
        self.released = True


class _Videos:
    def __init__(self, path):
        self.video_path = path

    def path(self, video_id):
        assert video_id == "case.mp4"
        return self.video_path


class _Analyzer:
    def __init__(self):
        self.detected = Event()
        self.temporal = Event()
        self.reset = Event()
        self.reset_count = 0

    def load_detector(self):
        return None

    def load_phase(self):
        return None

    def inspect_frame(self, _frame, time_s, **_kwargs):
        self.detected.set()
        return {
            "time_s": time_s,
            "width": 32,
            "height": 24,
            "detections": [],
            "target_candidates": [],
        }

    def step_phase(self, _frame):
        self.temporal.set()
        return [{"id": 1, "name": "Duodenum transection", "prob": 0.9}]

    def reset_phase(self):
        self.reset_count += 1
        self.reset.set()


def test_video_replay_uses_independent_scope_workers_and_resets_on_seek(
    tmp_path, monkeypatch
):
    captures = []

    def make_capture(path):
        capture = _Capture(path)
        captures.append(capture)
        return capture

    monkeypatch.setitem(
        sys.modules,
        "cv2",
        SimpleNamespace(CAP_PROP_POS_MSEC=0, VideoCapture=make_capture),
    )
    analyzer = _Analyzer()
    scope = RealtimeScope(_Videos(tmp_path / "case.mp4"), analyzer)
    scope.start()
    try:
        first = scope.submit("case.mp4", 1.25, playing=False, seeked=True)
        assert analyzer.detected.wait(2)
        assert analyzer.temporal.wait(2)
        with scope._condition:
            assert scope._condition.wait_for(
                lambda: scope._state["visual"] is not None
                and scope._state["stage"]["status"] == "ready",
                timeout=2,
            )

        state = scope.snapshot()
        assert first["generation"] == state["generation"]
        assert state["visual"]["time_s"] == 1.25
        assert state["stage"]["top3"][0]["name"] == "Duodenum transection"
        assert state["workers"]["segmentation"]["status"] == "ready"
        assert state["workers"]["temporal"]["status"] == "ready"
        assert scope._requests.maxsize == 1

        old_generation = state["generation"]
        analyzer.reset.clear()
        scope.submit("case.mp4", 0.2, playing=False, seeked=True)
        assert scope.snapshot()["generation"] > old_generation
        assert analyzer.reset.wait(2)
        assert analyzer.reset_count >= 2
        assert captures
    finally:
        scope.close()

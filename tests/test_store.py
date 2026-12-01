from datetime import datetime, timezone

from egsi.models import Evidence, UnifiedSurgicalState
from egsi.store import SQLiteEventStore


def test_sqlite_persists_state_and_timestamped_events(tmp_path):
    store = SQLiteEventStore(tmp_path / "state.sqlite3")
    now = datetime.now(timezone.utc)
    state = UnifiedSurgicalState(
        updated_at=now,
        phase=Evidence(
            category="phase",
            value="Hepatic artery exposure",
            observed_at=now,
            source="test",
        ),
    )

    store.save_state(state)
    store.append("test_event", {"ok": True}, timestamp=now)

    assert store.load_state().phase.value == "Hepatic artery exposure"
    assert store.list_events()[0]["data"] == {"ok": True}

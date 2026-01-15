from eye_dodge.storage import ScoreRecord, ScoreStore


def test_score_store_sorts_and_trims(tmp_path):
    store = ScoreStore(tmp_path)
    for index in range(55):
        store.add(ScoreRecord("classic_rain", index, 1, 0, 3))

    records = store.load()

    assert len(records) == 50
    assert records[0].score == 54
    assert store.best_for("classic_rain") == 54

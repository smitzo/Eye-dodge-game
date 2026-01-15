from eye_dodge.difficulty import difficulty_for, level_from_score


def test_level_from_score_caps_at_twelve():
    assert level_from_score(0) == 1
    assert level_from_score(1800) == 3
    assert level_from_score(999999) == 12


def test_difficulty_gets_faster_and_smoother():
    early = difficulty_for(0)
    late = difficulty_for(7200)
    assert late.speed > early.speed
    assert late.spawn_rate < early.spawn_rate
    assert late.sensor_smoothing < early.sensor_smoothing

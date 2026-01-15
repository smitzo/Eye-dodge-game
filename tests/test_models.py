from eye_dodge.models import ScoreState, Vec2


def test_vec2_clamps_to_bounds():
    point = Vec2(-10, 500)
    point.clamp(0, 0, 100, 100)
    assert point.x == 0
    assert point.y == 100


def test_score_tracks_combo_and_game_over():
    score = ScoreState(lives=1)
    score.add_combo()
    score.add_combo()
    score.add_points(50, "token")
    assert score.best_combo == 2
    assert score.score == 50
    score.hit()
    assert score.over
    assert score.combo == 0

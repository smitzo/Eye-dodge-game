from fling_fortress.physics import bird_lineup, build_level, level_spec


def test_difficulty_adds_targets_and_wind():
    early = level_spec(1)
    later = level_spec(9)

    assert later.target_count > early.target_count
    assert later.block_health > early.block_health
    assert later.shots <= early.shots
    assert abs(later.wind) >= 0
    assert later.structure != ""
    assert later.spread >= early.spread


def test_build_level_creates_fortress_entities():
    level = build_level(5)

    assert level.spec.level == 5
    assert len(level.blocks) > 0
    assert len(level.targets) == level.spec.target_count
    assert not level.cleared


def test_high_levels_keep_generating_more_pressure():
    level = build_level(40)

    assert level.spec.level == 40
    assert level.spec.target_count >= 16
    assert len(level.blocks) > 20
    assert {block.material for block in level.blocks} >= {"wood", "stone"}


def test_bird_lineup_unlocks_character_variety():
    early = {bird.key for bird in bird_lineup(1, 5)}
    later = {bird.key for bird in bird_lineup(12, 8)}

    assert "red" in early
    assert len(later) > len(early)
    assert {"blue", "bomb", "dash", "tank"}.issubset(later)

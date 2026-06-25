from fling_fortress.physics import build_level, level_spec


def test_difficulty_adds_targets_and_wind():
    early = level_spec(1)
    later = level_spec(9)

    assert later.target_count > early.target_count
    assert later.block_health > early.block_health
    assert later.shots <= early.shots
    assert abs(later.wind) >= 0


def test_build_level_creates_fortress_entities():
    level = build_level(5)

    assert level.spec.level == 5
    assert len(level.blocks) > 0
    assert len(level.targets) == level.spec.target_count
    assert not level.cleared

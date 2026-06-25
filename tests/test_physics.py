from fling_fortress.physics import (
    Block,
    Projectile,
    Target,
    Vec2,
    blast_damage,
    collide_projectile_with_block,
    collide_projectile_with_target,
    dash_projectile,
    split_projectile,
)


def test_vector_clamps_length():
    vector = Vec2(30, 40).clamp_length(10)

    assert round(vector.length(), 5) == 10


def test_projectile_moves_with_gravity_and_wind():
    projectile = Projectile(Vec2(100, 100), Vec2(50, -100))

    projectile.update(0.5, gravity=600, wind=20)

    assert projectile.pos.x > 100
    assert projectile.pos.y > 100
    assert projectile.vel.x > 50


def test_projectile_damages_block_and_target():
    projectile = Projectile(Vec2(105, 105), Vec2(500, 0))
    block = Block(100, 100, 50, 30, 60, "wood")
    target = Target(Vec2(105, 105), 18, 60)

    assert collide_projectile_with_block(projectile, block)
    assert block.health < 60
    assert collide_projectile_with_target(projectile, target)
    assert target.health < 60


def test_blue_bird_splits_into_three_projectiles():
    projectile = Projectile(Vec2(100, 100), Vec2(300, -120), character="blue")

    split = split_projectile(projectile)

    assert len(split) == 3
    assert not projectile.active
    assert {bird.character for bird in split} == {"blue"}


def test_dash_and_blast_powers_change_world():
    projectile = Projectile(Vec2(100, 100), Vec2(100, 0), character="dash")
    dash_projectile(projectile)
    assert projectile.vel.length() > 100

    blocks = [Block(110, 95, 40, 30, 80, "wood")]
    targets = [Target(Vec2(130, 105), 18, 70)]
    hits = blast_damage(Vec2(120, 105), blocks, targets, radius=100, force=100)

    assert hits == 2
    assert blocks[0].health < 80
    assert targets[0].health < 70

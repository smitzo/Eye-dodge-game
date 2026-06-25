from fling_fortress.physics import Block, Projectile, Target, Vec2, collide_projectile_with_block, collide_projectile_with_target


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

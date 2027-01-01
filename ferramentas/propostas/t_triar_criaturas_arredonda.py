from funcao import arredonda

# ===== Exhaustive boundary and range tests =====
# xp <= 0 branch
for xp in range(-20, 1):
    if xp <= 0:
        assert arredonda(xp) == xp, f"xp={xp}"

# 0 < xp < 500 branch (p=5, min 6)
for xp in range(1, 500):
    p = 5
    expected = max(xp // p * p, 6)
    assert arredonda(xp) == expected, f"xp={xp}"

# 500 <= xp < 1000 branch (p=10)
for xp in range(500, 1000):
    p = 10
    expected = max(xp // p * p, 6)
    assert arredonda(xp) == expected, f"xp={xp}"

# 1000 <= xp < 5000 branch (p=50)
for xp in range(1000, 5000):
    p = 50
    expected = max(xp // p * p, 6)
    assert arredonda(xp) == expected, f"xp={xp}"

# xp >= 5000 branch (p=100)
for xp in range(5000, 10001):
    p = 100
    expected = max(xp // p * p, 6)
    assert arredonda(xp) == expected, f"xp={xp}"

# ===== Specific mutation-targeting tests =====
# Mutation: LtE -> Lt at xp <= 0 (xp=0 returns 6 instead of 0)
assert arredonda(0) == 0

# Mutation: Constant 0 -> 1 (xp <= 1, xp=1 returns 1 instead of 6)
assert arredonda(1) == 6

# Mutation: Constant 5 -> 6 (p=6 for xp<500)
assert arredonda(10) == 10
assert arredonda(20) == 20
assert arredonda(30) == 30

# Mutation: Constant 10 -> 11 (p=11 for 500<=xp<1000)
assert arredonda(500) == 500
assert arredonda(520) == 520
assert arredonda(560) == 560

# Mutation: Constant 50 -> 51 (p=51 for 1000<=xp<5000)
assert arredonda(1000) == 1000
assert arredonda(1050) == 1050
assert arredonda(1100) == 1100

# Mutation: Constant 100 -> 101 (p=101 for xp>=5000)
assert arredonda(5000) == 5000
assert arredonda(5100) == 5100
assert arredonda(5200) == 5200

# Mutation: Mult -> Add (xp // p * p becomes xp // p + p)
assert arredonda(20) == 20
assert arredonda(520) == 520
assert arredonda(1100) == 1100
assert arredonda(5200) == 5200

# Mutation: Constant 6 -> 7 (max(..., 7))
assert arredonda(1) == 6
assert arredonda(5) == 6
assert arredonda(6) == 6

print("CERTO")
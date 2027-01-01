from funcao import parte

# i < 4 -> None
assert parte(0) is None
assert parte(3) is None

# 4 <= i < 88 -> divmod(i - 4, 12)
assert parte(4) == (0, 0)
assert parte(15) == (0, 11)
assert parte(16) == (1, 0)
assert parte(87) == (6, 11)

# 88 <= i < 144 (0x90) -> (OITO[(i - 88) // 8], 2 + i % 8)
assert parte(88) == (1, 2)
assert parte(95) == (1, 9)
assert parte(96) == (2, 2)
assert parte(143) == (1, 9)

# 144 <= i < 176 (0xB0) -> (4, 2 + i % 8)
assert parte(144) == (4, 2)
assert parte(151) == (4, 9)
assert parte(175) == (4, 9)

# 176 <= i < 184 (0xB8) -> (3, 2 + i % 8)
assert parte(176) == (3, 2)
assert parte(183) == (3, 9)

# i >= 184 -> (4, 2 + i % 8)
assert parte(184) == (4, 2)
assert parte(191) == (4, 9)

print("CERTO")

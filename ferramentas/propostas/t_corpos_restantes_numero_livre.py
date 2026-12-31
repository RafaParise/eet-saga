from funcao import numero_livre

# caso comum: primeiro livre
assert numero_livre(0x7002, []) == 0x7003
assert numero_livre(0x7002, [0x7003]) == 0x7004
assert numero_livre(0x7002, [0x7003, 0x7004]) == 0x7005

# tipo monster_old: passo 16, so o penultimo digito muda
assert numero_livre(0x7002, [], "monster_old") == 0x7012
assert numero_livre(0x7002, [0x7012], "monster_old") == 0x7022
assert numero_livre(0x7002, [0x7012, 0x7022], "monster_old") == 0x7032

# limites do k para monster_old: 16, 32, ..., 240 (15 valores)
usados_mo = [(0x7002 & 0xFF00) | ((0x7002 + k) & 0xFF) for k in range(16, 240, 16)]
assert numero_livre(0x7002, usados_mo, "monster_old") == 0x70F2  # k=240

# limites do k para tipo normal: 1..255
usados_norm = [(0x7002 & 0xFF00) | ((0x7002 + k) & 0xFF) for k in range(1, 256)]
try:
    numero_livre(0x7002, usados_norm)
    assert False, "deveria ter levantado ValueError"
except ValueError as e:
    assert "bloco 0x7002 cheio" in str(e)

# bloco cheio monster_old
usados_mo_full = [(0x7002 & 0xFF00) | ((0x7002 + k) & 0xFF) for k in range(16, 256, 16)]
try:
    numero_livre(0x7002, usados_mo_full, "monster_old")
    assert False, "deveria ter levantado ValueError"
except ValueError as e:
    assert "bloco 0x7002 cheio" in str(e)

# lista vazia e tipo vazio (padrao)
assert numero_livre(0x1234, []) == 0x1235
assert numero_livre(0x1234, [], "") == 0x1235

# wrap do byte baixo: gemeo 0x70FF, k=1 -> 0x7000
assert numero_livre(0x70FF, [], "") == 0x7000
assert numero_livre(0x70FF, [0x7000], "") == 0x7001

# wrap monster_old: gemeo 0x70F0, k=16 -> 0x7000
assert numero_livre(0x70F0, [], "monster_old") == 0x7000

print("CERTO")

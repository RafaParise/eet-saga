from funcao import um_so, struct


def _monta(lugares_off, itens_off, n, slots, nomes):
    """Monta bytes mínimos: offset 0x2B8 tem lugares, itens, n; slots em lugares_off; nomes em itens_off."""
    base = bytearray(2000)
    base[0x2B8:0x2B8+4] = lugares_off.to_bytes(4, "little")
    base[0x2BC:0x2BC+4] = itens_off.to_bytes(4, "little")
    base[0x2C0:0x2C0+4] = n.to_bytes(4, "little")
    for k, v in enumerate(slots):
        base[lugares_off + 2 * k:lugares_off + 2 * k + 2] = v.to_bytes(2, "little", signed=True)
    for i, nome in enumerate(nomes):
        b = nome.encode("latin1")[:8]
        base[itens_off + 20 * i:itens_off + 20 * i + 8] = b + b"\0" * (8 - len(b))
    return bytes(base)


def _h(b, off):
    return int.from_bytes(b[off:off+2], "little", signed=True)


def _i(b, off):
    return int.from_bytes(b[off:off+4], "little")


# 1) Caso comum: item aparece 2 vezes nos slots 0..9 -> remove o SEGUNDO
# itens=0x200, i=0 (índice do item "espada"), corte=0x200 < 0x2C0 -> offsets após corte deslocam -20
d = _monta(0x100, 0x200, 3, [0, 0, -1, -1, -1, -1, -1, -1, -1, -1], ["espada", "escudo", "arco"])
r = um_so(d, "espada")
assert r != d
assert len(r) == len(d) - 20
assert _h(r, 0x100 + 2 * 1) == -1  # slot 1 virou -1
# n foi escrito em 0x2C0 no bytearray, mas corte=0x200 < 0x2C0 -> no resultado está em 0x2C0-20=0x2AC
assert _i(r, 0x2AC) == 2  # n decrementou

# 2) Menos de 2 itens: 0 ocorrências -> retorna original
d = _monta(0x100, 0x200, 3, [-1] * 10, ["espada", "escudo", "arco"])
assert um_so(d, "espada") == d

# 3) Menos de 2 itens: 1 ocorrência -> retorna original
d = _monta(0x100, 0x200, 3, [0, -1, -1, -1, -1, -1, -1, -1, -1, -1], ["espada", "escudo", "arco"])
assert um_so(d, "espada") == d

# 4) Limite: exatamente 2 ocorrências (fronteira do if len(veste) < 2)
d = _monta(0x100, 0x200, 3, [0, 0, -1, -1, -1, -1, -1, -1, -1, -1], ["espada", "escudo", "arco"])
r = um_so(d, "espada")
assert r != d
assert len(r) == len(d) - 20

# 5) Limite i == 0 (menor índice válido) -> x > i pega x >= 1
# Duas "espada" (índice 0) nos slots 0 e 1; uma "escudo" (índice 1) no slot 2
d = _monta(0x100, 0x200, 3, [0, 0, 1, -1, -1, -1, -1, -1, -1, -1], ["espada", "escudo", "arco"])
r = um_so(d, "espada")
# Remove o segundo (slot 1). Slot 2 tem índice 1 > 0, deve virar 0
assert _h(r, 0x100 + 2 * 2) == 0  # slot 2: 1 -> 0 (x=1 > i=0)

# 6) Limite i == n-1 (maior índice válido) -> x > i nunca verdadeiro
# Duas "arco" (índice 2 = n-1) nos slots 0 e 1
d = _monta(0x100, 0x200, 3, [2, 2, -1, -1, -1, -1, -1, -1, -1, -1], ["espada", "escudo", "arco"])
r = um_so(d, "arco")
# Remove o segundo (slot 1 -> -1). Slot 0 tem índice 2, não > 2, não muda
assert _h(r, 0x100 + 2 * 0) == 2  # slot 0 não muda
assert _h(r, 0x100 + 2 * 1) == -1  # slot 1 virou -1 (era o segundo)

# 7) Item não existe nos slots (nome diferente) -> len(veste) == 0
d = _monta(0x100, 0x200, 3, [0, 1, -1, -1, -1, -1, -1, -1, -1, -1], ["espada", "escudo", "arco"])
assert um_so(d, "machado") == d

# 8) Slot com índice inválido (i == n) -> não entra em veste porque i < n é falso
d = _monta(0x100, 0x200, 3, [3, 3, -1, -1, -1, -1, -1, -1, -1, -1], ["espada", "escudo", "arco"])
assert um_so(d, "espada") == d  # i=3 >= n=3, ignorado

# 9) Slot com índice -1 -> não entra em veste porque 0 <= -1 é falso
d = _monta(0x100, 0x200, 3, [-1, -1, -1, -1, -1, -1, -1, -1, -1, -1], ["espada", "escudo", "arco"])
assert um_so(d, "espada") == d

# 10) Teste de erro: dados muito curtos -> struct.unpack_from levanta struct.error
try:
    um_so(b"curto", "espada")
    assert False, "esperava struct.error"
except struct.error:
    pass

print("CERTO")

from funcao import equipe

# Teste 1: equipe vazia (n=0)
gam_vazio = b"\x00" * 0x20 + (0).to_bytes(4, "little") + (0).to_bytes(4, "little")
assert equipe(gam_vazio) == []

# Teste 2: um membro, valores normais
# o=0x40, n=1
# bloco em 0x40, onde=0x200 (depois do bloco), tam=0x300
cre1 = b"\x00" * 0x280 + b"JAHEIRA\0" + b"\x00" * (0x300 - 0x280 - 8)
bloco1 = (
    b"\x00\x00"
    + (1).to_bytes(2, "little")
    + (0x200).to_bytes(4, "little")
    + (0x300).to_bytes(4, "little")
    + b"\x00" * (0x20 - 0xC)
    + (100).to_bytes(2, "little")
    + (200).to_bytes(2, "little")
    + b"\x00" * (0x160 - 0x24)
)
# gam: header(0x28) + pad até 0x40(0x18) + bloco1(0x160) + pad até 0x200 + cre1
gam1 = (
    b"\x00" * 0x20 + (0x40).to_bytes(4, "little") + (1).to_bytes(4, "little")
    + b"\x00" * 0x18
    + bloco1
    + b"\x00" * (0x200 - 0x40 - 0x160)
    + cre1
)
r1 = equipe(gam1)
assert len(r1) == 1
assert r1[0][0] == 1
assert r1[0][1] == b"JAHEIRA"
assert r1[0][2] == (100, 200)
assert r1[0][3] == cre1

# Teste 3: vaga no limite superior (65535 = 0xFFFF)
cre_vaga = b"\x00" * 0x280 + b"TESTE\0" + b"\x00" * (0x300 - 0x280 - 6)
bloco_vaga = (
    b"\x00\x00"
    + (0xFFFF).to_bytes(2, "little")
    + (0x200).to_bytes(4, "little")
    + (0x300).to_bytes(4, "little")
    + b"\x00" * (0x20 - 0xC)
    + (0).to_bytes(2, "little")
    + (0).to_bytes(2, "little")
    + b"\x00" * (0x160 - 0x24)
)
gam_vaga = (
    b"\x00" * 0x20 + (0x40).to_bytes(4, "little") + (1).to_bytes(4, "little")
    + b"\x00" * 0x18
    + bloco_vaga
    + b"\x00" * (0x200 - 0x40 - 0x160)
    + cre_vaga
)
r_vaga = equipe(gam_vaga)
assert r_vaga[0][0] == 0xFFFF

# Teste 4: x e y no limite superior (65535)
cre_xy = b"\x00" * 0x280 + b"XY\0" + b"\x00" * (0x300 - 0x280 - 3)
bloco_xy = (
    b"\x00\x00"
    + (1).to_bytes(2, "little")
    + (0x200).to_bytes(4, "little")
    + (0x300).to_bytes(4, "little")
    + b"\x00" * (0x20 - 0xC)
    + (0xFFFF).to_bytes(2, "little")
    + (0xFFFF).to_bytes(2, "little")
    + b"\x00" * (0x160 - 0x24)
)
gam_xy = (
    b"\x00" * 0x20 + (0x40).to_bytes(4, "little") + (1).to_bytes(4, "little")
    + b"\x00" * 0x18
    + bloco_xy
    + b"\x00" * (0x200 - 0x40 - 0x160)
    + cre_xy
)
r_xy = equipe(gam_xy)
assert r_xy[0][2] == (0xFFFF, 0xFFFF)

# Teste 5: nome vazio no CRE (so \0 em 0x280)
cre_nome_vazio = b"\x00" * 0x280 + b"\0" + b"\x00" * (0x300 - 0x280 - 1)
bloco_nome_vazio = (
    b"\x00\x00"
    + (1).to_bytes(2, "little")
    + (0x200).to_bytes(4, "little")
    + (0x300).to_bytes(4, "little")
    + b"\x00" * (0x20 - 0xC)
    + (10).to_bytes(2, "little")
    + (20).to_bytes(2, "little")
    + b"\x00" * (0x160 - 0x24)
)
gam_nome_vazio = (
    b"\x00" * 0x20 + (0x40).to_bytes(4, "little") + (1).to_bytes(4, "little")
    + b"\x00" * 0x18
    + bloco_nome_vazio
    + b"\x00" * (0x200 - 0x40 - 0x160)
    + cre_nome_vazio
)
r_nome_vazio = equipe(gam_nome_vazio)
assert r_nome_vazio[0][1] == b""

# Teste 6: dois membros
# o=0x40, n=2
# bloco 0 em 0x40, onde=0x300 (depois dos 2 blocos: 0x40 + 2*0x160 = 0x300), tam=0x300
# bloco 1 em 0x1A0, onde=0x600, tam=0x300
cre_a = b"\x00" * 0x280 + b"KHALID\0" + b"\x00" * (0x300 - 0x280 - 7)
cre_b = b"\x00" * 0x280 + b"JAHEIRA\0" + b"\x00" * (0x300 - 0x280 - 8)
bloco_a = (
    b"\x00\x00" + (1).to_bytes(2, "little") + (0x300).to_bytes(4, "little") + (0x300).to_bytes(4, "little")
    + b"\x00" * (0x20 - 0xC) + (10).to_bytes(2, "little") + (20).to_bytes(2, "little") + b"\x00" * (0x160 - 0x24)
)
bloco_b = (
    b"\x00\x00" + (2).to_bytes(2, "little") + (0x600).to_bytes(4, "little") + (0x300).to_bytes(4, "little")
    + b"\x00" * (0x20 - 0xC) + (30).to_bytes(2, "little") + (40).to_bytes(2, "little") + b"\x00" * (0x160 - 0x24)
)
# gam: header(0x28) + pad até 0x40(0x18) + bloco_a(0x160) + bloco_b(0x160) + pad até 0x300 + cre_a + pad até 0x600 + cre_b
gam_dois = (
    b"\x00" * 0x20 + (0x40).to_bytes(4, "little") + (2).to_bytes(4, "little")
    + b"\x00" * 0x18
    + bloco_a + bloco_b
    + b"\x00" * (0x300 - 0x40 - 0x160 * 2)
    + cre_a
    + b"\x00" * (0x600 - 0x300 - 0x300)
    + cre_b
)
r_dois = equipe(gam_dois)
assert len(r_dois) == 2
assert r_dois[0][1] == b"KHALID"
assert r_dois[1][1] == b"JAHEIRA"

# Teste 7: vaga = 0 (limite inferior)
cre_vaga0 = b"\x00" * 0x280 + b"VAGA0\0" + b"\x00" * (0x300 - 0x280 - 6)
bloco_vaga0 = (
    b"\x00\x00"
    + (0).to_bytes(2, "little")
    + (0x200).to_bytes(4, "little")
    + (0x300).to_bytes(4, "little")
    + b"\x00" * (0x20 - 0xC)
    + (5).to_bytes(2, "little")
    + (5).to_bytes(2, "little")
    + b"\x00" * (0x160 - 0x24)
)
gam_vaga0 = (
    b"\x00" * 0x20 + (0x40).to_bytes(4, "little") + (1).to_bytes(4, "little")
    + b"\x00" * 0x18
    + bloco_vaga0
    + b"\x00" * (0x200 - 0x40 - 0x160)
    + cre_vaga0
)
r_vaga0 = equipe(gam_vaga0)
assert r_vaga0[0][0] == 0

# Teste 8: x=0, y=0 (limite inferior)
cre_xy0 = b"\x00" * 0x280 + b"XY0\0" + b"\x00" * (0x300 - 0x280 - 4)
bloco_xy0 = (
    b"\x00\x00"
    + (1).to_bytes(2, "little")
    + (0x200).to_bytes(4, "little")
    + (0x300).to_bytes(4, "little")
    + b"\x00" * (0x20 - 0xC)
    + (0).to_bytes(2, "little")
    + (0).to_bytes(2, "little")
    + b"\x00" * (0x160 - 0x24)
)
gam_xy0 = (
    b"\x00" * 0x20 + (0x40).to_bytes(4, "little") + (1).to_bytes(4, "little")
    + b"\x00" * 0x18
    + bloco_xy0
    + b"\x00" * (0x200 - 0x40 - 0x160)
    + cre_xy0
)
r_xy0 = equipe(gam_xy0)
assert r_xy0[0][2] == (0, 0)

print("CERTO")

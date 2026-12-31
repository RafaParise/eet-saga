from funcao import vida_maxima


def make_creature(**kw):
    b = bytearray(700)
    b[0x24:0x26] = kw.get("atual", 10).to_bytes(2, "little")
    b[0x26:0x28] = kw.get("maxima", 10).to_bytes(2, "little")
    b[0x20:0x24] = kw.get("flags", 0).to_bytes(4, "little")
    b[0x273] = kw.get("classe", 1)
    b[0x234] = kw.get("n1", 1)
    b[0x235] = kw.get("n2", 0)
    b[0x236] = kw.get("n3", 0)
    b[0x244:0x248] = kw.get("kit", 0).to_bytes(4, "little")
    b[0x10:0x14] = kw.get("marcas", 0).to_bytes(4, "little")
    return bytes(b)


# Caso comum: guerreiro (classe 1), nível 1, kit 0, sem flags especiais
b = make_creature(atual=10, maxima=10, classe=1, n1=1, kit=0, marcas=0)
assert vida_maxima(b) == (10, 10)

# Limite: classe 1 com kit 0x4023 (barbarian) -> dado 6 em vez de 4
b = make_creature(atual=10, maxima=10, classe=1, n1=1, kit=0x4023, marcas=0)
assert vida_maxima(b) == (10, 10)

# Limite: classe 1 com kit 0x4022 -> dado 4 (não 6)
b = make_creature(atual=10, maxima=10, classe=1, n1=1, kit=0x4022, marcas=0)
assert vida_maxima(b) == (10, 10)

# Limite: classe 2 (ranger) com kit 0x40000000 -> dado 12, nova > maxima
b = make_creature(atual=10, maxima=10, classe=2, n1=1, kit=0x40000000, marcas=0)
assert vida_maxima(b) == (12, 12)

# Limite: classe 2 com kit 0x4022 -> dado 12, nova > maxima
b = make_creature(atual=10, maxima=10, classe=2, n1=1, kit=0x4022, marcas=0)
assert vida_maxima(b) == (12, 12)

# Limite: classe 2 com kit 0 -> dado 10
b = make_creature(atual=10, maxima=10, classe=2, n1=1, kit=0, marcas=0)
assert vida_maxima(b) == (10, 10)

# Classe 3 (ladino) -> dado 8
b = make_creature(atual=10, maxima=10, classe=3, n1=1, kit=0, marcas=0)
assert vida_maxima(b) == (10, 10)

# Classe 4/5 (mago/bardo) -> dado 6
b = make_creature(atual=10, maxima=10, classe=4, n1=1, kit=0, marcas=0)
assert vida_maxima(b) == (10, 10)

# Classe 6,7,8,9,10,12,16,17 -> dado 10 (exceto kits especiais)
b = make_creature(atual=10, maxima=10, classe=6, n1=1, kit=0, marcas=0)
assert vida_maxima(b) == (10, 10)

# Classe 10 (monge) -> dois = (4,10,1), tres = (6,10,2), div=3, nova=23
b = make_creature(atual=10, maxima=10, classe=10, n1=5, n2=5, kit=0, marcas=0)
assert vida_maxima(b) == (23, 23)

# Classe 10 nível 9 (limite ate=10)
b = make_creature(atual=10, maxima=10, classe=10, n1=9, n2=0, kit=0, marcas=0)
assert vida_maxima(b) == (30, 30)

# Classe 10 nível 10 (acima do ate=10)
b = make_creature(atual=10, maxima=10, classe=10, n1=10, n2=0, kit=0, marcas=0)
assert vida_maxima(b) == (31, 31)

# Classe 17 (xamã) -> dois = (4,10,1), tres = (8,9,2), div=3, nova=23
b = make_creature(atual=10, maxima=10, classe=17, n1=5, n2=5, kit=0, marcas=0)
assert vida_maxima(b) == (23, 23)

# Classe 17 nível 9 (limite ate=9 para tres)
b = make_creature(atual=10, maxima=10, classe=17, n1=9, n2=0, kit=0, marcas=0)
assert vida_maxima(b) == (30, 30)

# Classe 17 nível 10 (acima do ate=9 para tres)
b = make_creature(atual=10, maxima=10, classe=17, n1=10, n2=0, kit=0, marcas=0)
assert vida_maxima(b) == (31, 31)

# Dual-class: marcas & 0x1F8 ativo, classe 7 com marcas & 8
b = make_creature(atual=10, maxima=10, classe=7, n1=5, n2=3, kit=0, marcas=8)
assert vida_maxima(b) == (50, 50)

# Dual-class: classe 7 com kit 0x4022 -> um[0] = 12
b = make_creature(atual=10, maxima=10, classe=7, n1=5, n2=3, kit=0x4022, marcas=8)
assert vida_maxima(b) == (60, 60)

# Dual-class: classe 7 com kit 0x40000000 -> um[0] = 12
b = make_creature(atual=10, maxima=10, classe=7, n1=5, n2=3, kit=0x40000000, marcas=8)
assert vida_maxima(b) == (60, 60)

# Dual-class: else branch (marcas & 0x1F8 mas condição falha) -> div = 2
b = make_creature(atual=10, maxima=10, classe=7, n1=5, n2=3, kit=0, marcas=0x1F8)
assert vida_maxima(b) == (50, 50)

# Dual-class: marcas sem 0x1F8 -> div = 2 (else do if marcas & 0x1F8)
b = make_creature(atual=10, maxima=10, classe=7, n1=5, n2=3, kit=0, marcas=0)
assert vida_maxima(b) == (31, 31)

# Dual-class: classe 13 com marcas & 0x10
b = make_creature(atual=10, maxima=10, classe=13, n1=5, n2=3, kit=0, marcas=0x10)
assert vida_maxima(b) == (20, 20)

# Dual-class: classe 14 com marcas & 0x20
b = make_creature(atual=10, maxima=10, classe=14, n1=5, n2=3, kit=0, marcas=0x20)
assert vida_maxima(b) == (40, 40)

# Early return: nome == "RIFTCR04"
b = make_creature(atual=10, maxima=10, classe=1, n1=1, kit=0, marcas=0)
assert vida_maxima(b, "RIFTCR04") == (10, 10)

# Early return: nome == "rifter04" (case insensitive)
b = make_creature(atual=10, maxima=10, classe=1, n1=1, kit=0, marcas=0)
assert vida_maxima(b, "rifter04") == (10, 10)

# Early return: atual == 0
b = make_creature(atual=0, maxima=10, classe=1, n1=1, kit=0, marcas=0)
assert vida_maxima(b) == (0, 10)

# Early return: maxima == 0
b = make_creature(atual=10, maxima=0, classe=1, n1=1, kit=0, marcas=0)
assert vida_maxima(b) == (10, 0)

# Early return: flags & 0xF40 != 0 (0x400)
b = make_creature(atual=10, maxima=10, classe=1, n1=1, kit=0, marcas=0, flags=0x400)
assert vida_maxima(b) == (10, 10)

# Early return: flags & 0xF40 != 0 (0x800)
b = make_creature(atual=10, maxima=10, classe=1, n1=1, kit=0, marcas=0, flags=0x800)
assert vida_maxima(b) == (10, 10)

# Early return: flags & 0xF40 != 0 (0xC00)
b = make_creature(atual=10, maxima=10, classe=1, n1=1, kit=0, marcas=0, flags=0xC00)
assert vida_maxima(b) == (10, 10)

# Early return: flags & 0xF40 == 0 (0x3FF)
b = make_creature(atual=10, maxima=10, classe=1, n1=1, kit=0, marcas=0, flags=0x3FF)
assert vida_maxima(b) == (10, 10)

# Early return: flags exatamente 0xF40
b = make_creature(atual=10, maxima=10, classe=1, n1=1, kit=0, marcas=0, flags=0xF40)
assert vida_maxima(b) == (10, 10)

# Early return: flags 0xF41 (acima de 0xF40)
b = make_creature(atual=10, maxima=10, classe=1, n1=1, kit=0, marcas=0, flags=0xF41)
assert vida_maxima(b) == (10, 10)

# Limite nova == maxima: classe 1 n1=2 -> nova=8 <= 10
b = make_creature(atual=10, maxima=10, classe=1, n1=2, kit=0, marcas=0)
assert vida_maxima(b) == (10, 10)

# Limite nova > maxima: classe 1 n1=3 -> nova=12 > 10
b = make_creature(atual=10, maxima=10, classe=1, n1=3, kit=0, marcas=0)
assert vida_maxima(b) == (12, 12)

# Limite nova == maxima: classe 3 n1=1 -> nova=8 <= 10
b = make_creature(atual=10, maxima=10, classe=3, n1=1, kit=0, marcas=0)
assert vida_maxima(b) == (10, 10)

# Limite nova > maxima: classe 3 n1=2 -> nova=16 > 10
b = make_creature(atual=10, maxima=10, classe=3, n1=2, kit=0, marcas=0)
assert vida_maxima(b) == (16, 16)

# Limite nova == maxima: classe 4 n1=1 -> nova=6 <= 10
b = make_creature(atual=10, maxima=10, classe=4, n1=1, kit=0, marcas=0)
assert vida_maxima(b) == (10, 10)

# Limite nova > maxima: classe 4 n1=2 -> nova=12 > 10
b = make_creature(atual=10, maxima=10, classe=4, n1=2, kit=0, marcas=0)
assert vida_maxima(b) == (12, 12)

# Classe 19 (no primeiro if c in (1, 13, 19))
b = make_creature(atual=10, maxima=10, classe=19, n1=1, kit=0, marcas=0)
assert vida_maxima(b) == (10, 10)

# Classe 19 nível alto
b = make_creature(atual=10, maxima=10, classe=19, n1=10, kit=0, marcas=0)
assert vida_maxima(b) == (40, 40)

# Classe 13 (no primeiro if)
b = make_creature(atual=10, maxima=10, classe=13, n1=1, kit=0, marcas=0)
assert vida_maxima(b) == (10, 10)

# Classe 0 (fallthrough, usa um default (8, 50, 0))
b = make_creature(atual=10, maxima=10, classe=0, n1=1, kit=0, marcas=0)
assert vida_maxima(b) == (10, 10)

# Classe 22 (fallthrough)
b = make_creature(atual=10, maxima=10, classe=22, n1=1, kit=0, marcas=0)
assert vida_maxima(b) == (10, 10)

# Classe 11 (terceiro if)
b = make_creature(atual=10, maxima=10, classe=11, n1=1, kit=0, marcas=0)
assert vida_maxima(b) == (10, 10)

# Classe 20 (terceiro if)
b = make_creature(atual=10, maxima=10, classe=20, n1=1, kit=0, marcas=0)
assert vida_maxima(b) == (10, 10)

# Classe 21 (terceiro if)
b = make_creature(atual=10, maxima=10, classe=21, n1=1, kit=0, marcas=0)
assert vida_maxima(b) == (10, 10)

# Classe 12 (segundo if)
b = make_creature(atual=10, maxima=10, classe=12, n1=1, kit=0, marcas=0)
assert vida_maxima(b) == (10, 10)

# Classe 16 (segundo if)
b = make_creature(atual=10, maxima=10, classe=16, n1=1, kit=0, marcas=0)
assert vida_maxima(b) == (10, 10)

# Classe 18 (terceiro if)
b = make_creature(atual=10, maxima=10, classe=18, n1=1, kit=0, marcas=0)
assert vida_maxima(b) == (10, 10)

# Classe 5 (quarto if c in (4, 5))
b = make_creature(atual=10, maxima=10, classe=5, n1=1, kit=0, marcas=0)
assert vida_maxima(b) == (10, 10)

# Classe 8 (segundo if, dois = (8, 9, 2))
b = make_creature(atual=10, maxima=10, classe=8, n1=5, n2=5, kit=0, marcas=0)
assert vida_maxima(b) == (45, 45)

# Classe 9 (segundo if, dois = (6, 10, 2))
b = make_creature(atual=10, maxima=10, classe=9, n1=5, n2=5, kit=0, marcas=0)
assert vida_maxima(b) == (40, 40)

# Classe 15 (segundo if, dois = (6, 10, 2))
b = make_creature(atual=10, maxima=10, classe=15, n1=5, n2=5, kit=0, marcas=0)
assert vida_maxima(b) == (35, 35)

# Dual-class: classe 8 com marcas & 8
b = make_creature(atual=10, maxima=10, classe=8, n1=5, n2=3, kit=0, marcas=8)
assert vida_maxima(b) == (50, 50)

# Dual-class: classe 9 com marcas & 8
b = make_creature(atual=10, maxima=10, classe=9, n1=5, n2=3, kit=0, marcas=8)
assert vida_maxima(b) == (50, 50)

# Dual-class: classe 16 com marcas & 8
b = make_creature(atual=10, maxima=10, classe=16, n1=5, n2=3, kit=0, marcas=8)
assert vida_maxima(b) == (50, 50)

# Dual-class: classe 15 com marcas & 0x20
b = make_creature(atual=10, maxima=10, classe=15, n1=5, n2=3, kit=0, marcas=0x20)
assert vida_maxima(b) == (40, 40)

# Dual-class: classe 18 com marcas & 0x20
b = make_creature(atual=10, maxima=10, classe=18, n1=5, n2=3, kit=0, marcas=0x20)
assert vida_maxima(b) == (40, 40)

# Caso onde nova > maxima: escala o atual
b = make_creature(atual=5, maxima=10, classe=1, n1=20, kit=0, marcas=0)
atual_novo, nova_max = vida_maxima(b)
assert nova_max > 10
assert atual_novo >= 5

print("CERTO")

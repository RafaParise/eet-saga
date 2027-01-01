from funcao import com_tintas

def u16(v): return v.to_bytes(2, "little")
def u32(v): return v.to_bytes(4, "little")

def make_item(op, t, lugar):
    b = bytearray(48)
    b[0:2] = u16(op)
    b[2] = 1
    b[3] = 0
    b[4:8] = u32(t)
    b[8:12] = u32(lugar)
    b[12] = 2
    b[13] = 0
    b[14] = 0
    b[15] = 100
    b[16] = 0
    return bytes(b)

def make_attack(index):
    # 56 bytes, índice no offset 0x20
    b = bytearray(56)
    b[0x20:0x22] = u16(index)
    return bytes(b)

def make_base(of, ini, n, num_attacks, attack_base, items_data, attacks_data):
    items_end = of + 48 * (ini + n)
    min_len = max(0x6A + 8, items_end, attack_base + 56 * num_attacks)
    b = bytearray(min_len)
    b[0x64:0x68] = u32(attack_base)
    b[0x68:0x6A] = u16(num_attacks)
    b[0x6A:0x6E] = u32(of)
    b[0x6E:0x70] = u16(ini)
    b[0x70:0x72] = u16(n)
    start_items = of + 48 * ini
    for i, item_data in enumerate(items_data):
        pos = start_items + 48 * i
        b[pos:pos+48] = item_data
    for i, atk in enumerate(attacks_data):
        pos = attack_base + 56 * i
        b[pos:pos+len(atk)] = atk
    return bytes(b)

def read_u16(b, off): return int.from_bytes(b[off:off+2], "little")
def read_u32(b, off): return int.from_bytes(b[off:off+4], "little")

# Caso comum: novas com 2 itens, op=7 padrão
# of=114 (mínimo válido), ini=2, n=3 -> itens nos índices 2,3,4 (3 itens)
# items_end = 114 + 48*5 = 354, attack_base=400
items = [
    make_item(7, 100, 10),  # lugar=10 casa com novas
    make_item(7, 200, 20),  # lugar=20 casa com novas
    make_item(7, 300, 99),  # lugar=99 não casa
]
attacks = [make_attack(5)]  # i=5, ini+n=5
b = make_base(114, 2, 3, 1, 400, items, attacks)
r = com_tintas(b, {10: 100, 20: 200})
# 3 itens originais (índices 2,3,4): 2 casam (lugar 10,20) e são removidos, 1 fica (lugar 99)
# 2 novos adicionados (lugar 10 e 20 com novos t)
# Total = 1 + 2 = 3
assert read_u16(r, 0x70) == 3
# ataque i=5 >= 5 -> ajustado para 5 + 3 - 3 = 5
assert read_u16(r, 400 + 0x20) == 5

# novas vazio: não adiciona, remove os que casam (op=7 e lugar em novas)
items2 = [make_item(7, 200, 10), make_item(7, 200, 20), make_item(7, 200, 30)]
b2 = make_base(114, 0, 3, 0, 400, items2, [])
r2 = com_tintas(b2, {})
# novas vazio -> nenhum lugar casa -> ficam 3
assert read_u16(r2, 0x70) == 3

# Limite: op igual ao padrão (7) - item É filtrado se lugar em novas
items3 = [make_item(7, 999, 5)]
b3 = make_base(114, 0, 1, 0, 400, items3, [])
r3 = com_tintas(b3, {5: 999})
# item tem op=7, lugar=5, novas={5:999} -> casa -> removido, sobra 0 + 1 novo = 1
assert read_u16(r3, 0x70) == 1

# Limite: op diferente (6) - item NÃO é filtrado com op=7
items4 = [make_item(6, 999, 5)]
b4 = make_base(114, 0, 1, 0, 400, items4, [])
r4 = com_tintas(b4, {5: 999})  # op=7 padrão
# item tem op=6 != 7 -> não casa -> fica original + 1 novo = 2
assert read_u16(r4, 0x70) == 2

# Mesmo item com op=6, função chamada com op=6 -> É filtrado
r4b = com_tintas(b4, {5: 999}, op=6)
# item op=6, lugar=5, novas={5:999} com op=6 -> casa -> removido, 1 novo = 1
assert read_u16(r4b, 0x70) == 1

# Limite: lugar em novas igual ao do item (5) - item É filtrado
items5 = [make_item(7, 42, 5)]
b5 = make_base(114, 0, 1, 0, 400, items5, [])
r5 = com_tintas(b5, {5: 42})
assert read_u16(r5, 0x70) == 1

# Limite: lugar em novas diferente (6) - item NÃO é filtrado
items6 = [make_item(7, 42, 5)]
b6 = make_base(114, 0, 1, 0, 400, items6, [])
r6 = com_tintas(b6, {6: 43})
# item lugar 5, novas {6:43} -> não casa -> fica original + 1 novo = 2
assert read_u16(r6, 0x70) == 2

# if i >= ini + n: índice de ataque é atualizado
items7 = [make_item(7, 100, 10), make_item(7, 100, 20), make_item(7, 100, 99)]
attacks7 = [make_attack(5)]  # i=5, ini+n=5
b7 = make_base(114, 2, 3, 1, 400, items7, attacks7)
r7 = com_tintas(b7, {10: 100, 20: 200})
# 3 originais: 2 casam (10,20), 1 fica (99) -> 1 original + 2 novos = 3
# novos=3, originais=3, delta=0, i=5 >= 5 -> 5 + 0 = 5
assert read_u16(r7, 400 + 0x20) == 5

# if i < ini + n: índice de ataque NÃO muda
attacks8 = [make_attack(3)]  # i=3 < 5
b8 = make_base(114, 2, 3, 1, 400, items7, attacks8)
r8 = com_tintas(b8, {10: 100, 20: 200})
assert read_u16(r8, 400 + 0x20) == 3

# ordem reverse: maior lugar vem primeiro
items9 = []
b9 = make_base(114, 0, 0, 0, 400, items9, [])
r9 = com_tintas(b9, {5: 111, 10: 222, 15: 333})
lugar0 = read_u32(r9, 114 + 8)
lugar1 = read_u32(r9, 114 + 48 + 8)
lugar2 = read_u32(r9, 114 + 96 + 8)
assert lugar0 == 15 and lugar1 == 10 and lugar2 == 5

# ini > 0: offset inicial não é zero
items10 = [make_item(7, 100, 1) for _ in range(2)]  # 2 itens nos índices 5,6
b10 = make_base(114, 5, 2, 0, 400, items10, [])
r10 = com_tintas(b10, {1: 999})
# itens nos índices 5,6 (2 itens), ambos têm lugar=1 que casa com novas={1:999}
# 2 removidos, 1 novo adicionado = 1
assert read_u16(r10, 0x70) == 1

# n = 0: nenhum item original, só adiciona
items11 = []
b11 = make_base(114, 0, 0, 0, 400, items11, [])
r11 = com_tintas(b11, {1: 111, 2: 222})
assert read_u16(r11, 0x70) == 2

# vários ataques: só os com i >= ini+n são ajustados
items12 = [make_item(7, 100, 10), make_item(7, 100, 20)]
attacks12 = [
    make_attack(3),  # i=3 < 4
    make_attack(4),  # i=4 >= 4
    make_attack(5),  # i=5 >= 4
]
b12 = make_base(114, 2, 2, 3, 400, items12, attacks12)
r12 = com_tintas(b12, {10: 100, 20: 200})
# ini+n=4, 2 originais (índices 2,3) ambos casam (lugar 10,20) -> 0 originais + 2 novos = 2
# novos=2, originais=2, delta=0
assert read_u16(r12, 400 + 0x20) == 3  # i=3 < 4, não muda
assert read_u16(r12, 400 + 56 + 0x20) == 4  # i=4 >= 4, 4+0=4
assert read_u16(r12, 400 + 112 + 0x20) == 5  # i=5 >= 4, 5+0=5

# op=9 (brilho): mesmo comportamento
items13 = [make_item(9, 777, 8)]
b13 = make_base(114, 0, 1, 0, 400, items13, [])
r13 = com_tintas(b13, {8: 777}, op=9)
# item op=9, lugar=8, novas={8:777} com op=9 -> casa -> removido, 1 novo = 1
assert read_u16(r13, 0x70) == 1

# item com op=9 mas lugar diferente não casa
items14 = [make_item(9, 777, 8)]
b14 = make_base(114, 0, 1, 0, 400, items14, [])
r14 = com_tintas(b14, {9: 888}, op=9)
# item lugar 8, novas {9:888} -> não casa -> fica original + 1 novo = 2
assert read_u16(r14, 0x70) == 2

print("CERTO")

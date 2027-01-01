from funcao import quantas


class MockL:
    def __init__(self, cre_data=None, eff_data=None, txt_data=None):
        self.cre_data = cre_data or {}
        self.eff_data = eff_data or {}
        self.txt_data = txt_data or {}

    def ler(self, resref, tipo):
        if tipo == "cre":
            return self.cre_data.get(resref.lower(), b"")
        if tipo == "eff":
            return self.eff_data.get(resref.lower(), b"")
        return b""

    def txt(self, offset):
        return self.txt_data.get(offset, "")


def u16(v):
    return v.to_bytes(2, "little")


def u32(v):
    return v.to_bytes(4, "little")


def i32(v):
    return v.to_bytes(4, "little", signed=True)


def make_b(o, q, e0, headers, effects):
    b = bytearray(0x1000)
    b[0x64:0x68] = u32(o)
    b[0x68:0x6A] = u16(q)
    b[0x6A:0x6E] = u32(e0)
    for h_idx, (k, i) in enumerate(headers):
        off = o + 40 * h_idx + 0x1E
        b[off:off+2] = u16(k)
        b[off+2:off+4] = u16(i)
    for j, eff in enumerate(effects):
        off = e0 + 48 * j
        b[off:off+len(eff)] = eff
    return bytes(b)


# CRE format: offset 8 = strref (dword, little-endian)
cre_goblin = b"\0" * 8 + i32(8) + b"\0" * 100  # strref 8 -> 'GOBLIN'
cre_orc = b"\0" * 8 + i32(12) + b"\0" * 100    # strref 12 -> 'ORC'

# EFF format for opcode 177's referenced .eff:
# offset 0x10 = opcode (dword) = 67
# offset 0x30 = CRE resref (8 bytes)
eff_summon = b"\0" * 0x10 + u32(67) + b"\0" * (0x30 - 0x14) + b"GOBLIN\0\0" + b"\0" * 0x30
eff_summon2 = b"\0" * 0x10 + u32(67) + b"\0" * (0x30 - 0x14) + b"GOBLIN\0\0" + b"\0" * 0x30

l = MockL(
    cre_data={"goblin": cre_goblin, "orc": cre_orc},
    eff_data={"summon": eff_summon, "summon2": eff_summon2},
    txt_data={8: "GOBLIN", 12: "ORC"}
)

# caso comum: lista vazia (q=0)
b_empty = make_b(0x100, 0, 0x200, [], [])
assert quantas(l, b_empty) == set()

# caso comum: 1 efeito (conta 1 -> removido)
b_one = make_b(0x100, 1, 0x200, [(1, 0)], [
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"GOBLIN\0\0" + b"\0" * 0x16
])
assert quantas(l, b_one) == set()

# caso comum: 2 efeitos mesmo nome, mesma faixa -> {2}
b_two_same = make_b(0x100, 1, 0x200, [(2, 0)], [
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"GOBLIN\0\0" + b"\0" * 0x16,
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"GOBLIN\0\0" + b"\0" * 0x16,
])
assert quantas(l, b_two_same) == {2}

# caso comum: 3 efeitos mesmo nome, mesma faixa -> {3}
b_three_same = make_b(0x100, 1, 0x200, [(3, 0)], [
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"GOBLIN\0\0" + b"\0" * 0x16,
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"GOBLIN\0\0" + b"\0" * 0x16,
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"GOBLIN\0\0" + b"\0" * 0x16,
])
assert quantas(l, b_three_same) == {3}

# if: nomes diferentes se excluem
b_diff_names = make_b(0x100, 1, 0x200, [(2, 0)], [
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"GOBLIN\0\0" + b"\0" * 0x16,
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"ORC\0\0\0\0\0" + b"\0" * 0x16,
])
assert quantas(l, b_diff_names) == set()

# if: alinhamento diferente (faixas não se sobrepõem) se excluem
b_diff_align = make_b(0x100, 1, 0x200, [(2, 0)], [
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"GOBLIN\0\0" + b"\0" * 0x16,  # 0-100
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([200, 101]) + b"GOBLIN\0\0" + b"\0" * 0x16,  # 101-200
])
assert quantas(l, b_diff_align) == set()

# if: alinhamento mesmo (faixas se sobrepõem) contam juntos
b_same_align = make_b(0x100, 1, 0x200, [(2, 0)], [
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"GOBLIN\0\0" + b"\0" * 0x16,
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"GOBLIN\0\0" + b"\0" * 0x16,
])
assert quantas(l, b_same_align) == {2}

# if: opcode 177 com .eff de opcode 67
b_op177 = make_b(0x100, 1, 0x200, [(1, 0)], [
    u16(177) + u16(0) + b"KEY\0\0\0\0\0" + b"\0" * 6 + bytes([100, 0]) + b"summon\0\0" + b"\0" * 0x14
])
assert quantas(l, b_op177) == set()

# if: dois opcode 177 mesmo .eff e mesma chave -> {2}
b_op177_two = make_b(0x100, 1, 0x200, [(2, 0)], [
    u16(177) + u16(0) + b"KEY1\0\0\0\0" + b"\0" * 6 + bytes([100, 0]) + b"summon\0\0" + b"\0" * 0x14,
    u16(177) + u16(0) + b"KEY1\0\0\0\0" + b"\0" * 6 + bytes([100, 0]) + b"summon\0\0" + b"\0" * 0x14,
])
assert quantas(l, b_op177_two) == {2}

# limite: alinhamento min=0, max=0 (só p=0)
b_edge_low = make_b(0x100, 1, 0x200, [(1, 0)], [
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([0, 0]) + b"GOBLIN\0\0" + b"\0" * 0x16,
])
assert quantas(l, b_edge_low) == set()

# limite: alinhamento min=255, max=255 (só p=255)
b_edge_high = make_b(0x100, 1, 0x200, [(1, 0)], [
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([255, 255]) + b"GOBLIN\0\0" + b"\0" * 0x16,
])
assert quantas(l, b_edge_high) == set()

# if: CRE curto (<=12 bytes) -> usa resref como nome
b_cre_short = make_b(0x100, 1, 0x200, [(1, 0)], [
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"SHORT\0\0\0" + b"\0" * 0x16,
])
l2 = MockL(cre_data={"short": b"short"}, txt_data={})
assert quantas(l2, b_cre_short) == set()

# if: chamada retorna None (op != 67 e != 177) -> ignorado
b_op_other = make_b(0x100, 1, 0x200, [(1, 0)], [
    u16(123) + b"\0" * 46,
])
assert quantas(l, b_op_other) == set()

# if: chamada 177 mas .eff curto ou opcode != 67 -> ignora
b_op177_bad = make_b(0x100, 1, 0x200, [(1, 0)], [
    u16(177) + u16(0) + b"KEY\0\0\0\0\0" + b"\0" * 6 + bytes([100, 0]) + b"bad\0\0\0\0\0" + b"\0" * 0x14,
])
l3 = MockL(eff_data={"bad": b"short"})
assert quantas(l3, b_op177_bad) == set()

# --- Mutation catchers ---

# Mutation 1: len(c) > 12 vs > 13
# CRE with exactly 13 bytes: strref=8 ('GOBLIN'), resref='DIFFERENT'
# Two effects with DIFFERENT resrefs but SAME strref
cre_13_a = b"\0" * 8 + i32(8) + b"A"  # 13 bytes, strref 8 -> 'GOBLIN'
cre_13_b = b"\0" * 8 + i32(8) + b"B"  # 13 bytes, strref 8 -> 'GOBLIN'
l_mut1 = MockL(
    cre_data={"goblin1": cre_13_a, "goblin2": cre_13_b},
    txt_data={8: "GOBLIN"}
)
b_mut1 = make_b(0x100, 1, 0x200, [(2, 0)], [
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"GOBLIN1\0\0" + b"\0" * 0x16,
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"GOBLIN2\0\0" + b"\0" * 0x16,
])
assert quantas(l_mut1, b_mut1) == {2}, f"Mutation 1: got {quantas(l_mut1, b_mut1)}"

# Mutation 2: o + 40*h vs o - 40*h
# Header 0: 1 effect GOBLIN
# Header 1: 2 effects GOBLIN (at correct offset), 0 effects at mutated offset (o-40+30)
# Original: header 0 -> count 1, header 1 -> count 2 -> union {1,2} - {1} = {2}
# Mutated: header 0 -> count 1, header 1 reads k=0 -> count 0 -> union {1} - {1} = set()
b_mut2 = bytearray(make_b(0x100, 2, 0x200, [(1, 0), (2, 1)], [
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"GOBLIN\0\0" + b"\0" * 0x16,
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"GOBLIN\0\0" + b"\0" * 0x16,
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"GOBLIN\0\0" + b"\0" * 0x16,
]))
# Mutated offset for h=1: o - 40*1 + 0x1E = 0x100 - 40 + 30 = 0x10E
b_mut2[0x10E:0x112] = b"\0\0\0\0"
assert quantas(l, bytes(b_mut2)) == {2}, f"Mutation 2: got {quantas(l, bytes(b_mut2))}"

# Mutation 3: x[0] == 177 vs x[0] != 177
# Two opcode 177 effects with SAME .eff resref (same name) but DIFFERENT x[4:12] keys
# Original (x[0]==177): keys (GOBLIN, KEY1), (GOBLIN, KEY2) -> different -> set()
# Mutated (x[0]!=177): keys (GOBLIN, b''), (GOBLIN, b'') -> same -> {2}
eff_summon = b"\0" * 0x10 + u32(67) + b"\0" * (0x30 - 0x14) + b"GOBLIN\0\0" + b"\0" * 0x30
l_mut3 = MockL(eff_data={"summon": eff_summon}, txt_data={})
b_mut3 = make_b(0x100, 1, 0x200, [(2, 0)], [
    u16(177) + u16(0) + b"KEY1\0\0\0\0" + b"\0" * 6 + bytes([100, 0]) + b"summon\0\0" + b"\0" * 0x14,
    u16(177) + u16(0) + b"KEY2\0\0\0\0" + b"\0" * 6 + bytes([100, 0]) + b"summon\0\0" + b"\0" * 0x14,
])
assert quantas(l_mut3, b_mut3) == set(), f"Mutation 3: got {quantas(l_mut3, b_mut3)}"

# Mutation 4/5: z[2] (min) vs z[3] (max) in loop
# Three effects:
#   eff1: min=0, max=100
#   eff2: min=0, max=100
#   eff3: min=100, max=100
# Original: p in {0, 100}. p=0: eff1,eff2 (count=2). p=100: all three (count=3). Result {2,3}
# Mutated (z[3]): p in {100, 100} = {100}. p=100: all three (count=3). Result {3}
l_mut4 = MockL(cre_data={"goblin": cre_goblin}, txt_data={8: "GOBLIN"})
b_mut4 = make_b(0x100, 1, 0x200, [(3, 0)], [
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"GOBLIN\0\0" + b"\0" * 0x16,  # min=0,max=100
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"GOBLIN\0\0" + b"\0" * 0x16,  # min=0,max=100
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 100]) + b"GOBLIN\0\0" + b"\0" * 0x16,  # min=100,max=100
])
assert quantas(l_mut4, b_mut4) == {2, 3}, f"Mutation 4/5: got {quantas(l_mut4, b_mut4)}"

# Mutation 6: 40*h vs 41*h
# 3 headers: h=0,1,2
# Header 0: 1 effect
# Header 1: 1 effect
# Header 2: 2 effects (at correct offset), 0 at mutated offset (o+41*2+30)
# Original: header 0->1, header 1->1, header 2->2 -> union {1,2} - {1} = {2}
# Mutated: header 2 reads k=0 -> union {1} - {1} = set()
b_mut6 = bytearray(make_b(0x100, 3, 0x200, [(1, 0), (1, 1), (2, 2)], [
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"GOBLIN\0\0" + b"\0" * 0x16,
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"GOBLIN\0\0" + b"\0" * 0x16,
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"GOBLIN\0\0" + b"\0" * 0x16,
    u16(67) + b"\0\0" + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"GOBLIN\0\0" + b"\0" * 0x16,
]))
# Mutated offset for h=2: o + 41*2 + 0x1E = 0x100 + 82 + 30 = 0x162
b_mut6[0x162:0x166] = b"\0\0\0\0"
assert quantas(l, bytes(b_mut6)) == {2}, f"Mutation 6: got {quantas(l, bytes(b_mut6))}"

# Mutation 7: x[0] == 177 vs x[1] == 177
# Two opcode 67 effects with target=177 (at x[1])
# Original (x[0]==177): x[0]=67 != 177, takes else branch, uses CRE resref -> name GOBLIN
# Mutated (x[1]==177): x[1]=177 == 177, takes if branch, uses x[4:12] as eff resref
# x[4:12] = b'\0' * 8 (zeros), so looks up empty eff resref -> chamada returns None -> filtered out
# Result: original {2} (if two such effects), mutated set()
b_mut7 = make_b(0x100, 1, 0x200, [(2, 0)], [
    u16(67) + u16(177) + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"GOBLIN\0\0" + b"\0" * 0x16,
    u16(67) + u16(177) + b"\0" * 8 + b"\0" * 6 + bytes([100, 0]) + b"GOBLIN\0\0" + b"\0" * 0x16,
])
assert quantas(l, b_mut7) == {2}, f"Mutation 7: got {quantas(l, b_mut7)}"

# Mutation 8: x[4:12] vs x[4:13]
# Two opcode 177 effects with SAME .eff resref, SAME x[4:12], DIFFERENT x[12] (timing)
# Original (x[4:12]): keys (GOBLIN, param_key), (GOBLIN, param_key) -> same -> {2}
# Mutated (x[4:13]): keys (GOBLIN, param_key+timing1), (GOBLIN, param_key+timing2) -> different -> set()
def make_effect(opcode, target, key8, timing2, align_min, align_max, resref):
    eff = bytearray(48)
    eff[0:2] = u16(opcode)
    eff[2:4] = u16(target)
    eff[4:12] = key8.ljust(8, b"\0")[:8]
    eff[12:14] = timing2
    eff[18] = align_min
    eff[19] = align_max
    eff[20:28] = resref.ljust(8, b"\0")[:8]
    return bytes(eff)

eff_summon_timing = b"\0" * 0x10 + u32(67) + b"\0" * (0x30 - 0x14) + b"GOBLIN\0\0" + b"\0" * 0x30
l_mut8 = MockL(eff_data={"summon": eff_summon_timing}, txt_data={})
b_mut8 = make_b(0x100, 1, 0x200, [(2, 0)], [
    make_effect(177, 0, b"KEY1\0\0\0\0", b"\x01\0", 100, 0, b"summon\0\0"),
    make_effect(177, 0, b"KEY1\0\0\0\0", b"\x02\0", 100, 0, b"summon\0\0"),
])
assert quantas(l_mut8, b_mut8) == {2}, f"Mutation 8: got {quantas(l_mut8, b_mut8)}"

print("CERTO")

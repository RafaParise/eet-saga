from funcao import com_livro

# Caso comum: livro com magias em varios niveis (tipo 1)
ficha = b"\x00" * 0x300
livro = {
    1: [("MAGICMIS", 2), ("SHIELD", 1)],
    3: [("FIREBALL", 1)],
    5: [("CONEOFCO", 1)],
    9: [("WISH", 1)],
}
r = com_livro(ficha, livro)
assert len(r) > len(ficha)
assert type(r) is bytes

# Lista vazia: livro vazio (todos os niveis vazios)
livro_vazio = {}
r2 = com_livro(ficha, livro_vazio)
assert len(r2) > len(ficha)
assert type(r2) is bytes

# Limite inferior: nivel 1 com uma magia
livro_n1 = {1: [("SLEEP", 1)]}
r3 = com_livro(ficha, livro_n1)
assert len(r3) > len(ficha)

# Limite superior tipo 1: nivel 9
livro_n9 = {9: [("POWERWORD", 1)]}
r4 = com_livro(ficha, livro_n9)
assert len(r4) > len(ficha)

# Tipo 0 (niveis 1-7) sempre vazio: livro so com niveis 1-7 nao adiciona magias
livro_tipo0 = {1: [("MAGICMIS", 1)], 7: [("FINGER", 1)]}
r5 = com_livro(ficha, livro_tipo0)
assert len(r5) > len(ficha)

# Tipo 2 (nivel 1) sempre vazio
livro_tipo2 = {1: [("CURELIGHT", 1)]}
r6 = com_livro(ficha, livro_tipo2)
assert len(r6) > len(ficha)

# Quantidade > 1: tem repete a magia q vezes
livro_q = {1: [("MAGICMIS", 3)]}
r7 = com_livro(ficha, livro_q)
assert len(r7) > len(ficha)

# Nome da magia com 8 chars exatos (struct <8s trunca ou preenche)
livro_8 = {1: [("ABCDEFGH", 1)]}
r8 = com_livro(ficha, livro_8)
assert len(r8) > len(ficha)

# Nome da magia com mais de 8 chars (trunca para 8)
livro_long = {1: [("MAGICMISSILE", 1)]}
r9 = com_livro(ficha, livro_long)
assert len(r9) > len(ficha)

# Ficha minima (so cabecalho ate 0x2B0)
ficha_min = b"\x00" * 0x2B0
r10 = com_livro(ficha_min, {1: [("TEST", 1)]})
assert len(r10) > len(ficha_min)

# Varios niveis preenchidos
livro_multi = {1: [("A", 1)], 2: [("B", 1)], 3: [("C", 1)], 4: [("D", 1)], 5: [("E", 1)], 6: [("F", 1)], 7: [("G", 1)], 8: [("H", 1)], 9: [("I", 1)]}
r11 = com_livro(ficha, livro_multi)
assert len(r11) > len(ficha)

# Valor exato de k (soma das quantidades) no pack
livro_k = {1: [("S1", 2), ("S2", 3)]}  # k = 5
r12 = com_livro(ficha, livro_k)
assert len(r12) > len(ficha)

# Um a menos no nivel (nv-1 = 0 para nivel 1)
livro_nv1 = {1: [("LEVEL1", 1)]}
r13 = com_livro(ficha, livro_nv1)
assert len(r13) > len(ficha)

# Um a mais no nivel (nv-1 = 8 para nivel 9)
livro_nv9 = {9: [("LEVEL9", 1)]}
r14 = com_livro(ficha, livro_nv9)
assert len(r14) > len(ficha)

# Estrutura de saida: tres secoes escritas nos offsets 0x2A0, 0x2A8, 0x2B0
r15 = com_livro(ficha, {1: [("X", 1)]})
assert len(r15) >= 0x2B0 + 12

# Offsets 0x2A0, 0x2A8, 0x2B0 sao modificados (struct.pack_into)
r16 = com_livro(ficha, {1: [("Y", 1)]})
assert r16[0x2A0:0x2A8] != ficha[0x2A0:0x2A8]
assert r16[0x2A8:0x2B0] != ficha[0x2A8:0x2B0]
assert r16[0x2B0:0x2B8] != ficha[0x2B0:0x2B8]

# Verificar valores exatos do info pack para tipo=1, nv=1
# info += struct.pack('<HHHHII', nv - 1, k, k, tipo, n, k)
# n comeca em 0, tipo=1, nv=1, k=1
# conhece tem 1 entry = 12 bytes, info comeca em 0x300 + 12 = 0x30C
# tipo=1 entries comecam no index 7 (após 7 tipo=0)
# nv=1 esta no index 7, offset = 0x30C + 7*16 = 0x37C
# Valores esperados (little-endian): nv-1=0, k=1, k=1, tipo=1, n=0, k=1
# 00 00 01 00 01 00 01 00 00 00 00 00 01 00 00 00
r_test = com_livro(b"\x00" * 0x300, {1: [("TEST", 1)]})
info_off_t1_nv1 = 0x30C + 7*16  # 0x37C
expected_info_1 = bytes([0,0, 1,0, 1,0, 1,0, 0,0,0,0, 1,0,0,0])
assert r_test[info_off_t1_nv1:info_off_t1_nv1+16] == expected_info_1, f"info tipo1 nv1: got {r_test[info_off_t1_nv1:info_off_t1_nv1+16].hex()} expected {expected_info_1.hex()}"

# Verificar tipo=0: k=0, tipo=0, n=0
# Primeira entry de info (tipo=0, nv=1) esta em 0x30C (index 0)
# Valores: 0,0,0,0,0,0 = 16 bytes zeros
expected_info_0 = bytes(16)
assert r_test[0x30C:0x31C] == expected_info_0, f"info tipo0 nv1: got {r_test[0x30C:0x31C].hex()} expected zeros"

# Verificar tipo=2: nv=1, k=0, tipo=2
# tipo=2 entries comecam apos 7 (tipo0) + 9 (tipo1) = 16 entries
# offset = 0x30C + 16*16 = 0x30C + 256 = 0x40C
# Valores: nv-1=0, k=0, k=0, tipo=2, n=1 (apos tipo=1 processar k=1), k=0
# 00 00 00 00 00 00 02 00 01 00 00 00 00 00 00 00
expected_info_2 = bytes([0,0, 0,0, 0,0, 2,0, 1,0,0,0, 0,0,0,0])
info_off_t2 = 0x30C + 16*16
assert r_test[info_off_t2:info_off_t2+16] == expected_info_2, f"info tipo2: got {r_test[info_off_t2:info_off_t2+16].hex()} expected {expected_info_2.hex()}"

# Verificar conhece pack: struct.pack('<8sHH', spl.encode(), nv - 1, 1)
# 3o argumento hardcoded = 1
# 'TEST' + 4 zeros = 8 bytes, nv-1=0, 1
# 54 45 53 54 00 00 00 00 00 00 01 00
conhece_off = 0x300
expected_conhece = b"TEST\x00\x00\x00\x00\x00\x00\x01\x00"
assert r_test[conhece_off:conhece_off+12] == expected_conhece, f"conhece: got {r_test[conhece_off:conhece_off+12].hex()} expected {expected_conhece.hex()}"

# Verificar tem pack: struct.pack('<8sI', spl.encode(), 1) * q
# 2o argumento hardcoded = 1
# 'TEST' + 4 zeros, 1 = 12 bytes
# 54 45 53 54 00 00 00 00 01 00 00 00
tem_off = 0x300 + 12 + 17*16  # conhece + info
expected_tem = b"TEST\x00\x00\x00\x00\x01\x00\x00\x00"
assert r_test[tem_off:tem_off+12] == expected_tem, f"tem: got {r_test[tem_off:tem_off+12].hex()} expected {expected_tem.hex()}"

# Verificar q=3 repete 3 vezes
r_q = com_livro(b"\x00" * 0x300, {1: [("MAGICMIS", 3)]})
tem_off_q = 0x300 + 12 + 17*16
count = 0
expected_magicmis_tem = b"MAGICMIS\x01\x00\x00\x00"
for i in range(3):
    if r_q[tem_off_q + i*12:tem_off_q + (i+1)*12] == expected_magicmis_tem:
        count += 1
assert count == 3, f"tem count for q=3: got {count} expected 3"

# Verificar offsets exatos nos headers
# 0x2A0: (len(b), len(conhece)//12) = (768, 1) -> 00 03 00 00 01 00 00 00
h_conhece = r_test[0x2A0:0x2A8]
expected_h_conhece = bytes([0,3,0,0, 1,0,0,0])
assert h_conhece == expected_h_conhece, f"header conhece: got {h_conhece.hex()} expected {expected_h_conhece.hex()}"

# 0x2A8: (len(b)+len(conhece), len(info)//16) = (780, 17) -> 0C 03 00 00 11 00 00 00
# 780 = 0x30C = 0x0C 0x03 little-endian
h_info = r_test[0x2A8:0x2B0]
expected_h_info = bytes([0x0C, 0x03, 0, 0, 17, 0, 0, 0])
assert h_info == expected_h_info, f"header info: got {h_info.hex()} expected {expected_h_info.hex()}"

# 0x2B0: (len(b)+len(conhece)+len(info), len(tem)//12) = (1052, 1) -> 14 04 00 00 01 00 00 00
# 1052 = 0x41C = 0x1C 0x04 little-endian
h_tem = r_test[0x2B0:0x2B8]
expected_h_tem = bytes([0x1C, 0x04, 0, 0, 1, 0, 0, 0])
assert h_tem == expected_h_tem, f"header tem: got {h_tem.hex()} expected {expected_h_tem.hex()}"

# Verificar n incrementa corretamente entre niveis
# Para livro com 2 magias no nivel 1: k=2, n vai de 0 para 2
# Proximo nivel com magia (nv=3): n=2 no pack
# conhece tem 3 entries = 36 bytes, info comeca em 0x300 + 36 = 0x324
# nv=3 esta no index 9 de info (0-based: tipo0 0-6, tipo1 nv=1 idx7, nv=2 idx8, nv=3 idx9)
# offset = 0x324 + 9*16 = 0x324 + 144 = 0x3B4
r_n = com_livro(b"\x00" * 0x300, {1: [("A", 1), ("B", 1)], 3: [("C", 1)]})
info_nv3_off = 0x324 + 9*16
# Valores esperados para nv=3: nv-1=2, k=1, k=1, tipo=1, n=2, k=1
# 02 00 01 00 01 00 01 00 02 00 00 00 01 00 00 00
expected_nv3 = bytes([2,0, 1,0, 1,0, 1,0, 2,0,0,0, 1,0,0,0])
assert r_n[info_nv3_off:info_nv3_off+16] == expected_nv3, f"n for nv=3: got {r_n[info_nv3_off:info_nv3_off+16].hex()} expected {expected_nv3.hex()}"

print("CERTO")

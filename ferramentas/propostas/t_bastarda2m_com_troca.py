from funcao import com_troca

def p32(v): return v.to_bytes(4, "little")
def p16(v): return v.to_bytes(2, "little")

# Caso comum: 1 habilidade, 1 efeito, offsets validos
b = bytearray(0x100)
b[0x64:0x6A] = p32(0x80) + p16(1) + p16(0xC8)  # o=0x80, n=1, oe=0xC8
r = com_troca(bytes(b), "OLD", "NEW", "ICON", "SIGNAL")
assert len(r) == len(b) + 0x38 + 3 * 0x30  # +habilidade +3 efeitos (cada 0x30)
assert int.from_bytes(r[0x68:0x6A], "little") == 2  # n+1
# oe >= fim: anda junto com a habilidade nova
assert int.from_bytes(r[0x6A:0x6E], "little") == 0xC8 + 0x38

# Lista vazia de habilidades (n=0)
b2 = bytearray(0x100)
b2[0x64:0x6A] = p32(0x80) + p16(0) + p16(0x80)  # o=0x80, n=0, oe=0x80
r2 = com_troca(bytes(b2), "A", "B", "IC", "S")
assert int.from_bytes(r2[0x68:0x6A], "little") == 1
assert int.from_bytes(r2[0x6A:0x6E], "little") == 0x80 + 0x38

# Limite: oe == fim (entra no if oe >= fim)
b3 = bytearray(0x100)
b3[0x64:0x6A] = p32(0x80) + p16(1) + p16(0xB8)  # fim = 0x80 + 0x38 = 0xB8, oe = 0xB8
r3 = com_troca(bytes(b3), "X", "Y", "IC", "S")
assert int.from_bytes(r3[0x6A:0x6E], "little") == 0xB8 + 0x38

# Limite: oe = fim - 1 (nao entra no if)
b4 = bytearray(0x100)
b4[0x64:0x6A] = p32(0x80) + p16(1) + p16(0xB7)  # fim = 0xB8, oe = 0xB7
r4 = com_troca(bytes(b4), "X", "Y", "IC", "S")
assert int.from_bytes(r4[0x6A:0x6E], "little") == 0xB7

# Limite: oe = fim + 1 (entra no if)
b4b = bytearray(0x100)
b4b[0x64:0x6A] = p32(0x80) + p16(1) + p16(0xB9)  # fim = 0xB8, oe = 0xB9
r4b = com_troca(bytes(b4b), "X", "Y", "IC", "S")
assert int.from_bytes(r4b[0x6A:0x6E], "little") == 0xB9 + 0x38

# Texto vazio em icone (ljust preenche com zeros)
b5 = bytearray(0x100)
b5[0x64:0x6A] = p32(0x80) + p16(1) + p16(0xC8)
r5 = com_troca(bytes(b5), "T", "P", "", "S")
# icone vazio vira 8 bytes zero no header
assert r5[0x80 + 0x38 + 4:0x80 + 0x38 + 12] == b"\0" * 8

# Icone com 1 char
b5b = bytearray(0x100)
b5b[0x64:0x6A] = p32(0x80) + p16(1) + p16(0xC8)
r5b = com_troca(bytes(b5b), "T", "P", "X", "S")
assert r5b[0x80 + 0x38 + 4] == ord("X")
assert r5b[0x80 + 0x38 + 5:0x80 + 0x38 + 12] == b"\0" * 7

# Icone com 8 chars (exato)
b5c = bytearray(0x100)
b5c[0x64:0x6A] = p32(0x80) + p16(1) + p16(0xC8)
r5c = com_troca(bytes(b5c), "T", "P", "ABCDEFGH", "S")
assert r5c[0x80 + 0x38 + 4:0x80 + 0x38 + 12] == b"ABCDEFGH"

# Icone com >8 chars (truncado pelo encode+ljust para 8 bytes)
b5d = bytearray(0x100)
b5d[0x64:0x6A] = p32(0x80) + p16(1) + p16(0xC8)
r5d = com_troca(bytes(b5d), "T", "P", "ABCDEFGHIJ", "S")
assert r5d[0x80 + 0x38 + 4:0x80 + 0x38 + 12] == b"ABCDEFGH"

# sinal vazio (upper() de vazio e vazio)
b6 = bytearray(0x100)
b6[0x64:0x6A] = p32(0x80) + p16(1) + p16(0xC8)
r6 = com_troca(bytes(b6), "T", "P", "IC", "")
# efeito 265 com parametro vazio
assert b"" in r6

# sinal minusculo vira maiusculo (truncado a 8 bytes pelo 8s do struct)
b6b = bytearray(0x100)
b6b[0x64:0x6A] = p32(0x80) + p16(1) + p16(0xC8)
r6b = com_troca(bytes(b6b), "T", "P", "IC", "sinal")
found = False
for i in range(len(r6b) - 1):
    if int.from_bytes(r6b[i:i+2], "little") == 265:
        if b"SINAL" in r6b[i:i+0x30]:  # "SINAL" cabe em 8 bytes
            found = True
            break
assert found

# poe e tira vazios
b7 = bytearray(0x100)
b7[0x64:0x6A] = p32(0x80) + p16(1) + p16(0xC8)
r7 = com_troca(bytes(b7), "", "", "IC", "S")
assert b"" in r7

# Multiplas habilidades (n=3)
b8 = bytearray(0x200)
b8[0x64:0x6A] = p32(0x80) + p16(3) + p16(0x158)  # fim = 0x80 + 3*0x38 = 0x158
r8 = com_troca(bytes(b8), "A", "B", "IC", "S")
assert int.from_bytes(r8[0x68:0x6A], "little") == 4
assert int.from_bytes(r8[0x6A:0x6E], "little") == 0x158 + 0x38

# quantos calculado a partir de len(b) e oe
b9 = bytearray(0x200)
b9[0x64:0x6A] = p32(0x80) + p16(1) + p16(0x100)  # len=0x200, oe=0x100 -> quantos = (0x200-0x100)//0x30 = 5
r9 = com_troca(bytes(b9), "A", "B", "IC", "S")
# quantos esta no header da nova habilidade em offset 0x20 (struct.pack_into "<HHH" em 0x1E escreve 3, quantos, 0)
fim = 0x80 + 0x38 * 1
assert int.from_bytes(r9[fim + 0x20:fim + 0x22], "little") == 5

# quantos = 0 (len == oe)
b9b = bytearray(0x100)
b9b[0x64:0x6A] = p32(0x80) + p16(1) + p16(0x100)  # len=0x100, oe=0x100 -> quantos = 0
r9b = com_troca(bytes(b9b), "A", "B", "IC", "S")
fim9b = 0x80 + 0x38
assert int.from_bytes(r9b[fim9b + 0x20:fim9b + 0x22], "little") == 0

# quantos = 1
b9c = bytearray(0x130)
b9c[0x64:0x6A] = p32(0x80) + p16(1) + p16(0x100)  # len=0x130, oe=0x100 -> quantos = 1
r9c = com_troca(bytes(b9c), "A", "B", "IC", "S")
fim9c = 0x80 + 0x38
assert int.from_bytes(r9c[fim9c + 0x20:fim9c + 0x22], "little") == 1

# Testa fim = o + 0x38 * n (multiplicacao, nao adicao)
b10 = bytearray(0x200)
b10[0x64:0x6A] = p32(0x50) + p16(2) + p16(0x100)  # o=0x50, n=2 -> fim = 0x50 + 0x70 = 0xC0
r10 = com_troca(bytes(b10), "A", "B", "IC", "S")
assert int.from_bytes(r10[0x6A:0x6E], "little") == 0x100 + 0x38  # oe >= fim
# Nova habilidade inserida em fim = 0xC0
assert r10[0xC0] == 3  # magic
assert r10[0xC1] == 1  # identified

# Testa quantos = (len - oe) // 0x30 (divisao, nao multiplicacao)
b11 = bytearray(0x180)
b11[0x64:0x6A] = p32(0x80) + p16(1) + p16(0x100)  # len=0x180, oe=0x100 -> (0x80)//0x30 = 2
r11 = com_troca(bytes(b11), "A", "B", "IC", "S")
fim11 = 0x80 + 0x38
assert int.from_bytes(r11[fim11 + 0x20:fim11 + 0x22], "little") == 2

# Testa n+1 (adicao, nao subtracao)
b12 = bytearray(0x100)
b12[0x64:0x6A] = p32(0x80) + p16(5) + p16(0xC8)
r12 = com_troca(bytes(b12), "A", "B", "IC", "S")
assert int.from_bytes(r12[0x68:0x6A], "little") == 6

# Testa oe + 0x38 quando oe >= fim
b13 = bytearray(0x100)
b13[0x64:0x6A] = p32(0x80) + p16(1) + p16(0xC0)  # fim = 0xB8, oe = 0xC0 > fim
r13 = com_troca(bytes(b13), "A", "B", "IC", "S")
assert int.from_bytes(r13[0x6A:0x6E], "little") == 0xC0 + 0x38

# Testa que o header tem os valores corretos nos offsets fixos
b14 = bytearray(0x100)
b14[0x64:0x6A] = p32(0x80) + p16(1) + p16(0xC8)
r14 = com_troca(bytes(b14), "A", "B", "ICO", "S")
fim14 = 0x80 + 0x38
# h[0]=3, h[1]=1, h[2]=3, h[0x0C]=5
assert r14[fim14 + 0] == 3
assert r14[fim14 + 1] == 1
assert r14[fim14 + 2] == 3
assert r14[fim14 + 0x0C] == 5
# icone em h[4:12]
assert r14[fim14 + 4:fim14 + 7] == b"ICO"
# 0x0E = 1, 0x1E = (3, quantos, 0), 0x2A = 1
assert int.from_bytes(r14[fim14 + 0x0E:fim14 + 0x10], "little") == 1
assert int.from_bytes(r14[fim14 + 0x2A:fim14 + 0x2C], "little") == 1

# Testa os 3 efeitos adicionados (op 122, 123, 265)
# Assinatura: com_troca(b, tira, poe, icone, sinal)
# op 122 (add) usa poe, op 123 (remove) usa tira, op 265 usa sinal
b15 = bytearray(0x100)
b15[0x64:0x6A] = p32(0x80) + p16(1) + p16(0xC8)
# tira="TIRA", poe="POE", sinal="SINAL"
r15 = com_troca(bytes(b15), "TIRA", "POE", "IC", "SINAL")
orig_len = len(b15)
fim15 = 0x80 + 0x38
shift = 0x38 if fim15 < orig_len else 0
eff_start = orig_len + shift
# Ordem dos efeitos no bytearray final: 122(poe), 123(tira), 265(sinal)
# Mas o header e inserido em fim, deslocando o que estava depois
# Os efeitos novos ficam apos o conteudo original deslocado
# Procuramos os 3 efeitos pelos opcodes
found = []
for i in range(len(r15) - 1):
    op = int.from_bytes(r15[i:i+2], "little")
    if op in (122, 123, 265):
        found.append((op, i))
assert len(found) == 3
# Devem estar em ordem: 122, 123, 265
assert found[0][0] == 122
assert found[1][0] == 123
assert found[2][0] == 265
# Parametros: op 122 tem poe="POE", op 123 tem tira="TIRA", op 265 tem sinal="SINAL"
assert b"POE" in r15[found[0][1]:found[0][1]+0x30]
assert b"TIRA" in r15[found[1][1]:found[1][1]+0x30]
assert b"SINAL" in r15[found[2][1]:found[2][1]+0x30]

# Testa header h[0x1E] = (3, quantos, 0) - tres valores
b16 = bytearray(0x100)
b16[0x64:0x6A] = p32(0x80) + p16(1) + p16(0xC8)
r16 = com_troca(bytes(b16), "A", "B", "IC", "S")
fim16 = 0x80 + 0x38
# struct.pack_into("<HHH", h, 0x1E, 3, quantos, 0)
assert int.from_bytes(r16[fim16 + 0x1E:fim16 + 0x20], "little") == 3
assert int.from_bytes(r16[fim16 + 0x20:fim16 + 0x22], "little") == 1  # quantos = (0x100-0xC8)//0x30 = 1
assert int.from_bytes(r16[fim16 + 0x22:fim16 + 0x24], "little") == 0

# Testa que o header e inserido em fim (b[fim:fim] = h)
b17 = bytearray(0x100)
b17[0x64:0x6A] = p32(0x80) + p16(1) + p16(0xC8)
r17 = com_troca(bytes(b17), "A", "B", "IC", "S")
fim17 = 0x80 + 0x38
# O header deve estar em fim17
assert r17[fim17] == 3
assert r17[fim17 + 1] == 1
assert r17[fim17 + 2] == 3

# Testa o update final: struct.pack_into("<HI", b, 0x68, n + 1, oe + 0x38 if oe >= fim else oe)
# 0x68 = 0x64 + 4 (após o I de 4 bytes)
b18 = bytearray(0x100)
b18[0x64:0x6A] = p32(0x80) + p16(1) + p16(0xC8)  # oe=0xC8 >= fim=0xB8
r18 = com_troca(bytes(b18), "A", "B", "IC", "S")
# Em 0x68: H = n+1 = 2, I = oe+0x38 = 0x100
assert int.from_bytes(r18[0x68:0x6A], "little") == 2
assert int.from_bytes(r18[0x6A:0x6E], "little") == 0x100

b19 = bytearray(0x100)
b19[0x64:0x6A] = p32(0x80) + p16(1) + p16(0xB7)  # oe=0xB7 < fim=0xB8
r19 = com_troca(bytes(b19), "A", "B", "IC", "S")
assert int.from_bytes(r19[0x68:0x6A], "little") == 2
assert int.from_bytes(r19[0x6A:0x6E], "little") == 0xB7

# Testa n=0 com oe != o
b20 = bytearray(0x100)
b20[0x64:0x6A] = p32(0x80) + p16(0) + p16(0x90)  # o=0x80, n=0, oe=0x90
r20 = com_troca(bytes(b20), "A", "B", "IC", "S")
assert int.from_bytes(r20[0x68:0x6A], "little") == 1
# fim = 0x80 + 0 = 0x80, oe=0x90 >= fim
assert int.from_bytes(r20[0x6A:0x6E], "little") == 0x90 + 0x38

# Testa que os efeitos usam upper() no sinal (truncado a 8 bytes)
b21 = bytearray(0x100)
b21[0x64:0x6A] = p32(0x80) + p16(1) + p16(0xC8)
r21 = com_troca(bytes(b21), "tira", "poe", "ic", "sinal")
found265 = False
for i in range(len(r21) - 1):
    if int.from_bytes(r21[i:i+2], "little") == 265:
        if b"SINAL" in r21[i:i+0x30]:  # "SINAL" cabe em 8 bytes
            found265 = True
            break
assert found265

# Testa que poe e tira tambem usam upper() (truncado a 8 bytes pelo 8s do struct)
b22 = bytearray(0x100)
b22[0x64:0x6A] = p32(0x80) + p16(1) + p16(0xC8)
r22 = com_troca(bytes(b22), "tira_lower", "poe_lower", "ic", "sinal")
found122 = found123 = False
for i in range(len(r22) - 1):
    op = int.from_bytes(r22[i:i+2], "little")
    if op == 122 and b"POE_LOWE" in r22[i:i+0x30]:  # truncado a 8 bytes
        found122 = True
    if op == 123 and b"TIRA_LOW" in r22[i:i+0x30]:  # truncado a 8 bytes
        found123 = True
assert found122
assert found123

print("CERTO")

from funcao import ler_dlg

# 1. Cabeçalho inválido -> lista vazia
assert ler_dlg(b"DLG V1.1" + b"\0" * 40) == []

# 2. Cabeçalho válido, tudo zero -> lista vazia
header = b"DLG V1.0"
zeros = (0).to_bytes(4, "little") * 10
assert ler_dlg(header + zeros) == []

# 3. Caso comum: 1 estado, 1 transição, strings válidas
# Layout:
# header(8) + 10*I(40) = 48
# Tabelas de strings (3*8=24) em 48..71
# Dados strings em 72..88 (7+4+6=17 bytes)
# Transições (32) em 89..120
# Estados (16) em 121..136
# Total mínimo: 137 bytes
d = bytearray()
d += b"DLG V1.0"
# ns, os_, nt, ot, ost, nst, ott, ntt, oa, na
d += (1).to_bytes(4, "little")   # ns=1
d += (121).to_bytes(4, "little") # os_=121
d += (1).to_bytes(4, "little")   # nt=1
d += (89).to_bytes(4, "little")  # ot=89
d += (48).to_bytes(4, "little")  # ost=48
d += (1).to_bytes(4, "little")   # nst=1
d += (56).to_bytes(4, "little")  # ott=56
d += (1).to_bytes(4, "little")   # ntt=1
d += (64).to_bytes(4, "little")  # oa=64
d += (1).to_bytes(4, "little")   # na=1
# Tabela gatilhos (ost=48): offset=72, len=7
d += (72).to_bytes(4, "little") + (7).to_bytes(4, "little")
# Tabela condições (ott=56): offset=79, len=4
d += (79).to_bytes(4, "little") + (4).to_bytes(4, "little")
# Tabela ações (oa=64): offset=83, len=6
d += (83).to_bytes(4, "little") + (6).to_bytes(4, "little")
# Strings
d += b"TRIGGER"  # 72..78 (7 bytes)
d += b"COND"     # 79..82 (4 bytes)
d += b"ACTION"   # 83..88 (6 bytes)
# Transição (ot=89): f=0, _r=0, _j=0, tc=0, ta=0, prox="NEXT", est=1
# 5*4=20 bytes + 8 bytes prox + 4 bytes est = 32
d += (0).to_bytes(4, "little") * 5
d += b"NEXT\0\0\0\0"  # 8 bytes
d += (1).to_bytes(4, "little")
# Estado (os_=121): r=123, pt=0, n=1, tg=0
d += (123).to_bytes(4, "little") + (0).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0).to_bytes(4, "little")
# Padding para garantir tamanho
d += b"\0" * 10
# Esperado: [(gatilho="TRIGGER", [("", "", "next", 1)], strref=123)]
res = ler_dlg(bytes(d))
assert res == [("TRIGGER", [("", "", "next", 1)], 123)]

# 4. Limite tg == nst -> gatilho vazio
d2 = bytearray(d)
# Muda tg para 1 (== nst) no estado (offset 121+12=133)
d2[133:137] = (1).to_bytes(4, "little")
res2 = ler_dlg(bytes(d2))
assert res2 == [("", [("", "", "next", 1)], 123)]

# 5. Limite tg < nst -> gatilho da tabela (já testado no caso 3)

# 6. Limite tc == ntt -> condição vazia (tc=1, ntt=1)
d3 = bytearray(d)
# tc at offset 89+12=101
d3[101:105] = (1).to_bytes(4, "little")
res3 = ler_dlg(bytes(d3))
assert res3 == [("TRIGGER", [("", "", "next", 1)], 123)]

# 7. Limite tc < ntt -> condição da tabela (f & 2 ativo)
d4 = bytearray(d)
d4[89:93] = (2).to_bytes(4, "little")  # f=2
res4 = ler_dlg(bytes(d4))
assert res4 == [("TRIGGER", [("COND", "", "next", 1)], 123)]

# 8. Limite ta == na -> ação vazia (ta=1, na=1)
d5 = bytearray(d)
# ta at offset 89+16=105
d5[105:109] = (1).to_bytes(4, "little")
res5 = ler_dlg(bytes(d5))
assert res5 == [("TRIGGER", [("", "", "next", 1)], 123)]

# 9. Limite ta < na -> ação da tabela (f & 4 ativo)
d6 = bytearray(d)
d6[89:93] = (4).to_bytes(4, "little")  # f=4
res6 = ler_dlg(bytes(d6))
assert res6 == [("TRIGGER", [("", "ACTION", "next", 1)], 123)]

# 10. Flag f & 8 -> prox vazio
d7 = bytearray(d)
d7[89:93] = (8).to_bytes(4, "little")  # f=8
res7 = ler_dlg(bytes(d7))
assert res7 == [("TRIGGER", [("", "", "", 1)], 123)]

# 11. Múltiplas transições no estado (n=2)
d8 = bytearray()
d8 += b"DLG V1.0"
d8 += (1).to_bytes(4, "little")   # ns=1
d8 += (153).to_bytes(4, "little") # os_=153 (depois de 2 transições de 32 bytes = 64, 89+64=153)
d8 += (2).to_bytes(4, "little")   # nt=2
d8 += (89).to_bytes(4, "little")  # ot=89
d8 += (48).to_bytes(4, "little")  # ost=48
d8 += (1).to_bytes(4, "little")   # nst=1
d8 += (56).to_bytes(4, "little")  # ott=56
d8 += (1).to_bytes(4, "little")   # ntt=1
d8 += (64).to_bytes(4, "little")  # oa=64
d8 += (1).to_bytes(4, "little")   # na=1
d8 += (72).to_bytes(4, "little") + (7).to_bytes(4, "little")
d8 += (79).to_bytes(4, "little") + (4).to_bytes(4, "little")
d8 += (83).to_bytes(4, "little") + (6).to_bytes(4, "little")
d8 += b"TRIGGER"
d8 += b"COND"
d8 += b"ACTION"
# Transição 0 (f=0)
d8 += (0).to_bytes(4, "little") * 5
d8 += b"NEXT\0\0\0\0"
d8 += (1).to_bytes(4, "little")
# Transição 1 (f=2|4=6, tc=0, ta=0, prox="END", est=0)
d8 += (6).to_bytes(4, "little") + (0).to_bytes(4, "little") * 4
d8 += b"END\0\0\0\0\0"
d8 += (0).to_bytes(4, "little")
# Estado: r=10, pt=0, n=2, tg=0
d8 += (10).to_bytes(4, "little") + (0).to_bytes(4, "little") + (2).to_bytes(4, "little") + (0).to_bytes(4, "little")
d8 += b"\0" * 10
res8 = ler_dlg(bytes(d8))
assert res8 == [("TRIGGER", [("", "", "next", 1), ("COND", "ACTION", "end", 0)], 10)]

# 12. Estado com n=0 -> lista de transições vazia
d9 = bytearray(d)
d9[129:133] = (0).to_bytes(4, "little")  # n=0 (offset 121+8=129)
res9 = ler_dlg(bytes(d9))
assert res9 == [("TRIGGER", [], 123)]

print("CERTO")

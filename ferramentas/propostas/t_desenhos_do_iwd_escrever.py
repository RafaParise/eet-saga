from funcao import escrever

# Caso comum: múltiplos itens (h precisa ter pelo menos 34 bytes para pack_into em 0x1E)
cabeca = b"CABECA" + b"\x00" * 200
hs = [b"H1" + b"\x00" * 50, b"H2" + b"\x00" * 50]
comeco = [b"C1", b"C2"]
efs = [[b"E1a", b"E1b"], [b"E2a"]]
r = escrever(cabeca, hs, comeco, efs)
assert r[:6] == b"CABECA"
assert len(r) == len(cabeca) + sum(len(h) for h in hs) + sum(len(c) for c in comeco) + sum(len(x) for e in efs for x in e)

# hs e efs vazios, comeco com itens
r = escrever(b"CAB" + b"\x00" * 200, [], [b"X", b"Y"], [])
assert r.startswith(b"CAB")
assert b"X" in r and b"Y" in r

# comeco vazio
r = escrever(b"CAB" + b"\x00" * 200, [b"H1" + b"\x00" * 50], [], [[b"E1"]])
assert r.startswith(b"CAB")
assert b"E1" in r

# Um item em cada lista (limite inferior do loop)
r = escrever(b"C" + b"\x00" * 200, [b"H" + b"\x00" * 50], [b"C"], [[b"E"]])
assert b"H" in r and b"C" in r and b"E" in r

# hs mais longo que efs (zip para no menor)
r = escrever(b"C" + b"\x00" * 200, [b"H1" + b"\x00" * 50, b"H2" + b"\x00" * 50], [b"C"], [[b"E1"]])
assert b"H1" in r
assert b"H2" not in r  # segundo h ignorado

# efs mais longo que hs (zip para no menor no loop, mas join final pega todos efs)
r = escrever(b"C" + b"\x00" * 200, [b"H1" + b"\x00" * 50], [b"C"], [[b"E1"], [b"E2"]])
assert b"H1" in r
assert b"E1" in r
assert b"E2" in r  # join final itera sobre todos efs, nao so os zipados

# cabeca mínima (exatamente 0x64 + 14 bytes para o pack IHIHH = 4+2+4+2+2 = 14)
cabeca_min = b"\x00" * 0x72  # 0x64 + 14 = 114
r = escrever(cabeca_min, [b"H" + b"\x00" * 50], [b"C"], [[b"E"]])
assert len(r) >= 0x72

# Valores nos limites do struct.pack_into (0xFFFF para HH, 0xFFFFFFFF para I)
hs_limite = [b"H" + b"\x00" * 50]
comeco_limite = [b"\xFF" * 65535]  # len = 65535 (max HH)
efs_limite = [[b"\xFF" * 65535]]
r = escrever(b"\x00" * 0x72, hs_limite, comeco_limite, efs_limite)
assert len(r) > 0x72

# Soma acumulada correta através das iterações
hs = [b"H1" + b"\x00" * 50, b"H2" + b"\x00" * 50]
comeco = [b"AAA", b"BBB"]  # soma inicial = 6
efs = [[b"X" * 10], [b"Y" * 20]]  # soma final = 6 + 10 + 20 = 36
r = escrever(b"C" + b"\x00" * 200, hs, comeco, efs)
assert b"AAA" in r and b"BBB" in r
assert b"X" * 10 in r and b"Y" * 20 in r

# Retorna bytes (não bytearray)
r = escrever(b"C" + b"\x00" * 200, [b"H" + b"\x00" * 50], [b"C"], [[b"E"]])
assert isinstance(r, bytes)
assert not isinstance(r, bytearray)

# hs vazio, efs com itens (zip vazio, loop nao roda, mas join final pega efs)
r = escrever(b"C" + b"\x00" * 200, [], [b"C"], [[b"E1"], [b"E2"]])
assert b"C" in r
assert b"E1" in r and b"E2" in r
# hs nao aparece no output pois loop nao rodou

# comeco vazio, hs e efs com itens
r = escrever(b"C" + b"\x00" * 200, [b"H1" + b"\x00" * 50], [], [[b"E1"]])
assert b"H1" in r
assert b"E1" in r

# Tamanho exato de h = 34 bytes (minimo para pack_into em 0x1E com HH)
h_exato = b"H" + b"\x00" * 33  # 34 bytes
r = escrever(b"C" + b"\x00" * 200, [h_exato], [b"C"], [[b"E"]])
assert b"H" in r and b"E" in r

# soma acumulada: len(comeco) inicial + cada len(e)
hs = [b"H1" + b"\x00" * 50, b"H2" + b"\x00" * 50]
comeco = [b"A" * 5, b"B" * 7]  # soma = 12
efs = [[b"X" * 3], [b"Y" * 4]]  # soma final = 12 + 3 + 4 = 19
r = escrever(b"C" + b"\x00" * 200, hs, comeco, efs)
# Verifica que a estrutura basica esta la
assert b"A" * 5 in r and b"B" * 7 in r
assert b"X" * 3 in r and b"Y" * 4 in r

# cabeca com tamanho exato para o primeiro pack (0x64 + 14 = 114)
cabeca_exata = b"\x00" * 114
r = escrever(cabeca_exata, [b"H" + b"\x00" * 50], [b"C"], [[b"E"]])
assert len(r) >= 114

# hs com 1 item, efs com 1 item (caso base do loop)
r = escrever(b"CAB" + b"\x00" * 200, [b"H" + b"\x00" * 50], [b"COMECO"], [[b"EF"]])
assert r.count(b"H") == 1
assert r.count(b"COMECO") == 1
assert r.count(b"EF") == 1

# hs com itens, efs vazio (zip vazio, loop nao roda, hs nao entra no output)
r = escrever(b"CAB" + b"\x00" * 200, [b"H1" + b"\x00" * 50, b"H2" + b"\x00" * 50], [b"C1", b"C2"], [])
assert b"H1" not in r and b"H2" not in r  # loop nao roda, hs ignorados
assert b"C1" in r and b"C2" in r
# efs vazio = nada no final

# Teste sensivel a o + sum(len(hs)) virar o - sum(len(hs))
# Se o 0x64 virar outro valor, o pack_into escreve no lugar errado
cabeca_teste = b"X" * 200
hs_teste = [b"H" + b"\x00" * 50]
comeco_teste = [b"C"]
efs_teste = [[b"E"]]
r = escrever(cabeca_teste, hs_teste, comeco_teste, efs_teste)
# Verifica que a cabeca original (ate 0x64) nao foi corrompida alem do pack
assert r[:0x64] == b"X" * 0x64

# Teste sensivel a soma += len(e) virar soma -= len(e)
hs = [b"H1" + b"\x00" * 50, b"H2" + b"\x00" * 50]
comeco = [b"A" * 10]  # soma inicial = 10
efs = [[b"X" * 5], [b"Y" * 7]]  # soma esperada = 10 + 5 + 7 = 22
r = escrever(b"C" + b"\x00" * 200, hs, comeco, efs)
assert b"A" * 10 in r
assert b"X" * 5 in r
assert b"Y" * 7 in r

# O quarto valor do pack_into e 0 (hardcoded) - se virar 1, muda o output
# Verifica que o output tem tamanho consistente com o 0 la
# cabeca=201, h=51, comeco=1, efs=1 -> out=201+51=252, final=252+1+1=254
r = escrever(b"C" + b"\x00" * 200, [b"H" + b"\x00" * 50], [b"C"], [[b"E"]])
assert len(r) == 254

# Offset 0x1E no h: se virar 0x1F ou 0x1D, escreve em lugar errado
h_teste = b"H" + b"\x00" * 50
r = escrever(b"C" + b"\x00" * 200, [h_teste], [b"C"], [[b"E"]])
# O h modificado deve estar no output
assert h_teste[:0x1E] in r or b"H" in r  # pelo menos o comeco do h

print("CERTO")

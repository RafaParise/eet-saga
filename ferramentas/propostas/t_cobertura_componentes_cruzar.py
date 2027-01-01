from funcao import cruzar

# Caso comum: 3 provas, componentes com arquivos variados
provas = {"p1": {1, 2, 3}, "p2": {2, 3, 4}, "p3": {3, 4, 5}}
certas = {"p1": True, "p2": False, "p3": False}
comps = [("m1", "c1", "n1", {1, 2, 3, 6})]
r = cruzar(comps, provas, certas)
assert r[0]["estado"] == "certa"
assert r[0]["vistos"] == 3
assert r[0]["provas"] == [("p1", 2, True), ("p2", 1, False)]

# Menos de 3 provas: geral() devolve set vazio
provas2 = {"p1": {1, 2}, "p2": {2, 3}}
certas2 = {"p1": True, "p2": False}
comps2 = [("m1", "c1", "n1", {1, 2, 3})]
r2 = cruzar(comps2, provas2, certas2)
assert r2[0]["estado"] == "certa"
assert r2[0]["vistos"] == 3

# Lista vazia de componentes
assert cruzar([], provas, certas) == []

# Componente sem arquivos (SEM REGISTRO)
comps3 = [("m1", "c1", "n1", set())]
r3 = cruzar(comps3, provas, certas)
assert r3[0]["estado"] == "SEM REGISTRO"
assert r3[0]["arquivos"] == 0
assert r3[0]["vistos"] == 0
assert r3[0]["provas"] == []

# Limite: arquivo exatamente no comum (3 provas -> comum = {3})
comps4 = [("m1", "c1", "n1", {3})]
r4 = cruzar(comps4, provas, certas)
assert r4[0]["estado"] == "GERAL"
assert r4[0]["vistos"] == 1
assert r4[0]["provas"] == []

# Um a menos que o comum (arquivo 2 nao esta em todas 3) -> p1 tem certa=True, entao estado="certa"
comps5 = [("m1", "c1", "n1", {2})]
r5 = cruzar(comps5, provas, certas)
assert r5[0]["estado"] == "certa"
assert r5[0]["provas"] == [("p1", 1, True), ("p2", 1, False)]

# Um a mais que o comum (arquivo 6 nao esta em nenhuma prova)
comps6 = [("m1", "c1", "n1", {6})]
r6 = cruzar(comps6, provas, certas)
assert r6[0]["estado"] == "NENHUMA"
assert r6[0]["vistos"] == 0
assert r6[0]["provas"] == []

# Ordenacao de passou: certa=True vem primeiro, depois maior quantos, depois nome
provas7 = {"a": {1, 2}, "b": {1}, "c": {2}}
certas7 = {"a": False, "b": True, "c": False}
comps7 = [("m1", "c1", "n1", {1, 2})]
r7 = cruzar(comps7, provas7, certas7)
assert r7[0]["provas"] == [("b", 1, True), ("a", 2, False), ("c", 1, False)]

# Estado "sem placar": passou nao vazio mas nenhuma certa=True
provas8 = {"p1": {1}, "p2": {2}, "p3": {3}}
certas8 = {"p1": False, "p2": False, "p3": False}
comps8 = [("m1", "c1", "n1", {1, 2})]
r8 = cruzar(comps8, provas8, certas8)
assert r8[0]["estado"] == "sem placar"

# Estado "certa": pelo menos uma certa=True em passou
provas9 = {"p1": {1}, "p2": {2}, "p3": {3}}
certas9 = {"p1": True, "p2": False, "p3": False}
comps9 = [("m1", "c1", "n1", {1, 2})]
r9 = cruzar(comps9, provas9, certas9)
assert r9[0]["estado"] == "certa"

# Provas vazio: geral() vazio, vistos = 0
comps10 = [("m1", "c1", "n1", {1, 2})]
r10 = cruzar(comps10, {}, {})
assert r10[0]["estado"] == "NENHUMA"
assert r10[0]["vistos"] == 0
assert r10[0]["provas"] == []

# Exatamente 3 provas: comum nao vazio
provas11 = {"p1": {1, 2}, "p2": {2, 3}, "p3": {2, 4}}
certas11 = {"p1": False, "p2": False, "p3": False}
comps11 = [("m1", "c1", "n1", {2, 5})]
r11 = cruzar(comps11, provas11, certas11)
assert r11[0]["estado"] == "GERAL"
assert r11[0]["vistos"] == 1
assert r11[0]["provas"] == []

# 2 provas: comum vazio, arquivo so em uma prova
provas12 = {"p1": {1}, "p2": {2}}
certas12 = {"p1": False, "p2": False}
comps12 = [("m1", "c1", "n1", {1})]
r12 = cruzar(comps12, provas12, certas12)
assert r12[0]["estado"] == "sem placar"
assert r12[0]["provas"] == [("p1", 1, False)]

# Arquivo em comum E em prova especifica (comum vence para estado GERAL)
provas13 = {"p1": {1, 2}, "p2": {2, 3}, "p3": {2, 4}}
certas13 = {"p1": True, "p2": False, "p3": False}
comps13 = [("m1", "c1", "n1", {2})]
r13 = cruzar(comps13, provas13, certas13)
assert r13[0]["estado"] == "GERAL"
assert r13[0]["provas"] == []

# Varios componentes
comps14 = [
    ("m1", "c1", "n1", {6}),  # nao esta em nenhuma prova -> NENHUMA
    ("m2", "c2", "n2", {2}),  # em p1 e p2, p1 tem certa=True -> certa
    ("m3", "c3", "n3", set()),  # SEM REGISTRO
]
r14 = cruzar(comps14, provas, certas)
assert len(r14) == 3
assert r14[0]["estado"] == "NENHUMA"
assert r14[1]["estado"] == "certa"
assert r14[2]["estado"] == "SEM REGISTRO"

# certas.get(p) pode ser None (chave ausente) -> tratado como False no sort
provas15 = {"p1": {1}, "p2": {2}}
certas15 = {"p1": True}
comps15 = [("m1", "c1", "n1", {1, 2})]
r15 = cruzar(comps15, provas15, certas15)
assert r15[0]["provas"] == [("p1", 1, True), ("p2", 1, None)]

# vistos com arquivos em varias provas (contagem unica)
provas16 = {"p1": {1, 2}, "p2": {2, 3}, "p3": {3, 4}}
comps16 = [("m1", "c1", "n1", {2, 3})]
r16 = cruzar(comps16, provas16, {})
assert r16[0]["vistos"] == 2

# Limite: arquivo no comum e tambem fora (comum tem prioridade no estado, provas vazio pois so comum conta)
provas17 = {"p1": {1, 2}, "p2": {2, 3}, "p3": {2, 4}}
certas17 = {"p1": True, "p2": False, "p3": False}
comps17 = [("m1", "c1", "n1", {2, 5})]
r17 = cruzar(comps17, provas17, certas17)
assert r17[0]["estado"] == "GERAL"
assert r17[0]["provas"] == []

print("CERTO")

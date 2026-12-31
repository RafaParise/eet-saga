from funcao import poupados

# A funcao retorna [(protecao, pct)] onde protecao = (326, p1, p2)
# 1. f <= k vs f < k: entrada com fundo=k deve ser mantida
assert poupados([
    {"op": 100, "res": "A", "fundo": 0},
    {"op": 100, "res": "B", "fundo": 1},
], "X") == [[], []]

# 2. r in origem.values() vs r not in: guarda deve casar com origem
# efeito 1: op=100 res="X" fundo=0 -> origem={0:"X", 1:"X"}; saida []
# efeito 2: 318 alvo=2 res="X" fundo=1 -> filtra f<=1 (mantem 1); guarda vazio -> saida []; guarda=[("X",(326,1,2),1)]
# efeito 3: op=100 res="Y" fundo=1 -> filtra f<=1 (mantem 1); X em origem -> saida [((326,1,2),1)]
assert poupados([
    {"op": 100, "res": "X", "fundo": 0},
    {"op": 318, "alvo": 2, "res": "X", "p1": 1, "p2": 2, "fundo": 1},
    {"op": 100, "res": "Y", "fundo": 1},
], "X") == [[], [], [((326, 1, 2), 1)]]

# 3. e["op"] in (318,324) vs not in: op=318 deve ir para guarda
assert poupados([
    {"op": 100, "res": "X", "fundo": 0},
    {"op": 318, "alvo": 2, "res": "X", "p1": 1, "p2": 2, "fundo": 1},
    {"op": 100, "res": "Y", "fundo": 1},
], "X") == [[], [], [((326, 1, 2), 1)]]

# 4. e["alvo"] == 2 vs != 2: alvo=2 deve ir para guarda
assert poupados([
    {"op": 318, "alvo": 1, "res": "X", "p1": 1, "p2": 2, "fundo": 0},
    {"op": 318, "alvo": 2, "res": "X", "p1": 1, "p2": 2, "fundo": 1},
    {"op": 100, "res": "Y", "fundo": 1},
], "X") == [[], [], [((326, 1, 2), 1)]]

# 5. k + 1 vs k - 1: proximo fundo deve ser k+1
# efeito 1: 318 alvo=2 res="R1" fundo=5 -> filtra f<=5 (origem={0:"X"}); guarda vazio -> saida []; guarda=[("R1",(326,1,2),1)]; origem={0:"X", 6:"R1"}
# efeito 2: op=100 res="X" fundo=5 -> filtra f<=5 -> {0:"X"} (remove 6); R1 nao em origem -> saida []
# se mutado k-1: efeito 1 -> origem={0:"X", 4:"R1"}; efeito 2 filtra f<=5 -> {0:"X", 4:"R1"}; R1 em origem -> saida [((326,1,2),1)]
assert poupados([
    {"op": 318, "alvo": 2, "res": "R1", "p1": 1, "p2": 2, "fundo": 5},
    {"op": 100, "res": "X", "fundo": 5},
], "X") == [[], []]

# 6. e.get("pct", 1) default 1 vs 2: pct deve ser 1 quando nao informado
assert poupados([
    {"op": 100, "res": "X", "fundo": 0},
    {"op": 318, "alvo": 2, "res": "X", "p1": 1, "p2": 2, "fundo": 1},
    {"op": 100, "res": "Y", "fundo": 1},
], "X") == [[], [], [((326, 1, 2), 1)]]

# 7. origem inicial {0: nome} vs {1: nome}: fundo 0 deve manter entrada inicial
assert poupados([
    {"op": 100, "res": "X", "fundo": 0},
    {"op": 318, "alvo": 2, "res": "X", "p1": 1, "p2": 2, "fundo": 0},
    {"op": 100, "res": "Y", "fundo": 0},
], "X") == [[], [], [((326, 1, 2), 1)]]

# 8. e["res"] truthiness: res="" (falsy) vs res="X" (truthy)
assert poupados([
    {"op": 318, "alvo": 2, "res": "", "p1": 1, "p2": 2, "fundo": 0},
    {"op": 100, "res": "", "fundo": 1},
], "X") == [[], []]

# 9. op=324 igual a 318
assert poupados([
    {"op": 100, "res": "X", "fundo": 0},
    {"op": 324, "alvo": 2, "res": "X", "p1": 5, "p2": 6, "fundo": 1},
    {"op": 100, "res": "Y", "fundo": 1},
], "X") == [[], [], [((326, 5, 6), 1)]]

# 10. fundo negativo: e.get("fundo", 0) default 0, mas -1 passa
assert poupados([
    {"op": 100, "res": "A", "fundo": -1},
], "X") == [[]]

# 11. Dois efeitos 318/324 alvo 2 seguidos, mesmo fundo
assert poupados([
    {"op": 318, "alvo": 2, "res": "R4", "p1": 1, "p2": 2, "fundo": 0},
    {"op": 324, "alvo": 2, "res": "R5", "p1": 3, "p2": 4, "fundo": 0},
], "X") == [[], []]

# 12. Lista vazia
assert poupados([], "qualquer") == []

# 13. Nome vazio
assert poupados([{"op": 100, "res": "X", "fundo": 0}], "") == [[]]

# 14. Efeito 318/324 alvo 2 sem res -> nao entra em guarda nem origem
assert poupados([
    {"op": 318, "alvo": 2, "res": None, "p1": 1, "p2": 2, "fundo": 0},
], "X") == [[]]

# 15. Efeito sem res -> KeyError (defeito da funcao)
try:
    poupados([{"op": 100, "fundo": 0}], "Y")
except KeyError as e:
    assert str(e) == "'res'"

# 16. Caso comum: efeitos mistos
assert poupados([
    {"op": 318, "alvo": 2, "res": "SPWI101", "p1": 1, "p2": 2, "pct": 1, "fundo": 0},
    {"op": 100, "res": "SPWI102", "fundo": 1},
    {"op": 324, "alvo": 2, "res": "SPWI103", "p1": 3, "p2": 4, "fundo": 2},
], "inicial") == [[], [], []]

# 17. Multipla origem mesmo fundo: ultima sobrescreve
assert poupados([
    {"op": 100, "res": "A", "fundo": 0},
    {"op": 100, "res": "B", "fundo": 0},
], "X") == [[], []]

# 18. Guarda acumula e filtra por origem.values()
assert poupados([
    {"op": 318, "alvo": 2, "res": "R1", "p1": 1, "p2": 2, "fundo": 0},
    {"op": 318, "alvo": 2, "res": "R2", "p1": 3, "p2": 4, "fundo": 1},
    {"op": 100, "res": "R1", "fundo": 2},
], "O") == [[], [], []]

# 19. Efeito 318/324 alvo 2 com res, seguido de efeito com mesmo res no MESMO fundo
assert poupados([
    {"op": 318, "alvo": 2, "res": "R3", "p1": 1, "p2": 2, "fundo": 0},
    {"op": 100, "res": "R3", "fundo": 0},
], "O") == [[], []]

# 20. pct customizado
assert poupados([
    {"op": 100, "res": "X", "fundo": 0},
    {"op": 318, "alvo": 2, "res": "X", "p1": 1, "p2": 2, "pct": 50, "fundo": 1},
    {"op": 100, "res": "Y", "fundo": 1},
], "X") == [[], [], [((326, 1, 2), 50)]]

print("CERTO")

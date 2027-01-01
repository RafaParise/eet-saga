from funcao import somar

# Caso comum: adiciona itens novos, mantém os antigos, remove "fora" correspondente a trocas novas
velho = {"casos": [{"item": "a", "trocas": [("x", 1)]}], "fora": [{"item": "a", "campo": "x"}, {"item": "b", "campo": "y"}]}
casos = [{"item": "b", "trocas": [("y", 2)]}, {"item": "c", "trocas": [("z", 3)]}]
r = somar(velho, casos)
assert r["casos"] == [{"item": "a", "trocas": [("x", 1)]}, {"item": "b", "trocas": [("y", 2)]}, {"item": "c", "trocas": [("z", 3)]}]
assert r["fora"] == [{"item": "a", "campo": "x"}]

# casos vazio: devolve o velho intacto
velho = {"casos": [{"item": "a", "trocas": [("x", 1)]}], "fora": [{"item": "a", "campo": "x"}]}
casos = []
r = somar(velho, casos)
assert r["casos"] == [{"item": "a", "trocas": [("x", 1)]}]
assert r["fora"] == [{"item": "a", "campo": "x"}]

# velho["casos"] vazio: adiciona todos os casos novos
velho = {"casos": [], "fora": []}
casos = [{"item": "a", "trocas": [("x", 1)]}]
r = somar(velho, casos)
assert r["casos"] == [{"item": "a", "trocas": [("x", 1)]}]
assert r["fora"] == []

# Item já existente em velho: não duplica, não adiciona trocas dele
velho = {"casos": [{"item": "a", "trocas": [("x", 1)]}], "fora": []}
casos = [{"item": "a", "trocas": [("y", 2)]}]
r = somar(velho, casos)
assert r["casos"] == [{"item": "a", "trocas": [("x", 1)]}]
assert r["fora"] == []

# Limite: item novo com trocas vazias (não adiciona nada a trocado, não remove fora)
velho = {"casos": [], "fora": [{"item": "a", "campo": "x"}]}
casos = [{"item": "a", "trocas": []}]
r = somar(velho, casos)
assert r["casos"] == [{"item": "a", "trocas": []}]
assert r["fora"] == [{"item": "a", "campo": "x"}]

# Limite: fora vazio, trocas novas não encontram nada para remover
velho = {"casos": [{"item": "a", "trocas": [("x", 1)]}], "fora": []}
casos = [{"item": "b", "trocas": [("y", 2)]}]
r = somar(velho, casos)
assert r["casos"] == [{"item": "a", "trocas": [("x", 1)]}, {"item": "b", "trocas": [("y", 2)]}]
assert r["fora"] == []

# Múltiplas trocas no mesmo item novo: todas entram em trocado
velho = {"casos": [], "fora": [{"item": "a", "campo": "x"}, {"item": "a", "campo": "y"}]}
casos = [{"item": "a", "trocas": [("x", 1), ("y", 2)]}]
r = somar(velho, casos)
assert r["casos"] == [{"item": "a", "trocas": [("x", 1), ("y", 2)]}]
assert r["fora"] == []

# Item em fora que NÃO está nas trocas novas: permanece
velho = {"casos": [], "fora": [{"item": "a", "campo": "x"}, {"item": "b", "campo": "y"}]}
casos = [{"item": "a", "trocas": [("x", 1)]}]
r = somar(velho, casos)
assert r["casos"] == [{"item": "a", "trocas": [("x", 1)]}]
assert r["fora"] == [{"item": "b", "campo": "y"}]

# Ordem: novos são appendados no final, ordem de casos preservada
velho = {"casos": [{"item": "a", "trocas": []}], "fora": []}
casos = [{"item": "b", "trocas": []}, {"item": "c", "trocas": []}]
r = somar(velho, casos)
assert [c["item"] for c in r["casos"]] == ["a", "b", "c"]

# velho["fora"] com item repetido: cada ocorrência é verificada independentemente
velho = {"casos": [], "fora": [{"item": "a", "campo": "x"}, {"item": "a", "campo": "x"}]}
casos = [{"item": "a", "trocas": [("x", 1)]}]
r = somar(velho, casos)
assert r["fora"] == []

print("CERTO")

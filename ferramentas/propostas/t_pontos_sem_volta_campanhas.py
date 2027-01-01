from funcao import campanhas

class MockLer:
    def __init__(self, data):
        self.data = data
    def ler(self, nome, ext):
        return self.data.get((nome, ext), b"")

# Caso comum: campaign.2da com STARTARE na coluna 1 (indice 1), dados com 3 colunas (nome, _, area)
# col = index('startare') + 1 = 2, precisa len(x) > 2, area em x[2]
l = MockLer({
    ("campaign", "2da"): b"2DA V1.0\n2\nLABEL STARTARE EXTRA\ncamp1 x area1\ncamp2 y area2\n",
    ("area1", "2da"): b"2DA V1.0\n1\nNAME area1\n",
    ("area2", "2da"): b"2DA V1.0\n1\nNAME area2\n",
})
assert campanhas(l, ["area1", "area2"]) == {"camp1": "area1", "camp2": "area2"}

# Lista areas vazia: nao acha nada
l = MockLer({
    ("campaign", "2da"): b"2DA V1.0\n2\nLABEL STARTARE EXTRA\ncamp1 x area1\n",
    ("area1", "2da"): b"2DA V1.0\n1\nNAME area1\n",
})
assert campanhas(l, []) == {}

# Texto vazio: campaign.2da vazio
l = MockLer({("campaign", "2da"): b""})
assert campanhas(l, ["area1"]) == {}

# Sem STARTARE no cabecalho
l = MockLer({("campaign", "2da"): b"2DA V1.0\n2\nLABEL OUTRO EXTRA\ncamp1 x area1\n"})
assert campanhas(l, ["area1"]) == {}

# Linha com len == col (nao entra no if len(x) > col) - col=2, len=2
l = MockLer({
    ("campaign", "2da"): b"2DA V1.0\n2\nLABEL STARTARE EXTRA\ncamp1 x\n",
})
assert campanhas(l, ["area1"]) == {}

# Linha com len == col+1 (entra, mas area nao esta em areas) - col=2, len=3, area em x[2]
l = MockLer({
    ("campaign", "2da"): b"2DA V1.0\n2\nLABEL STARTARE EXTRA\ncamp1 x areaX\n",
    ("areax", "2da"): b"2DA V1.0\n1\nNAME areaX\n",
})
assert campanhas(l, ["area1"]) == {}

# Area 2da nao tem a area na lista areas
l = MockLer({
    ("campaign", "2da"): b"2DA V1.0\n2\nLABEL STARTARE EXTRA\ncamp1 x area1\n",
    ("area1", "2da"): b"2DA V1.0\n1\nNAME outra\n",
})
assert campanhas(l, ["area1"]) == {}

# Multiplas areas no 2da da area, pega a primeira que esta em areas
l = MockLer({
    ("campaign", "2da"): b"2DA V1.0\n2\nLABEL STARTARE EXTRA\ncamp1 x area1\n",
    ("area1", "2da"): b"2DA V1.0\n1\nNAME areaX area1 areaY\n",
})
assert campanhas(l, ["area1", "areaY"]) == {"camp1": "area1"}

# Campanha com nome vazio na linha (x[0] vazio) - caso limite
# Precisa 3 colunas na linha de dados para len(x) > col (col=2)
l = MockLer({
    ("campaign", "2da"): b"2DA V1.0\n2\nLABEL STARTARE EXTRA\n x y area1\n",
    ("area1", "2da"): b"2DA V1.0\n1\nNAME area1\n",
})
assert campanhas(l, ["area1"]) == {"x": "area1"}

print("CERTO")

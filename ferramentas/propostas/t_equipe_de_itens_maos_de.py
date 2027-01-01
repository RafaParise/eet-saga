from funcao import maos_de

class P:
    def __init__(self, veste):
        self.veste = veste

# caso vazio: sem armas nem escudos
assert maos_de(P([]), [], [], {}, set()) == []

# caso comum: uma arma 1-mao, um escudo, sem conflitos
p = P([])
armas = [{"nome": "espada", "maos": 1, "esquerda": False, "grupos": {1}, "ha": 1, "vale": 10, "um": 5, "sozinho": False}]
escudos = [{"nome": "escudo", "maos": 1, "esquerda": True, "grupos": {1}, "ha": 1, "vale": 8, "um": 0, "sozinho": False}]
usados = {}
fora = set()
res = maos_de(p, armas, escudos, usados, fora)
assert len(res) == 2
assert res[0]["estilo"] == "arma unica"
assert res[1]["estilo"] == "escudo"

# limite: ha == usados (nao pode usar)
usados = {"espada": 1}
res = maos_de(p, armas, escudos, usados, fora)
assert res == []

# limite: ha = usados + 1 (pode usar uma)
usados = {"espada": 0}
res = maos_de(p, armas, escudos, usados, fora)
assert len(res) == 2

# fora bloqueia grupo da arma
fora = {1}
res = maos_de(p, armas, escudos, usados, fora)
assert res == []

# sozinho: arma sozinha e outra sozinha em p.veste bloqueia
p2 = P([{"sozinho": True, "nome": "outra"}])
armas2 = [{"nome": "espada", "maos": 1, "esquerda": False, "grupos": {1}, "ha": 1, "vale": 10, "um": 5, "sozinho": True}]
res = maos_de(p2, armas2, [], {}, set())
assert res == []

# sozinho: arma sozinha mas p.veste vazio permite
p3 = P([])
res = maos_de(p3, armas2, [], {}, set())
assert len(res) == 1
assert res[0]["estilo"] == "arma unica"

# duas armas: precisa esquerda com nome diferente ou ha suficiente
armas3 = [
    {"nome": "espada", "maos": 1, "esquerda": False, "grupos": {1}, "ha": 1, "vale": 10, "um": 5, "sozinho": False},
    {"nome": "adaga", "maos": 1, "esquerda": True, "grupos": {1}, "ha": 1, "vale": 6, "um": 3, "sozinho": False},
]
res = maos_de(P([]), armas3, [], {}, set())
estilos = [r["estilo"] for r in res]
assert "duas armas" in estilos

# duas armas: mesmo nome mas ha >= usados+2 permite
usados4 = {"espada": 0}
armas4 = [
    {"nome": "espada", "maos": 1, "esquerda": False, "grupos": {1}, "ha": 2, "vale": 10, "um": 5, "sozinho": False},
    {"nome": "espada", "maos": 1, "esquerda": True, "grupos": {1}, "ha": 2, "vale": 6, "um": 3, "sozinho": False},
]
res = maos_de(P([]), armas4, [], usados4, set())
estilos = [r["estilo"] for r in res]
assert "duas armas" in estilos

# duas armas: mesmo nome, ha = usados+1 NAO permite (limite exato)
usados5 = {"espada": 1}
armas5 = [
    {"nome": "espada", "maos": 1, "esquerda": False, "grupos": {1}, "ha": 2, "vale": 10, "um": 5, "sozinho": False},
    {"nome": "espada", "maos": 1, "esquerda": True, "grupos": {1}, "ha": 2, "vale": 6, "um": 3, "sozinho": False},
]
res = maos_de(P([]), armas5, [], usados5, set())
estilos = [r["estilo"] for r in res]
assert "duas armas" not in estilos

# duas maos: arma 2-maos
armas6 = [{"nome": "espadao", "maos": 2, "esquerda": False, "grupos": {1}, "ha": 1, "vale": 15, "um": 0, "sozinho": False}]
res = maos_de(P([]), armas6, [], {}, set())
assert len(res) == 1
assert res[0]["estilo"] == "duas maos"

# de longe: arma maos==0
armas7 = [{"nome": "arco", "maos": 0, "esquerda": False, "grupos": {1}, "ha": 1, "vale": 12, "um": 0, "sozinho": False}]
res = maos_de(P([]), armas7, [], {}, set())
assert len(res) == 1
assert res[0]["estilo"] == "de longe"

# tipo filtra grupos (tipo nao esta nos grupos da arma)
armas8 = [{"nome": "espada", "maos": 1, "esquerda": False, "grupos": {2}, "ha": 1, "vale": 10, "um": 5, "sozinho": False}]
res = maos_de(P([]), armas8, [], {}, set(), tipo=1)
assert res == []

# tipo filtra grupos (tipo esta nos grupos da arma)
armas9 = [{"nome": "espada", "maos": 1, "esquerda": False, "grupos": {1, 2}, "ha": 1, "vale": 10, "um": 5, "sozinho": False}]
res = maos_de(P([]), armas9, [], {}, set(), tipo=1)
assert len(res) == 1

# limite de 4 por categoria (arma unica) durante coleta
armas10 = [
    {"nome": f"a{i}", "maos": 1, "esquerda": False, "grupos": {1}, "ha": 1, "vale": 10, "um": 5, "sozinho": False}
    for i in range(20)
]
res = maos_de(P([]), armas10, [], {}, set())
assert len([r for r in res if r["estilo"] == "arma unica"]) <= 4

# escudos: maximo 4 durante coleta
escudos2 = [
    {"nome": f"e{i}", "maos": 1, "esquerda": True, "grupos": {1}, "ha": 1, "vale": 8, "um": 0, "sozinho": False}
    for i in range(10)
]
res = maos_de(P([]), [{"nome": "espada", "maos": 1, "esquerda": False, "grupos": {1}, "ha": 1, "vale": 10, "um": 5, "sozinho": False}], escudos2, {}, set())
assert len([r for r in res if r["estilo"] == "escudo"]) <= 4

# fora filtra estilos no resultado final (fora vazio nao bloqueia)
res = maos_de(P([]), [{"nome": "espada", "maos": 1, "esquerda": False, "grupos": {1}, "ha": 1, "vale": 10, "um": 5, "sozinho": False}], [], {}, set())
estilos = [r["estilo"] for r in res]
assert "arma unica" in estilos

# fora bloqueia estilo "arma unica" no final
fora_estilo = {"arma unica"}
res = maos_de(P([]), [{"nome": "espada", "maos": 1, "esquerda": False, "grupos": {1}, "ha": 1, "vale": 10, "um": 5, "sozinho": False}], [], {}, fora_estilo)
assert res == []

# pode() retorna False quando grupos & fora
armas12 = [{"nome": "espada", "maos": 1, "esquerda": False, "grupos": {1}, "ha": 1, "vale": 10, "um": 5, "sozinho": False}]
res = maos_de(P([]), armas12, [], {}, {1})
assert res == []

# pode() retorna False quando usados >= ha
usados13 = {"espada": 1}
armas13 = [{"nome": "espada", "maos": 1, "esquerda": False, "grupos": {1}, "ha": 1, "vale": 10, "um": 5, "sozinho": False}]
res = maos_de(P([]), armas13, [], usados13, set())
assert res == []

# esquerda so entra se a["esquerda"] == True
armas14 = [
    {"nome": "espada", "maos": 1, "esquerda": False, "grupos": {1}, "ha": 1, "vale": 10, "um": 5, "sozinho": False},
    {"nome": "adaga", "maos": 1, "esquerda": False, "grupos": {1}, "ha": 1, "vale": 6, "um": 3, "sozinho": False},  # nao esquerda
]
res = maos_de(P([]), armas14, [], {}, set())
estilos = [r["estilo"] for r in res]
assert "duas armas" not in estilos  # nao tem arma esquerda

# duas armas: limite de 2 por arma principal (slice [:2] na lista filtrada)
armas15 = [
    {"nome": "espada", "maos": 1, "esquerda": False, "grupos": {1}, "ha": 1, "vale": 10, "um": 5, "sozinho": False},
] + [
    {"nome": f"adaga{i}", "maos": 1, "esquerda": True, "grupos": {1}, "ha": 1, "vale": 6, "um": 3, "sozinho": False}
    for i in range(5)
]
res = maos_de(P([]), armas15, [], {}, set())
# espada (em uma) combina com ate 2 adagas (em esquerda)
duas_espada = [r for r in res if r["estilo"] == "duas armas" and r["itens"][0]["nome"] == "espada"]
assert len(duas_espada) <= 2

# break quando coleta atinge 16 itens (4 por categoria * 4 categorias)
armas16 = [
    {"nome": f"a{i}", "maos": 1, "esquerda": False, "grupos": {1}, "ha": 1, "vale": 10, "um": 5, "sozinho": False}
    for i in range(4)
] + [
    {"nome": f"b{i}", "maos": 1, "esquerda": True, "grupos": {1}, "ha": 1, "vale": 10, "um": 5, "sozinho": False}
    for i in range(4)
] + [
    {"nome": f"c{i}", "maos": 2, "esquerda": False, "grupos": {1}, "ha": 1, "vale": 10, "um": 5, "sozinho": False}
    for i in range(4)
] + [
    {"nome": f"d{i}", "maos": 0, "esquerda": False, "grupos": {1}, "ha": 1, "vale": 10, "um": 5, "sozinho": False}
    for i in range(4)
] + [
    {"nome": "extra", "maos": 1, "esquerda": False, "grupos": {1}, "ha": 1, "vale": 10, "um": 5, "sozinho": False}
]
res = maos_de(P([]), armas16, [], {}, set())
# so 4 por categoria coletados, o extra nao entra
coletados_uma = len([r for r in res if r["estilo"] == "arma unica"])
assert coletados_uma <= 4

# duas maos: maximo 4 durante coleta
armas17 = [
    {"nome": f"c{i}", "maos": 2, "esquerda": False, "grupos": {1}, "ha": 1, "vale": 10, "um": 5, "sozinho": False}
    for i in range(10)
]
res = maos_de(P([]), armas17, [], {}, set())
assert len([r for r in res if r["estilo"] == "duas maos"]) <= 4

# de longe: maximo 4 durante coleta
armas18 = [
    {"nome": f"d{i}", "maos": 0, "esquerda": False, "grupos": {1}, "ha": 1, "vale": 10, "um": 5, "sozinho": False}
    for i in range(10)
]
res = maos_de(P([]), armas18, [], {}, set())
assert len([r for r in res if r["estilo"] == "de longe"]) <= 4

print("CERTO")

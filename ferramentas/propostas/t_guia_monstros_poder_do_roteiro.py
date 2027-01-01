from funcao import poder_do_roteiro

class MockG:
    def __init__(self, roteiros_map, nomes_map):
        self.roteiros_map = roteiros_map
        self.nomes_map = nomes_map
    def roteiro(self, b):
        return self.roteiros_map.get(b, [])
    def nome_spl(self, n):
        return self.nomes_map.get(n)

# Caso comum
g = MockG({"r1": ["p1", "p2"]}, {"p1": "Poder 1", "p2": "Poder 2"})
f = {"roteiros": ["r1"], "poderes": []}
assert poder_do_roteiro(g, f) == "`P1` Poder 1, `P2` Poder 2"

# Lista vazia
f_vazio = {"roteiros": [], "poderes": []}
assert poder_do_roteiro(g, f_vazio) == ""

# Limites: 11, 12, 13
g_lim = MockG(
    {
        "r11": [f"p{i}" for i in range(11)],
        "r12": [f"p{i}" for i in range(12, 24)],
        "r13": [f"p{i}" for i in range(24, 37)]
    },
    {f"p{i}": f"Poder {i}" for i in range(37)}
)
f_lim = {"roteiros": ["r11", "r12", "r13"], "poderes": []}
res = poder_do_roteiro(g_lim, f_lim)
assert "`P0` Poder 0" in res
assert "os 13 do roteiro `R13`" in res

# Teste poderes filtrados
f_filtro = {"roteiros": ["r1"], "poderes": ["p1"]}
assert poder_do_roteiro(g, f_filtro) == "`P2` Poder 2"

# Teste nome None
g_none = MockG({"r1": ["p1"]}, {"p1": None})
assert poder_do_roteiro(g_none, f) == "`P1` (sem nome)"

# Teste limite exato 12
g_12 = MockG({"r12": [f"p{i}" for i in range(12)]}, {f"p{i}": f"Poder {i}" for i in range(12)})
f_12 = {"roteiros": ["r12"], "poderes": []}
res_12 = poder_do_roteiro(g_12, f_12)
assert "`P0` Poder 0" in res_12
assert "`P11` Poder 11" in res_12
assert "os 12 do roteiro" not in res_12

print("CERTO")

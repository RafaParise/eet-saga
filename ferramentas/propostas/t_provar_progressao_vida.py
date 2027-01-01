from funcao import vida

class MockTab:
    def __init__(self, d=None, v_map=None, lin=None):
        self.d = d or set()
        self.v_map = v_map or {}
        self.lin = lin or []

    def v(self, key, col):
        return self.v_map.get(key)

class MockX:
    def __init__(self, tabs):
        self.tabs = tabs

    def tab(self, name):
        return self.tabs.get(name)

# Caso comum: caso[0] em HPCLASS.d, tab existe e != "*", len(caso[3]) == 1, tb existe
# tb.lin espera tuplas (indice, (v0, v1, v2))
hpclass = MockTab(d={1, 2}, v_map={1: "HP1"})
hp1 = MockTab(lin=[(0, ("1", "2", "3")), (1, ("4", "5", "6"))])
x1 = MockX({"HPCLASS": hpclass, "HP1": hp1})
assert vida(x1, [1, 0, 0, [99]], [2]) == 31

# caso[0] NAO em HPCLASS.d -> usa caso[3][0]
hpclass2 = MockTab(d={5}, v_map={5: "HP5"})
hp5 = MockTab(lin=[(0, ("10", "1", "0"))])
x2 = MockX({"HPCLASS": hpclass2, "HP5": hp5})
assert vida(x2, [9, 0, 0, [5]], [1]) == 10

# tab == "*" -> tb = None -> retorna None
hpclass3 = MockTab(d={1}, v_map={1: "*"})
x3 = MockX({"HPCLASS": hpclass3})
assert vida(x3, [1, 0, 0, [99]], [1]) is None

# tab inexistente -> tb = None -> retorna None
hpclass4 = MockTab(d={1}, v_map={1: "NAOEXISTE"})
x4 = MockX({"HPCLASS": hpclass4})
assert vida(x4, [1, 0, 0, [99]], [1]) is None

# len(caso[3]) > 1 -> retorna None
hpclass5 = MockTab(d={1}, v_map={1: "HP1"})
hp1b = MockTab(lin=[(0, ("1", "1", "1"))])
x5 = MockX({"HPCLASS": hpclass5, "HP1": hp1b})
assert vida(x5, [1, 0, 0, [99, 88]], [1]) is None

# nv[0] = 0 -> soma vazia = 0
hpclass6 = MockTab(d={1}, v_map={1: "HP1"})
hp1c = MockTab(lin=[(0, ("1", "2", "3"))])
x6 = MockX({"HPCLASS": hpclass6, "HP1": hp1c})
assert vida(x6, [1, 0, 0, [99]], [0]) == 0

# nv[0] = len(tb.lin) -> usa todas as linhas
hpclass7 = MockTab(d={1}, v_map={1: "HP1"})
hp1d = MockTab(lin=[(0, ("1", "2", "3")), (1, ("4", "5", "6"))])
x7 = MockX({"HPCLASS": hpclass7, "HP1": hp1d})
assert vida(x7, [1, 0, 0, [99]], [2]) == 31

# nv[0] > len(tb.lin) -> usa so as que ha (slice nao estora)
hpclass8 = MockTab(d={1}, v_map={1: "HP1"})
hp1e = MockTab(lin=[(0, ("1", "2", "3"))])
x8 = MockX({"HPCLASS": hpclass8, "HP1": hp1e})
assert vida(x8, [1, 0, 0, [99]], [5]) == 5

# entrada que a tabela do jogo não tem: cai com IndexError, à vista (caso[3] vazio quebra antes do if)
erro = None
try:
    hpclass9 = MockTab(d={1}, v_map={1: "HP1"})
    hp1f = MockTab(lin=[(0, ("1", "1", "1"))])
    x9 = MockX({"HPCLASS": hpclass9, "HP1": hp1f})
    vida(x9, [9, 0, 0, []], [1])
except IndexError as e:
    erro = e
assert erro is not None and type(erro) == IndexError

# entrada que a tabela do jogo não tem: cai com IndexError, à vista (nv vazio quebra antes da soma)
erro = None
try:
    hpclass10 = MockTab(d={1}, v_map={1: "HP1"})
    hp1g = MockTab(lin=[(0, ("1", "1", "1"))])
    x10 = MockX({"HPCLASS": hpclass10, "HP1": hp1g})
    vida(x10, [1, 0, 0, [99]], [])
except IndexError as e:
    erro = e
assert erro is not None and type(erro) == IndexError

# entrada que a tabela do jogo não tem: cai com IndexError, à vista (l[2] nao existe)
erro = None
try:
    hpclass11 = MockTab(d={1}, v_map={1: "HP1"})
    hp1h = MockTab(lin=[(0, ("1", "2"))])
    x11 = MockX({"HPCLASS": hpclass11, "HP1": hp1h})
    vida(x11, [1, 0, 0, [99]], [1])
except IndexError as e:
    erro = e
assert erro is not None and type(erro) == IndexError

# entrada que a tabela do jogo não tem: cai com ValueError, à vista (l[0] nao vira int)
erro = None
try:
    hpclass12 = MockTab(d={1}, v_map={1: "HP1"})
    hp1i = MockTab(lin=[(0, ("a", "2", "3"))])
    x12 = MockX({"HPCLASS": hpclass12, "HP1": hp1i})
    vida(x12, [1, 0, 0, [99]], [1])
except ValueError as e:
    erro = e
assert erro is not None and type(erro) == ValueError

print("CERTO")

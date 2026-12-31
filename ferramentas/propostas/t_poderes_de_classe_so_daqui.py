from funcao import so_daqui

class MockLer:
    def __init__(self, resultados):
        self.resultados = resultados
    def ler(self, r, tipo):
        return self.resultados.get((r, tipo), False)

class MockNomes:
    def __init__(self, valores):
        self.valores = valores
    def __getitem__(self, key):
        return self.valores
    def values(self):
        return self.valores.values()

class MockLA:
    def __init__(self, ler_resultados=None, splstate_valores=None):
        self.l = MockLer(ler_resultados or {})
        self.nomes = {"splstate": MockNomes(splstate_valores or {})}
        self.chamou_nome_de = False
    def nome_de(self, tipo, idx):
        self.chamou_nome_de = True

# Caso comum: op 172, r existe no jogo -> False (não retorna True)
la1 = MockLA({("SPWI101", "spl"): True})
assert so_daqui([None, [172, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, "SPWI101"]], la1) == False

# Caso comum: op 172, r NÃO existe no jogo -> True
la2 = MockLA({("SPWI101", "spl"): False})
assert so_daqui([None, [172, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, "SPWI101"]], la2) == True

# Limite: len(x) == 14 (um a menos que 15) -> False
assert so_daqui([None, [1,2,3,4,5,6,7,8,9,10,11,12,13,14]], MockLA()) == False

# Limite: len(x) == 15 (exato) -> prossegue
la3 = MockLA({("X", "spl"): False})
assert so_daqui([None, [172, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, "X"]], la3) == True

# Limite: len(x) == 16 (um a mais) -> prossegue
la4 = MockLA({("X", "spl"): False})
assert so_daqui([None, [172, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, "X", 0]], la4) == True

# op 206 (no grupo), r vazio -> False (curto-circuito no "r not in")
la5 = MockLA()
assert so_daqui([None, [206, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, ""]], la5) == False

# op 206, r "ele mesmo" -> False
la6 = MockLA()
assert so_daqui([None, [206, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, "ele mesmo"]], la6) == False

# op 318 (no grupo), r="ele mesmo" -> pula primeiro if, cai no segundo ramo; p2[0]=="0x112", p2[1] nao em tem -> True
la7 = MockLA({}, splstate_valores={0: "A"})
assert so_daqui([None, [318, 0, ["0x112", "X"], 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, "ele mesmo"]], la7) == True

# op 321 (no grupo), r não existe -> True
la8 = MockLA({("SPWI999", "spl"): False})
assert so_daqui([None, [321, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, "SPWI999"]], la8) == True

# op 324 (no grupo), r não existe -> True
la9 = MockLA({("SPWI999", "spl"): False})
assert so_daqui([None, [324, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, "SPWI999"]], la9) == True

# Segundo ramo: op 328, p2 NÃO em tem -> True
la10 = MockLA(splstate_valores={0: "A", 1: "B"})
assert so_daqui([None, [328, 0, "C", 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]], la10) == True

# Segundo ramo: op 328, p2 EM tem -> False
la11 = MockLA(splstate_valores={0: "A", 1: "B"})
assert so_daqui([None, [328, 0, "A", 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]], la11) == False

# Terceiro ramo: op 318, p2[0] == "0x112", p2[1] NÃO em tem -> True
la12 = MockLA(splstate_valores={0: "A"})
assert so_daqui([None, [318, 0, ["0x112", "B"], 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]], la12) == True

# Terceiro ramo: op 318, r="ele mesmo" (pula 1o if), p2[0]=="0x112", p2[1] EM tem -> False
la13 = MockLA({}, splstate_valores={0: "A"})
assert so_daqui([None, [318, 0, ["0x112", "A"], 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, "ele mesmo"]], la13) == False

# Terceiro ramo: op 324, p2[0] == "0x112", p2[1] NÃO em tem -> True
la14 = MockLA(splstate_valores={0: "A"})
assert so_daqui([None, [324, 0, ["0x112", "B"], 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]], la14) == True

# op fora dos grupos (ex: 999) -> False
la15 = MockLA(splstate_valores={0: "A"})
assert so_daqui([None, [999, 0, "X", 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]], la15) == False

print("CERTO")

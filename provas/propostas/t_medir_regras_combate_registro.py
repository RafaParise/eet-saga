from funcao import registro

# Caso comum: etapa, roll sem DamageMod, depois DamageMod na mesma etapa/classe
log1 = (
    "UVREF ETAPA COMBATE\n"
    "UVREF REG Herói: Roll: Attack 10 Defense 5 // Inimigo: Roll: Attack 8 Defense 3\n"
    "UVREF REG Herói: Roll: DamageMod 15\n"
)
quem1 = {"Herói": "Guerreiro", "Inimigo": "Orc"}
assert registro(log1, quem1) == [
    ("COMBATE", "Guerreiro", {"Attack": 10, "Defense": 5}, True, {"DamageMod": 15}),
    ("COMBATE", "Orc", {"Attack": 8, "Defense": 3}, False, {}),
]

# Lista vazia: log vazio
assert registro("", quem1) == []

# Texto vazio: quem vazio
assert registro("UVREF ETAPA X\nUVREF REG A: Roll: V 1", {}) == []

# Limite: etapa muda entre roll e damage (não casa) -> roll fica False (bool(None))
log2 = (
    "UVREF ETAPA A\n"
    "UVREF REG Herói: Roll: Attack 10\n"
    "UVREF ETAPA B\n"
    "UVREF REG Herói: Roll: DamageMod 5\n"
)
assert registro(log2, quem1) == [
    ("A", "Guerreiro", {"Attack": 10}, False, {}),
    ("B", "Guerreiro", {}, True, {"DamageMod": 5}),
]

# Limite: classe diferente na mesma etapa (não casa) -> roll fica False
log3 = (
    "UVREF ETAPA COMBATE\n"
    "UVREF REG Herói: Roll: Attack 10\n"
    "UVREF REG Outro: Roll: DamageMod 5\n"
)
quem3 = {"Herói": "Guerreiro", "Outro": "Mago"}
assert registro(log3, quem3) == [
    ("COMBATE", "Guerreiro", {"Attack": 10}, False, {}),
    ("COMBATE", "Mago", {}, True, {"DamageMod": 5}),
]

# If: nome não está em quem -> continua (ignora)
log4 = "UVREF ETAPA X\nUVREF REG Desconhecido: Roll: Attack 10\n"
assert registro(log4, quem1) == []

# If: resto não começa com "Roll:" -> continua
log5 = "UVREF ETAPA X\nUVREF REG Herói: OutraCoisa: Attack 10\n"
assert registro(log5, quem1) == []

# Else: roll sem DamageMod -> adiciona com acertou=None (vira False no return)
log6 = "UVREF ETAPA X\nUVREF REG Herói: Roll: Attack 10 Defense 5\n"
assert registro(log6, quem1) == [("X", "Guerreiro", {"Attack": 10, "Defense": 5}, False, {})]

# If DamageMod: ult encontrado (mesma etapa, mesma classe, acertou=None) -> atualiza
log7 = (
    "UVREF ETAPA X\n"
    "UVREF REG Herói: Roll: Attack 10\n"
    "UVREF REG Herói: Roll: DamageMod 7\n"
)
assert registro(log7, quem1) == [("X", "Guerreiro", {"Attack": 10}, True, {"DamageMod": 7})]

# Else DamageMod: ult NÃO encontrado -> adiciona novo com acertou=True
log8 = "UVREF ETAPA X\nUVREF REG Herói: Roll: DamageMod 9\n"
assert registro(log8, quem1) == [("X", "Guerreiro", {}, True, {"DamageMod": 9})]

# Múltiplos // na mesma linha REG -> B sem DamageMod fica False
log9 = (
    "UVREF ETAPA X\n"
    "UVREF REG A: Roll: Attack 1 // B: Roll: Attack 2 // A: Roll: DamageMod 3\n"
)
quem9 = {"A": "ClasseA", "B": "ClasseB"}
assert registro(log9, quem9) == [
    ("X", "ClasseA", {"Attack": 1}, True, {"DamageMod": 3}),
    ("X", "ClasseB", {"Attack": 2}, False, {}),
]

# Valor exato, um a menos, um a mais no parsing de números (NUM) - regex captura só a primeira letra de chaves com números
log10 = "UVREF ETAPA X\nUVREF REG Herói: Roll: V 0 V2 -1 V3 1\n"
assert registro(log10, quem1) == [("X", "Guerreiro", {"V": 3}, False, {})]

# Limpeza de ^0x... e ^- no resto
log11 = "UVREF ETAPA X\nUVREF REG Herói: Roll: Attack^0x12345678 10 ^- Defense 5\n"
assert registro(log11, quem1) == [("X", "Guerreiro", {"Attack": 10, "Defense": 5}, False, {})]

# Várias etapas, várias classes - DamageMod só casa com roll na MESMA etapa
log12 = (
    "UVREF ETAPA A\n"
    "UVREF REG Herói: Roll: Attack 1\n"
    "UVREF REG Inimigo: Roll: Attack 2\n"
    "UVREF ETAPA B\n"
    "UVREF REG Herói: Roll: DamageMod 10\n"
    "UVREF REG Inimigo: Roll: DamageMod 20\n"
)
assert registro(log12, quem1) == [
    ("A", "Guerreiro", {"Attack": 1}, False, {}),
    ("A", "Orc", {"Attack": 2}, False, {}),
    ("B", "Guerreiro", {}, True, {"DamageMod": 10}),
    ("B", "Orc", {}, True, {"DamageMod": 20}),
]

# DamageMod sem roll anterior na MESMA etapa, mas com roll em etapa anterior
log13 = (
    "UVREF ETAPA A\n"
    "UVREF REG Herói: Roll: Attack 1\n"
    "UVREF ETAPA B\n"
    "UVREF REG Herói: Roll: DamageMod 5\n"
)
assert registro(log13, quem1) == [
    ("A", "Guerreiro", {"Attack": 1}, False, {}),
    ("B", "Guerreiro", {}, True, {"DamageMod": 5}),
]

# Roll com chave que tem espaço no nome (regex [A-Z][A-Za-z ]*?)
log14 = "UVREF ETAPA X\nUVREF REG Herói: Roll: Attack Bonus 5\n"
assert registro(log14, quem1) == [("X", "Guerreiro", {"Attack Bonus": 5}, False, {})]

print("CERTO")

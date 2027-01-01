from funcao import escolher

# Caso comum: vozes fornecidas retorna apenas essas colunas
def fala_simples(ref):
    return (f"som{ref}", f"texto{ref}")

tabela_comum = {
    "I2FBARD": {1: 100, 2: 200},
    "I2MDROW": {3: 300},
    "OUTRA": {4: 400},
}
assert escolher(tabela_comum, fala_simples, ["I2FBARD"]) == [
    ("I2FBARD", 1, 100, "som100"),
    ("I2FBARD", 2, 200, "som200"),
]

# vozes vazia -> cai no else: inteiras + extras + max de minhas (prefixos válidos)
# OUTRA não tem prefixo válido, então não entra
assert escolher(tabela_comum, fala_simples, []) == [
    ("I2FBARD", 1, 100, "som100"),
    ("I2FBARD", 2, 200, "som200"),
    ("I2MDROW", 3, 300, "som300"),
]

# tabela vazia
assert escolher({}, fala_simples, []) == []
# vozes com coluna inexistente -> KeyError (comportamento atual, não testamos)

# ref < 0 é ignorado (coluna com prefixo válido para entrar em minhas)
tabela_neg = {"I2ABC": {1: -1, 2: 5}}
assert escolher(tabela_neg, fala_simples, []) == [("I2ABC", 2, 5, "som5")]

# linha 74 é ignorada (coluna com prefixo válido)
tabela_74 = {"I2ABC": {74: 10, 75: 20}}
assert escolher(tabela_74, fala_simples, []) == [("I2ABC", 75, 20, "som20")]

# minhas: prefixos I2, IW, FF, FM, FT, MF, MM, MT
tabela_prefixos = {
    "I2ABC": {1: 10},
    "IWXYZ": {2: 20},
    "FFOO": {3: 30},
    "FMBAR": {4: 40},
    "FTBAZ": {5: 50},
    "MFQUX": {6: 60},
    "MMQUX": {7: 70},
    "MTQUX": {8: 80},
    "OUTRO": {9: 90},  # prefixo OU não é válido
}
resultado = escolher(tabela_prefixos, fala_simples, [])
assert len(resultado) == 8
for r in resultado:
    assert r[0] in tabela_prefixos
    assert r[0] != "OUTRO"

# inteiras: I2FBARD e I2MDROW entram completas (não entram no max final)
tabela_inteiras = {
    "I2FBARD": {1: 10, 2: 20},
    "I2MDROW": {3: 30},
    "I2OUTRO": {4: 40},  # prefixo I2 -> entra em minhas
}
resultado = escolher(tabela_inteiras, fala_simples, [])
# inteiras: 3 itens (I2FBARD 2 + I2MDROW 1)
# extras: 0
# minhas: I2OUTRO (max) -> 1 item
assert len(resultado) == 4
assert resultado[:3] == [
    ("I2FBARD", 1, 10, "som10"),
    ("I2FBARD", 2, 20, "som20"),
    ("I2MDROW", 3, 30, "som30"),
]
assert resultado[3][0] == "I2OUTRO"

# extras: FFIGHT1 com som começando com I2V
def fala_extra(ref):
    if ref == 100:
        return ("I2VTEST", "texto")
    return ("OUTRO", "texto")

tabela_extras = {
    "FFIGHT1": {1: 100, 2: 200},
    "OUTRA": {3: 300},
}
resultado = escolher(tabela_extras, fala_extra, [])
# extras: apenas ref 100 (som I2VTEST)
# inteiras: 0
# minhas: FFIGHT1 (prefixo FF) -> max de FFIGHT1; OUTRA sem prefixo -> 0
# FFIGHT1 tem dois itens: ref 100 (som I2VTEST) e ref 200 (som OUTRO)
# max por len(texto): ambos "texto" (len 5), pega o primeiro da lista -> ref 100
# Então: extras (1) + max de FFIGHT1 (1) = 2 itens
assert len(resultado) == 2
assert resultado[0] == ("FFIGHT1", 1, 100, "I2VTEST")
assert resultado[1][0] == "FFIGHT1"
assert resultado[1][2] == 100  # max pega o primeiro em empate

# max por coluna em minhas: pega o de maior len(fala(ref)[1])
def fala_tamanho(ref):
    textos = {10: "a", 20: "abc", 30: "ab"}
    return ("som", textos[ref])

tabela_max = {"I2ABC": {1: 10, 2: 20, 3: 30}}
resultado = escolher(tabela_max, fala_tamanho, [])
# I2ABC em minhas, max len texto é ref 20 ("abc" len 3)
assert resultado == [("I2ABC", 2, 20, "som")]

# I2FBARD e I2MDROW em minhas são excluídos do max final
tabela_exclui = {
    "I2FBARD": {1: 10},
    "I2MDROW": {2: 20},
    "I2OUTRO": {3: 30},
}
resultado = escolher(tabela_exclui, fala_simples, [])
# inteiras: I2FBARD + I2MDROW = 2 itens
# minhas: I2OUTRO (I2FBARD e I2MDROW excluídos) = 1 item
assert len(resultado) == 3
assert resultado[0][0] == "I2FBARD"
assert resultado[1][0] == "I2MDROW"
assert resultado[2][0] == "I2OUTRO"

# vozes com coluna inexistente -> KeyError em todas[c] (comportamento atual)
# Não testamos erro pois a função não trata; o teste_prova.py usa cópias estragadas

# Limites: ref == 0 é válido (>= 0)
tabela_zero = {"I2ABC": {0: 100, 1: 200}}
resultado = escolher(tabela_zero, fala_simples, [])
# inteiras 0 + extras 0 + max de I2ABC (prefixo I2) = 1
assert len(resultado) == 1
assert resultado[0] == ("I2ABC", 0, 100, "som100")

# ref (strref) exato no limite: ref = -1 é ignorado, ref = 0 é válido
# t.items() -> (linha, ref). O filtro é ref >= 0.
tabela_limite = {"I2ABC": {1: -1, 2: 0}}  # linha 1 tem ref -1 (ignorado), linha 2 tem ref 0 (válido)
resultado = escolher(tabela_limite, fala_simples, [])
assert len(resultado) == 1
assert resultado[0][2] == 0

# linha exata 74 ignorada, 73 e 75 válidas
# max por coluna pega o de maior len(texto); empate pega o primeiro
tabela_linha = {"I2ABC": {73: 10, 74: 20, 75: 30}}
resultado = escolher(tabela_linha, fala_simples, [])
assert len(resultado) == 1
# textos: "texto10", "texto20", "texto30" todos len 7 -> pega o primeiro (linha 73, ref 10)
assert resultado[0][2] == 10

print("CERTO")

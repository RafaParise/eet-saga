from funcao import lancadas

# Caso comum: uma linha DIARIO com nome da equipe e magia válida (sem espaço antes do primeiro :)
assert lancadas(["DIARIO Guerreiro: Fender : alvo 1"]) == {
    "Fender": [(0, "Guerreiro", "alvo 1")],
    "Visão Verdadeira": [],
    "Teia": [],
}

# Lista vazia
assert lancadas([]) == {"Fender": [], "Visão Verdadeira": [], "Teia": []}

# Texto vazio na linha (sem DIARIO)
assert lancadas([""]) == {"Fender": [], "Visão Verdadeira": [], "Teia": []}

# Linha sem DIARIO
assert lancadas(["qualquer coisa"]) == {"Fender": [], "Visão Verdadeira": [], "Teia": []}

# DIARIO sem dois-pontos depois do nome (partition sep vazio)
assert lancadas(["DIARIO Guerreiro sem dois-pontos"]) == {"Fender": [], "Visão Verdadeira": [], "Teia": []}

# Nome não está na equipe
assert lancadas(["DIARIO Inimigo: Fender : alvo"]) == {"Fender": [], "Visão Verdadeira": [], "Teia": []}

# Nome na equipe, mas texto não começa com nenhuma magia
assert lancadas(["DIARIO Mago 1: outra coisa"]) == {"Fender": [], "Visão Verdadeira": [], "Teia": []}

# Limite: texto começa com "Fender : " e tem alvo
assert lancadas(["DIARIO Clerigo: Fender : alvo"]) == {
    "Fender": [(0, "Clerigo", "alvo")],
    "Visão Verdadeira": [],
    "Teia": [],
}

# Limite: um a menos no prefixo ("Fender :" sem espaço final) — não casa
assert lancadas(["DIARIO Clerigo: Fender :x"]) == {"Fender": [], "Visão Verdadeira": [], "Teia": []}

# Limite: um a mais no prefixo ("Fender :  " dois espaços) — CASA (startswith aceita espaço extra)
assert lancadas(["DIARIO Clerigo: Fender :  x"]) == {
    "Fender": [(0, "Clerigo", "x")],
    "Visão Verdadeira": [],
    "Teia": [],
}

# UVREF luta incrementa tempo em 2
assert lancadas(["UVREF luta", "DIARIO Paladino: Teia : presa"]) == {
    "Fender": [],
    "Visão Verdadeira": [],
    "Teia": [(2, "Paladino", "presa")],
}

# Múltiplas UVREF luta acumulam tempo
assert lancadas(["UVREF luta", "UVREF luta", "DIARIO Mago 2: Visão Verdadeira : alvo"]) == {
    "Fender": [],
    "Visão Verdadeira": [(4, "Mago 2", "alvo")],
    "Teia": [],
}

# Múltiplas magias na mesma linha — só a primeira casa (startswith)
assert lancadas(["DIARIO Guerreiro: Fender : Visão Verdadeira : extra"]) == {
    "Fender": [(0, "Guerreiro", "Visão Verdadeira : extra")],
    "Visão Verdadeira": [],
    "Teia": [],
}

# Múltiplas linhas para a mesma magia acumulam
assert lancadas([
    "DIARIO Patrulheiro: Teia : primeira",
    "DIARIO Patrulheiro: Teia : segunda",
]) == {
    "Fender": [],
    "Visão Verdadeira": [],
    "Teia": [(0, "Patrulheiro", "primeira"), (0, "Patrulheiro", "segunda")],
}

# Equipe e magias personalizadas
assert lancadas(["DIARIO X: Fogo : alvo"], equipe=("X",), magias=("Fogo",)) == {"Fogo": [(0, "X", "alvo")]}

print("CERTO")

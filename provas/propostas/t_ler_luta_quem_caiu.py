from funcao import quem_caiu

# lista vazia
assert quem_caiu([]) == {n: {"dano": 0, "caiu": None, "por": None} for n in ("Clerigo", "Guerreiro", "Patrulheiro", "Paladino", "Mago 1", "Mago 2")}

# caso comum: Clerigo sofre dano e morre
# regex precisa de pelo menos 1 char entre "dano " e " de "
linhas = [
    "UVREF luta",
    "DIARIO Clerigo: Sofreu 10 de dano fisico de Goblin",
    "UVREF luta",
    "DIARIO Clerigo: Morreu",
]
r = quem_caiu(linhas)
assert r["Clerigo"]["dano"] == 10
assert r["Clerigo"]["caiu"] == 4
assert r["Clerigo"]["por"] == "Goblin"

# limite do regex: valor exato, um a menos, um a mais no dano
linhas = [
    "UVREF luta",
    "DIARIO Guerreiro: Sofreu 1 de dano fisico de Rato",
    "DIARIO Guerreiro: Sofreu 9 de dano fisico de Rato",
    "DIARIO Guerreiro: Sofreu 10 de dano fisico de Rato",
    "DIARIO Guerreiro: Sofreu 11 de dano fisico de Rato",
]
r = quem_caiu(linhas)
assert r["Guerreiro"]["dano"] == 31  # 1+9+10+11

# limite do texto de queda: exato "Morreu", parecido nao conta
linhas = [
    "UVREF luta",
    "DIARIO Patrulheiro: Morreu",
    "DIARIO Patrulheiro: Morreuu",
    "DIARIO Patrulheiro: morreu",
]
r = quem_caiu(linhas)
assert r["Patrulheiro"]["caiu"] == 2
assert r["Patrulheiro"]["por"] is None

# UVREF luta incrementa tempo em 2
linhas = [
    "UVREF luta",
    "UVREF luta",
    "DIARIO Paladino: Sofreu 5 de dano fisico de Orc",
    "UVREF luta",
    "DIARIO Paladino: Morreu",
]
r = quem_caiu(linhas)
assert r["Paladino"]["caiu"] == 6  # 2+2+2

# personagem fora da equipe e ignorado
linhas = [
    "UVREF luta",
    "DIARIO Inimigo: Sofreu 50 de dano fisico de Heroi",
    "DIARIO Inimigo: Morreu",
]
r = quem_caiu(linhas)
assert r["Clerigo"]["dano"] == 0
assert r["Clerigo"]["caiu"] is None

# ja caiu: ignora linhas posteriores
linhas = [
    "UVREF luta",
    "DIARIO Mago 1: Sofreu 5 de dano fisico de Lobo",
    "DIARIO Mago 1: Morreu",
    "DIARIO Mago 1: Sofreu 100 de dano fisico de Dragao",
    "DIARIO Mago 1: Morreu",
]
r = quem_caiu(linhas)
assert r["Mago 1"]["dano"] == 5
assert r["Mago 1"]["caiu"] == 2
assert r["Mago 1"]["por"] == "Lobo"

# multiplo personagens, cada um com seu ultimo agressor
linhas = [
    "UVREF luta",
    "DIARIO Mago 1: Sofreu 3 de dano fisico de Esqueleto",
    "DIARIO Mago 2: Sofreu 7 de dano fisico de Zumbi",
    "UVREF luta",
    "DIARIO Mago 1: Morreu",
    "DIARIO Mago 2: Morreu",
]
r = quem_caiu(linhas)
assert r["Mago 1"]["por"] == "Esqueleto"
assert r["Mago 2"]["por"] == "Zumbi"

# texto vazio na linha DIARIO (sem dois pontos)
linhas = [
    "UVREF luta",
    "DIARIO Clerigo: ",
]
r = quem_caiu(linhas)
assert r["Clerigo"]["dano"] == 0
assert r["Clerigo"]["caiu"] is None

# Sofre (sem u) tambem casa
linhas = [
    "UVREF luta",
    "DIARIO Mago 2: Sofre 8 de dano magico de Fantasma",
]
r = quem_caiu(linhas)
assert r["Mago 2"]["dano"] == 8
assert r["Mago 2"]["por"] is None  # por so e preenchido ao morrer

print("CERTO")

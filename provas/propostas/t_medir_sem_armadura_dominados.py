from funcao import dominados

# caso comum: guerreiro domina dois, um empata (nao entra), um vence em um olho (nao entra)
linhas = {
    "guerreiro": (10, 5, 3, 8, 4, 2),
    "orc": (8, 4, 4, 6, 3, 1),        # todos <=, pelo menos um <
    "goblin": (5, 3, 5, 4, 2, 1),     # todos <=, pelo menos um <
    "mago": (10, 5, 3, 8, 4, 2),      # igual ao guerreiro -> nao entra
    "dragao": (12, 6, 2, 9, 5, 3),    # vence em dano -> nao entra
}
assert dominados(linhas) == ["orc", "goblin"]

# lista vazia
assert dominados({}) == []

# guerreiro ausente
assert dominados({"ladrao": (5, 3, 4, 5, 2, 1)}) == []

# limite exato em cada olho (igual ao guerreiro -> nao entra)
g = (10, 5, 3, 8, 4, 2)
assert dominados({"guerreiro": g, "clone": g}) == []

# um a menos em dano (entra)
assert dominados({"guerreiro": g, "fraco_dano": (9, 5, 3, 8, 4, 2)}) == ["fraco_dano"]
# um a mais em dano (nao entra)
assert dominados({"guerreiro": g, "forte_dano": (11, 5, 3, 8, 4, 2)}) == []

# um a menos em rodadas (entra)
assert dominados({"guerreiro": g, "fraco_rod": (10, 4, 3, 8, 4, 2)}) == ["fraco_rod"]
# um a mais em rodadas (nao entra)
assert dominados({"guerreiro": g, "forte_rod": (10, 6, 3, 8, 4, 2)}) == []

# salvaguardas: menor e melhor -> olho usa -salvaguardas
# um a menos em salvaguardas (valor 2 -> -2 > -3, entao vence -> nao entra)
assert dominados({"guerreiro": g, "melhor_salva": (10, 5, 2, 8, 4, 2)}) == []
# um a mais em salvaguardas (valor 4 -> -4 < -3, entra)
assert dominados({"guerreiro": g, "pior_salva": (10, 5, 4, 8, 4, 2)}) == ["pior_salva"]

# resistencia a magia: um a menos (entra), um a mais (nao entra)
assert dominados({"guerreiro": g, "fraco_res": (10, 5, 3, 7, 4, 2)}) == ["fraco_res"]
assert dominados({"guerreiro": g, "forte_res": (10, 5, 3, 9, 4, 2)}) == []

# magias: um a menos (entra), um a mais (nao entra)
assert dominados({"guerreiro": g, "fraco_mag": (10, 5, 3, 8, 3, 2)}) == ["fraco_mag"]
assert dominados({"guerreiro": g, "forte_mag": (10, 5, 3, 8, 5, 2)}) == []

# poderes: um a menos (entra), um a mais (nao entra)
assert dominados({"guerreiro": g, "fraco_pod": (10, 5, 3, 8, 4, 1)}) == ["fraco_pod"]
assert dominados({"guerreiro": g, "forte_pod": (10, 5, 3, 8, 4, 3)}) == []

# multiplo dominados, ordem de iteracao do dict (Python 3.7+ mantem insercao)
linhas2 = {
    "guerreiro": (10, 5, 3, 8, 4, 2),
    "a": (9, 4, 4, 7, 3, 1),
    "b": (8, 3, 5, 6, 2, 1),
    "c": (10, 5, 3, 8, 4, 2),
}
assert dominados(linhas2) == ["a", "b"]

print("CERTO")

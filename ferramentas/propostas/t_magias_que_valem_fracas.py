from funcao import fracas

# ms: {magia: {nivel: ({chave_dano: {"força": int, "já": int}}, {"vezes": int, "já": int, "área": bool, "alcance": int})}}
# chave_dano = (tipo, k1, k2, k3) onde tipo in ("dano", "arma criada"), k1 in (0, 3), k3 == False
# m: {magia: (circulo, tipo, ...)}

# 1. ms vazio -> lista vazia
assert fracas({}, {}, 1) == []

# 2. magia sem dano no nivel -> nao entra em d
ms1 = {"Fogo": {1: ({('dano', 0, 0, False): {'força': 10, 'já': 5}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})}}
assert fracas(ms1, {"Fogo": (1, "evocação")}, 2) == []

# 3. magia com dano, sem rival mesmo circulo/tipo
ms2 = {"Fogo": {1: ({('dano', 0, 0, False): {'força': 10, 'já': 5}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})}}
assert fracas(ms2, {"Fogo": (1, "evocação")}, 1) == []

# 4. rival mesmo circulo/tipo, mas v >= 0.75*w (nao passa com folga)
# v=10, w=12 -> 10 < 9? falso
ms3 = {
    "Fogo": {1: ({('dano', 0, 0, False): {'força': 10, 'já': 5}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})},
    "Gelo": {1: ({('dano', 0, 0, False): {'força': 12, 'já': 6}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})},
}
assert fracas(ms3, {"Fogo": (1, "evocação"), "Gelo": (1, "evocação")}, 1) == []

# 5. rival mesmo circulo/tipo, v < 0.75*w, mas z < ja (perde na 1a rodada)
# v=10, w=15 -> 10 < 11.25 verdadeiro; z=4, ja=5 -> 4 >= 5 falso
ms4 = {
    "Fogo": {1: ({('dano', 0, 0, False): {'força': 10, 'já': 5}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})},
    "Gelo": {1: ({('dano', 0, 0, False): {'força': 15, 'já': 4}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})},
}
assert fracas(ms4, {"Fogo": (1, "evocação"), "Gelo": (1, "evocação")}, 1) == []

# 6. caso comum: rival mais forte, passa com folga, nao perde na 1a rodada
# v=10, w=15 -> 10 < 11.25; z=6, ja=5 -> 6 >= 5
ms5 = {
    "Fogo": {1: ({('dano', 0, 0, False): {'força': 10, 'já': 5}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})},
    "Gelo": {1: ({('dano', 0, 0, False): {'força': 15, 'já': 6}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})},
}
assert fracas(ms5, {"Fogo": (1, "evocação"), "Gelo": (1, "evocação")}, 1) == [("Fogo", 10, "Gelo", 15)]

# 7. limite exato: v == 0.75*w -> nao entra (precisa ser estritamente menor)
# v=9, w=12 -> 9 < 9? falso
ms6 = {
    "Fogo": {1: ({('dano', 0, 0, False): {'força': 9, 'já': 5}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})},
    "Gelo": {1: ({('dano', 0, 0, False): {'força': 12, 'já': 6}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})},
}
assert fracas(ms6, {"Fogo": (1, "evocação"), "Gelo": (1, "evocação")}, 1) == []

# 8. limite: v == 0.75*w - 1 -> entra
# v=8, w=12 -> 8 < 9 verdadeiro
ms7 = {
    "Fogo": {1: ({('dano', 0, 0, False): {'força': 8, 'já': 5}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})},
    "Gelo": {1: ({('dano', 0, 0, False): {'força': 12, 'já': 6}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})},
}
assert fracas(ms7, {"Fogo": (1, "evocação"), "Gelo": (1, "evocação")}, 1) == [("Fogo", 8, "Gelo", 12)]

# 9. limite: z == ja -> entra (>=)
ms8 = {
    "Fogo": {1: ({('dano', 0, 0, False): {'força': 10, 'já': 5}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})},
    "Gelo": {1: ({('dano', 0, 0, False): {'força': 15, 'já': 5}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})},
}
assert fracas(ms8, {"Fogo": (1, "evocação"), "Gelo": (1, "evocação")}, 1) == [("Fogo", 10, "Gelo", 15)]

# 10. limite: z == ja - 1 -> nao entra
ms9 = {
    "Fogo": {1: ({('dano', 0, 0, False): {'força': 10, 'já': 5}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})},
    "Gelo": {1: ({('dano', 0, 0, False): {'força': 15, 'já': 4}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})},
}
assert fracas(ms9, {"Fogo": (1, "evocação"), "Gelo": (1, "evocação")}, 1) == []

# 11. multiplo rivais: pega o max (mais forte)
ms10 = {
    "Fogo": {1: ({('dano', 0, 0, False): {'força': 10, 'já': 5}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})},
    "Gelo": {1: ({('dano', 0, 0, False): {'força': 15, 'já': 6}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})},
    "Raio": {1: ({('dano', 0, 0, False): {'força': 20, 'já': 7}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})},
}
assert fracas(ms10, {"Fogo": (1, "evocação"), "Gelo": (1, "evocação"), "Raio": (1, "evocação")}, 1) == [("Fogo", 10, "Raio", 20)]

# 12. tipos diferentes (area vs toque vs longe) -> nao compara
ms11 = {
    "Fogo": {1: ({('dano', 0, 0, False): {'força': 10, 'já': 5}}, {'vezes': 1, 'já': 1, 'área': True, 'alcance': 10})},
    "Gelo": {1: ({('dano', 0, 0, False): {'força': 15, 'já': 6}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})},
}
assert fracas(ms11, {"Fogo": (1, "evocação"), "Gelo": (1, "evocação")}, 1) == []

# 13. circulos diferentes -> nao compara
ms12 = {
    "Fogo": {1: ({('dano', 0, 0, False): {'força': 10, 'já': 5}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})},
    "Gelo": {1: ({('dano', 0, 0, False): {'força': 15, 'já': 6}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})},
}
assert fracas(ms12, {"Fogo": (1, "evocação"), "Gelo": (2, "evocação")}, 1) == []

# 14. arma criada conta como toque (alcance <= 5 ou arma criada)
ms13 = {
    "Fogo": {1: ({('arma criada', 0, 0, False): {'força': 10, 'já': 5}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 30})},
    "Gelo": {1: ({('dano', 0, 0, False): {'força': 15, 'já': 6}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})},
}
# Fogo tem "arma criada" -> jeito "toque"; Gelo alcance 10 -> jeito "longe"; tipos diferentes
assert fracas(ms13, {"Fogo": (1, "evocação"), "Gelo": (1, "evocação")}, 1) == []

# 15. multiplo golpes (dano 0 e 3) somados
ms14 = {
    "Fogo": {1: ({('dano', 0, 0, False): {'força': 5, 'já': 2}, ('dano', 3, 0, False): {'força': 5, 'já': 3}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})},
    "Gelo": {1: ({('dano', 0, 0, False): {'força': 15, 'já': 6}}, {'vezes': 1, 'já': 1, 'área': False, 'alcance': 10})},
}
# v = (5+5)*1 = 10, ja = (2+3)*1 = 5
assert fracas(ms14, {"Fogo": (1, "evocação"), "Gelo": (1, "evocação")}, 1) == [("Fogo", 10, "Gelo", 15)]

print("CERTO")

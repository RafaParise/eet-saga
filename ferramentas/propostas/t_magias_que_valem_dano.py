from funcao import dano

# Caso comum: magia com dano normal, alcance > 5, sem área
ms1 = {
    "bola_de_fogo": {
        3: (
            {("dano", 0, 0, False): {"força": 10, "já": 2}},
            {"vezes": 2, "já": 1, "área": False, "alcance": 10}
        )
    }
}
assert dano(ms1, 3) == {"bola_de_fogo": (20, 2, "longe")}

# Limite alcance == 5 -> toque
ms2 = {
    "choque": {
        1: (
            {("dano", 0, 0, False): {"força": 5, "já": 1}},
            {"vezes": 1, "já": 1, "área": False, "alcance": 5}
        )
    }
}
assert dano(ms2, 1) == {"choque": (5, 1, "toque")}

# Limite alcance == 4 -> toque (um a menos)
ms3 = {
    "toque_gélido": {
        1: (
            {("dano", 0, 0, False): {"força": 3, "já": 0}},
            {"vezes": 1, "já": 1, "área": False, "alcance": 4}
        )
    }
}
assert dano(ms3, 1) == {"toque_gélido": (3, 0, "toque")}

# Limite alcance == 6 -> longe (um a mais)
ms4 = {
    "seta_ácida": {
        1: (
            {("dano", 0, 0, False): {"força": 4, "já": 1}},
            {"vezes": 1, "já": 1, "área": False, "alcance": 6}
        )
    }
}
assert dano(ms4, 1) == {"seta_ácida": (4, 1, "longe")}

# Área True -> "área"
ms5 = {
    "explosão": {
        2: (
            {("dano", 3, 0, False): {"força": 8, "já": 3}},
            {"vezes": 1, "já": 2, "área": True, "alcance": 20}
        )
    }
}
assert dano(ms5, 2) == {"explosão": (8, 6, "área")}

# Arma criada -> toque (mesmo com alcance > 5)
ms6 = {
    "espada_mágica": {
        4: (
            {("arma criada", 0, 0, False): {"força": 12, "já": 2}},
            {"vezes": 3, "já": 1, "área": False, "alcance": 30}
        )
    }
}
assert dano(ms6, 4) == {"espada_mágica": (36, 2, "toque")}

# k[1] == 3 (limite superior) entra
ms7 = {
    "raio": {
        3: (
            {("dano", 3, 0, False): {"força": 6, "já": 1}},
            {"vezes": 2, "já": 1, "área": False, "alcance": 15}
        )
    }
}
assert dano(ms7, 3) == {"raio": (12, 1, "longe")}

# k[1] == 2 (um a menos do limite 3) NÃO entra
ms8 = {
    "fora": {
        1: (
            {("dano", 2, 0, False): {"força": 100, "já": 100}},
            {"vezes": 1, "já": 1, "área": False, "alcance": 10}
        )
    }
}
assert dano(ms8, 1) == {}

# k[3] == True (filtro not k[3] falha) NÃO entra
ms9 = {
    "bloqueado": {
        1: (
            {("dano", 0, 0, True): {"força": 50, "já": 50}},
            {"vezes": 1, "já": 1, "área": False, "alcance": 10}
        )
    }
}
assert dano(ms9, 1) == {}

# k[0] == "cura" (não é "dano" nem "arma criada") NÃO entra
ms10 = {
    "cura": {
        1: (
            {("cura", 0, 0, False): {"força": 20, "já": 5}},
            {"vezes": 1, "já": 1, "área": False, "alcance": 5}
        )
    }
}
assert dano(ms10, 1) == {}

# v == 0 (força 0) -> não entra no out
ms11 = {
    "fraco": {
        1: (
            {("dano", 0, 0, False): {"força": 0, "já": 10}},
            {"vezes": 5, "já": 1, "área": False, "alcance": 10}
        )
    }
}
assert dano(ms11, 1) == {}

# ms vazio -> {}
assert dano({}, 1) == {}

# Nível inexistente na magia -> {}
ms12 = {
    "fogo": {
        1: (
            {("dano", 0, 0, False): {"força": 5, "já": 1}},
            {"vezes": 1, "já": 1, "área": False, "alcance": 10}
        )
    }
}
assert dano(ms12, 9) == {}

# Múltiplas magias, uma entra outra não
ms13 = {
    "entra": {
        1: (
            {("dano", 0, 0, False): {"força": 7, "já": 2}},
            {"vezes": 1, "já": 1, "área": False, "alcance": 10}
        )
    },
    "sai": {
        1: (
            {("cura", 0, 0, False): {"força": 7, "já": 2}},
            {"vezes": 1, "já": 1, "área": False, "alcance": 10}
        )
    }
}
assert dano(ms13, 1) == {"entra": (7, 2, "longe")}

# u.get("já", 1) default 1 quando não tem chave "já"
ms14 = {
    "sem_ja": {
        1: (
            {("dano", 0, 0, False): {"força": 4, "já": 3}},
            {"vezes": 2, "área": False, "alcance": 10}
        )
    }
}
assert dano(ms14, 1) == {"sem_ja": (8, 3, "longe")}

print("CERTO")

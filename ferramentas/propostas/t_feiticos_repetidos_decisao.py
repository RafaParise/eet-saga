from funcao import decisao


class B:
    def __init__(self, nomes):
        self._nomes = set(nomes)

    def nome(self, n):
        return n in self._nomes


# Caso comum: proprio com resto vazio -> fica
m = {"nome_proprio": {"A": "motivoA"}}
assert decisao(["A"], m, B([]), {}) == "fica: motivoA"

# Proprio com 1 resto -> fica (len(resto)=1 < 2)
assert decisao(["A", "X"], m, B([]), {}) == "fica: motivoA"

# Proprio com 2 resto -> nao fica (len(resto)=2 nao < 2), segue para familias/juntar/grupos -> None
assert decisao(["A", "X", "Y"], m, B([]), {}) is None

# Proprio vazio, grupo vai para familias
m2 = {"nome_proprio": {}, "familias": [{"padrao": "^F", "so_com": "1", "junta": True}]}
assert decisao(["F1", "F2"], m2, B([]), {}) == "junta: F1"

# Familia: padrao falha em um -> nao entra
m2b = {"nome_proprio": {}, "familias": [{"padrao": "^F", "so_com": "1", "junta": True}]}
assert decisao(["F1", "G2"], m2b, B([]), {}) is None

# Familia: so_com falha (nenhum casa) -> nao entra
m3 = {"nome_proprio": {}, "familias": [{"padrao": "^F", "so_com": "Z", "junta": True}]}
assert decisao(["F1", "F2"], m3, B([]), {}) is None

# Familia: sem_nome True e b.nome True -> nao entra (not any)
m4 = {"nome_proprio": {}, "familias": [{"padrao": "^F", "so_com": "1", "sem_nome": True, "junta": True}]}
assert decisao(["F1"], m4, B(["F1"]), {}) is None

# Familia: sem_nome True e b.nome False -> entra
assert decisao(["F1"], m4, B([]), {}) == "junta: F1"

# Familia: barra_a_si True e usa tem ("barra", n) para todos -> entra
m5 = {"nome_proprio": {}, "familias": [{"padrao": "^F", "so_com": "1", "barra_a_si": True, "junta": True}]}
assert decisao(["F1", "F2"], m5, B([]), {"F1": [("barra", "F1")], "F2": [("barra", "F2")]}) == "junta: F1"

# Familia: barra_a_si True mas usa falta para um -> nao entra
assert decisao(["F1", "F2"], m5, B([]), {"F1": [("barra", "F1")]}) is None

# Familia: junta False -> fica: motivo
m6 = {"nome_proprio": {}, "familias": [{"padrao": "^F", "so_com": "1", "motivo": "motivoF", "junta": False}]}
assert decisao(["F1", "F2"], m6, B([]), {}) == "fica: motivoF"

# Juntar: grupo subconjunto de {q, *saem} -> junta: q
m7 = {"nome_proprio": {}, "familias": [], "juntar": [("Q", "S1", "S2")]}
assert decisao(["Q", "S1"], m7, B([]), {}) == "junta: Q"

# Juntar: grupo nao subconjunto -> nao entra
assert decisao(["Q", "X"], m7, B([]), {}) is None

# Grupos: grupo subconjunto de k.split(",") -> fica: v
m8 = {"nome_proprio": {}, "familias": [], "juntar": [], "grupos": {"A,B,C": "motivoG"}}
assert decisao(["A", "B"], m8, B([]), {}) == "fica: motivoG"

# Grupos: grupo nao subconjunto -> None
assert decisao(["A", "X"], m8, B([]), {}) is None

# Vazio: grupo vazio -> None (proprios vazio, resto vazio, len(resto)=0 < 2 mas proprios falsy)
assert decisao([], {}, B([]), {}) is None

# m vazio -> None
assert decisao(["X"], {}, B([]), {}) is None

print("CERTO")

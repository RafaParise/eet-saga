import provar_conversa_familiar as p


def test_so_vale_na_mochila_de_quem_falou():
    s = {"solto": (True, []), "falou": (False, [1]), "falou2": (False, [1])}
    assert p.comparar(s) == [] and p.comparar(s | {"falou": (True, [])}) == []
    assert p.comparar(s | {"falou": (False, [0])}) and p.comparar(s | {"falou": (False, [])})
    assert p.comparar({"solto": (True, []), "falou": (True, []), "falou2": (True, [])})
    assert p.comparar(s | {"solto": (False, [])})[0].startswith("SEM PROVA")

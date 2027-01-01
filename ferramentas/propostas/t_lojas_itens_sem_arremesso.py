from funcao import sem_arremesso

# Caso comum: loja tipo 0 vende, tem itens, falta alguns COMUNS (retorna VALORES de COMUNS)
itens = {
    "dagg05": {"cat": 0x0F}, "ax1h04": {"cat": 0x10}, "bdhamm03": {"cat": 0x11}, "sper04": {"cat": 0x12},
    "espada": {"cat": 0x13}, "arco": {"cat": 0x39}, "cajado": {"cat": 0x45},
}
lojas = {
    "loja1": {"tipo": 0, "nome": "Armadaria", "itens": [("dagg05", 1, 10), ("espada", 1, 50)]},
}
assert sem_arremesso(itens, lojas, lambda n: True) == [("loja1", "Armadaria", ["machado", "martelo", "lanca"])]

# Loja tipo 1 (taverna) COM interseção com armas -> entra
lojas_t1 = {
    "taverna": {"tipo": 1, "nome": "Copo Cheio", "itens": [("dagg05", 1, 10), ("espada", 1, 50)]},
}
assert sem_arremesso(itens, lojas_t1, lambda n: True) == [("taverna", "Copo Cheio", ["machado", "martelo", "lanca"])]

# Loja tipo 2 (estalagem) COM interseção com armas -> entra
lojas_t2 = {
    "estalagem": {"tipo": 2, "nome": "Descanso", "itens": [("ax1h04", 1, 10), ("arco", 1, 50)]},
}
assert sem_arremesso(itens, lojas_t2, lambda n: True) == [("estalagem", "Descanso", ["adaga", "martelo", "lanca"])]

# Loja tipo 1 SEM interseção com armas -> NÃO entra (tem & armas vazio)
lojas_t1_sem = {
    "taverna2": {"tipo": 1, "nome": "Secco", "itens": [("pocao", 1, 10), ("comida", 1, 5)]},
}
assert sem_arremesso(itens, lojas_t1_sem, lambda n: True) == []

# vende() retorna False -> NÃO entra
assert sem_arremesso(itens, lojas, lambda n: False) == []

# Loja com tem vazio -> NÃO entra
lojas_vazia = {"vazia": {"tipo": 0, "nome": "Vazia", "itens": []}}
assert sem_arremesso(itens, lojas_vazia, lambda n: True) == []

# Loja tipo 0, tem itens, mas TODOS COMUNS presentes -> falta vazio -> NÃO entra
lojas_completa = {"completa": {"tipo": 0, "nome": "Completa", "itens": [("dagg05", 1, 10), ("ax1h04", 1, 10), ("bdhamm03", 1, 10), ("sper04", 1, 10)]}}
assert sem_arremesso(itens, lojas_completa, lambda n: True) == []

# Limite cat 0x0F (15) -> É arma
itens_limite = {"dagg05": {"cat": 0x0F}, "ax1h04": {"cat": 0x10}, "bdhamm03": {"cat": 0x11}, "sper04": {"cat": 0x12}, "limite": {"cat": 0x0F}}
lojas_lim = {"l1": {"tipo": 0, "nome": "L", "itens": [("dagg05", 1, 10)]}}
assert sem_arremesso(itens_limite, lojas_lim, lambda n: True) == [("l1", "L", ["machado", "martelo", "lanca"])]

# Limite cat 0x1E (30) -> É arma
itens_limite2 = {"dagg05": {"cat": 0x0F}, "ax1h04": {"cat": 0x10}, "bdhamm03": {"cat": 0x11}, "sper04": {"cat": 0x12}, "limite2": {"cat": 0x1E}}
assert sem_arremesso(itens_limite2, lojas_lim, lambda n: True) == [("l1", "L", ["machado", "martelo", "lanca"])]

# Limite cat 0x1C (28) -> NÃO é arma (exceção)
itens_exc = {"dagg05": {"cat": 0x0F}, "ax1h04": {"cat": 0x10}, "bdhamm03": {"cat": 0x11}, "sper04": {"cat": 0x12}, "exc": {"cat": 0x1C}}
assert sem_arremesso(itens_exc, lojas_lim, lambda n: True) == [("l1", "L", ["machado", "martelo", "lanca"])]

# Limite cat 0x39 (57) -> É arma
itens_39 = {"dagg05": {"cat": 0x0F}, "ax1h04": {"cat": 0x10}, "bdhamm03": {"cat": 0x11}, "sper04": {"cat": 0x12}, "arco": {"cat": 0x39}}
assert sem_arremesso(itens_39, lojas_lim, lambda n: True) == [("l1", "L", ["machado", "martelo", "lanca"])]

# Limite cat 0x45 (69) -> É arma
itens_45 = {"dagg05": {"cat": 0x0F}, "ax1h04": {"cat": 0x10}, "bdhamm03": {"cat": 0x11}, "sper04": {"cat": 0x12}, "cajado": {"cat": 0x45}}
assert sem_arremesso(itens_45, lojas_lim, lambda n: True) == [("l1", "L", ["machado", "martelo", "lanca"])]

# Um a menos que 0x0F (0x0E = 14) -> NÃO é arma
itens_menos = {"dagg05": {"cat": 0x0F}, "ax1h04": {"cat": 0x10}, "bdhamm03": {"cat": 0x11}, "sper04": {"cat": 0x12}, "nao_arma": {"cat": 0x0E}}
assert sem_arremesso(itens_menos, lojas_lim, lambda n: True) == [("l1", "L", ["machado", "martelo", "lanca"])]

# Um a mais que 0x1E (0x1F = 31) -> NÃO é arma
itens_mais = {"dagg05": {"cat": 0x0F}, "ax1h04": {"cat": 0x10}, "bdhamm03": {"cat": 0x11}, "sper04": {"cat": 0x12}, "nao_arma2": {"cat": 0x1F}}
assert sem_arremesso(itens_mais, lojas_lim, lambda n: True) == [("l1", "L", ["machado", "martelo", "lanca"])]

# itens vazio -> armas vazio -> taverna/estalagem nunca entram
lojas_t1_vazio = {"taverna3": {"tipo": 1, "nome": "T", "itens": [("dagg05", 1, 10)]}}
assert sem_arremesso({}, lojas_t1_vazio, lambda n: True) == []

# lojas vazio -> retorna lista vazia
assert sem_arremesso(itens, {}, lambda n: True) == []

print("CERTO")

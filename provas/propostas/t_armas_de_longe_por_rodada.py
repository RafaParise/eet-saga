from funcao import por_rodada, ataques_da_tabela, chance

SEMPRE_ACERTA = 32767

t = {
    "esp": [(0, 0), (1, 2), (2, 3)],
    "forca": {
        10: (0, 0),
        18: (1, 2),
        19: (3, 7),
    },
    "exc": {
        0: (0, 0),
        50: (1, 3),
        100: (2, 4),
    },
    "atk": [list(range(50)), list(range(50)), list(range(50))],
    "thac0": [20, 19, 18, 17, 16, 15, 14, 13, 12, 11],
    "des": {
        10: (0, 0),
        18: (0, -2),
    },
}

arma = {"ataques": 1, "mais": 0, "dano": 0, "acerto": 0}
tiro = {"dado": 6, "bonus": 0, "fere": "corte", "forca_dano": True, "forca_acerto": True, "acerto": 0, "extra": 0}
municao = {"dado": 4, "bonus": 1, "fere": "perfuracao", "forca_dano": False, "forca_acerto": False, "acerto": 0, "extra": 2, "fixo": 3}
ficha = (10, 0, 10)
alvo = {"res": {"corte": 0, "perfuracao": 25}, "ca": 10}

# Caso comum: tudo preenchido, fo != 18, sem SEMPRE_ACERTA, com municao
r = por_rodada(arma, tiro, municao, 1, 0, t, ficha, alvo)
assert r == (7.3, 1, 0.55, 10.2)

# Lista vazia em partes: municao = None (arremesso)
r = por_rodada(arma, tiro, None, 1, 0, t, ficha, alvo)
assert r == (3.3, 1, 0.55, 6.0)

# Limite ataques_da_tabela: v = 0 (positivo)
assert ataques_da_tabela(0) == 0
# Limite ataques_da_tabela: v = -1 (metade)
assert ataques_da_tabela(-1) == 0.5
# Limite ataques_da_tabela: v = -2 (negativo normal)
assert ataques_da_tabela(-2) == 1.5
# Limite ataques_da_tabela: v = 1 (positivo)
assert ataques_da_tabela(1) == 1

# Limite chance: thac0 - ca = 1 -> 19/20 = 0.95
assert chance(20, 19) == 0.95
# Limite chance: thac0 - ca = 19 -> 2/20 = 0.1
assert chance(20, 1) == 0.1
# Limite chance: thac0 - ca = 20 -> 1/20 = 0.05
assert chance(20, 0) == 0.05
# Limite chance: thac0 - ca = 0 -> 19/20 = 0.95
assert chance(10, 10) == 0.95
# Limite chance: thac0 - ca = -1 -> 19/20 = 0.95
assert chance(9, 10) == 0.95

# If fo == 18: adiciona bonus excepcional
ficha18 = (18, 50, 10)
r = por_rodada(arma, tiro, municao, 1, 0, t, ficha18, alvo)
assert r[3] == 14.0  # dano do golpe inclui f_dano + exc

# If forca_dano False: nao adiciona f_dano (mas f_dano=0 para fo=10, entao mesmo resultado)
tiro_sem_forca = {**tiro, "forca_dano": False}
r = por_rodada(arma, tiro_sem_forca, municao, 1, 0, t, ficha, alvo)
assert r[3] == 10.2  # f_dano=0 para fo=10

# If forca_acerto False: nao subtrai f_hit do thac0 (mas f_hit=0 para fo=10)
tiro_sem_forca_acerto = {**tiro, "forca_acerto": False}
r = por_rodada(arma, tiro_sem_forca_acerto, municao, 1, 0, t, ficha, alvo)
assert r[2] == 0.55  # f_hit=0 para fo=10

# If SEMPRE_ACERTA em partes: chance = 0.95
tiro_sempre = {**tiro, "acerto": SEMPRE_ACERTA}
r = por_rodada(arma, tiro_sempre, municao, 1, 0, t, ficha, alvo)
assert r[2] == 0.95

# Limite nivel em atk: nivel alto -> min(nivel, 50) - 1
r = por_rodada(arma, tiro, municao, 100, 0, t, ficha, alvo)
assert r[1] == 5  # ataques limitados a 5

# Limite ataques: min(5, ...) -> 5
arma5 = {"ataques": 3, "mais": 2, "dano": 0, "acerto": 0}
r = por_rodada(arma5, tiro, municao, 10, 0, t, ficha, alvo)
assert r[1] == 5

# Resistencia 100%: dano vira 0 + extra
alvo100 = {"res": {"corte": 0, "perfuracao": 100}, "ca": 10}
r = por_rodada(arma, tiro, municao, 1, 0, t, ficha, alvo100)
assert r[3] == 2.0  # so extra da municao

# Dano negativo vira 0 antes da resistencia
tiro_neg = {**tiro, "dado": -10, "bonus": -5}
arma_neg = {**arma, "dano": -20}
r = por_rodada(arma_neg, tiro_neg, municao, 1, 0, t, ficha, alvo)
assert r[3] == 2.0  # max(0, negativo) = 0, * resistencia + extra = 2

print("CERTO")

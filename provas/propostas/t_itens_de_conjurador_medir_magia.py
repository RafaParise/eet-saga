from funcao import medir_magia

# sabedoria simplificada: chave = sabedoria, valor = lista de extras por nivel (1..9)
SAB = {
    10: [], 11: [], 12: [1], 13: [1], 14: [1, 1], 15: [1, 1],
    16: [1, 1, 1], 17: [1, 1, 1], 18: [1, 1, 1, 1], 19: [1, 1, 1, 1],
    20: [2, 1, 1, 1, 1], 21: [2, 1, 1, 1, 1], 22: [2, 2, 1, 1, 1, 1],
    23: [2, 2, 1, 1, 1, 1], 24: [2, 2, 2, 1, 1, 1, 1], 25: [2, 2, 2, 1, 1, 1, 1],
}

# base de magias por nivel (1..9) para mago nivel 5
BASE_MAGO_5 = [4, 3, 2, 1, 0, 0, 0, 0, 0]
# tempos de conjuracao por nivel: lista de listas (valores em segmentos)
TEMPOS = [
    [1, 1], [2, 2], [3, 3], [4, 4], [5, 5], [6, 6], [7, 7], [8, 8], [9, 9]
]

# x vazio (sem efeitos) para mago
X_VAZIO = {"mais": [0]*9, "dobra": set(), "sab": None, "sab_mais": 0,
           "tempo": [], "nivel": 0, "falha": 0, "impede": False, "aura": False}

# 1) caso comum: item com varios efeitos
x_comum = {"mais": [0, 1, 0, 0, 0, 0, 0, 0, 0], "dobra": {2}, "sab": None, "sab_mais": 2,
           "tempo": [(0, 1)], "nivel": 2, "falha": 10, "impede": False, "aura": True}
m, r, n = medir_magia(x_comum, BASE_MAGO_5, TEMPOS, SAB)
assert m == 23  # peso(antes)=30, peso(depois)=41, falha 10% -> 23%
assert r == 47  # tempo reduzido 47%
assert n == 2

# 2) lista vazia de efeitos -> x vazio, mago tem magias, nao retorna (0,0,0)
m, r, n = medir_magia(X_VAZIO, BASE_MAGO_5, TEMPOS, SAB)
assert m == 0 and r == 0 and n == 0

# 3) bardo nivel 1 (base zerada) -> peso(antes)=0 -> (0,0,0)
BASE_BARDO_1 = [0]*9
m, r, n = medir_magia(X_VAZIO, BASE_BARDO_1, TEMPOS, SAB)
assert m == 0 and r == 0 and n == 0

# 4) limite sabedoria: sab=25 (teto) com sab_mais nao passa de 25
x_sab_max = {"mais": [0]*9, "dobra": set(), "sab": 25, "sab_mais": 5,
             "tempo": [], "nivel": 0, "falha": 0, "impede": False, "aura": False}
m, r, n = medir_magia(x_sab_max, BASE_MAGO_5, TEMPOS, SAB)
assert m > 0  # sab 25 vs sab 18 (padrao do vazio) da diferenca

# 5) limite sabedoria: sab=10 (chao) com sab_mais sobe para 18 (igual ao padrao do vazio)
x_sab_min = {"mais": [0]*9, "dobra": set(), "sab": 10, "sab_mais": 8,
             "tempo": [], "nivel": 0, "falha": 0, "impede": False, "aura": False}
m, r, n = medir_magia(x_sab_min, BASE_MAGO_5, TEMPOS, SAB)
assert m == 0  # sab 10+8=18 igual ao padrao do vazio (sab=None -> 18)

# 6) limite falha: 100% zera o bonus de magias
x_falha_100 = {"mais": [1]*9, "dobra": {1,2,3}, "sab": None, "sab_mais": 0,
               "tempo": [], "nivel": 0, "falha": 100, "impede": False, "aura": False}
m, r, n = medir_magia(x_falha_100, BASE_MAGO_5, TEMPOS, SAB)
assert m == -100  # (peso*0/peso-1)*100 = -100

# 7) limite falha: 99% ainda deixa 1%
x_falha_99 = {"mais": [1]*9, "dobra": {1,2,3}, "sab": None, "sab_mais": 0,
              "tempo": [], "nivel": 0, "falha": 99, "impede": False, "aura": False}
m, r, n = medir_magia(x_falha_99, BASE_MAGO_5, TEMPOS, SAB)
assert m > -100

# 8) tempo modo 0 (subtrai) nao vai abaixo de 0
x_tempo_sub = {"mais": [0]*9, "dobra": set(), "sab": None, "sab_mais": 0,
               "tempo": [(0, 5)], "nivel": 0, "falha": 0, "impede": False, "aura": False}
m, r, n = medir_magia(x_tempo_sub, BASE_MAGO_5, TEMPOS, SAB)
assert r >= 0

# 9) tempo modo 1 (fixa) respeita teto 10
x_tempo_fixa = {"mais": [0]*9, "dobra": set(), "sab": None, "sab_mais": 0,
                "tempo": [(1, 15)], "nivel": 0, "falha": 0, "impede": False, "aura": False}
m, r, n = medir_magia(x_tempo_fixa, BASE_MAGO_5, TEMPOS, SAB)
assert r <= 100  # percentual nao estoura

# 10) tempo modo 2 (teto) nao sobe acima do original
x_tempo_teto = {"mais": [0]*9, "dobra": set(), "sab": None, "sab_mais": 0,
                "tempo": [(2, 2)], "nivel": 0, "falha": 0, "impede": False, "aura": False}
m, r, n = medir_magia(x_tempo_teto, BASE_MAGO_5, TEMPOS, SAB)
assert r >= 0  # tempo so melhora ou fica igual

# 11) nivel de conjurador soma
x_nivel = {"mais": [0]*9, "dobra": set(), "sab": None, "sab_mais": 0,
           "tempo": [], "nivel": 5, "falha": 0, "impede": False, "aura": False}
m, r, n = medir_magia(x_nivel, BASE_MAGO_5, TEMPOS, SAB)
assert n == 5

# 12) dobra niveis 1..a (b==0)
x_dobra_range = {"mais": [0]*9, "dobra": {1,2,3}, "sab": None, "sab_mais": 0,
                 "tempo": [], "nivel": 0, "falha": 0, "impede": False, "aura": False}
m, r, n = medir_magia(x_dobra_range, BASE_MAGO_5, TEMPOS, SAB)
assert m > 0  # dobra niveis 1-3 aumenta peso

# 13) dobra nivel unico (b & DOBRA_SO_O_NIVEL)
x_dobra_unico = {"mais": [0]*9, "dobra": {4}, "sab": None, "sab_mais": 0,
                 "tempo": [], "nivel": 0, "falha": 0, "impede": False, "aura": False}
m, r, n = medir_magia(x_dobra_unico, BASE_MAGO_5, TEMPOS, SAB)
assert m > 0

# 14) mais com bitmask (b nao 0, nao DOBRA_SO_O_NIVEL)
x_mais_bit = {"mais": [0, 2, 0, 0, 0, 0, 0, 0, 0], "dobra": set(), "sab": None, "sab_mais": 0,
              "tempo": [], "nivel": 0, "falha": 0, "impede": False, "aura": False}
m, r, n = medir_magia(x_mais_bit, BASE_MAGO_5, TEMPOS, SAB)
assert m > 0

# 15) sab override (op 49 b=1) substitui sabedoria base: sab=12 < 18 padrao -> menos magias
x_sab_override = {"mais": [0]*9, "dobra": set(), "sab": 12, "sab_mais": 0,
                  "tempo": [], "nivel": 0, "falha": 0, "impede": False, "aura": False}
m, r, n = medir_magia(x_sab_override, BASE_MAGO_5, TEMPOS, SAB)
assert m < 0  # sab 12 da menos extras que sab 18 padrao

print("CERTO")

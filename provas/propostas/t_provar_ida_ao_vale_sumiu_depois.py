from funcao import sumiu_depois

# UVVOLTOU no início do log (i = 0): testa i >= 0 vs i > 0
log_i0 = "UVVOLTOU1,m_nValue=1 Name=UVQGIRO,m_nValue=30 UVREF vivo Name=UVQGIRO,m_nValue=165"
assert sumiu_depois(log_i0, 1) == 9.0

# UVVOLTOU não no início (i > 0): testa i >= 0 vs i <= 0
log_i_pos = "xxxUVVOLTOU1,m_nValue=1 Name=UVQGIRO,m_nValue=30 UVREF vivo Name=UVQGIRO,m_nValue=165"
assert sumiu_depois(log_i_pos, 1) == 9.0

# UVVOLTOU não encontrado (i = -1): testa i >= 0
assert sumiu_depois("sem o marcador", 1) == 0

# UVREF vivo no início de d (u = 0): testa u < 0 vs u <= 0
log_u0 = "UVVOLTOU2,m_nValue=1 UVREF vivo Name=UVQGIRO,m_nValue=165"
assert sumiu_depois(log_u0, 2) == 0

# UVREF vivo não encontrado (u = -1): testa u < 0
log_u_neg = "UVVOLTOU3,m_nValue=1 Name=UVQGIRO,m_nValue=30 Name=UVQGIRO,m_nValue=150"
assert sumiu_depois(log_u_neg, 3) == 8.0

# Hora exatamente na posição do UVREF vivo (k == u): testa k < u vs k <= u
# UVREF vivo em posição ~46, UVQGIRO antes e depois
log_ku = "UVVOLTOU4,m_nValue=1 Name=UVQGIRO,m_nValue=30 UVREF vivo Name=UVQGIRO,m_nValue=165"
assert sumiu_depois(log_ku, 4) == 9.0

# Limite exato s = 8.0: testa s > 8 vs s >= 8
log_s8 = "UVVOLTOU5,m_nValue=1 Name=UVQGIRO,m_nValue=30 UVREF vivo Name=UVQGIRO,m_nValue=150"
assert sumiu_depois(log_s8, 5) == 0

# s = 8.1: passa do limite
log_s81 = "UVVOLTOU6,m_nValue=1 Name=UVQGIRO,m_nValue=30 UVREF vivo Name=UVQGIRO,m_nValue=151"
assert sumiu_depois(log_s81, 6) == 8.1

# UVUNICOS vs UVQGIRO: testa m[1] == "UVUNICOS" vs !=
log_unicos = "UVVOLTOU7,m_nValue=1 Name=UVUNICOS,m_nValue=315 UVREF vivo Name=UVUNICOS,m_nValue=435"
assert sumiu_depois(log_unicos, 7) == 0

log_unicos_mais = "UVVOLTOU8,m_nValue=1 Name=UVUNICOS,m_nValue=315 UVREF vivo Name=UVUNICOS,m_nValue=436"
assert sumiu_depois(log_unicos_mais, 8) == 8.1

# Misto UVUNICOS e UVQGIRO: cada um com seu offset
log_misto = "UVVOLTOU9,m_nValue=1 Name=UVQGIRO,m_nValue=30 Name=UVUNICOS,m_nValue=315 UVREF vivo Name=UVQGIRO,m_nValue=165"
assert sumiu_depois(log_misto, 9) == 9.0

# Misto com UVUNICOS primeiro (testa offset 300 vs 301)
log_misto_unicos_first = "UVVOLTOU10,m_nValue=1 Name=UVUNICOS,m_nValue=315 Name=UVQGIRO,m_nValue=165"
assert sumiu_depois(log_misto_unicos_first, 10) == 9.0

# Misto com UVQGIRO primeiro (testa offset 15 vs 16)
log_misto_qgiro_first = "UVVOLTOU11,m_nValue=1 Name=UVQGIRO,m_nValue=30 Name=UVUNICOS,m_nValue=450"
assert sumiu_depois(log_misto_qgiro_first, 11) == 9.0

# Sem horas (lista vazia) e sem UVREF vivo -> retorna 1
log_sem_horas = "UVVOLTOU12,m_nValue=1"
assert sumiu_depois(log_sem_horas, 12) == 1

# Com horas mas sem UVREF vivo: horas[-1][1] - horas[0][1] = 0 -> max(round(0,1), 1) = 1
log_com_horas_iguais = "UVVOLTOU13,m_nValue=1 Name=UVQGIRO,m_nValue=30 Name=UVUNICOS,m_nValue=315"
assert sumiu_depois(log_com_horas_iguais, 13) == 1

# Com horas diferentes sem UVREF vivo: diff > 0, divisão inteira
log_com_horas_diff = "UVVOLTOU14,m_nValue=1 Name=UVQGIRO,m_nValue=30 Name=UVQGIRO,m_nValue=150"
assert sumiu_depois(log_com_horas_diff, 14) == 8.0

# Com horas diferentes sem UVREF vivo: divisão NÃO inteira (testa round(..., 1) vs round(..., 2))
log_com_horas_diff_frac = "UVVOLTOU15,m_nValue=1 Name=UVQGIRO,m_nValue=30 Name=UVQGIRO,m_nValue=151"
assert sumiu_depois(log_com_horas_diff_frac, 15) == 8.1

# Vista = 0 (nenhuma hora antes de UVREF vivo) -> s = 0 -> 0
log_vista0 = "UVVOLTOU16,m_nValue=1 UVREF vivo Name=UVQGIRO,m_nValue=30"
assert sumiu_depois(log_vista0, 16) == 0

# Vista > 0 mas último = vista -> s = 0 -> 0
log_ultimo_igual_vista = "UVVOLTOU17,m_nValue=1 Name=UVQGIRO,m_nValue=30 UVREF vivo Name=UVQGIRO,m_nValue=45"
assert sumiu_depois(log_ultimo_igual_vista, 17) == 0

# n diferente: UVVOLTOU99 vs n=1 -> não encontra -> 0
log_n_diff = "UVVOLTOU99,m_nValue=1 Name=UVQGIRO,m_nValue=30 UVREF vivo Name=UVQGIRO,m_nValue=165"
assert sumiu_depois(log_n_diff, 1) == 0

# Log vazio
assert sumiu_depois("", 1) == 0

# Apenas UVVOLTOU sem mais nada -> d não vazio, mas sem horas -> horas=[] -> retorna 1
log_so_volta = "UVVOLTOU18,m_nValue=1"
assert sumiu_depois(log_so_volta, 18) == 1

# UVREF vivo presente mas sem horas antes dele
log_ref_sem_horas_antes = "UVVOLTOU19,m_nValue=1 UVREF vivo Name=UVQGIRO,m_nValue=30 Name=UVQGIRO,m_nValue=150"
assert sumiu_depois(log_ref_sem_horas_antes, 19) == 0

# Testa offset 300 (UVUNICOS) vs 301: UVUNICOS primeiro, UVQGIRO último, sem UVREF vivo
log_offset_unicos = "UVVOLTOU20,m_nValue=1 Name=UVUNICOS,m_nValue=315 Name=UVQGIRO,m_nValue=165"
assert sumiu_depois(log_offset_unicos, 20) == 9.0

# Testa offset 15 (UVQGIRO) vs 16: UVQGIRO primeiro, UVUNICOS último, sem UVREF vivo
log_offset_qgiro = "UVVOLTOU21,m_nValue=1 Name=UVQGIRO,m_nValue=30 Name=UVUNICOS,m_nValue=450"
assert sumiu_depois(log_offset_qgiro, 21) == 9.0

# Testa divisão por 15: s = diff / 15
log_div15 = "UVVOLTOU22,m_nValue=1 Name=UVQGIRO,m_nValue=30 UVREF vivo Name=UVQGIRO,m_nValue=165"
assert sumiu_depois(log_div15, 22) == 9.0

# Testa round(..., 1): arredondamento a 1 casa no branch final
log_round_final = "UVVOLTOU23,m_nValue=1 Name=UVQGIRO,m_nValue=30 UVREF vivo Name=UVQGIRO,m_nValue=151"
assert sumiu_depois(log_round_final, 23) == 8.1

# Testa max(..., 1) no branch sem UVREF vivo
log_max1 = "UVVOLTOU24,m_nValue=1 Name=UVQGIRO,m_nValue=30"
assert sumiu_depois(log_max1, 24) == 1

# Testa default=0 no max para vista
log_default_vista = "UVVOLTOU25,m_nValue=1 UVREF vivo Name=UVQGIRO,m_nValue=30"
assert sumiu_depois(log_default_vista, 25) == 0

# Testa m_nValue=1 no find: se mudar para 2, não encontra
log_mnvalue = "UVVOLTOU26,m_nValue=1 Name=UVQGIRO,m_nValue=30 UVREF vivo Name=UVQGIRO,m_nValue=165"
assert sumiu_depois(log_mnvalue, 26) == 9.0

# m_nValue diferente no log
log_mnvalue2 = "UVVOLTOU27,m_nValue=2 Name=UVQGIRO,m_nValue=30 UVREF vivo Name=UVQGIRO,m_nValue=165"
assert sumiu_depois(log_mnvalue2, 1) == 0

# Testa re.finditer com padrão: Name=(UVQGIRO|UVUNICOS),m_nValue=(\d+)
# Se padrão não casa, horas vazio
log_sem_padrao = "UVVOLTOU28,m_nValue=1 UVREF vivo OutraCoisa=123"
assert sumiu_depois(log_sem_padrao, 28) == 0

# Testa que UVREF vivo deve estar em d (após UVVOLTOU)
log_ref_antes = "UVREF vivo UVVOLTOU29,m_nValue=1 Name=UVQGIRO,m_nValue=30 UVREF vivo Name=UVQGIRO,m_nValue=165"
assert sumiu_depois(log_ref_antes, 29) == 9.0

# Testa horas[0] vs horas[1] no branch u<0
log_horas_index = "UVVOLTOU30,m_nValue=1 Name=UVQGIRO,m_nValue=30 Name=UVQGIRO,m_nValue=150"
assert sumiu_depois(log_horas_index, 30) == 8.0

# Testa horas[-1] vs horas[-2] no branch u<0
log_horas_last = "UVVOLTOU31,m_nValue=1 Name=UVQGIRO,m_nValue=30 Name=UVQGIRO,m_nValue=150 Name=UVQGIRO,m_nValue=300"
assert sumiu_depois(log_horas_last, 31) == 18.0

# Testa regex group index m[2] (value) vs m[3] (inexistente)
log_regex_group = "UVVOLTOU32,m_nValue=1 Name=UVQGIRO,m_nValue=30 UVREF vivo Name=UVQGIRO,m_nValue=165"
assert sumiu_depois(log_regex_group, 32) == 9.0

print("CERTO")

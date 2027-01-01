from funcao import tipo_do_lancador

# Caso comum: arco longo (per=104)
assert tipo_do_lancador({"per": 104, "nome": "", "desc": "", "tiros": [], "enc": 0}) == "arco longo"

# Caso comum: arco curto (per=105)
assert tipo_do_lancador({"per": 105, "nome": "", "desc": "", "tiros": [], "enc": 0}) == "arco curto"

# Caso comum: funda (per=107)
assert tipo_do_lancador({"per": 107, "nome": "", "desc": "", "tiros": [], "enc": 0}) == "funda"

# Besta com "besta pesada" no nome
assert tipo_do_lancador({"per": 103, "nome": "Besta Pesada", "desc": "", "tiros": [{"bonus": 0}], "enc": 0}) == "besta pesada"

# Besta com "besta leve" no nome
assert tipo_do_lancador({"per": 103, "nome": "Besta Leve", "desc": "", "tiros": [{"bonus": 0}], "enc": 0}) == "besta leve"

# Besta com "besta pesada" na descricao
assert tipo_do_lancador({"per": 103, "nome": "", "desc": "Besta Pesada", "tiros": [{"bonus": 0}], "enc": 0}) == "besta pesada"

# Besta com "besta leve" na descricao
assert tipo_do_lancador({"per": 103, "nome": "", "desc": "Besta Leve", "tiros": [{"bonus": 0}], "enc": 0}) == "besta leve"

# Besta com ambos no texto -> cai no calculo de bonus (pes == lev == True)
assert tipo_do_lancador({"per": 103, "nome": "Besta Pesada Leve", "desc": "", "tiros": [{"bonus": 5}], "enc": 0}) == "besta pesada"

# Besta sem nenhum no texto, bonus - enc = 2 (limite exato -> pesada)
assert tipo_do_lancador({"per": 103, "nome": "Outra", "desc": "", "tiros": [{"bonus": 2}], "enc": 0}) == "besta pesada"

# Besta sem nenhum no texto, bonus - enc = 1 (um a menos -> leve)
assert tipo_do_lancador({"per": 103, "nome": "Outra", "desc": "", "tiros": [{"bonus": 1}], "enc": 0}) == "besta leve"

# Besta sem nenhum no texto, bonus - enc = 3 (um a mais -> pesada)
assert tipo_do_lancador({"per": 103, "nome": "Outra", "desc": "", "tiros": [{"bonus": 3}], "enc": 0}) == "besta pesada"

# Besta com enc > 0: bonus 5, enc 3 -> diff 2 (limite exato -> pesada)
assert tipo_do_lancador({"per": 103, "nome": "Outra", "desc": "", "tiros": [{"bonus": 5}], "enc": 3}) == "besta pesada"

# Besta com enc > 0: bonus 5, enc 4 -> diff 1 (um a menos -> leve)
assert tipo_do_lancador({"per": 103, "nome": "Outra", "desc": "", "tiros": [{"bonus": 5}], "enc": 4}) == "besta leve"

# Multiplos tiros: pega o max bonus
assert tipo_do_lancador({"per": 103, "nome": "Outra", "desc": "", "tiros": [{"bonus": 1}, {"bonus": 5}, {"bonus": 3}], "enc": 0}) == "besta pesada"

print("CERTO")

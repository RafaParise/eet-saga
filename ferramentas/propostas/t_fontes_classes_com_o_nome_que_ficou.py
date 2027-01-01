from funcao import com_o_nome_que_ficou

# Caso comum: ambos os prefixos existem
fontes = {"AP_VELHO": "valor_ap", "GA_VELHO": "valor_ga"}
troca = {"velho": "novo"}
assert com_o_nome_que_ficou(fontes, troca) == {"AP_VELHO": "valor_ap", "GA_VELHO": "valor_ga", "AP_NOVO": "valor_ap", "GA_NOVO": "valor_ga"}

# Apenas AP_ existe
fontes = {"AP_VELHO": "valor_ap"}
troca = {"velho": "novo"}
assert com_o_nome_que_ficou(fontes, troca) == {"AP_VELHO": "valor_ap", "AP_NOVO": "valor_ap"}

# Apenas GA_ existe
fontes = {"GA_VELHO": "valor_ga"}
troca = {"velho": "novo"}
assert com_o_nome_que_ficou(fontes, troca) == {"GA_VELHO": "valor_ga", "GA_NOVO": "valor_ga"}

# Nenhum prefixo existe (não adiciona nada)
fontes = {"OUTRO": "valor"}
troca = {"velho": "novo"}
assert com_o_nome_que_ficou(fontes, troca) == {"OUTRO": "valor"}

# fontes vazio
assert com_o_nome_que_ficou({}, {"velho": "novo"}) == {}

# troca vazio
fontes = {"AP_VELHO": "valor"}
assert com_o_nome_que_ficou(fontes, {}) == {"AP_VELHO": "valor"}

# Múltiplos mapeamentos em troca
fontes = {"AP_A": "1", "GA_A": "2", "AP_B": "3"}
troca = {"a": "x", "b": "y"}
assert com_o_nome_que_ficou(fontes, troca) == {"AP_A": "1", "GA_A": "2", "AP_B": "3", "AP_X": "1", "GA_X": "2", "AP_Y": "3"}

# novo já existe em fontes (setdefault não sobrescreve)
fontes = {"AP_VELHO": "velho_val", "AP_NOVO": "existente"}
troca = {"velho": "novo"}
assert com_o_nome_que_ficou(fontes, troca) == {"AP_VELHO": "velho_val", "AP_NOVO": "existente"}

# Case insensitive: velho em minúsculo, fontes em maiúsculo
fontes = {"AP_TESTE": "valor"}
troca = {"teste": "novo"}
assert com_o_nome_que_ficou(fontes, troca) == {"AP_TESTE": "valor", "AP_NOVO": "valor"}

# Case insensitive: velho em maiúsculo
fontes = {"AP_TESTE": "valor"}
troca = {"TESTE": "novo"}
assert com_o_nome_que_ficou(fontes, troca) == {"AP_TESTE": "valor", "AP_NOVO": "valor"}

# Chave com underscore no nome
fontes = {"AP_VELHO_NOME": "valor"}
troca = {"velho_nome": "novo_nome"}
assert com_o_nome_que_ficou(fontes, troca) == {"AP_VELHO_NOME": "valor", "AP_NOVO_NOME": "valor"}

# fontes não é modificado (cópia)
fontes = {"AP_VELHO": "valor"}
troca = {"velho": "novo"}
resultado = com_o_nome_que_ficou(fontes, troca)
assert "AP_NOVO" in resultado
assert "AP_NOVO" not in fontes

print("CERTO")

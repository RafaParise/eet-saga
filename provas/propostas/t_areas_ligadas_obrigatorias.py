from funcao import obrigatorias

# Caso comum: linhas de tabela com AR, BG, ID, IW
md = "| **AR1234** | desc |\n| BG5678 | desc |\n| ID9012 | desc |\n| IW3456 | desc |"
assert obrigatorias(md, "1") == ["bg1234", "bg5678", "id9012", "iw3456"]

# n="5": usa a linha inteira (não divide por "]("); PREFIXO["5"] = "id"
md5 = "| AR1111 | desc ] (link) |\n| BG2222 | desc ] (link) |"
assert obrigatorias(md5, "5") == ["id1111", "bg2222"]

# n="2": PREFIXO["2"] é vazio, AR vira "ar" + num
md2 = "| AR9999 | desc |"
assert obrigatorias(md2, "2") == ["ar9999"]

# n="3": PREFIXO["3"] é vazio, AR vira "ar" + num
md3 = "| AR8888 | desc |"
assert obrigatorias(md3, "3") == ["ar8888"]

# n="4": PREFIXO["4"] é vazio, AR vira "ar" + num
md4 = "| AR7777 | desc |"
assert obrigatorias(md4, "4") == ["ar7777"]

# n="6": PREFIXO["6"] = "iw", AR vira "iw" + num
md6 = "| AR6666 | desc |"
assert obrigatorias(md6, "6") == ["iw6666"]

# n="7": PREFIXO["7"] é vazio, AR vira "ar" + num
md7 = "| AR5555 | desc |"
assert obrigatorias(md7, "7") == ["ar5555"]

# BD e OH: prefixo + num em lowercase
md_bd_oh = "| BD1111 | desc |\n| OH2222 | desc |"
assert obrigatorias(md_bd_oh, "1") == ["bd1111", "oh2222"]

# Duplicados: só entra uma vez
md_dup = "| AR1234 | desc |\n| AR1234 | desc |\n| BG5678 | desc |"
assert obrigatorias(md_dup, "1") == ["bg1234", "bg5678"]

# Linha sem padrão numérico na tabela: ignorada
md_no_match = "| **texto** | desc |\n| outro | desc |"
assert obrigatorias(md_no_match, "1") == []

# Texto vazio
assert obrigatorias("", "1") == []

# Linha que não é tabela (não começa com |)
md_not_table = "AR1234 | desc\n| BG5678 | desc |"
assert obrigatorias(md_not_table, "1") == ["bg5678"]

# Limite do regex: número no final da célula
md_limite = "| **AR1234**extra | desc |"
assert obrigatorias(md_limite, "1") == ["bg1234"]

# n="5" com AR: usa PREFIXO["5"] = "id"
md5_ar = "| AR9999 | desc ] (link) |"
assert obrigatorias(md5_ar, "5") == ["id9999"]

# Linha com ** mas sem padrão AR/BG/BD/ID/IW/OH: ignorada
md_star_no_match = "| **ABC1234** | desc |"
assert obrigatorias(md_star_no_match, "1") == []

# Linha com padrão mas sem ** no início: ainda pega (regex permite \** opcional)
md_no_star = "| AR1234 | desc |"
assert obrigatorias(md_no_star, "1") == ["bg1234"]

# Múltiplos padrões na mesma linha
md_multi = "| AR1111 e BG2222 | desc |"
assert obrigatorias(md_multi, "1") == ["bg1111", "bg2222"]

# n="1" com BG: PREFIXO["1"] = "bg", BG vira "bg" + num
md_bg = "| BG9999 | desc |"
assert obrigatorias(md_bg, "1") == ["bg9999"]

# n="1" com ID: PREFIXO["1"] = "bg", mas ID não é AR, vira "id" + num
md_id = "| ID9999 | desc |"
assert obrigatorias(md_id, "1") == ["id9999"]

# n="1" com IW: vira "iw" + num
md_iw = "| IW9999 | desc |"
assert obrigatorias(md_iw, "1") == ["iw9999"]

# Linha com ] ( mas n != "5": divide por ] (
md_split = "| AR1234 ] (link) | desc |"
assert obrigatorias(md_split, "1") == ["bg1234"]

# Ordem preservada: aparece BG primeiro, depois AR
md_ordem = "| BG2222 | desc |\n| AR1111 | desc |"
assert obrigatorias(md_ordem, "1") == ["bg2222", "bg1111"]

# Limite do regex: 3 dígitos (não casa, precisa 4)
md_3dig = "| AR123 | desc |"
assert obrigatorias(md_3dig, "1") == []

# Limite do regex: 5 dígitos (não casa, \b exige fronteira após 4 dígitos)
md_5dig = "| AR12345 | desc |"
assert obrigatorias(md_5dig, "1") == []

# n="5" com BG: não é AR, usa prefixo BG + num
md5_bg = "| BG9999 | desc ] (link) |"
assert obrigatorias(md5_bg, "5") == ["bg9999"]

# n="5" com ID: usa "id" + num
md5_id = "| ID9999 | desc ] (link) |"
assert obrigatorias(md5_id, "5") == ["id9999"]

# n="5" com IW: usa "iw" + num
md5_iw = "| IW9999 | desc ] (link) |"
assert obrigatorias(md5_iw, "5") == ["iw9999"]

# n="5" com BD: usa "bd" + num
md5_bd = "| BD9999 | desc ] (link) |"
assert obrigatorias(md5_bd, "5") == ["bd9999"]

# n="5" com OH: usa "oh" + num
md5_oh = "| OH9999 | desc ] (link) |"
assert obrigatorias(md5_oh, "5") == ["oh9999"]

# Célula com ponto antes do número: \b não casa (ponto não é \w), então ignora
md_dot = "| AR.1234 | desc |"
assert obrigatorias(md_dot, "1") == []

# Linha com pipe no meio mas não no início: ignorada
md_pipe_mid = "texto | AR1234 | desc"
assert obrigatorias(md_pipe_mid, "1") == []

# Duas linhas de tabela, segunda sem match
md_second_no = "| AR1111 | desc |\n| **texto** | desc |"
assert obrigatorias(md_second_no, "1") == ["bg1111"]

# n="6" com BG: PREFIXO["6"]="iw", mas BG não é AR, vira "bg" + num
md6_bg = "| BG9999 | desc |"
assert obrigatorias(md6_bg, "6") == ["bg9999"]

# n="6" com AR: PREFIXO["6"]="iw", AR vira "iw" + num
md6_ar = "| AR9999 | desc |"
assert obrigatorias(md6_ar, "6") == ["iw9999"]

# n="2" com BG: PREFIXO["2"]="", BG vira "bg" + num
md2_bg = "| BG9999 | desc |"
assert obrigatorias(md2_bg, "2") == ["bg9999"]

# n="5" com ] ( na linha: não divide (n == "5")
md5_split = "| AR1234 ] (link) | desc |"
assert obrigatorias(md5_split, "5") == ["id1234"]

# n="1" com ] ( na linha: divide por ] ( e pega a primeira parte
md1_split = "| AR1234 ] (link) | desc |"
assert obrigatorias(md1_split, "1") == ["bg1234"]

# n="5" sem ] ( na linha: usa a linha toda
md5_no_split = "| AR1234 | desc |"
assert obrigatorias(md5_no_split, "5") == ["id1234"]

# PREFIXO[n] vazio (n="2","3","4","7"): "ar" é usado para AR
md_pref_vazio = "| AR1234 | desc |"
assert obrigatorias(md_pref_vazio, "2") == ["ar1234"]
assert obrigatorias(md_pref_vazio, "3") == ["ar1234"]
assert obrigatorias(md_pref_vazio, "4") == ["ar1234"]
assert obrigatorias(md_pref_vazio, "7") == ["ar1234"]

# Duplicados não entram (testa if z not in out)
md_dup2 = "| AR1111 | desc |\n| AR1111 | desc |\n| AR1111 | desc |"
assert obrigatorias(md_dup2, "1") == ["bg1111"]

# Múltiplos prefixos diferentes na mesma linha
md_multi_pref = "| AR1111 BG2222 ID3333 | desc |"
assert obrigatorias(md_multi_pref, "1") == ["bg1111", "bg2222", "id3333"]

# n="6" com AR: PREFIXO["6"]="iw", AR vira "iw" + num
md6_ar2 = "| AR9999 | desc |"
assert obrigatorias(md6_ar2, "6") == ["iw9999"]

# n="6" com BG: PREFIXO["6"]="iw", mas BG não é AR, vira "bg" + num
md6_bg2 = "| BG9999 | desc |"
assert obrigatorias(md6_bg2, "6") == ["bg9999"]

# n="5" sem ] ( : usa a linha toda (não divide)
md5_no_paren = "| AR1234 | desc |"
assert obrigatorias(md5_no_paren, "5") == ["id1234"]

# n="1" sem ] ( : usa a linha toda (não divide)
md1_no_paren = "| AR1234 | desc |"
assert obrigatorias(md1_no_paren, "1") == ["bg1234"]

# n="5" com ] ( : NÃO divide (condição n != "5" é falsa)
md5_com_paren = "| AR1234 ] (link) | desc |"
assert obrigatorias(md5_com_paren, "5") == ["id1234"]

# n="1" com ] ( : DIVIDE por ] ( e pega primeira parte
md1_com_paren = "| AR1234 ] (link) | desc |"
assert obrigatorias(md1_com_paren, "1") == ["bg1234"]

# n="2" com ] ( : DIVIDE (n != "5" é verdadeiro)
md2_com_paren = "| AR1234 ] (link) | desc |"
assert obrigatorias(md2_com_paren, "2") == ["ar1234"]

# Testa split pega índice [0] (primeira parte), não [1]
md_split_idx = "| AR1111 ] (link) | desc |"
assert obrigatorias(md_split_idx, "1") == ["bg1111"]

# n="1" com ] ( : divide e pega primeira parte (antes de ] () - ainda vê BG2222 na primeira parte
md1_paren_diff = "| AR1111 ] (link) | BG2222 | desc |"
assert obrigatorias(md1_paren_diff, "1") == ["bg1111", "bg2222"]

# n="5" com ] ( : NÃO divide, usa linha toda
md5_paren_full = "| AR1111 ] (link) | BG2222 | desc |"
assert obrigatorias(md5_paren_full, "5") == ["id1111", "bg2222"]

# n="1" sem ] ( : usa linha toda
md1_no_paren_full = "| AR1111 | BG2222 | desc |"
assert obrigatorias(md1_no_paren_full, "1") == ["bg1111", "bg2222"]

# n="2" com ] ( : divide (n != "5")
md2_paren = "| AR1111 ] (link) | desc |"
assert obrigatorias(md2_paren, "2") == ["ar1111"]

# n="3" com ] ( : divide
md3_paren = "| AR1111 ] (link) | desc |"
assert obrigatorias(md3_paren, "3") == ["ar1111"]

# n="4" com ] ( : divide
md4_paren = "| AR1111 ] (link) | desc |"
assert obrigatorias(md4_paren, "4") == ["ar1111"]

# n="6" com ] ( : divide
md6_paren = "| AR1111 ] (link) | desc |"
assert obrigatorias(md6_paren, "6") == ["iw1111"]

# n="7" com ] ( : divide
md7_paren = "| AR1111 ] (link) | desc |"
assert obrigatorias(md7_paren, "7") == ["ar1111"]

# --- Testes para pegar mutações específicas ---

# MUTAÇÃO 50: condição vira '](' in l or n != "5"
# Caso: ] ( presente E n="5" -> original NÃO divide, mutação DIVIDE
md_mut50 = "| AR1111 ] (link) | desc |"
assert obrigatorias(md_mut50, "5") == ["id1111"]  # original: linha toda -> id1111

# Caso: ] ( ausente E n="1" -> original DIVIDE (usa linha toda), mutação NÃO divide
md_mut50b = "| AR1111 | desc |"
assert obrigatorias(md_mut50b, "1") == ["bg1111"]

# MUTAÇÃO 63: condição vira '](' not in l and n != "5"
# Caso: ] ( presente E n="1" -> original DIVIDE, mutação NÃO divide
md_mut63 = "| AR1111 ] (link) | desc |"
assert obrigatorias(md_mut63, "1") == ["bg1111"]

# MUTAÇÃO 64: condição vira '](' in l and n == "5"
# Caso: ] ( presente E n="1" -> original DIVIDE, mutação NÃO divide
md_mut64 = "| AR1111 ] (link) | desc |"
assert obrigatorias(md_mut64, "1") == ["bg1111"]

# MUTAÇÃO 66: usa split()[1] em vez de split()[0]
# Primeira parte SEM match, segunda parte COM match
# Original: pega primeira parte -> [], mutação: pega segunda parte -> ["bg2222"]
md_mut66 = "| texto ] (link) AR2222 | desc |"
assert obrigatorias(md_mut66, "1") == []

# --- Testes específicos para pegar as mutações que escaparam ---

# MUTAÇÃO 50: condição '](' in l or n != "5"
# Diferença: n="5" COM ]( -> original NÃO divide, mutação DIVIDE
# Linha: primeira parte tem AR1111, segunda parte tem AR2222
# Original (não divide): vê ambos -> ["id1111", "id2222"]
# Mutação (divide): vê só primeira parte -> ["id1111"]
md_mut50 = "| AR1111](link) AR2222 | desc |"
assert obrigatorias(md_mut50, "5") == ["id1111", "id2222"]

# MUTAÇÃO 63: condição '](' not in l and n != "5"
# Diferença: n="1" COM ]( -> original DIVIDE, mutação NÃO divide
# Linha: primeira parte tem AR1111, segunda parte tem AR2222
# Original (divide): vê só primeira parte -> ["bg1111"]
# Mutação (não divide): vê ambos -> ["bg1111", "bg2222"]
md_mut63 = "| AR1111](link) AR2222 | desc |"
assert obrigatorias(md_mut63, "1") == ["bg1111"]

# MUTAÇÃO 64: condição '](' in l and n == "5"
# Diferença: n="1" COM ]( -> original DIVIDE, mutação NÃO divide
# Mesmo caso da mutação 63
md_mut64 = "| AR1111](link) AR2222 | desc |"
assert obrigatorias(md_mut64, "1") == ["bg1111"]

# MUTAÇÃO 66: usa split()[1] (segunda parte)
# Diferença: primeira parte SEM match, segunda parte COM match
# Original (índice 0): [] | Mutação (índice 1): ["bg2222"]
md_mut66b = "| texto](link) AR2222 | desc |"
assert obrigatorias(md_mut66b, "1") == []

print("CERTO")

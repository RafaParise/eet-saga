from funcao import sai

def ler_vazio(_):
    return []

def ler_sem_transicoes(_):
    return [[[], [], []]]

def ler_com_saida_direta(_):
    return [[[], [], [("True()", "acao", None, None)]]]

def ler_com_volta(_):
    return [[[], [], [("True()", "JoinParty()", None, None)]]]

def ler_com_alvo_valido(arq):
    if arq == "arq1":
        return [[[], [], [("True()", "acao", ("arq2", 0), None)]]]
    return [[[], [], [("True()", "acao", None, None)]]]

def ler_ciclo(_):
    return [[[], [], [("True()", "acao", ("arq1", 0), None)]]]

def ler_global_eq(_):
    return [[[], [], [("Global(\"chapter\",\"global\",5)", "acao", None, None)]]]

def ler_global_gt(_):
    return [[[], [], [("GlobalGT(\"chapter\",\"global\",5)", "acao", None, None)]]]

def ler_global_lt(_):
    return [[[], [], [("GlobalLT(\"chapter\",\"global\",5)", "acao", None, None)]]]

def ler_areacheck(_):
    return [[[], [], [("AreaCheck(\"AR0100\")", "acao", None, None)]]]

def ler_or(_):
    return [[[], [], [("OR(2) True() False()", "acao", None, None)]]]

def ler_muitos_desconhecidos(_):
    gatilhos = " ".join([f"Global(\"v{i}\",\"global\",1)" for i in range(15)])
    return [[[], [], [(gatilhos, "acao", None, None)]]]

# 1. Caso comum: arquivo vazio ou índice fora do range -> True
assert sai(ler_vazio, "arq", 0, 1, "area") == (True, set())
assert sai(ler_sem_transicoes, "arq", 5, 1, "area") == (True, set())

# 2. Transição com alvo None -> True
assert sai(ler_com_saida_direta, "arq", 0, 1, "area") == (True, set())

# 3. Transição com JoinParty -> False (não pode sair)
assert sai(ler_com_volta, "arq", 0, 1, "area") == (False, set())

# 4. Transição com alvo válido que leva a saída -> True
assert sai(ler_com_alvo_valido, "arq1", 0, 1, "area") == (True, set())

# 5. Ciclo detectado -> False
assert sai(ler_ciclo, "arq1", 0, 1, "area") == (False, set())

# 6. Global igual ao capítulo (capitulo=5) -> True
assert sai(ler_global_eq, "arq", 0, 5, "area") == (True, set())

# 7. Global igual: valor exato (5), um a menos (4) -> False, um a mais (6) -> False
assert sai(ler_global_eq, "arq", 0, 4, "area") == (False, set())
assert sai(ler_global_eq, "arq", 0, 6, "area") == (False, set())

# 8. GlobalGT: capitulo=6 -> 6>5 True; capitulo=5 -> 5>5 False; capitulo=4 -> 4>5 False
assert sai(ler_global_gt, "arq", 0, 6, "area") == (True, set())
assert sai(ler_global_gt, "arq", 0, 5, "area") == (False, set())
assert sai(ler_global_gt, "arq", 0, 4, "area") == (False, set())

# 9. GlobalLT: capitulo=4 -> 4<5 True; capitulo=5 -> 5<5 False; capitulo=6 -> 6<5 False
assert sai(ler_global_lt, "arq", 0, 4, "area") == (True, set())
assert sai(ler_global_lt, "arq", 0, 5, "area") == (False, set())
assert sai(ler_global_lt, "arq", 0, 6, "area") == (False, set())

# 10. AreaCheck: área igual -> True; diferente -> False
assert sai(ler_areacheck, "arq", 0, 1, "AR0100") == (True, set())
assert sai(ler_areacheck, "arq", 0, 1, "AR0200") == (False, set())

# 11. OR(2) True False -> grupo tem True -> True
assert sai(ler_or, "arq", 0, 1, "area") == (True, set())

# 12. Muitos desconhecidos (> LIMITE=12) -> None (com duvidas)
assert sai(ler_muitos_desconhecidos, "arq", 0, 1, "area")[0] is None

print("CERTO")

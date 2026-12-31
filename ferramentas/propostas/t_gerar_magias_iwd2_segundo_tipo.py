from funcao import segundo_tipo

# Caso comum: hostil=True, op 12 presente -> 10
assert segundo_tipo({"hostil": True}, [{"op": 12, "res": ""}]) == 10

# hostil=True, op 12 ausente -> 11
assert segundo_tipo({"hostil": True}, [{"op": 5, "res": ""}]) == 11

# hostil=False, op em {0,27,28,120,177,272} -> 7
assert segundo_tipo({"hostil": False}, [{"op": 0, "res": ""}]) == 7
assert segundo_tipo({"hostil": False}, [{"op": 27, "res": ""}]) == 7
assert segundo_tipo({"hostil": False}, [{"op": 28, "res": ""}]) == 7
assert segundo_tipo({"hostil": False}, [{"op": 120, "res": ""}]) == 7
assert segundo_tipo({"hostil": False}, [{"op": 177, "res": ""}]) == 7
assert segundo_tipo({"hostil": False}, [{"op": 272, "res": ""}]) == 7

# hostil=False, op fora do conjunto -> 13
assert segundo_tipo({"hostil": False}, [{"op": 5, "res": ""}]) == 13

# op 67 presente -> 6 (prioridade máxima)
assert segundo_tipo({"hostil": True}, [{"op": 67, "res": ""}]) == 6
assert segundo_tipo({"hostil": False}, [{"op": 67, "res": ""}]) == 6

# res "uvmvibo" presente -> 6 (prioridade máxima)
assert segundo_tipo({"hostil": True}, [{"op": 5, "res": "uvmvibo"}]) == 6
assert segundo_tipo({"hostil": False}, [{"op": 5, "res": "uvmvibo"}]) == 6

# Limites: op 66 (um a menos que 67) não dispara o 6
assert segundo_tipo({"hostil": True}, [{"op": 66, "res": ""}]) == 11
assert segundo_tipo({"hostil": False}, [{"op": 66, "res": ""}]) == 13

# Limites: op 68 (um a mais que 67) não dispara o 6
assert segundo_tipo({"hostil": True}, [{"op": 68, "res": ""}]) == 11
assert segundo_tipo({"hostil": False}, [{"op": 68, "res": ""}]) == 13

# Lista vazia: ops vazio, hostil=True -> 11 (sem op 12)
assert segundo_tipo({"hostil": True}, []) == 11

# Lista vazia: ops vazio, hostil=False -> 13 (sem op no conjunto)
assert segundo_tipo({"hostil": False}, []) == 13

print("CERTO")

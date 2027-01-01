from funcao import o_que_falta

# Caso comum: todas as categorias com itens
r = {
    "origem": {"a": "BG2", "b": "BG1", "c": "BG2", "d": "IWD"},
    "vivo": {"b"},
    "sem": {"x": ["a", "c"], "y": ["d"]},
    "texto": ["a", "b", "c"]
}
dec = {"a": ("junta", 1), "b": ("sai", 2), "c": ("junta", 3), "d": ("sai", 4)}
assert o_que_falta(r, dec) == {
    "junta": ["a", "c"],
    "sai": ["b", "d"],
    "sem funcao": ["d"],
    "texto": ["b"]
}

# guardados exclui apenas de junta e sai (sem funcao e texto nao filtram guardados)
assert o_que_falta(r, dec, guardados=frozenset(["a", "d"])) == {
    "junta": ["c"],
    "sai": ["b"],
    "sem funcao": ["d"],
    "texto": ["b"]
}

# dec vazio -> resultado vazio (tudo filtrado)
r2 = {"origem": {"a": "BG2"}, "vivo": set(), "sem": {"x": ["a"]}, "texto": ["a"]}
assert o_que_falta(r2, {}) == {}

# sem e texto vazios -> apenas junta (sai excluido porque origem BG2)
r3 = {"origem": {"a": "BG1", "b": "BG2"}, "vivo": {"b"}, "sem": {}, "texto": []}
dec3 = {"a": ("junta", 1), "b": ("sai", 2)}
assert o_que_falta(r3, dec3) == {"junta": ["a"]}

# origem BG2 e nao vivo -> parado=True, exclui de sem funcao e texto
r4 = {"origem": {"a": "BG2", "b": "BG1"}, "vivo": {"b"}, "sem": {"x": ["a", "b"]}, "texto": ["a", "b"]}
dec4 = {"a": ("junta", 1), "b": ("sai", 2)}
assert o_que_falta(r4, dec4) == {"junta": ["a"], "sai": ["b"], "sem funcao": ["b"], "texto": ["b"]}

# limite: origem exatamente "BG2" vs "BG1" vs outro
r5 = {"origem": {"a": "BG2", "b": "BG1", "c": "BG2X"}, "vivo": set(), "sem": {"x": ["a", "b", "c"]}, "texto": ["a", "b", "c"]}
dec5 = {"a": ("sai", 1), "b": ("sai", 2), "c": ("sai", 3)}
assert o_que_falta(r5, dec5) == {"sai": ["b", "c"], "sem funcao": ["b", "c"], "texto": ["b", "c"]}

# limite: n em vivo (exato, um a menos, um a mais na logica de conjunto)
r6 = {"origem": {"a": "BG2", "b": "BG2", "c": "BG2"}, "vivo": {"b"}, "sem": {"x": ["a", "b", "c"]}, "texto": ["a", "b", "c"]}
dec6 = {"a": ("junta", 1), "b": ("junta", 2), "c": ("junta", 3)}
assert o_que_falta(r6, dec6) == {"junta": ["a", "b", "c"], "sem funcao": ["b"], "texto": ["b"]}

# chaves com lista vazia sao omitidas do resultado
r7 = {"origem": {"a": "BG1"}, "vivo": set(), "sem": {"x": []}, "texto": []}
dec7 = {"a": ("sai", 1)}
assert o_que_falta(r7, dec7) == {"sai": ["a"]}

# decisao "junta" e "sai" sao strings exatas (case sensitive)
r8 = {"origem": {"a": "BG1", "b": "BG1"}, "vivo": set(), "sem": {}, "texto": []}
dec8 = {"a": ("junta", 1), "b": ("JUNTA", 2)}
assert o_que_falta(r8, dec8) == {"junta": ["a"]}

# "sai" com origem BG2 e nao vivo -> excluido da saida
r9 = {"origem": {"a": "BG2"}, "vivo": set(), "sem": {}, "texto": []}
dec9 = {"a": ("sai", 1)}
assert o_que_falta(r9, dec9) == {}

# "junta" com item em guardados -> excluido
r10 = {"origem": {"a": "BG1"}, "vivo": set(), "sem": {}, "texto": []}
dec10 = {"a": ("junta", 1)}
assert o_que_falta(r10, dec10, guardados=frozenset(["a"])) == {}

# sem funcao: item em sem mas parado=True -> excluido
r11 = {"origem": {"a": "BG2"}, "vivo": set(), "sem": {"x": ["a"]}, "texto": []}
dec11 = {}
assert o_que_falta(r11, dec11) == {}

# texto: item em texto mas parado=True -> excluido
r12 = {"origem": {"a": "BG2"}, "vivo": set(), "sem": {}, "texto": ["a"]}
dec12 = {}
assert o_que_falta(r12, dec12) == {}

# multiplo sem: union de valores
r13 = {"origem": {"a": "BG1", "b": "BG1", "c": "BG1"}, "vivo": set(), "sem": {"x": ["a"], "y": ["b", "c"]}, "texto": []}
dec13 = {}
assert o_que_falta(r13, dec13) == {"sem funcao": ["a", "b", "c"]}

# vivo vazio vs nao vazio muda parado
r14a = {"origem": {"a": "BG2"}, "vivo": set(), "sem": {"x": ["a"]}, "texto": ["a"]}
r14b = {"origem": {"a": "BG2"}, "vivo": {"a"}, "sem": {"x": ["a"]}, "texto": ["a"]}
assert o_que_falta(r14a, {}) == {}
assert o_que_falta(r14b, {}) == {"sem funcao": ["a"], "texto": ["a"]}

print("CERTO")

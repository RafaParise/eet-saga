from funcao import para_sempre

# Caso comum: efeitos novos com modo permanente (não 0 nem 0x1000)
s = {
    "equipe": {"a": {"efeitos": [(1, 0, 0, 1, 0, "fogo")]}},
    "gente": {"b": {"efeitos": [(2, 0, 0, 2, 0, "gelo")]}}
}
antes = {
    "equipe": {"a": {"efeitos": []}, "b": {"efeitos": []}},
    "gente": {}
}
assert para_sempre(s, antes) == {"fogo": {1}, "gelo": {2}}

# Lista vazia em s
s = {"equipe": {}, "gente": {}}
antes = {"equipe": {}, "gente": {}}
assert para_sempre(s, antes) == {}

# antes vazio, s com efeitos (chaves existem em antes)
s = {"equipe": {"a": {"efeitos": [(1, 0, 0, 1, 0, "fogo")]}}, "gente": {}}
antes = {"equipe": {"a": {"efeitos": []}}, "gente": {}}
assert para_sempre(s, antes) == {"fogo": {1}}

# modo == 0 (excluído)
s = {"equipe": {"a": {"efeitos": [(1, 0, 0, 0, 0, "fogo")]}}, "gente": {}}
antes = {"equipe": {"a": {"efeitos": []}}, "gente": {}}
assert para_sempre(s, antes) == {}

# modo == 0x1000 (4096) (excluído)
s = {"equipe": {"a": {"efeitos": [(1, 0, 0, 0x1000, 0, "fogo")]}}, "gente": {}}
antes = {"equipe": {"a": {"efeitos": []}}, "gente": {}}
assert para_sempre(s, antes) == {}

# modo == 1 (incluído, limite inferior)
s = {"equipe": {"a": {"efeitos": [(1, 0, 0, 1, 0, "fogo")]}}, "gente": {}}
antes = {"equipe": {"a": {"efeitos": []}}, "gente": {}}
assert para_sempre(s, antes) == {"fogo": {1}}

# modo == 4095 (incluído, um antes de 0x1000)
s = {"equipe": {"a": {"efeitos": [(1, 0, 0, 4095, 0, "fogo")]}}, "gente": {}}
antes = {"equipe": {"a": {"efeitos": []}}, "gente": {}}
assert para_sempre(s, antes) == {"fogo": {1}}

# modo == 4097 (incluído, um depois de 0x1000)
s = {"equipe": {"a": {"efeitos": [(1, 0, 0, 4097, 0, "fogo")]}}, "gente": {}}
antes = {"equipe": {"a": {"efeitos": []}}, "gente": {}}
assert para_sempre(s, antes) == {"fogo": {1}}

# Efeito já existia em antes (excluído)
s = {"equipe": {"a": {"efeitos": [(1, 0, 0, 1, 0, "fogo")]}}, "gente": {}}
antes = {"equipe": {"a": {"efeitos": [(1, 0, 0, 0, 0, "fogo")]}}, "gente": {}}
assert para_sempre(s, antes) == {}

# Efeito não existia em antes (incluído)
s = {"equipe": {"a": {"efeitos": [(1, 0, 0, 1, 0, "fogo")]}}, "gente": {}}
antes = {"equipe": {"a": {"efeitos": [(2, 0, 0, 0, 0, "gelo")]}}, "gente": {}}
assert para_sempre(s, antes) == {"fogo": {1}}

# Múltiplos efeitos no mesmo r (set acumula)
s = {"equipe": {"a": {"efeitos": [(1, 0, 0, 1, 0, "fogo"), (2, 0, 0, 2, 0, "fogo")]}}, "gente": {}}
antes = {"equipe": {"a": {"efeitos": []}}, "gente": {}}
assert para_sempre(s, antes) == {"fogo": {1, 2}}

# Efeito em equipe e gente
s = {"equipe": {"a": {"efeitos": [(1, 0, 0, 1, 0, "fogo")]}}, "gente": {"b": {"efeitos": [(2, 0, 0, 2, 0, "gelo")]}}}
antes = {"equipe": {"a": {"efeitos": []}, "b": {"efeitos": []}}, "gente": {}}
assert para_sempre(s, antes) == {"fogo": {1}, "gelo": {2}}

# antes tem equipe e gente
s = {"equipe": {"a": {"efeitos": [(1, 0, 0, 1, 0, "fogo")]}}, "gente": {}}
antes = {"equipe": {"a": {"efeitos": []}, "x": {"efeitos": [(9, 0, 0, 0, 0, "outro")]}}, "gente": {"y": {"efeitos": [(8, 0, 0, 0, 0, "outro2")]}}}
assert para_sempre(s, antes) == {"fogo": {1}}

print("CERTO")

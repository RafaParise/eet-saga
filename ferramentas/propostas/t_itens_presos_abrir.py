from funcao import abrir

# Caso comum: item direto em linhas com filhos
linhas = {"a": {"b", "c"}, "b": set(), "c": set()}
assert abrir("a", linhas) == {"b", "c"}

# Item direto em linhas sem filhos (folha)
linhas = {"x": set()}
assert abrir("x", linhas) == {"x"}

# Item não está em linhas, mas casa com POR_NUMERO (rndmag -> rndmagic)
linhas = {"rndmagic:1": {"m1"}, "rndmagic:2": {"m2"}}
assert abrir("rndmag01", linhas) == {"m1", "m2"}

# Limite do regex: exatamente 2 dígitos (rndmag01 casa, rndmag1 não, rndmag001 não)
linhas = {"rndmagic:1": {"m1"}}
assert abrir("rndmag1", linhas) == {"rndmag1"}  # não casa -> folha
assert abrir("rndmag001", linhas) == {"rndmag001"}  # não casa -> folha

# Outro prefixo POR_NUMERO: rndscr -> rndscrol
linhas = {"rndscrol:1": {"s1"}}
assert abrir("rndscr05", linhas) == {"s1"}

# Item não em linhas e não casa com POR_NUMERO -> vira folha
linhas = {}
assert abrir("desconhecido", linhas) == {"desconhecido"}

# Linhas vazias
linhas = {}
assert abrir("qualquer", linhas) == {"qualquer"}

# Ciclo: a -> b -> a (vistos evita loop infinito; nenhum é folha -> fim vazio)
linhas = {"a": {"b"}, "b": {"a"}}
assert abrir("a", linhas) == set()

# Múltiplos níveis: a -> b -> c (folha)
linhas = {"a": {"b"}, "b": {"c"}, "c": set()}
assert abrir("a", linhas) == {"c"}

# Item em linhas mas valor None (linhas.get devolve None -> falsy -> folha)
linhas = {"item": None}
assert abrir("item", linhas) == {"item"}

# POR_NUMERO com chave que não tem filhos em linhas -> folha
linhas = {}
assert abrir("rndwep99", linhas) == {"rndwep99"}

# União de vários filhos do mesmo prefixo
linhas = {"rndtreas:1": {"t1"}, "rndtreas:2": {"t2"}, "rndtreas:3": {"t3"}}
assert abrir("rndtre01", linhas) == {"t1", "t2", "t3"}

# Item que está em linhas E casa com POR_NUMERO: prioridade é estar em linhas (t=None)
linhas = {"rndmag01": {"direto"}, "rndmagic:1": {"via_prefixo"}}
assert abrir("rndmag01", linhas) == {"direto"}

print("CERTO")

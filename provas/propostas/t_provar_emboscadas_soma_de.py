from funcao import soma_de, collections

# Caso comum: tem tem 'a' 2x e 'b' 1x; op tem b1 com 'a' 1x, b2 com 'a' 1x e 'b' 1x -> soma 2
tem = collections.Counter([('a', 1), ('a', 2), ('b', 3)])
op = {'b1': collections.Counter([('a', 10)]), 'b2': collections.Counter([('a', 20), ('b', 30)])}
assert soma_de(tem, op) == 2

# tem vazio: falta = Counter(), tenta retorna 0 (n=0)
tem_vazio = collections.Counter()
op_com_bandos = {'b1': collections.Counter([('a', 1)])}
assert soma_de(tem_vazio, op_com_bandos) == 0

# op vazio: bandos = [], loop não roda, retorna 0
tem_com_itens = collections.Counter([('a', 1)])
op_vazio = {}
assert soma_de(tem_com_itens, op_vazio) == 0

# Limite: bandos[i] vazio (falsy) - pula esse bando
tem = collections.Counter([('a', 1)])
op_com_vazio = {'b1': collections.Counter(), 'b2': collections.Counter([('a', 1)])}
assert soma_de(tem, op_com_vazio) == 1

# Limite: bandos[i] - resto vazio (subconjunto exato) - entra no if
tem = collections.Counter([('a', 1), ('b', 1)])
op_exato = {'b1': collections.Counter([('a', 1)]), 'b2': collections.Counter([('b', 1)])}
assert soma_de(tem, op_exato) == 2

# Limite: bandos[i] - resto NÃO vazio (tem elemento extra) - não entra no if
tem = collections.Counter([('a', 1)])
op_com_extra = {'b1': collections.Counter([('a', 1), ('b', 1)])}
assert soma_de(tem, op_com_extra) == 0

# Limite: resto - bandos[i] vazio após subtração - recursão base
tem = collections.Counter([('a', 1)])
op = {'b1': collections.Counter([('a', 1)])}
assert soma_de(tem, op) == 1

# Múltiplos bandos possíveis: tem 'a' 2x; b1 'a' 1x, b2 'a' 1x -> precisa dos dois (desde=i evita reuso)
tem = collections.Counter([('a', 1), ('a', 1)])
op = {'b1': collections.Counter([('a', 1)]), 'b2': collections.Counter([('a', 1)])}
assert soma_de(tem, op) == 2

# Bando com contagem maior que o necessário - não é subconjunto
tem = collections.Counter([('a', 1)])
op_maior = {'b1': collections.Counter([('a', 1), ('a', 1)])}
assert soma_de(tem, op_maior) == 0

# Ordem dos bandos importa (desde=i): não reusa bando anterior
tem = collections.Counter([('a', 1), ('a', 1)])
op_ordem = {'b1': collections.Counter([('a', 1), ('a', 1)]), 'b2': collections.Counter([('a', 1)])}
assert soma_de(tem, op_ordem) == 1

# Vários elementos no tem, bandos combinam
tem = collections.Counter([('a', 1), ('b', 1), ('c', 1)])
op = {'b1': collections.Counter([('a', 1)]), 'b2': collections.Counter([('b', 1)]), 'b3': collections.Counter([('c', 1)])}
assert soma_de(tem, op) == 3

# Elemento em tem que não existe em nenhum bando
tem = collections.Counter([('a', 1), ('x', 1)])
op = {'b1': collections.Counter([('a', 1)])}
assert soma_de(tem, op) == 0

print("CERTO")

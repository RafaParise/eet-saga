from funcao import item

# Caso comum: r começa com ID, não está em do_iwd, acha por prefixo de 6 chars
assert item("IDRING95", ["RING95"]) == "RING95"

# Caso comum: acha por remoção de 'E'
assert item("IDRINGE95", ["RING95"]) == "RING95"

# r não começa com ID: retorna r direto
assert item("RING95", ["RING95"]) == "RING95"

# r já está em do_iwd: retorna r direto (não procura)
assert item("IDRING95", ["IDRING95", "RING95"]) == "IDRING95"

# do_iwd vazio: achado é None, retorna r
assert item("IDRING95", []) == "IDRING95"

# r vazio: não começa com ID, retorna vazio
assert item("", ["RING95"]) == ""

# r começa com ID mas sem match: retorna r
assert item("IDXXXXXX", ["RING95"]) == "IDXXXXXX"

# Limite: exatamente 6 chars após ID (x[:6] == r[2:])
assert item("IDABCDEF", ["ABCDEF"]) == "ABCDEF"

# Limite: 5 chars após ID (um a menos) - x[:6] pega tudo disponível
assert item("IDABCDE", ["ABCDE"]) == "ABCDE"

# Limite: 7 chars após ID (um a mais) - x[:6] != r[2:], mas pode achar por E
assert item("IDABCDEFG", ["ABCDEFG"]) == "ABCDEFG"

# Segundo if: match por remoção de E quando prefixo falha
assert item("IDABCEXXX", ["ABCXXX"]) == "ABCXXX"

# Múltiplos candidatos: pega o primeiro em ordem alfabética
assert item("IDRING95", ["RING95", "RING96"]) == "RING95"

# r com ID mas match exato em do_iwd tem prioridade sobre busca
assert item("IDRING95", ["IDRING95"]) == "IDRING95"

print("CERTO")

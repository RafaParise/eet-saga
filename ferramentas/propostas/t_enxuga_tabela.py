from funcao import tabela

# Caso comum: substituição com prefixos AP_ e GA_ (d é bytes)
assert tabela("spell", b"AP_FIRE\nGA_ICE\nNORMAL\n", {"fire": "FLAME", "ice": "FROST"}) == b"AP_FLAME\nGA_FROST\nNORMAL\n"

# Caso comum: sem prefixo
assert tabela("spell", b"FIRE\nICE\n", {"fire": "FLAME", "ice": "FROST"}) == b"FLAME\nFROST\n"

# SO_LINHA (hidespl): remove linhas cujo primeiro palavra está em muda
assert tabela("hidespl", b"FIRE\nICE\nWIND\n", {"fire": "X", "wind": "Y"}) == b"ICE\n"

# SO_LINHA: linha vazia mantida (split() retorna [])
assert tabela("hidespl", b"\nFIRE\n", {"fire": "X"}) == b"\n"

# Entrada vazia
assert tabela("spell", b"", {"fire": "FLAME"}) == b""

# muda vazia: retorna original inalterado
assert tabela("spell", b"FIRE\nICE\n", {}) == b"FIRE\nICE\n"

# Case-insensitive: chave em muda é lowercase
assert tabela("spell", b"fire\nFire\nFIRE\n", {"fire": "FLAME"}) == b"FLAME\nFLAME\nFLAME\n"

# Limite: nome exato na muda
assert tabela("spell", b"FIREBALL\n", {"fireball": "EXPLOSION"}) == b"EXPLOSION\n"

# Limite: um a menos (prefixo não casa)
assert tabela("spell", b"FIREBALL\n", {"fire": "X"}) == b"FIREBALL\n"

# Limite: um a mais (sufixo não casa)
assert tabela("spell", b"FIRE\n", {"fireball": "X"}) == b"FIRE\n"

# Múltiplas substituições na mesma linha
assert tabela("spell", b"FIRE ICE\n", {"fire": "FLAME", "ice": "FROST"}) == b"FLAME FROST\n"

# Linha só com espaços: split() retorna [], mantida no SO_LINHA
assert tabela("hidespl", b"   \nFIRE\n", {"fire": "X"}) == b"   \n"

# Valor com bytes não-ASCII (latin1)
assert tabela("spell", b"FIRE\n", {"fire": "FLAMÉ"}) == b"FLAM\xc9\n"

# Chave não existente: mantém original
assert tabela("spell", b"FIRE\nWATER\n", {"fire": "FLAME"}) == b"FLAME\nWATER\n"

print("CERTO")
